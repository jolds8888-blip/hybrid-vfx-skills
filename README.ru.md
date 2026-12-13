<div align="center">

<p align="center">
  <img src="assets/hero-banner.png" alt="Hybrid VFX Skills & Anti-Loop Engine" width="100%" />
</p>

<h1>⚡ Hybrid VFX Skills &amp; Anti-Loop Engine</h1>

<p>
  <strong>Набор AI Agent Skills + локальный CPU-движок beat-synced анимации объектов и VFX с безопасным подключением Google Colab MCP</strong>
</p>

<p>
  <a href="README.md"><img src="https://img.shields.io/badge/Docs-🇬🇧_English-0f172a?style=for-the-badge" alt="English Docs"></a>
  <a href="#-быстрый-старт-за-30-секунд"><img src="https://img.shields.io/badge/Quickstart-30_секунд-06b6d4?style=for-the-badge" alt="Quickstart"></a>
  <a href="https://github.com/jolds8888-blip/hybrid-vfx-skills/actions"><img src="https://img.shields.io/badge/CI-Skill_Lint_&_Compile-10b981?style=for-the-badge&logo=githubactions&logoColor=white" alt="CI Status"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-f59e0b?style=for-the-badge" alt="MIT License"></a>
</p>

</div>

---

## 🎯 Зачем нужен этот проект

Большинство видео-пайплайнов предполагают наличие **RTX 4090** или дорогих API, а AI-агенты при первой ошибке в зависимостях или таймауте Colab **сжигают сотни тысяч токенов, повторяя одну и ту же сломанную команду**.

**`hybrid-vfx-skills`** объединяет два проверенных решения:
1. **Универсальный предохранитель `two-strike-pivot`** — останавливает зацикливание агента после 2 неудачных попыток, запрещает битый base64 в ячейках и требует дешёвый 4-кадровый `--preview` до запуска полного рендера.
2. **Гибрид CPU + Google Colab MCP** — отработан на ноутбуке 2011 года (**Intel Core i7-2670QM без дискретной GPU**) + **Colab T4**. Вся анимация сфокусирована на **предметах, логотипах, тексте, 2.5D-параллаксе и VFX** — без «зловещей долины» на человеческих лицах.

---

## 🎬 Демонстрация работы

<table>
  <tr>
    <td width="46%" align="center">
      <strong>Beat-Synced физика объектов (100% CPU)</strong><br/><br/>
      <img src="assets/demo-object-fx.gif" alt="Beat-Synced Object Demo" width="88%"/><br/><br/>
      <sub>Срендерено через <code>scripts/beat_fx_engine.py</code>: деформация <code>pwarp</code> + удары под бит <code>librosa</code> + RGB-сплит.</sub>
    </td>
    <td width="54%" align="center">
      <strong>Архитектура и правило 4 кадров</strong><br/><br/>
      <img src="assets/code-card-preview.png" alt="Beat FX Engine Code Card" width="100%"/><br/><br/>
      <sub>Перед рендером полной последовательности агент всегда проверяет контакт-лист из 4 состояний (<code>--preview</code>).</sub>
    </td>
  </tr>
</table>

---

## 🔥 Реальные замеры и выводы из практики

| Проблема | Обычный подход | Наше решение | Результат |
| :--- | :--- | :--- | :--- |
| **ARAP-сетка на старом CPU** *(i7-2670QM)* | `pwarp` в 1 поток, `delta=32` | `mp.Pool` на все ядра + `delta=64` | **~3.0 сек → ~0.65 сек/кадр** *(в 4.6× быстрее)* |
| **Передача файлов в Colab MCP** | Вставка `>2 KB` base64 в ячейку | Подготовка в `work/` + drag-and-drop | **0% битых MD5, ~90% экономии токенов** |
| **Python 3.13 в Google Colab** | Слепой `pip install -r requirements.txt` | Использование встроенного PyTorch 2.14 | **Без 20-минутных падений сборки** |
| **Анимация лиц / липсинк** | Широкоплановый `EchoMimicV2` / 2D-рот | **Фокус на объектах, тексте и VFX** | **Чистая графика без искажений** |

---

## ⚡ Быстрый старт за 30 секунд

```bash
git clone https://github.com/jolds8888-blip/hybrid-vfx-skills.git
cd hybrid-vfx-skills

# Установка скиллов сразу в Antigravity, Claude Code, Cursor и Agents
./install.sh --all

# Установка зависимостей и быстрый 4-кадровый QA-просмотр
pip install -r requirements.txt
python3 scripts/beat_fx_engine.py --image examples/demo_emblem.png --audio examples/demo_beat.wav --mode pulse --preview

# Полный рендер MP4 (-14 LUFS) + GIF
python3 scripts/beat_fx_engine.py --image examples/demo_emblem.png --audio examples/demo_beat.wav --mode pulse --strength 0.65 --workers 8
```

<div align="center">
  <sub>Автор: <a href="https://github.com/jolds8888-blip"><strong>jolds8888-blip</strong></a> • Лицензия MIT</sub>
</div>
