---
name: learning-video-studio
description: Lean educational video orchestrator for universal-learner and standalone study videos. Routes math, physics, biomechanics vectors, and algorithms to manim-video, and clinical/PT pathways, slide recaps, language drills, exam.json SVG walkthroughs, and 9:16 shorts to hyperframes (with headless Chromium CDP fallback). Enforces the 5-Dimension Arc, Pause & Predict active recall beats with tick/chime cues, Thai Neural TTS normalization, pure-vector Manim equations, and mandatory keyframe visual QA. Use whenever the user asks to create an educational video, explainer animation, study reel, slide recap video, or exam solution walkthrough.
license: MIT
metadata:
  author: Rotnep
  homepage: https://github.com/Rotnep/universal-learner
---
# Learning Video Studio (Lean v3)

Produce crisp, high-retention educational videos by combining active learning pedagogy with battle-tested rendering guardrails across two primary engines.

## When to Use

- Explaining any concept, math derivation, algorithm, or biomechanics mechanism as a video
- Turning lecture slides (`manifest.json`) or missed exam questions (`exam.json` + `figure_svg`) into a narrated walkthrough
- Making 9:16 micro-review reels for Red Flags, clinical pearls, or language traps

## Engine Routing (Default 2-Engine Split)

Load only the chosen engine skill (via sibling paths when bundled together):
- **Math / physics / algorithms:** activate `manim-video` (`../manim-video/SKILL.md`).
- **Clinical / PT / slides / language / shorts:** activate `hyperframes` (`../hyperframes/SKILL.md`), together with `hyperframes-cli` (`../hyperframes-cli/SKILL.md`) and `hyperframes-registry` (`../hyperframes-registry/SKILL.md`).

| Learning Material / Goal | Engine | Default Format |
| :--- | :--- | :--- |
| Math derivations, physics, biomechanics vectors/FBD, dynamic graphs, algorithms | `manim-video` | 16:9, 1280x720 (`-qm`), 30fps, 60-120s |
| PT/clinical pathways, slide recaps, language drills, `exam.json` SVG walkthroughs, 9:16 shorts | `hyperframes` | 9:16 (1080x1920) or 16:9, 30fps, 45-90s |

## Core Workflow

1. **Outline Directly (5-Dimension Arc)**: Go straight to a 4-5 scene outline:
   - `1 / HOOK`: Open with a concrete paradox, intuition, or error case (never generic greetings).
   - `2 / MECHANISM`: Causal pathway, equation, vector, or grammar rule.
   - `3 / APPLICATION` *(compress into Mechanism for 45-60s 9:16 shorts)*: Animated step-by-step example, patient case, or slide citation (`Slide X` / `Q#`).
   - `4 / PAUSE & PREDICT`: 1 active recall question + 2-3 option chips (highlight each as narrated) + **3.5s countdown ring**.
   - `5 / REVEAL & TAKEAWAY`: Reveal the answer, show why the top misconception fails, and end with 1 crisp takeaway / Clinical Pearl.
   *(If handed off from `universal-learner` with `exam.json` or `manifest.json`, read missed Qs, `figure_svg`, or slide ranges directly instead of redrawing them.)*

2. **Generate Thai Neural TTS First**: Generate speech per scene in parallel before locking animation durations.
   - Language & Voice: `th-TH`, warm documentary mentor tone.
   - Separate **On-Screen Text** (concise Thai + exact English terms) from **Spoken Script** (convert symbols and units into speakable Thai, e.g., `η` -> `เอต้า`, `w_new` -> `ดับเบิลยูใหม่`, `dL/dw` -> `เกรเดียนต์`, `2 Hz` -> `สองเฮิรตซ์`, `GRF` -> `จีอาร์เอฟ`).
   - Record each WAV's exact `duration_seconds` and size every scene to `>= audio_duration_s + 0.7s` (add `+ 3.5s` countdown window on Pause & Predict).

3. **Build & Render with Verified Guardrails**:
   - **Manim (`manim-video`)**:
     - Render at `-qm` (1280x720, 30fps) by default for fast, sharp output.
     - Use `font="Noto Sans Thai"` for all Thai text, headers, and bottom captions.
     - **Use pure Unicode/vector `Text` + `Line` fraction bars for equations** instead of `MathTex`, and avoid `Axes(..., x_axis_config={"numbers_to_include": ...})` to prevent `latex`/DVI errors. Add explicit `Text` tick numbers when helpful.
     - **Never use `Transform` on multi-line changing text** (causes mid-morph glyph jumble); use quick `FadeOut`/`FadeIn` (`0.12s`) anchored to a fixed reference object.
     - Add subtle `0.25s` fade-out/in between scenes instead of abrupt hard cuts.
   - **HyperFrames (`hyperframes`)**:
     - Keep all text and captions inside the 80% title-safe box and embed extracted `figure_svg` directly inside scene templates.
     - For Thai text (`Noto Sans Thai`), embed the font via `@font-face` pointing to a local file under `assets/fonts/` (HyperFrames only resolves bundled fonts by bare name). Handle Thai TTS and FFmpeg audio muxing directly if HyperFrames' optional `/media-use` community skill is not installed.
     - **CDP Fallback:** If the `hyperframes` CLI is not installed, render a deterministic HTML/CSS/SVG composition exposing `window.__seek(t)` via headless Chromium + CDP (`websockets`) piped directly into `ffmpeg` (`1080x1920` @ 15fps source encoded to 30fps MP4).

4. **Mux, Normalize & Add Active Recall SFX (`ffmpeg`)**:
   - Resample voiceover to `44100 Hz` stereo, loudness-normalize (`loudnorm=I=-16:TP=-1.5:LRA=11`), offset speech by `300-400ms`, pad cleanly (`apad`), and encode `libx264` (`yuv420p`, `crf=20-21`) + `aac` (`192k`) with `-movflags +faststart`.
   - Mix soft countdown tick tones (`880 Hz`, `0.06s`, `volume=0.14`) during the 3-second Pause & Predict ring and a subtle reveal chime (`1175 Hz`, `0.22s`, `volume=0.16`) right before the reveal beat.

5. **Mandatory Keyframe Visual QA**:
   - Extract 1 representative PNG frame per scene with `ffmpeg` and inspect every frame before presenting the video.
   - Check for: text/curve/legend overlap, SVG arrowheads grazing labels, orphan trailing icons wrapping onto a new line, and `Transform` artifacts.

## Gotchas

- Never use `MathTex` first in sandbox Manim renders; pure Unicode/vector `Text` compiles reliably and matches `Noto Sans Thai`.
- Always verify `ffprobe` durations per scene so video and audio stay synced without cutoff speech.
- Always check every rendered scene keyframe visually before delivering.
