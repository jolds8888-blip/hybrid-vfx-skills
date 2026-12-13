<div align="center">

<p align="center">
  <img src="assets/hero-banner.png" alt="Hybrid VFX Skills & Anti-Loop Engine" width="100%" />
</p>

<h1>⚡ Hybrid VFX Skills &amp; Anti-Loop Engine</h1>

<p>
  <strong>Production AI Agent Skills + Beat-Synced CPU Motion Engine for Low-Spec Hardware &amp; One-Shot Google Colab MCP</strong>
</p>

<p>
  <a href="#-hybrid-execution-architecture"><img src="https://img.shields.io/badge/Architecture-Hybrid_Pipeline-0f172a?style=for-the-badge" alt="Architecture"></a>
  <a href="#-30-second-quickstart"><img src="https://img.shields.io/badge/Quickstart-30_Seconds-06b6d4?style=for-the-badge" alt="Quickstart"></a>
  <a href="https://github.com/jolds8888-blip/hybrid-vfx-skills/actions"><img src="https://img.shields.io/badge/CI-Skill_Lint_&_Compile-10b981?style=for-the-badge&logo=githubactions&logoColor=white" alt="CI Status"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-f59e0b?style=for-the-badge" alt="MIT License"></a>
</p>

<p>
  <img src="https://img.shields.io/badge/Agents-Antigravity_%7C_Claude_Code_%7C_Cursor_%7C_Gemini_CLI-0284c7?style=flat-square" alt="Supported Agents">
  <img src="https://img.shields.io/badge/Hardware-CPU_First_(i7_Laptop)_%2B_Colab_T4_MCP-0d9488?style=flat-square" alt="Hardware">
  <img src="https://img.shields.io/badge/Guardrail-Two--Strike_Pivot_Protocol-ef4444?style=flat-square" alt="Two-Strike Guardrail">
</p>

</div>

---

## 🎯 Why This Repository Exists

Most AI video toolkits assume you own an **RTX 4090** or unlimited API credits - and when coding agents hit a Python dependency mismatch or Colab timeout, they **burn 100k+ tokens looping on the exact same broken command**.

**`hybrid-vfx-skills`** packages two battle-tested systems into one open-source toolkit:
1. **Universal Anti-Loop Guardrail (`two-strike-pivot`)** - stops AI coding agents after 2 consecutive failures/stalls, eliminates base64 binary bloat in tool calls, and enforces cheap 4-frame QA previews before batch rendering.
2. **Split CPU + Colab MCP Pipeline** - engineered on a 2011 laptop (**Intel Core i7-2670QM, no dedicated GPU**) + free-tier **Google Colab T4** via MCP. Motion graphics focus strictly on **objects, logos, typography, depth parallax, and VFX**, avoiding uncanny AI/2D face deformation.

---

## 🎬 Live Visual Showcase

<table>
  <tr>
    <td width="46%" align="center">
      <strong>Beat-Synced Object Physics (100% CPU)</strong><br/><br/>
      <img src="assets/demo-object-fx.gif" alt="Beat-Synced Object Demo" width="88%"/><br/><br/>
      <sub>Rendered via <code>scripts/beat_fx_engine.py</code> on <code>examples/demo_emblem.png</code> + <code>examples/demo_beat.wav</code> (<code>pwarp</code> ARAP + <code>librosa</code> beat spring + RGB hit split).</sub>
    </td>
    <td width="54%" align="center">
      <strong>Core Engine &amp; Two-Strike QA Gate</strong><br/><br/>
      <img src="assets/code-card-preview.png" alt="Beat FX Engine Code Card" width="100%"/><br/><br/>
      <sub>Always render a 4-frame contact sheet (<code>--preview</code>) before committing CPU cycles to a full frame sequence.</sub>
    </td>
  </tr>
</table>

---

## 🏗️ Hybrid Execution Architecture

```mermaid
flowchart TD
    A["🎬 Input Asset (PNG / Audio / Video)"] --> B{"🛡️ Two-Strike Guard\nCheap 4-Frame / Grid Probe"}
    B -->|"Objects, Props, Logos,\nText, VFX, Audio Mix"| C["💻 Local CPU Engine\npwarp (delta=64) + librosa + FFmpeg"]
    B -->|"Depth Maps, Stem Split,\nUpscale, Sync Foley"| D["☁️ Google Colab MCP (T4 GPU)\nDrag-and-Drop /content/ (No Base64!)"]
    D --> E["🔌 Mandatory Kill-Switch\nruntime.unassign()"]
    C --> F["🔍 Contact-Sheet QA\n+ 2-Pass Loudnorm (-14 LUFS)"]
    E --> F
    B -->|"❌ 2 Failures / Stall"| G["🔀 Two-Strike Pivot\nHalt Loop → Offer 2-3 Exits"]
```

---

## 🔥 Battle-Tested Benchmarks & Post-Mortems

Every rule in `.github/skills/` was earned from measured failures and fixes:

| Bottleneck / Failure | Naive Approach | Engineered Fix | Measured Result |
| :--- | :--- | :--- | :--- |
| **ARAP Mesh on Old CPU** *(i7-2670QM)* | Single-core `pwarp` at `delta=32` | Multi-core `mp.Pool` + `delta=64` | **~3.0 s → ~0.65 s/frame** *(4.6× speedup)* |
| **Colab File Transfer via MCP** | Inline `>2 KB` base64 strings in cells | Stage in `work/` + 1-click drag-and-drop | **0% MD5 drops, ~90% fewer tokens** |
| **Colab Python 3.13 Dependency Rot** | Legacy `pip install -r requirements.txt` | Keep preinstalled PyTorch + thin packages only | **Zero wheel build crashes** |
| **Human Face Puppetry / Lip-Sync** | Wide-shot `EchoMimicV2` / 2D mouth warp | **Pivot to Objects, Logos, Text &amp; VFX** | **Crisp, deterministic output** |

<details>
<summary><strong>📖 Read the Engineering Post-Mortem: Why We Stopped Animating Faces &amp; Built Two-Strike Pivot</strong></summary>

1. **Silent Token Corruption in Base64 Cells:** Asking an LLM to copy multi-kilobyte base64 blobs into a Colab cell drops individual characters across long lines. Always keep binary assets on disk and use Colab's left Files panel for drag-and-drop transfer.
2. **The Uncanny Face Trap:** Wide-frame talking-head models break facial geometry when faces occupy a small portion of the frame, while local 2D mouth/jaw warps create rubbery artifacts. Moving the exact same `librosa` + `pwarp` physics to **logos, props, banners, foliage, and kinetic UI cards** delivers clean motion graphics locally on CPU.
3. **Sunk-Cost Retry Loops:** Without an explicit circuit breaker, agents keep tweaking broken commands until context hits 100%. `two-strike-pivot` enforces a strict rule: **2 consecutive fails -> 2-line root cause -> 2-3 distinct alternative paths.**

</details>

---

## 🧩 Included Skills & Tools

| Component | Type | Purpose |
| :--- | :--- | :--- |
| [`two-strike-pivot`](.github/skills/two-strike-pivot/SKILL.md) | `Agent Skill` | Global anti-loop guardrail: 2-strike pivot, cheap probes, context hygiene |
| [`colab-mcp-workflow`](.github/skills/colab-mcp-workflow/SKILL.md) | `Agent Skill` | Safe Colab GPU offloading via MCP, Python 3.13 fixes, `runtime.unassign()` |
| [`procedural-puppet-anim`](.github/skills/procedural-puppet-anim/SKILL.md) | `Agent Skill` | Beat-synced `pwarp` + `librosa` &amp; GLSL/CSS animation for objects &amp; props |
| [`vfx-sfx-pack`](.github/skills/vfx-sfx-pack/SKILL.md) | `Agent Skill` | Camera shake, glitch, RGB split, grain, LUTs &amp; procedural SFX recipes |
| [`image-animator`](.github/skills/image-animator/SKILL.md) | `Agent Skill` | 3-tier static image motion: Local 2D → Colab 2.5D Depth → API |
| [`beat_fx_engine.py`](scripts/beat_fx_engine.py) | `Python CLI` | Standalone CPU renderer: PNG + Audio → beat-synced MP4/GIF (`-14 LUFS`) |
| [`validate_skills.py`](scripts/validate_skills.py) | `CI Validator` | Checks YAML frontmatter, line budgets, and path hygiene across all skills |
| [`vfx_offload_starter.ipynb`](colab/vfx_offload_starter.ipynb) | `Colab Notebook` | Clean T4 starter (`Demucs` + `Depth Anything V2` + GPU kill-switch) |

---

## ⚡ 30-Second Quickstart

### 1. Install Agent Skills into Your IDE (One Command)
```bash
git clone https://github.com/jolds8888-blip/hybrid-vfx-skills.git
cd hybrid-vfx-skills
./install.sh --all
```
> Symlinks all skills into `~/.gemini/config/skills/`, `~/.claude/skills/`, `~/.cursor/skills/`, and `~/.agents/skills/` cleanly without duplicating files.

### 2. Run the Local Beat-Synced Object Engine
```bash
pip install -r requirements.txt

# Step 1: Visual coordinate grid + 4-frame QA contact sheet (Two-Strike Gate)
python3 scripts/beat_fx_engine.py \
  --image examples/demo_emblem.png \
  --audio examples/demo_beat.wav \
  --mode pulse \
  --preview

# Step 2: Render normalized MP4 (-14 LUFS) + looping showcase GIF
python3 scripts/beat_fx_engine.py \
  --image examples/demo_emblem.png \
  --audio examples/demo_beat.wav \
  --mode pulse \
  --strength 0.65 \
  --workers 8 \
  --out output/demo_object_fx.mp4 \
  --gif assets/demo-object-fx.gif
```

---

## 🗺️ Roadmap

- [x] Universal `two-strike-pivot` anti-loop guardrail skill
- [x] `colab-mcp-workflow` Python 3.13 + mandatory `runtime.unassign()` playbook
- [x] CPU-optimized `pwarp` (`delta=64`) + `librosa` beat physics CLI + CI linter
- [ ] Interactive pin-placement preview generator for custom ARAP rigs
- [ ] Pre-built HyperFrames / Remotion `<BeatProp />` React component

<div align="center">
  <sub>Built by <a href="https://github.com/jolds8888-blip"><strong>jolds8888-blip</strong></a> • Powered by FFmpeg, Librosa, Pwarp &amp; Open Agent Skills</sub>
</div>
