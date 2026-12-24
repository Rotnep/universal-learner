---
name: manim-video
description: Generate Manim animations from ideas, research papers, or math topics. Use when user asks to "make a video about X", "animate X", "explain X with Manim", or invokes /manim-video. Orchestrates a 4-role pipeline (researcher + planner + implementer + main) to produce out/<run-id>/video.mp4 with chrome (header bar + captions), natural Neural TTS voiceover by default, and cross-fade transitions, plus storyboard, scenes, narration script, and captions.srt.
license: Apache-2.0
metadata:
  author: vumichien
  homepage: https://github.com/vumichien/manim-skill
  version: 0.2.1-neural-tts
---
# manim-video

Turn ideas, papers, and math topics into rendered Manim animations with on-screen
chrome (header bar + scene title cards), bottom-of-frame captions, natural **Neural
TTS voiceover (default)**, and cross-fade transitions between scenes.

## When to use

Activate this skill whenever the user wants:
- A short or medium explanatory video for a concept ("explain Fourier transforms", "animate Pythagoras")
- A research paper visualized ("turn this arXiv paper into a 5-min video")
- A math derivation animated step by step
- Any invocation of `/manim-video --idea | --paper | --math`

## Inputs

| Flag | Required | Default | Notes |
|---|---|---|---|
| `--idea "<topic>"` | one of these three | — | Pure topic; pipeline invents scope. |
| `--paper <id\|url\|path>` | one of these three | — | arXiv id, PDF (local/URL), or HTML page. |
| `--math "<topic>"` | one of these three | — | Math specialization; prefers MathTex when LaTeX available, or clean Unicode `Text` otherwise. |
| `--voice neural-tts\|gtts\|openai\|elevenlabs` | optional | `neural-tts` | Default: `neural-tts` (or `gtts` when no built-in TTS tool is available). |
| `--no-voice` | optional | off | Opt out; captions still render. Mutually exclusive with `--voice`. |
| `--no-chrome` | optional | off | Disable header + title cards. Captions still render. |
| `--transition-s <float>` | optional | 0.7 | Cross-fade duration; range 0.3–1.5. |
| `--quality low\|medium\|high\|4k` | optional | `medium` | 720p30 fast default (use `high` for 1080p60). |
| `--storyboard-only` | optional | off | Stop after T1; skip rendering. |
| `--out <dir>` | optional | `out/<run-id>/` | Override output directory. |

## Pipeline

```
T0 main → outline.md + storyboard.draft.yaml
T1 main → storyboard.yaml (schema 0.2.0) + generate per-scene TTS WAVs & measure durations
T2 main → emit scenes/_shared.py (Noto Sans Thai support for Thai, palette substituted)
       → emit scenes/scene_NN.py per scene (header + title card + caption track)
       → render per-scene mp4 via scripts/render.py (retry budget = 5)
       → mux normalized TTS WAV into each scene mp4
       → concatenate with cross-fades via scripts/concat-xfade.py
       → emit captions.srt via scripts/emit-captions-srt.py
T3 main → verify video+audio streams via ffprobe, inspect keyframes, write summary.md
```

### Thai & LaTeX Rendering Notes

- For Thai titles, labels, and captions, use `font="Noto Sans Thai"` in `_shared.py` and pass explicit Thai phrase chunks to the caption track so words are never split mid-word.
- Avoid `Axes(..., x_axis_config={"numbers_to_include": ...})` when `dvisvgm`/LaTeX is unavailable (Manim renders axis numbers via `MathTex`); place explicit `Text(...)` tick labels instead.

## References

Lazy-load these only when needed:

- [`references/manim-api-cheatsheet.md`](references/manim-api-cheatsheet.md)
- [`references/storyboard-schema.md`](references/storyboard-schema.md)
- [`references/voiceover-text-style.md`](references/voiceover-text-style.md)
- [`references/shared-chrome-template.py`](references/shared-chrome-template.py)
- [`references/flag-reference.md`](references/flag-reference.md)
- [`references/render-runner-contract.md`](references/render-runner-contract.md)
- [`references/xfade-concat-contract.md`](references/xfade-concat-contract.md)
- [`references/voiceover-setup.md`](references/voiceover-setup.md)
