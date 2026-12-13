---
name: procedural-puppet-anim
description: >-
  Animate static objects, props, logos, foliage, fabric, UI cards, and kinetic elements locally
  on CPU without generative AI using beat-synced puppet-warp (pwarp ARAP mesh), librosa
  beat tracking, and procedural GLSL/CSS/Canvas effects. Exclude human face/lip-sync animation.
---

# Procedural Object & FX Animation (No-AI / Local CPU)

Animate static **props, products, logos, foliage, fabric, kinetic cards, and graphic elements** deterministically on CPU (`Lenovo G570`) with zero GPU and zero generative artifacts.

> [!IMPORTANT] Production Scope
> Do **not** use 2D puppet-warp or lip-sync on photorealistic human faces/heads (produces uncanny jaw/teeth/skin artifacts). Keep human shots intact or use camera/atmosphere motion (`image-animator`, `text-behind-subject`, `vfx-sfx-pack`). Focus procedural motion strictly on objects, props, particles, typography, and backgrounds.

## 1. Beat-Synced ARAP Mesh Deformation (`puppet-warp` → `import pwarp` + `librosa`)
Use `pwarp` (`pip install puppet-warp`, imported as `import pwarp`) for elastic bounce, sway, recoil, and squash-and-stretch on isolated RGBA objects/props:
1. **Extract audio beats**: Run `librosa.beat.beat_track` (or bandpass/RMS envelope) to get exact impact timestamps (`beat_times`) for snappy spring impulses (`exp(-5*dt) * cos(18*dt)`).
2. **Map coordinates visually first**: Generate a labeled pixel-grid overlay (`work/<asset>_grid.png`) and inspect it before setting pin coordinates.
3. **Anchor vs control pins**: Pin fixed bases/frames/borders tightly so surrounding edges never tear; drive only the moving tips/edges (flag corner, leaf tip, speaker cone, emblem, prop).
4. **CPU performance recipe** *(verified on `i7-2670QM`)*:
   - Keep `delta=64` (~150–200 vertices at `768px`, **~4–5× faster** than `delta=32`).
   - Render frames in parallel with `multiprocessing.Pool` across CPU cores (~0.65 s/frame effective throughput).
   - Always render a 4-state `--preview` contact sheet first; launch the full frame batch only after visual verification.

## 2. Procedural GLSL / CSS / Canvas Effects (HyperFrames & Remotion)
Prefer lightweight GPU-composited browser/canvas transforms over per-frame Python warping whenever possible:
- **Cloth / Foliage / Banner Sway**: SVG `<feTurbulence>` + `<feDisplacementMap>` or GLSL UV sine wave anchored at `uv.y = 0`.
- **Liquid / Heat Ripple**: GLSL radial sine/noise UV refraction driven by timeline `t` (`window.__timelines`, never `Date.now()`).
- **Hover / Levitation**: Smooth vertical sine (`±6–10 px`) + `±1.5°` tilt (`power1.inOut`), synced to ground shadow scale (`0.96 ↔ 1.04`).
- **Beat Recoil / Kinetic Pop**: Combine `zoom-pulse.tsx` / `camera-shake.tsx` (`vfx-sfx-pack`) with subtle shadow separation and `seamless-cuts` curves.
