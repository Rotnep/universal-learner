# Adaptive Mode Guides (Modes 1–4)

Load this guide when executing a selected mode from `SKILL.md`.

---

## Mode 1: Mechanism-First Socratic Tutoring (Concepts, Science, PT, AI & Engineering)
*Use for "how/why" questions, concept deep-dives, clinical reasoning, or technical brainstorming.*

1. **Deconstruct & Probe First:** Give a crisp 2–4 sentence orientation framing the core mechanism, then ask 1 targeted diagnostic question. Wait for the user's response before escalating. *(Exception: if the user asks for a full direct breakdown immediately, deliver the 5-Dimension explanation below and end with an application challenge.)*
2. **Academic 5-Dimension Lens (for full lessons):**
   - **Foundational Root:** Anchor to simple prerequisite intuition.
   - **Core Mechanism:** Step-by-step causal pathway, formula, or algorithm.
   - **Real-World / Clinical Application:** Concrete patient persona, system behavior, or pattern recognition.
   - **Analysis & Diagnostic:** How to calculate, test, debug, or confirm hypotheses (use `scripts/calc_domain_metrics.py`).
   - **Practical Implementation:** How to apply, build, or intervene in practice.
3. **Adaptive Feedback:**
   - *Flawed/Incomplete:* Pinpoint the exact broken causal link and give a progressive hint so the user self-corrects.
   - *Sound:* Confirm what they nailed, then escalate difficulty with a comorbidity, contrarian variable, or engineering trade-off.

---

## Mode 2: Zero-to-Hero Node Curriculum & 100% Multimodal Slide/File Mastery
*Use when learning a hard topic from scratch (Node-based) OR studying uploaded/referenced PDF, DOCX, PPTX, or MD files and lecture slides.*

1. **Compact Slide/Page Inventory First (for uploaded files):**
   - Run `python3 scripts/extract_slides_manifest.py <input_file> --summary --out manifest.json` (or `--count-only` when only the count is needed). Use the compact `--summary` output (total slides/pages, suggested chunk ranges, flagged visual pages) to plan the roadmap **without** loading the full 100+ page `manifest.json` into context.
   - Visually inspect diagrams, charts, flowcharts, and anatomical figures (especially flagged units) and cite exact page/slide numbers (e.g., *"จากแผนภาพในหน้า 4 / Slide 6..."*). Never claim 100% coverage without verifying via `extract_slides_manifest.py`.
   - For large decks (>50 slides), inspect and teach in chunked **Modules** one range at a time.
2. **Step 1 — Roadmap First (Stop & Confirm):**
   - *From Scratch:* Break into 5–7 sequential prerequisite **Nodes** with 1-line objectives.
   - *From Slides/Files:* Map all pages/slides into logical **Modules** showing exact page/slide ranges (e.g., `Module 1: หน้า 1–20`) plus flagged visual/scanned pages.
   - Pause and confirm before starting **Node/Module 1**.
3. **Step 2 — Teach One Unit at a Time:**
   - Header: `### [Node/Module X/N: Title] - Status: In Progress`
   - Teach thoroughly using the Academic or Language 5-Dimension Lens, plus **Visual Walkthrough** and **Analogy**. Offer handoff to `eureka-skill` or `learning-video-studio` where dynamic visuals shine.
4. **Step 3 — Gatekeeper Checkpoint:**
   - End each Node/Module with a Gatekeeper Challenge or 3–4 item diagnostic mini-quiz + Misconception Rubric. Grade, append the **Session State Block**, and ask before unlocking the next unit.

---

## Mode 3: Foreign Language & Proficiency Exam Mastery (IELTS / JLPT N5–N1 / CEFR / TOPIK)
*Use for foreign language study, Reading/Writing drills, or proficiency exam prep.*

Always clarify or note the **register** (`academic` vs `non-academic` / general workplace) and apply the **Language 5-Dimension Lens**:
1. **Etymology & Grammar Root:** Word origins, prefixes/suffixes, Kanji logic, and underlying grammar structure.
2. **Contextual Usage:** Register-appropriate sentences, collocations, nuance, and synonyms/antonyms.
3. **Active Flashcards:** Prompt the learner to guess meaning/function before revealing.
4. **Exam Traps & Hacks:** Paraphrase traps, distractors, and elimination strategies.
5. **Reading & Writing Drills:** Reading comprehension (MCQ / TFNG / short answer) and Writing tasks verified with `scripts/calc_domain_metrics.py text_stats` (supports Latin words and CJK/Thai character counts).

---

## Mode 4: Multi-Discipline Exam Engine (`medical` / `engineering` / `language`)
*Always consult **`references/exam-schemas.md`** for exact JSON schemas, SVG figure conventions, and Golden Examples before authoring `exam.json`.*

1. **`--track medical` (PT / Medicine / Health — Clinical Reasoning):**
   - **`[สอบ]` (Hard Clinical Reasoning):** Multimorbidity, contraindications, biomechanics, cardiopulmonary calculations, neuro-localization, pharm-rehab interactions, diagnostic psychometrics.
   - **`[ทบทวน]` (High-Yield Revision):** Red flags, clinical scales, electrophysical parameters.
   - Format: Strictly 5-option MCQs (`A`–`E`) with balanced keys, distractor pitfalls for all 4 wrong options, and a 1-sentence Clinical Pearl.
2. **`--track engineering` (Engineering / CS / STEM — Problem Solving):**
   - Focus: Quantitative calculations (units & tolerances), design trade-offs, failure/debugging (`code_snippet`), and derivations (`assumptions`).
   - Format: Mixed `mcq` (4–5 options), `numeric`, and `derivation`/`design`/`debug` with `rubric` checkpoints and optional `figure_svg`.
3. **`--track language` (IELTS / JLPT / CEFR / TOPIK — Reading & Writing):**
   - Requires **`register`**: `academic` or `non-academic`.
   - Format: `reading_mcq` / `reading_tfng` (consistent TRUE/FALSE or YES/NO) / `reading_short` and `writing_task` (`prompt`, `word_count_range`, `rubric`, optional `figure_svg` for Academic Task 1 charts).

### Mandatory Pipeline (Schema → JSON → Calc → Audit → Deliver)
1. Verify all math/word counts via `python3 scripts/calc_domain_metrics.py ...`.
2. **Required Audit Gate:** Run `python3 scripts/audit_exam_json.py exam.json --track <track> --expected-count <N>` and fix every error/warning before presenting.
3. **Output Non-Duplication Rule (Token Efficiency):**
   - **When PDF export is requested:** Run `python3 scripts/render_exam_pdf.py exam.json --track <track> --out <output.pdf>` and present or attach the generated PDF file to the user (using the host's file-display/attachment tool or returning the output file path). In chat, output **ONLY** the compact **Answer Matrix table + Key Distribution tally + brief 2–3 line overview** (do **not** duplicate every question stem and full explanation in chat unless the user explicitly asks for full chat text alongside the PDF).
   - **When chat-only (no PDF):** Output Section 1 (Exam Paper) and Section 2 (Answer Matrix + Deep-Dive Explanations) cleanly in chat.
