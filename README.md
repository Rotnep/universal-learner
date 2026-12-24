# Universal Learning Skills Pack

A modular, open-standard **Agent Skills** suite for adaptive learning, mechanism-first tutoring, 100% slide/file mastery, multi-discipline exams (with deterministic psychometric auditing, inline SVG diagrams, and Thai/CJK-safe PDF export), educational explainer videos, and interactive learning labs.

Compatible with:
- **CLI / Coding Harnesses:** **Antigravity (`agy`)**, **Claude Code**, **Codex**, **Pi**, **Hermes Agent**, **`llama.cpp`** (`llama-agent`, `llama-server`, `llama-cli`), and any harness supporting the `SKILL.md` specification (`npx skills add`).
- **Consumer AI Apps:** **ChatGPT**, **Claude App**, and **Gemini App**.

---

## Included Skills (`skills/`)

| Skill | Role | Highlights |
| :--- | :--- | :--- |
| **`universal-learner`** | Core Orchestrator & Adaptive Tutor | 4 Modes (Socratic Tutoring, Zero-to-Hero / 100% Slide Mastery, Language Academic/Non-Academic, Multi-Discipline Exam Engine: `medical` / `engineering` / `language`), deterministic Python scripts, inline SVG & Thai/CJK PDF export. |
| **`learning-video-studio`** | Educational Video Orchestrator | 5-Dimension Arc + Pause & Predict active recall beats + Thai Neural TTS normalization + keyframe visual QA. Routes math/physics/algorithms to `manim-video` and clinical/slides/shorts to `hyperframes` (with Chromium CDP fallback). |
| **`eureka-skill`** | Interactive Learning Labs (Clean-Room) | Single-file interactive HTML labs, Mechanism-First Mastery Loop (4 stages), 4 domain archetypes (Physiology/Clinical, Biomechanics/3D Three.js r128, Math/AI/Control, Code/Language), Semantic Scientific Workbench (Dark/Light), HiDPI Canvas, Thai/English typography, and `verify_lab_html.py` QA. |
| **`manim-video`** | Math & Algorithm Animation Engine | 4-role pipeline (researcher, planner, implementer, main) for Manim Community animations with header chrome, captions (`.srt`), cross-fades, and voiceover. *(Apache-2.0, upstream by vumichien)* |
| **`hyperframes`** | HTML-to-Video Render Engine | Deterministic HTML/GSAP video compositions rendered frame-by-frame to MP4 for explainers, clinical/PT pathways, slide recaps, charts, and 9:16 shorts. *(Apache-2.0, upstream by HeyGen)* |
| **`hyperframes-cli`** | HyperFrames CLI Workflow | Scaffold, lint, check, snapshot, preview, timeline editing, and local/cloud rendering for HyperFrames projects. *(Apache-2.0, upstream by HeyGen)* |
| **`hyperframes-registry`** | HyperFrames Block & Component Registry | 450+ ready-made editable transitions, overlays, titles, kinetic type, caption styles, charts, and 3D blocks. *(Apache-2.0, upstream by HeyGen)* |

---

## Quick Install — CLI & Coding Agent Harnesses

> Replace `<owner>` with your GitHub username or organization after pushing this repository.

### Universal Command (`npx skills`)

```bash
# Install all 7 skills globally to detected/selected agents
npx skills add <owner>/universal-learning-skills -g -y

# Or target specific harnesses explicitly
npx skills add <owner>/universal-learning-skills -a antigravity claude-code codex pi hermes-agent -g -y

# Install a single skill (e.g., universal-learner)
npx skills add <owner>/universal-learning-skills --skill universal-learner -g -y
```

---

### 1. Antigravity (`agy`)

Native plugin install (uses `plugin.json`):

```bash
agy plugin install https://github.com/<owner>/universal-learning-skills
# Or from a local clone:
agy plugin install .
```

Or via Skills CLI (`~/.gemini/config/skills/` globally, `.agents/skills/` per project):

```bash
npx skills add <owner>/universal-learning-skills -a antigravity -g -y
```

---

### 2. Claude Code

Native plugin marketplace (run inside Claude Code; uses `.claude-plugin/marketplace.json`):

```text
/plugin marketplace add <owner>/universal-learning-skills
/plugin install universal-learning-skills@universal-learning-skills
```

Or via Skills CLI (`~/.claude/skills/` globally, `.claude/skills/` per project):

```bash
npx skills add <owner>/universal-learning-skills -a claude-code -g -y
```

---

### 3. Codex (OpenAI Codex CLI / App)

Via Skills CLI (`~/.agents/skills/` / `~/.codex/skills/`):

```bash
npx skills add <owner>/universal-learning-skills -a codex -g -y
```

Or via built-in `$skill-installer` inside Codex:

```text
$skill-installer https://github.com/<owner>/universal-learning-skills/tree/main/skills/universal-learner
$skill-installer https://github.com/<owner>/universal-learning-skills/tree/main/skills/learning-video-studio
$skill-installer https://github.com/<owner>/universal-learning-skills/tree/main/skills/eureka-skill
$skill-installer https://github.com/<owner>/universal-learning-skills/tree/main/skills/manim-video
$skill-installer https://github.com/<owner>/universal-learning-skills/tree/main/skills/hyperframes
$skill-installer https://github.com/<owner>/universal-learning-skills/tree/main/skills/hyperframes-cli
$skill-installer https://github.com/<owner>/universal-learning-skills/tree/main/skills/hyperframes-registry
```

Local/team Codex plugin discovery is also wired via `.codex-plugin/plugin.json` and `.agents/plugins/marketplace.json`.

---

### 4. Pi (`pi`)

Native Pi package manager (uses `package.json` `"pi.skills"`):

```bash
# Global (~/.pi/agent/settings.json)
pi install git:github.com/<owner>/universal-learning-skills

# Project-local (.pi/settings.json)
pi install git:github.com/<owner>/universal-learning-skills -l

# Local clone or single-session load without installing:
pi install .
pi --skill ./skills
```

Or via Skills CLI:

```bash
npx skills add <owner>/universal-learning-skills -a pi -g -y
```

---

### 5. Hermes Agent (`hermes`)

Via Skills CLI (`~/.hermes/skills/` on Unix, `%LOCALAPPDATA%\hermes\skills\` on Windows):

```bash
npx skills add <owner>/universal-learning-skills -a hermes-agent -g -y
```

Or via Hermes Skills Hub:

```bash
hermes skills tap add <owner>/universal-learning-skills
hermes skills install <owner>/universal-learning-skills/skills/universal-learner
hermes skills install <owner>/universal-learning-skills/skills/learning-video-studio
hermes skills install <owner>/universal-learning-skills/skills/eureka-skill
hermes skills install <owner>/universal-learning-skills/skills/manim-video
hermes skills install <owner>/universal-learning-skills/skills/hyperframes
hermes skills install <owner>/universal-learning-skills/skills/hyperframes-cli
hermes skills install <owner>/universal-learning-skills/skills/hyperframes-registry
```

---

### 6. `llama.cpp` (`llama-agent`, `llama-server`, `llama-cli`)

**Option A — `llama-agent` (native `llama.cpp` Agent Skills runner; auto-discovers `~/.agents/skills/` and `./.agents/skills/`):**

```bash
npx skills add <owner>/universal-learning-skills -a universal -g -y
# Or load directly from a cloned folder:
llama-agent --skills-path ./universal-learning-skills/skills
```

**Option B — `llama-server` / `llama-cli` (pass `SKILL.md` directly via `-spf` / `--system-prompt-file`):**

```bash
git clone https://github.com/<owner>/universal-learning-skills.git
llama-server -m /path/to/model.gguf -spf universal-learning-skills/skills/universal-learner/SKILL.md --port 8080

# Interactive CLI:
llama-cli -m /path/to/model.gguf -spf universal-learning-skills/skills/universal-learner/SKILL.md
```

**Option C — Full Local Agent Stack (`llama-server` + `pi` / `hermes` / `codex`):**

Start `llama-server -m /path/to/model.gguf --port 8080`, then connect `pi`, `hermes`, or `codex` to `http://127.0.0.1:8080/v1` so the local GGUF model gets progressive-disclosure skill loading plus Python script execution (`audit_exam_json.py`, `render_exam_pdf.py`, etc.).

---

## Easy Prompt-Based Install — ChatGPT, Claude App & Gemini App

ไม่ต้องใช้ CLI — ก๊อปปี้ Prompt ด้านล่างไปวางในแชทหรืออัปโหลดไฟล์ `.zip` / `SKILL.md` ได้เลย

### ChatGPT (Web / Desktop / Mobile)

- **Prompt Install (ใช้ใน Skills "Create with chat" / `@skill-creator` หรือแชททั่วไปพร้อมแนบลิงก์ GitHub / ไฟล์):**

  **Thai:**
  ```text
  ช่วยติดตั้ง/สร้าง Skill ชื่อ universal-learner ให้ฉันจากลิงก์นี้:
  https://github.com/<owner>/universal-learning-skills/tree/main/skills/universal-learner
  (หรือจากไฟล์ SKILL.md / .zip ที่ฉันแนบมา)
  โดยอ่าน SKILL.md และไฟล์ใน references/ ให้ครบ แล้วบันทึกเป็น ChatGPT Skill
  (หากแพ็กเกจของฉันยังไม่รองรับ Skills ให้สรุปเป็น Instructions สำหรับ ChatGPT Project และใช้เป็นคำสั่งหลักของแชทนี้แทน)
  เสร็จแล้วแสดงเมนู 4 โหมดให้ฉันเลือกเริ่มเรียนได้เลย
  ```

  **English:**
  ```text
  Read the skill files at https://github.com/<owner>/universal-learning-skills/tree/main/skills/universal-learner
  (or the attached SKILL.md / .zip), install or create it as a ChatGPT Skill (or configure it as Project / session instructions if Skills aren't enabled on my plan),
  and show the 4-Mode menu so I can start learning immediately.
  ```

- **Native Upload:** `Plugins / Settings → Skills → Add → Upload from your computer` (อัปโหลด `.zip` ที่มีโฟลเดอร์ `<skill-name>/SKILL.md`, `references/`, `scripts/` หรือไฟล์ `SKILL.md` เดี่ยว)

---

### Claude App (Claude.ai Web / Desktop / Mobile)

- **Prompt Install (ใช้กับ `skill-creator` / Artifacts หรือ Claude Projects):**

  **Thai:**
  ```text
  ช่วยติดตั้ง Skill ชื่อ universal-learner ให้ฉันจากลิงก์นี้:
  https://github.com/<owner>/universal-learning-skills/tree/main/skills/universal-learner
  (หรือจากไฟล์ SKILL.md / .zip ที่แนบ)
  อ่าน SKILL.md และไฟล์ใน references/ แล้วแพ็ก/บันทึกเป็น Custom Skill ให้พร้อมใช้งาน
  (หากยังเปิด Custom Skills ไม่ได้ ให้ตั้งเป็น Instructions ของ Claude Project นี้แทน)
  จากนั้นเปิดเมนู Mode Selection Gate ให้ฉันเลือกโหมดเรียนได้เลย
  ```

  **English:**
  ```text
  Fetch the skill from https://github.com/<owner>/universal-learning-skills/tree/main/skills/universal-learner
  (or inspect the attached SKILL.md / .zip), package/save it as a Custom Skill (or load it into this Claude Project's instructions if Custom Skills are unavailable),
  and display the Mode Selection Gate so I can choose a study mode.
  ```

- **Native Upload:** `Settings → Customize (or Capabilities) → Skills → Add → Upload skill` (อัปโหลด `.zip` ที่มีโฟลเดอร์ `<skill-name>/` พร้อม `SKILL.md`, `references/`, `scripts/`)

---

### Gemini App (`gemini.google.com` / Mobile)

- **Prompt Install (Gemini Skills — "Create with Gemini"):**

  **Thai:**
  ```text
  ช่วยสร้างและเปิดใช้งาน Gemini Skill ชื่อ universal-learner จากลิงก์นี้:
  https://github.com/<owner>/universal-learning-skills/tree/main/skills/universal-learner
  (หรือจากข้อความ SKILL.md + references/mode-guides.md ที่ฉันแนบ/วาง)
  หากบัญชีนี้ยังใช้ Gems ให้จัดเป็นคำสั่งสำหรับสร้าง Gem หรือใช้เป็นคำสั่งหลักของแชทนี้แทน
  เสร็จแล้วแสดงเมนู 4 โหมดให้ฉันเลือกเริ่มเรียนได้เลย
  ```

  **English:**
  ```text
  Create and activate a Gemini Skill named universal-learner from
  https://github.com/<owner>/universal-learning-skills/tree/main/skills/universal-learner
  (or the pasted SKILL.md + references/mode-guides.md). If this account uses legacy Gems, format it as Gem instructions or apply it for this chat.
  Then show the 4-Mode menu so I can start immediately.
  ```

- **Native Upload:** `Customize (or Settings) → Skills → Add skill → Upload` (อัปโหลด `SKILL.md` หรือ `.zip`) → ตรวจสอบการ์ดแล้วกด **Activate** → เรียกใช้ในแชทใดก็ได้ด้วย `/` หรือ `@`

---

### Quick One-Chat "Paste & Go" Prompt (Free Tiers — Works Everywhere)

สำหรับบัญชีฟรีหรือแชทที่เปิดลิงก์ GitHub ไม่ได้ ให้ก๊อปปี้เนื้อหา `SKILL.md` (และแนบ/วาง `references/mode-guides.md` เพิ่มได้) ต่อท้าย Prompt นี้:

```text
Adopt the following SKILL.md instructions for this entire conversation.
Acknowledge briefly and immediately present the Mode Selection Gate so I can pick a mode:

[PASTE SKILL.md HERE]
```

### Quick ZIP Packaging One-Liner (สำหรับอัปโหลดขึ้น ChatGPT / Claude / Gemini App)

**Windows PowerShell:**

```powershell
Compress-Archive -Path .\skills\universal-learner -DestinationPath universal-learner.zip -Force
```

**macOS / Linux:**

```bash
(cd skills && zip -r ../universal-learner.zip universal-learner)
```

---

## Python Dependencies (for Deterministic Scripts)

Install core dependencies for `universal-learner` scripts (slide manifest, exam auditing, Thai/CJK PDF rendering, and domain calculators):

```bash
pip install -r requirements.txt
```

- **Thai / CJK PDF Fonts:** Install `Noto Sans Thai` (and optionally `Noto Sans CJK`) on your system so WeasyPrint renders Thai vowels/tone marks and CJK characters crisply:
  - Ubuntu/Debian: `sudo apt-get install -y fonts-noto-core fonts-noto-cjk`
  - macOS: `brew install --cask font-noto-sans-thai`
- **Optional Video Dependencies:**
  - Manim animations: `pip install -r skills/manim-video/scripts/requirements.txt` (requires `ffmpeg`)
  - HyperFrames (`hyperframes`, `hyperframes-cli`, `hyperframes-registry` are already bundled in `skills/`): requires **Node.js 22.19+** and **`ffmpeg`**

---

## Repository Structure

```text
universal-learning-skills/
├── README.md
├── THIRD_PARTY_LICENSES.md             # Upstream credits & Apache-2.0 notices
├── plugin.json                         # Antigravity (agy) plugin manifest
├── package.json                        # Pi package manifest ("pi.skills")
├── requirements.txt
├── .agents/
│   └── plugins/
│       └── marketplace.json            # Codex plugin marketplace catalog
├── .claude-plugin/
│   ├── plugin.json                     # Claude Code plugin manifest
│   └── marketplace.json                # Claude Code marketplace catalog
├── .codex-plugin/
│   └── plugin.json                     # Codex plugin manifest
└── skills/
    ├── universal-learner/
    │   ├── SKILL.md
    │   ├── references/
    │   │   ├── mode-guides.md
    │   │   └── exam-schemas.md
    │   └── scripts/
    │       ├── extract_slides_manifest.py
    │       ├── audit_exam_json.py
    │       ├── render_exam_pdf.py
    │       ├── calc_domain_metrics.py
    │       └── calc_pt_metrics.py
    ├── learning-video-studio/
    │   └── SKILL.md
    ├── eureka-skill/
    │   ├── SKILL.md
    │   ├── references/ (3 guides)
    │   └── scripts/verify_lab_html.py
    ├── manim-video/
    │   ├── LICENSE (Apache-2.0)
    │   ├── SKILL.md
    │   ├── agents/ (3 pipeline roles)
    │   ├── references/ (8 contracts & templates)
    │   ├── schemas/ (storyboard JSON Schema + example)
    │   └── scripts/ (12 render/ingest/validation scripts)
    ├── hyperframes/
    │   ├── LICENSE (Apache-2.0)
    │   ├── SKILL.md
    │   ├── assets/, references/, scripts/
    ├── hyperframes-cli/
    │   ├── SKILL.md
    │   └── references/
    └── hyperframes-registry/
        ├── SKILL.md
        └── references/
```

---

## Credits & Licenses

Third-party skills bundled in this repository (see [`THIRD_PARTY_LICENSES.md`](THIRD_PARTY_LICENSES.md) for full details and modification notices):

- **`manim-video`** — Created by **Chien Vu (`vumichien`)** ([github.com/vumichien/manim-skill](https://github.com/vumichien/manim-skill)), licensed under **Apache-2.0** ([`skills/manim-video/LICENSE`](skills/manim-video/LICENSE)).
- **`hyperframes`, `hyperframes-cli`, `hyperframes-registry`** — Created by **HeyGen, Inc.** ([github.com/heygen-com/hyperframes](https://github.com/heygen-com/hyperframes)), licensed under **Apache-2.0** ([`skills/hyperframes/LICENSE`](skills/hyperframes/LICENSE)).

---

## Pushing to GitHub

```bash
git init
git add .
git commit -m "feat: Universal Learning Skills Pack with cross-harness manifests"
git branch -M main
git remote add origin https://github.com/<owner>/universal-learning-skills.git
git push -u origin main
```
