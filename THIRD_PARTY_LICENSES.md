# Third-Party Licenses & Attributions

This repository bundles the following third-party Agent Skills alongside original skills (`universal-learner`, `learning-video-studio`, and `eureka-skill`), which are authored by **Rotnep** and licensed under the **MIT License** ([`LICENSE`](LICENSE)).

---

## 1. `manim-video`

- **Upstream Author:** Chien Vu (`vumichien`)
- **Upstream Repository:** https://github.com/vumichien/manim-skill
- **License:** Apache License 2.0 (full text: [`skills/manim-video/LICENSE`](skills/manim-video/LICENSE))
- **Notice of Modifications (Apache-2.0 §4(b)):**
  - Updated `SKILL.md` with Thai / `Noto Sans Thai` rendering notes, `neural-tts` default option, and corrected upstream homepage URL (`vumichien/manim-skill`).
  - Fixed internal relative links in `agents/manim-planner.md`, `agents/manim-implementer.md`, `references/storyboard-schema.md`, `references/manim-api-cheatsheet.md`, and `scripts/validate-storyboard.py` so the skill is self-contained inside `skills/manim-video/`.
  - Included upstream `schemas/storyboard.schema.json` and `schemas/storyboard.example.yaml` for offline storyboard validation.
  - Updated `agents/manim-implementer.md` and `scripts/requirements.txt` to remove legacy `install.ps1` / `install.sh` references.

---

## 2. `hyperframes`, `hyperframes-cli`, `hyperframes-registry`

- **Upstream Author:** HeyGen, Inc. (`Copyright 2026 HeyGen, Inc.`)
- **Upstream Repository:** https://github.com/heygen-com/hyperframes
- **License:** Apache License 2.0 (full text: [`skills/hyperframes/LICENSE`](skills/hyperframes/LICENSE))
- **Upstream Third-Party Attributions:** See upstream [`CREDITS.md`](https://github.com/heygen-com/hyperframes/blob/main/CREDITS.md) for prior-art acknowledgments and dependencies used by HyperFrames at runtime.
- **Notice of Modifications (Apache-2.0 §4(b)):**
  - Updated `skills/hyperframes/scripts/plugin-cli.js` (`readManifestVersion`) to skip non-`hyperframes` plugin manifests so the bundled skills fall back cleanly to standalone CLI execution when packaged inside a multi-skill plugin.
  - Fixed `plugin-cli.mjs` → `plugin-cli.js` references in `skills/hyperframes-cli/SKILL.md`, `skills/hyperframes-cli/references/unattended.md`, `skills/hyperframes-cli/references/upgrade-info-misc.md`, and `skills/hyperframes-registry/SKILL.md`.

