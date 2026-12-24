---
name: eureka-skill
description: Build clean-room, mechanism-first single-file HTML interactive learning labs, explorable explanations, and domain simulators. Use when creating interactive lessons, live physiology or clinical simulators, biomechanics or 3D visualizers, math/AI/control sandboxes, code step-throughs, or hands-on educational tools in Thai or English. Do NOT use for static read-only diagrams or summaries (use visual-explainer), prompt-copying UI configurators (use playground), narrated educational videos (use learning-video-studio), or printable exams and PDFs (use universal-learner).
license: MIT
metadata:
  author: Rotnep
  homepage: https://github.com/Rotnep/universal-learner
---
# Eureka Skill

Build self-contained, mechanism-first interactive learning labs that help learners understand causal systems by seeing how they work, manipulating live parameters, testing predictions, and applying concepts to real cases. Built 100% clean-room on permissive open-source foundations with native Thai and English support.

## When to Use

- The user asks for an interactive learning lab, explorable explanation, simulator, or hands-on study web app.
- A concept involves dynamic mechanisms, cause-and-effect chains, parameter trade-offs, waveforms, vectors, or 3D geometry that static text cannot convey well.
- Handed off from a tutoring or study workflow (such as `universal-learner`) to turn a lesson, lecture slide deck, or clinical/engineering topic into an interactive lab.

Do NOT use for static read-only explainers (`visual-explainer`), prompt-builder configurators (`playground`), educational videos (`learning-video-studio`), or printable exams (`universal-learner`).

## Core Philosophy: Mechanism-First Mastery Loop

Teach the underlying mechanism visibly before testing the learner. Every lab follows a four-stage arc rather than jumping straight into passive text or unguided quizzes:

1. **Causal Breakdown (Teach First):** Present the step-by-step cause-and-effect chain (Cause -> Mechanism -> Effect), normal-vs-perturbed comparisons, and clinical or engineering rationale clearly before quizzing.
2. **Interactive Mechanism Sandbox:** Provide live sliders, toggles, or scenario presets that visibly alter the simulation within 100ms. Include at least one "Break the System" or clinical pathology preset so learners see boundary failures.
3. **Predict & Diagnose (Active Recall):** After learners see the baseline mechanism, pose targeted prediction questions ("What happens if X increases?") and misconception traps with immediate, specific feedback explaining why each choice is right or wrong.
4. **Apply & Retain:** End with an applied case or transfer challenge, a quick confidence self-rating, and lightweight `localStorage` progress plus URL-hash parameter sharing.

## Default Delivery Format

Generate **one self-contained `.html` file** using vanilla HTML, CSS, and JavaScript (plus synchronous CDN scripts only when needed) and present it directly to the user (using the host's HTML preview/file-display tool or returning the output file path). Zero build step, instant preview, and easy sharing. If the user explicitly requests a full multi-route repository (Next.js or Vite), reuse the same Mechanism-First Loop and Semantic Scientific Workbench tokens inside that project.

## Workflow

1. **Choose the Domain Archetype:** Match the topic to one of the four archetypes in `references/archetypes-and-pedagogy.md`:
   - Physiology & Clinical Simulator (PT, Neuro, Cardiopulm, Medicine)
   - Biomechanics & 3D Workbench (FBD, Torque/Levers, Three.js r128)
   - Math, AI & Control Sandbox (Live Canvas plots, Time-Travel steppers)
   - Code & Language Drill Studio (Step tracers, Before/After diffs, IELTS/JLPT highlighters)
2. **Design the Causal Model & Controls:** Identify 2 to 4 meaningful parameters (not decorative knobs) and map each control to a direct mathematical, physiological, or logical equation rendered live on SVG, HiDPI Canvas, or Three.js r128.
3. **Assemble with the Clean-Room Lab Kit:** Load `references/single-file-lab-kit.md` for tokens, layout, HiDPI Canvas, and state persistence. When building 3D scenes, animated waveforms, or time-stepping simulations, also load `references/simulation-and-3d-patterns.md`.
4. **Add Active Recall & Persistence:** Embed at least one misconception-aware micro-check after the sandbox, a confidence rating, `localStorage` completion tracking, and URL-hash state sync.
5. **Run Deterministic Pre-Output QA:** Before presenting the file, run `python3 scripts/verify_lab_html.py <output.html>` (or `python` on Windows) to verify zero JS syntax errors, clean-room license hygiene, Thai font loading, and no broken ES module `importmap` declarations. For equation-driven labs, also sanity-check the JS model outputs at minimum, maximum, and preset inputs (and cross-check clinical reference metrics against `universal-learner` when applicable).

## Clean-Room Design & License Standards

To avoid trademark or proprietary design-system dependencies, use only clean-room styles and permissive open-source libraries:

- **Typography (SIL OFL):** `IBM Plex Sans Thai` or `Noto Sans Thai` paired with `Inter` for prose, and `JetBrains Mono` for equations, values, and code. Always write Thai prose paired with exact English technical terms when teaching in Thai.
- **Icons & Graphics (MIT / ISC / Native):** Inline clean SVG or Lucide Icons (ISC). Avoid proprietary brand assets or external image scraping.
- **Visualization Libraries (MIT):** Native HTML5 Canvas (with `devicePixelRatio` scaling) and inline SVG first. Use `Chart.js` or `Three.js r128` via synchronous `<script>` tags when charts or 3D scenes add real clarity. Never use ES module `importmap` in single-file HTML previews.
- **Semantic Learning Palette:**
  - Normal / Physiology / Correct: Emerald (`#10B981`)
  - Pathology / Error / Failure Bound: Rose (`#F43F5E`)
  - Intervention / User Control / Focus: Sky (`#0EA5E9`)
  - Threshold / Hint / Clinical Red Flag: Amber (`#F59E0B`)
  - Surfaces: Dark Slate default (`#0F172A` / `#1E293B`) with a one-click Light Paper toggle (`#F8FAFC` / `#FFFFFF`).

## Bundled Resources

Read or run these bundled files as needed:

- `references/archetypes-and-pedagogy.md` - Detailed Mechanism-First loop, the 4 domain archetypes, misconception traps, and bilingual teaching patterns.
- `references/single-file-lab-kit.md` - Semantic Workbench CSS tokens (Dark/Light), zero-failure HTML skeleton, HiDPI Canvas + ResizeObserver helper, state persistence, and QA checklist.
- `references/simulation-and-3d-patterns.md` - Synchronous Three.js r128 + OrbitControls + theme sync, Time-Travel Scrubber with `dt` clamping, and interactive SVG pointer/vector helpers.
- `scripts/verify_lab_html.py` - Deterministic pre-output validator checking JS syntax (`node --check`), clean-room hygiene, Thai font declaration, interactive elements, and preview safety.

## Gotchas

- **Quiz-Before-Teaching Trap:** Do not open a lab with an unexplained quiz. Always give the learner a clear causal model and visible mechanism first, then test prediction and transfer.
- **Blurry Canvas on HiDPI Screens:** Always scale `<canvas>` backing stores by `window.devicePixelRatio` and re-render on resize using `setupHiDPICanvas` from `references/single-file-lab-kit.md`.
- **Three.js Version Drift:** Never mix Three.js r150+ APIs (such as `outputColorSpace`) with Three.js r128 synchronous scripts. Follow `references/simulation-and-3d-patterns.md`.
- **Fake Interactivity:** Every slider or toggle must visibly update the diagram, graph, or live metrics within 100ms. Remove any control that only changes a text label.
- **Broken Preview Imports:** ES module `importmap` and bare npm imports frequently fail in sandboxed HTML previews. Use synchronous `<script>` tags or self-contained vanilla JS/Canvas/SVG.
- **Thai Font Fallback:** Never rely on Latin-only fonts when authoring Thai labs. Always load a Thai-capable Google Font (`IBM Plex Sans Thai` or `Noto Sans Thai`) with sensible system fallbacks.
