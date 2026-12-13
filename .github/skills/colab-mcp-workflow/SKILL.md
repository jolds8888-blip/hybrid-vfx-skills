---
name: colab-mcp-workflow
description: >-
  Run Google Colab GPU tasks via colab-mcp without burning tokens: prepare trimmed files locally
  for 1-click user drag-and-drop into /content/, handle Python 3.13 / EchoMimicV2 / Demucs setups,
  avoid base64-in-cell loops, enforce 2-try pivot to alternatives, and unassign GPU right after.
---

# Colab MCP Workflow & Anti-Loop Protocol

Execute Colab GPU jobs cleanly via `colab-mcp` without multi-hour token loops.

## 1. File Transfer Contract (Never Inline Base64 Binaries)
`colab-mcp` only edits and runs cells — it cannot upload binary files. Encoding images, audio, or video (>2 KB) as raw base64 strings inside cell code or reading huge base64 back in LLM tokens drops characters and fails MD5 checks.

**Always use this split workflow:**
1. **Prepare locally** inside `work/` (e.g., `work/portrait_768.png`, `work/excerpt_full.wav` trimmed to 5–15 s).
2. **Connect & verify GPU** with `open_colab_browser_connection` + `!nvidia-smi`.
3. **Ask the user once** to drag-and-drop those exact 1–2 files from `work/` into Colab's left **Files** panel (`/content/` — folder icon on the left bar, NOT into a code cell). Give clickable `file://` links.
4. **Download back** via Colab's left **Files** panel (`⋮ -> Download` on `/content/output.mp4`) or `files.download(...)`, never via base64 stdout dumps.

## 2. Two-Strike Pivot (Stop Token-Burning Loops)
If **any** step fails twice, times out twice, or hits a structural bottleneck across any task:
1. **Stop retrying the same path immediately** (never loop or brute-force chunk retries).
2. Propose **2–3 concrete alternative approaches** (e.g., manual 1-click file drag-and-drop, switching to local CPU `rhubarb` + `pwarp`, trimming duration/resolution to `512x512` / 5 s, or choosing another model) and pick/recommend the fastest, highest-reliability option.
3. For Colab inference exceeding `run_code_cell`'s 3-minute MCP timeout: set one `schedule` timer (90–120 s) instead of polling repeatedly; if the kernel stays blocked >12–15 min, tell the user to check the live progress bar or click Stop (⏹) / restart runtime.

## 3. Colab Environment Gotchas (Python 3.13 / T4)
- **Do not run `pip install -r requirements.txt`** on legacy repos (old pins fail on Colab's Python 3.13 + PyTorch 2.14+cu130). Preinstalled `torch`, `diffusers`, `transformers`, `accelerate`, `moviepy` usually work directly; install only missing lightweight deps (`!pip install -q ffmpeg-python av demucs`).
- **Idle disconnects reset `/content/`**: Always check `os.listdir('/content')` at cell start and guard downloads with `if not os.path.exists(...)`.
- **`EchoMimicV2` working fixes**:
  - `lambdalabs/sd-image-variations-diffusers` returns 401/404; fetch `unet/*` + `model_index.json` from `lambda/sd-image-variations-diffusers`.
  - `infer_acc.py` ignores `--refimg_name` in its loop and reads `config["test_cases"]` from YAML; generate a custom YAML pointing to `/content/portrait_768.png`, `/content/vocals_16k.wav`, and `./assets/halfbody_demo/pose/01/`.
  - **Portrait framing rule**: `EchoMimicV2` strongly distorts faces when the face is small inside a wide half-body shot (e.g. ~65 px face in `768x768`) or mismatched with preset hand poses (`pose/01`). Use tight head-and-shoulders framing (or generate close-up AI faces) for talking/singing heads; keep Colab jobs to simple focused animations (e.g. `LivePortrait`, close-up `MuseTalk`, `MMAudio`, `Real-ESRGAN`) rather than fighting full-body pose mismatches.
- **`Demucs` vocal isolation** (for lip-sync):
  `demucs --two-stems=vocals -n htdemucs -o /content/demucs_out /content/excerpt_full.wav` -> convert to `16 kHz` mono `/content/vocals_16k.wav`.

## 4. Mandatory Shutdown & Cleanup
Immediately after the user downloads the output (or if switching away from Colab), run in a cell:
```python
from google.colab import runtime
runtime.unassign()
```
Verify locally with `ffprobe` + contact-sheet inspection (`AI-Artifact Shield`) and normalize final audio via 2-pass `ffmpeg loudnorm` (`-14 LUFS`, `-1 dBTP`).
