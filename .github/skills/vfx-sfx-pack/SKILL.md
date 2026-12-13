---
name: vfx-sfx-pack
description: >-
  Ready-to-use visual FX recipes (camera shake, chromatic aberration, glitch, lens flare,
  shockwave, letterbox, film grain, LUT) backed by remotion-templates and FFmpeg, plus SFX
  synthesis/library workflow (whooshes, risers, sub-drops, bass hits).
---

# VFX & SFX Pack

Always check **`~/VideoStudio/templates/remotion-templates/templates/`** and **`~/VideoStudio/sfx/`** before building effects from scratch.

## 1. Visual FX Recipes (Remotion Templates + FFmpeg)

| Effect | Remotion Template (`~/VideoStudio/templates/remotion-templates/templates/`) | FFmpeg / HyperFrames Equivalent |
| :--- | :--- | :--- |
| **Camera Shake** | `camera-shake.tsx` | `crop` + deterministic sine/noise `x`/`y` offset (`1.04x` overscan) |
| **Chromatic Aberration** | Combine RGB layer offset (`±4-8 px` on hits) | `rgbashift=rh=-5:bh=5:edge=smear` (on impact frames) |
| **Glitch** | `glitch-text.tsx`, `logo-glitch-reveal.tsx`, `pixel-transition.tsx` | `rgbashift` + `tblend` + horizontal slice `crop/overlay` |
| **Lens Flare / Glow** | `spotlight-reveal.tsx`, `bokeh-circles.tsx`, `film-burn.tsx` | Radial light overlay (`blend=screen`, `opacity 0.25-0.5`) |
| **Shockwave / Impact** | `zoom-pulse.tsx`, `particle-explosion.tsx`, `iris-transition.tsx` | `zoompan` burst (`1.0 → 1.08 → 1.0` in `0.2 s`) + flash frame |
| **Letterbox** | `letterbox-reveal.tsx` | `drawbox=0:0:iw:ih*0.12:black@1:t=fill,drawbox=0:ih*0.88:iw:ih*0.12:black@1:t=fill` |
| **Film Grain** | `noise-grain.tsx` | `noise=alls=6:allf=t+u` (light) / `alls=10` (gritty) |
| **Color LUT** | CSS / Canvas LUT or post-render FFmpeg | `lut3d=file=~/VideoStudio/luts/<name>.cube` |

## 2. Sound Design (SFX) Recipes
1. **Library First**: Check `~/VideoStudio/sfx/` for matching files before synthesizing.
2. **Procedural Synthesis (FFmpeg / Python `numpy`)** - fast & local:
   - **Whoosh (`0.35 s`)**: filtered pink/white noise (`anoisesrc`) swept through `bandpass` (`300 Hz → 2400 Hz → 400 Hz`) with fade-in/out.
   - **Riser (`1.5-2.5 s`)**: rising sine/saw sweep (`120 Hz → 900 Hz`) + high-passed noise swell ending cleanly 1 frame before drop.
   - **Sub-Drop (`0.8-1.2 s`)**: `aevalsrc` sine pitch-drop (`85 Hz * exp(-4*t) + 32 Hz`) with exponential decay (`exp(-3.2*t)`).
   - **Bass Hit / Impact**: `55 Hz` punchy sine (`0.25 s`) layered with `15 ms` filtered noise transient + `acompressor`.
   - Save generated reusable SFX into `~/VideoStudio/sfx/` with clear names (`whoosh_fast_01.wav`, `subdrop_85hz.wav`).
3. **Complex Foley / Ambience**: Run **AudioGen** on Colab GPU via `colab-mcp`, download `.wav`, and shut down GPU afterward.

## 3. Mix & Timing Standards
- Place SFX transient **1 frame after** the visual hit; keep hits **3-6 dB** above music bed.
- Auto-duck music under voice (`sidechaincompress`) and run two-pass `ffmpeg loudnorm` to **`-14 LUFS`** / **`-1 dBTP`**.
