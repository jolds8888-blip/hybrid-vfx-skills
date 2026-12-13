---
name: two-strike-pivot
description: >-
  Universal Two-Strike Pivot & token-efficiency protocol for all tasks (code, FFmpeg, Colab,
  builds, APIs, renders). Trigger immediately whenever any command, script, install, or tool
  step fails, stalls, or produces unacceptable results twice.
---

# Two-Strike Pivot (Token & Time Guardrail)

Stop burning tokens and hours on dead-end retries. Apply across **every** workflow - local code, FFmpeg, builds, APIs, and Colab GPU.

## 1. The Two-Strike Rule
When any approach fails, times out, hits dependency rot, or fails visual/QA checks **twice in a row**:
1. **Halt the loop**: Do not attempt a third tweak of the exact same failing mechanism.
2. **Pinpoint the blocker** in 1-2 plain sentences (missing wheel, OOM, codec incompatibility, scale mismatch, etc.).
3. **Present 2-3 distinct alternative paths** with trade-offs (speed vs quality, local CPU vs cloud GPU, lighter subset/resolution, or manual 1-click user step) and recommend the highest-reliability path.

## 2. Probe Cheap Before Scaling
- **Visual renders / edits**: Render a `4-frame` contact sheet (`--preview`) or `5-10 s` `720p` slice first; scale to full length/`1080p` only after visual approval.
- **Coordinates & masks**: Plot a coordinate grid overlay (`portrait_grid.png`) and inspect it before hardcoding warp/crop coordinates.
- **Multiprocessing / heavy loops**: Benchmark 1-4 frames before launching 200+ frame jobs.

## 3. Keep Transfers & Waiting Lean
- **No binary blobs in tokens**: Never encode files `>2 KB` as base64 in code cells or prompts; use file paths on disk or user drag-and-drop.
- **No polling loops**: Use a single `schedule` timer for long background jobs instead of repeated status checks.
- **Context hygiene**: Once context passes ~50-70% or before pivoting to a brand-new phase, warn the user and recommend `/compact` or a clean handoff.
