#!/usr/bin/env python3
"""CPU-optimized beat-synced ARAP object, logo, and VFX animation engine.

Combines librosa beat tracking, pwarp ARAP mesh deformation (delta=64),
chromatic aberration / scale impulses on drops, 4-frame QA previews,
and 2-pass FFmpeg -14 LUFS loudness normalization.
"""

from __future__ import annotations

import argparse
import glob
import json
import math
import multiprocessing as mp
import os
import re
import subprocess
import sys
import time
from dataclasses import dataclass
from typing import List, Sequence, Tuple

import cv2
import librosa
import numpy as np
from PIL import Image, ImageDraw
import pwarp
from pwarp.core import ops
from pwarp.core.arap import StepOne


@dataclass(frozen=True)
class BeatTimeline:
    """Extracted beat timestamps and frame-aligned energy curve."""

    duration: float
    fps: int
    total_frames: int
    tempo: float
    beat_times: Tuple[float, ...]
    rms_curve: Tuple[float, ...]


_WORKER_STATE: dict = {}


def load_rgba_canvas(image_path: str, size: int) -> Tuple[np.ndarray, np.ndarray]:
    """Load an image as centered RGBA (uint8) and binary subject mask (uint8)."""
    src = Image.open(image_path).convert("RGBA")
    src.thumbnail((int(size * 0.72), int(size * 0.72)), Image.Resampling.LANCZOS)

    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    ox = (size - src.width) // 2
    oy = (size - src.height) // 2
    canvas.paste(src, (ox, oy), src)

    rgba = np.array(canvas)
    alpha = rgba[:, :, 3]
    if int(alpha.min()) > 240:
        # Opaque input: treat whole centered plate as subject mask with slight margin.
        mask = np.zeros((size, size), dtype=np.uint8)
        mask[oy : oy + src.height, ox : ox + src.width] = 255
    else:
        mask = np.where(alpha > 20, 255, 0).astype(np.uint8)
    return rgba, mask


def build_cyber_backdrop(size: int, t: float, beat_hit: float) -> np.ndarray:
    """Render a clean dark studio radial backdrop with subtle beat glow (BGR)."""
    y, x = np.mgrid[0:size, 0:size].astype(np.float32)
    cx = size * 0.5 + math.sin(t * 0.9) * 14.0
    cy = size * 0.5 + math.cos(t * 0.7) * 10.0
    dist = np.sqrt((x - cx) ** 2 + (y - cy) ** 2) / (size * 0.65)
    glow = np.clip(1.0 - dist, 0.0, 1.0) ** 2.1

    base = np.zeros((size, size, 3), dtype=np.float32)
    base[:, :, 0] = 17.0 + glow * (38.0 + 36.0 * beat_hit)  # B
    base[:, :, 1] = 13.0 + glow * (26.0 + 28.0 * beat_hit)  # G
    base[:, :, 2] = 11.0 + glow * (8.0 + 6.0 * beat_hit)    # R

    # Subtle horizontal scanline grid for clean cyber aesthetic
    grid_y = ((y.astype(np.int32) % 36) == 0).astype(np.float32) * 5.0
    grid_x = ((x.astype(np.int32) % 36) == 0).astype(np.float32) * 5.0
    base[:, :, 0] += grid_y + grid_x
    base[:, :, 1] += (grid_y + grid_x) * 0.7
    return np.clip(base, 0, 255).astype(np.uint8)


def analyze_audio(audio_path: str, fps: int, max_duration: float | None) -> BeatTimeline:
    """Extract duration, tempo, beat timestamps, and normalized RMS energy."""
    y, sr = librosa.load(audio_path, sr=22050, mono=True, duration=max_duration)
    duration = float(librosa.get_duration(y=y, sr=sr))
    tempo_arr, beat_frames = librosa.beat.beat_track(y=y, sr=sr)
    tempo = float(np.atleast_1d(tempo_arr)[0])
    beat_times = tuple(float(t) for t in librosa.frames_to_time(beat_frames, sr=sr))

    total_frames = max(1, int(round(duration * fps)))
    rms = librosa.feature.rms(y=y, frame_length=1024, hop_length=512)[0]
    rms_t = librosa.frames_to_time(np.arange(len(rms)), sr=sr, hop_length=512)
    frame_times = np.arange(total_frames) / float(fps)
    rms_interp = np.interp(frame_times, rms_t, rms) if len(rms) else np.zeros(total_frames)
    peak = float(np.max(rms_interp)) if np.max(rms_interp) > 1e-6 else 1.0
    rms_norm = tuple(float(v / peak) for v in rms_interp)

    return BeatTimeline(
        duration=duration,
        fps=fps,
        total_frames=total_frames,
        tempo=tempo,
        beat_times=beat_times,
        rms_curve=rms_norm,
    )


def compute_beat_impulse(t: float, beat_times: Sequence[float]) -> float:
    """Return damped spring impulse [0..1] right after the nearest preceding beat."""
    dt = min((t - b for b in beat_times if t >= b), default=10.0)
    if dt > 0.65:
        return 0.0
    return float(max(0.0, math.exp(-6.5 * dt) * math.cos(14.0 * dt)))


def build_control_grid(size: int, bbox: Tuple[int, int, int, int]) -> dict:
    """Construct coarse ARAP mesh, precomputed StepOne matrices, and pin indices."""
    verts, faces = pwarp.triangular_mesh(size - 1, size - 1, delta=64)
    edges = ops.get_edges(len(faces), faces)
    gi, g_prod = StepOne.compute_g_matrix(verts, edges, faces)
    h_mat = StepOne.compute_h_matrix(edges, g_prod, gi, verts)

    x0, y0, x1, y1 = bbox
    anchors = set()
    # Pin image perimeter vertices so background frame stays rock solid
    for idx, (vx, vy) in enumerate(verts):
        if vx <= 2 or vx >= size - 3 or vy <= 2 or vy >= size - 3:
            anchors.add(idx)

    # Pick 5 semantic pins relative to the object bounding box:
    # 0=top, 1=left, 2=right, 3=center, 4=bottom_base
    cx = (x0 + x1) * 0.5
    cy = (y0 + y1) * 0.5
    targets = [
        (cx, y0 + (y1 - y0) * 0.12),
        (x0 + (x1 - x0) * 0.12, cy),
        (x1 - (x1 - x0) * 0.12, cy),
        (cx, cy),
        (cx, y1 - (y1 - y0) * 0.08),
    ]
    ctrl_indices: List[int] = []
    for tx, ty in targets:
        best_i = int(np.argmin((verts[:, 0] - tx) ** 2 + (verts[:, 1] - ty) ** 2))
        anchors.discard(best_i)
        if best_i not in ctrl_indices:
            ctrl_indices.append(best_i)

    anchor_list = sorted(anchors)
    return {
        "verts": verts,
        "faces": faces,
        "edges": edges,
        "precomputed": (gi, g_prod, h_mat),
        "anchors": np.array(anchor_list, dtype=np.int32),
        "ctrl_idx": np.array(ctrl_indices, dtype=np.int32),
    }


def _init_worker(rgba: np.ndarray, bbox: Tuple[int, int, int, int], mode: str, strength: float,
                 fps: int, beat_times: Tuple[float, ...], rms_curve: Tuple[float, ...]) -> None:
    size = rgba.shape[0]
    rig = build_control_grid(size, bbox)
    _WORKER_STATE.update({
        "rgba": rgba,
        "rgb": rgba[:, :, :3].copy(),
        "alpha3": np.repeat(rgba[:, :, 3:4], 3, axis=2),
        "size": size,
        "verts": rig["verts"],
        "faces": rig["faces"],
        "edges": rig["edges"],
        "precomputed": rig["precomputed"],
        "anchors": rig["anchors"],
        "ctrl_idx": rig["ctrl_idx"],
        "all_idx": np.concatenate([rig["anchors"], rig["ctrl_idx"]]),
        "mode": mode,
        "strength": strength,
        "fps": fps,
        "beat_times": beat_times,
        "rms_curve": rms_curve,
    })


def render_single_frame(frame_idx: int) -> Tuple[int, np.ndarray]:
    """Deterministically render frame_idx using precomputed ARAP mesh + beat FX."""
    st = _WORKER_STATE
    rgba: np.ndarray = st["rgba"]
    size: int = st["size"]
    verts: np.ndarray = st["verts"]
    faces: np.ndarray = st["faces"]
    anchors: np.ndarray = st["anchors"]
    ctrl_idx: np.ndarray = st["ctrl_idx"]
    all_idx: np.ndarray = st["all_idx"]
    mode: str = st["mode"]
    strength: float = st["strength"]

    t = frame_idx / float(st["fps"])
    rms = st["rms_curve"][min(frame_idx, len(st["rms_curve"]) - 1)]
    hit = compute_beat_impulse(t, st["beat_times"])
    energy = min(1.0, 0.65 * hit + 0.35 * rms)

    new_pts = verts[all_idx].astype(np.float64).copy()
    k = len(anchors)
    # Control offsets: [top, left, right, center, bottom]
    if mode == "bounce":
        squash = 14.0 * strength * energy
        float_y = 6.0 * strength * math.sin(2.0 * math.pi * 0.5 * t)
        new_pts[k + 0] += [0.0, squash + float_y]
        new_pts[k + 1] += [-squash * 0.55, float_y * 0.5]
        new_pts[k + 2] += [squash * 0.55, float_y * 0.5]
        new_pts[k + 3] += [0.0, float_y * 0.7]
        new_pts[k + 4] += [0.0, -squash * 0.25 + float_y * 0.3]
    elif mode == "sway":
        wave = (16.0 + 10.0 * energy) * strength * math.sin(2.0 * math.pi * 0.65 * t)
        bob = 5.0 * strength * math.cos(2.0 * math.pi * 1.3 * t)
        new_pts[k + 0] += [wave, bob]
        new_pts[k + 1] += [wave * 0.45, bob * 0.6]
        new_pts[k + 2] += [wave * 0.45, bob * 0.6]
        new_pts[k + 3] += [wave * 0.25, bob * 0.3]
        # Bottom stays pinned for flag/foliage feel
    else:  # pulse
        expand = 13.0 * strength * energy
        hover = 7.0 * strength * math.sin(2.0 * math.pi * 0.55 * t)
        new_pts[k + 0] += [0.0, -expand + hover]
        new_pts[k + 1] += [-expand, hover]
        new_pts[k + 2] += [expand, hover]
        new_pts[k + 3] += [0.0, hover]
        new_pts[k + 4] += [0.0, expand + hover]

    nv = pwarp.graph_warp(
        verts, faces, all_idx, new_pts,
        edges=st["edges"], precomputed=st["precomputed"],
    )
    warped_rgb = pwarp.graph_defined_warp(st["rgb"], verts, faces, nv, faces)
    warped_alpha = pwarp.graph_defined_warp(st["alpha3"], verts, faces, nv, faces)[:, :, 0:1]
    warped_rgba = np.concatenate([warped_rgb, warped_alpha], axis=2)

    # Beat-synced chromatic aberration micro-split on hard hits
    if hit > 0.25:
        shift = max(1, int(round(4.0 * strength * hit)))
        warped_rgba[:, :-shift, 0] = warped_rgba[:, shift:, 0]
        warped_rgba[:, shift:, 2] = warped_rgba[:, :-shift, 2]

    # Beat zoom pulse (smooth 1.00 -> 1.06)
    zoom = 1.0 + 0.055 * strength * energy
    if zoom > 1.001:
        m = cv2.getRotationMatrix2D((size * 0.5, size * 0.5), 0.0, zoom)
        warped_rgba = cv2.warpAffine(warped_rgba, m, (size, size), flags=cv2.INTER_LINEAR,
                                     borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))

    bg = build_cyber_backdrop(size, t, hit)
    fg_bgr = cv2.cvtColor(warped_rgba[:, :, :3], cv2.COLOR_RGB2BGR).astype(np.float32)
    alpha = (warped_rgba[:, :, 3:4].astype(np.float32)) / 255.0
    comp = fg_bgr * alpha + bg.astype(np.float32) * (1.0 - alpha)
    return frame_idx, np.clip(comp, 0, 255).astype(np.uint8)


def save_grid_overlay(rgba: np.ndarray, bbox: Tuple[int, int, int, int], out_path: str) -> None:
    """Save a labeled coordinate grid image so pin positions are visually verifiable."""
    size = rgba.shape[0]
    bg = Image.new("RGB", (size, size), (15, 20, 28))
    fg = Image.fromarray(rgba, mode="RGBA")
    bg.paste(fg, (0, 0), fg)
    draw = ImageDraw.Draw(bg)

    for step in range(0, size, 64):
        draw.line([(step, 0), (step, size)], fill=(45, 70, 95), width=1)
        draw.line([(0, step), (size, step)], fill=(45, 70, 95), width=1)
        draw.text((step + 3, 4), str(step), fill=(120, 220, 255))
        draw.text((4, step + 3), str(step), fill=(120, 220, 255))

    x0, y0, x1, y1 = bbox
    draw.rectangle([x0, y0, x1, y1], outline=(0, 240, 200), width=2)
    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
    bg.save(out_path)


def save_preview_sheet(timeline: BeatTimeline, out_path: str) -> None:
    """Render 4 representative frames (idle, beat peak, recoil, mid-sway) into one contact sheet."""
    peak_idx = int(np.argmax(timeline.rms_curve))
    sample_indices = [
        0,
        peak_idx,
        min(timeline.total_frames - 1, peak_idx + max(1, timeline.fps // 6)),
        timeline.total_frames // 2,
    ]
    labels = ["01_IDLE", "02_BEAT_PEAK", "03_RECOIL", "04_MID_MOTION"]
    tiles = []
    for idx, label in zip(sample_indices, labels):
        _, bgr = render_single_frame(idx)
        cv2.putText(bgr, f"{label} (f={idx})", (18, 34), cv2.FONT_HERSHEY_SIMPLEX,
                    0.75, (0, 245, 212), 2, cv2.LINE_AA)
        tiles.append(bgr)

    top = np.hstack(tiles[:2])
    bot = np.hstack(tiles[2:])
    sheet = np.vstack([top, bot])
    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
    cv2.imwrite(out_path, sheet)


def mux_loudnorm_mp4(frames_dir: str, audio_path: str, out_mp4: str, fps: int, duration: float) -> None:
    """Encode frame sequence + audio using 2-pass FFmpeg loudnorm (-14 LUFS, -1 dBTP)."""
    probe_cmd = [
        "ffmpeg", "-y", "-t", f"{duration:.3f}", "-i", audio_path,
        "-af", "loudnorm=I=-14:TP=-1:LRA=11:print_format=json",
        "-f", "null", "-",
    ]
    res = subprocess.run(probe_cmd, capture_output=True, text=True, check=True)
    match = re.search(r"\{\s*\"input_i\"[\s\S]*?\}", res.stderr)
    if not match:
        raise RuntimeError(f"Could not parse FFmpeg loudnorm JSON:\n{res.stderr[-500:]}")
    stats = json.loads(match.group(0))

    loudnorm_filter = (
        f"loudnorm=I=-14:TP=-1:LRA=11:linear=true:"
        f"measured_I={stats['input_i']}:measured_TP={stats['input_tp']}:"
        f"measured_LRA={stats['input_lra']}:measured_thresh={stats['input_thresh']}:"
        f"offset={stats['target_offset']}"
    )

    os.makedirs(os.path.dirname(out_mp4) or ".", exist_ok=True)
    encode_cmd = [
        "ffmpeg", "-y",
        "-framerate", str(fps),
        "-i", os.path.join(frames_dir, "frame_%04d.png"),
        "-t", f"{duration:.3f}", "-i", audio_path,
        "-af", loudnorm_filter,
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "medium", "-crf", "18",
        "-c:a", "aac", "-b:a", "192k", "-shortest", out_mp4,
    ]
    subprocess.run(encode_cmd, capture_output=True, text=True, check=True)


def export_gif(frames_dir: str, out_gif: str, fps: int, width: int) -> None:
    """Export an optimized high-quality GIF via FFmpeg palettegen/paletteuse."""
    os.makedirs(os.path.dirname(out_gif) or ".", exist_ok=True)
    vf = f"fps={min(fps, 20)},scale={width}:-1:flags=lanczos,split[s0][s1];[s0]palettegen=max_colors=128[p];[s1][p]paletteuse=dither=bayer"
    cmd = [
        "ffmpeg", "-y",
        "-framerate", str(fps),
        "-i", os.path.join(frames_dir, "frame_%04d.png"),
        "-vf", vf,
        out_gif,
    ]
    subprocess.run(cmd, capture_output=True, text=True, check=True)


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Beat-synced CPU ARAP object & VFX renderer")
    p.add_argument("--image", required=True, help="Path to object/logo PNG (RGBA preferred)")
    p.add_argument("--audio", required=True, help="Path to music/SFX audio (.wav or .mp3)")
    p.add_argument("--mode", choices=["bounce", "sway", "pulse"], default="pulse")
    p.add_argument("--size", type=int, default=640, help="Square canvas resolution (px)")
    p.add_argument("--fps", type=int, default=24, help="Output frame rate")
    p.add_argument("--strength", type=float, default=1.0, help="Motion intensity multiplier")
    p.add_argument("--max-duration", type=float, default=None, help="Trim audio seconds")
    p.add_argument("--workers", type=int, default=max(1, min(8, os.cpu_count() or 1)))
    p.add_argument("--work-dir", default="work", help="Directory for grids, previews, and frames")
    p.add_argument("--grid", action="store_true", help="Export coordinate grid and exit")
    p.add_argument("--preview", action="store_true", help="Render 4-frame QA contact sheet and exit")
    p.add_argument("--out", default="output/object_fx.mp4", help="Output MP4 path")
    p.add_argument("--gif", default=None, help="Optional output GIF path")
    return p.parse_args()


def main() -> int:
    args = parse_args()
    rgba, mask = load_rgba_canvas(args.image, args.size)
    ys, xs = np.where(mask > 0)
    if len(xs) == 0:
        print("Error: input image has an empty foreground mask.", file=sys.stderr)
        return 1
    bbox = (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max()))

    if args.grid:
        grid_path = os.path.join(args.work_dir, "grid_overlay.png")
        save_grid_overlay(rgba, bbox, grid_path)
        print(f"Saved coordinate grid: {grid_path}")
        return 0

    timeline = analyze_audio(args.audio, args.fps, args.max_duration)
    print(f"Audio: {timeline.duration:.2f}s | Tempo: {timeline.tempo:.1f} BPM | "
          f"Beats: {len(timeline.beat_times)} | Frames: {timeline.total_frames}")

    if args.preview:
        _init_worker(rgba, bbox, args.mode, args.strength, args.fps, timeline.beat_times, timeline.rms_curve)
        sheet_path = os.path.join(args.work_dir, "preview_sheet.jpg")
        save_preview_sheet(timeline, sheet_path)
        print(f"Saved 4-frame QA preview: {sheet_path}")
        return 0

    frames_dir = os.path.join(args.work_dir, "fx_frames")
    os.makedirs(frames_dir, exist_ok=True)
    for old in glob.glob(os.path.join(frames_dir, "frame_*.png")):
        os.remove(old)

    t0 = time.time()
    init_args = (rgba, bbox, args.mode, args.strength, args.fps, timeline.beat_times, timeline.rms_curve)
    with mp.Pool(processes=args.workers, initializer=_init_worker, initargs=init_args) as pool:
        for idx, bgr in pool.imap_unordered(render_single_frame, range(timeline.total_frames), chunksize=4):
            cv2.imwrite(os.path.join(frames_dir, f"frame_{idx:04d}.png"), bgr)
    elapsed = time.time() - t0
    print(f"Rendered {timeline.total_frames} frames in {elapsed:.2f}s ({elapsed / timeline.total_frames:.2f}s/frame)")

    mux_loudnorm_mp4(frames_dir, args.audio, args.out, args.fps, timeline.duration)
    print(f"Saved normalized MP4: {args.out}")

    if args.gif:
        export_gif(frames_dir, args.gif, args.fps, min(args.size, 512))
        print(f"Saved GIF: {args.gif}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
