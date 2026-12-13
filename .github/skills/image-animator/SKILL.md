---
name: image-animator
description: >-
  Animate static images from assets/ across three tiers: (A) local 2D/2.5D motion in
  HyperFrames/Remotion/FFmpeg (Ken Burns, whip pan, beat zoom, sparks/rain/smoke/flares, neon),
  (B) 2.5D depth parallax via Depth Anything on Colab GPU, or (C) API Image-to-Video using .env keys.
---

# Image Animator

When the user puts static images into `assets/` and asks to bring them to life, pick the lowest-cost tier that satisfies the shot (start with Level A locally unless 3D parallax or AI video generation is requested).

## Level A — Local 2D / 2.5D Motion (HyperFrames / Remotion / FFmpeg)
Runs fast locally on Lenovo G570 (`720p` draft first, `1080p` final). Check `~/VideoStudio/templates/remotion-templates/templates/` before writing effects from scratch:
- **Camera Motion**:
  - **Ken Burns**: slow scale (`1.00 → 1.08`) + gentle pan (`ken-burns.tsx` or GSAP `fromTo` with `ease: "none"` or `power1.inOut`).
  - **Whip Pan**: rapid directional slide (`0.2–0.35 s`, `power4.inOut`) + directional blur (`whip-pan.tsx`).
  - **Beat-Synced Zoom**: extract beat timestamps with `librosa` (`beat_sync.py`) and trigger `1.00 → 1.07 → 1.02` micro-pulses (`zoom-pulse.tsx`) right on strong beats.
- **Atmosphere & Particles**: layer sparks, floating dust, rain streaks, drifting smoke/fog, bokeh (`bokeh-circles.tsx`), flares, or neon glow/scanlines (`~/VideoStudio/BRAND_KIT.md` `cyber-neon`).
- **Safe Rules**: never put GSAP transforms over CSS transforms; keep text inside 9:16 Safe Zones (`220 / 420 / 140 / 60 px`).

## Level B — Volumetric 2.5D Depth Parallax (Colab GPU via `colab-mcp`)
Use when a photo needs true 3D foreground/background separation:
1. Send image(s) to Google Colab GPU and run **Depth Anything V2** to generate a 16-bit grayscale depth map (`work/<name>_depth.png`).
2. **Shut down Colab GPU** immediately after downloading depth maps.
3. Animate locally in Three.js / Remotion (`parallax-pan.tsx` or displaced mesh / depth-shader) or Blender (`Displace` modifier + camera move) with subtle dolly/orbit (`max 3–6°` to avoid edge stretching, plus edge-inpaint/crop `105%`).

## Level C — AI Image-to-Video (API)
Use when organic character/water/cloth motion is required:
1. Read API credentials strictly from `.env` (never ask the user to paste API keys in chat).
2. Send image + concise camera/motion prompt (consistent with `CHARACTERS.md` if present).
3. Save outputs into `work/`, verify stream with `ffprobe`, inspect frames with `video-frames`, and assemble via `seamless-cuts` + `vfx-sfx-pack`.
