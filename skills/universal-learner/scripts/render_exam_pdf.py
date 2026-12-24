#!/usr/bin/env python3
"""Multi-discipline Thai/CJK-safe PDF exam renderer using WeasyPrint.

Supports tracks (auto-detected from JSON "track" or --track):
- medical     : Clinical vignette 5-option MCQs + Answer Matrix + Distractor Pitfalls + Clinical Pearl
- engineering : Mixed Problem Solving (MCQ, numeric w/ units, derivation/design/debug w/ code & rubric)
- language    : Reading passages + comprehension questions & Writing tasks (academic / non-academic)

Also embeds inline or file-based SVG diagrams ("figure_svg" + "figure_caption") cleanly at vector sharpness.
"""
from __future__ import annotations

import argparse
import html
import json
import re
import sys
from collections import Counter
from pathlib import Path

VALID_TRACKS = {"medical", "engineering", "language"}
KEYS_5 = ["A", "B", "C", "D", "E"]
FONT_STACK = '"Noto Sans Thai", "Noto Sans CJK JP", "Noto Sans CJK KR", "Noto Serif CJK SC", "Noto Sans", sans-serif'
MONO_STACK = '"Noto Sans Mono", "DejaVu Sans Mono", "Liberation Mono", monospace'


def esc(val: object) -> str:
    return html.escape(str(val or "")).replace("\n", "<br/>")


def _load_svg_html(q: dict, base_dir: Path) -> str:
    svg_val = q.get("figure_svg")
    if not svg_val:
        return ""
    s = str(svg_val).strip()
    if s.startswith("<"):
        svg_text = s
    else:
        p = Path(s)
        if not p.is_absolute():
            p = base_dir / p
        if not p.exists():
            return ""
        svg_text = p.read_text(encoding="utf-8", errors="replace")
    # Strip any script blocks defensively
    svg_text = re.sub(r"<script\b[^>]*>.*?</script>", "", svg_text, flags=re.IGNORECASE | re.DOTALL)
    caption = f'<figcaption class="fig-cap">{esc(q["figure_caption"])}</figcaption>' if q.get("figure_caption") else ""
    return f'<figure class="svg-figure">{svg_text}{caption}</figure>'


def _render_code(q: dict) -> str:
    code = q.get("code_snippet")
    if not code:
        return ""
    return f'<pre class="code-box"><code>{html.escape(str(code))}</code></pre>'


def _base_css(accent: str) -> str:
    return f"""
  @page {{
    size: A4;
    margin: 16mm 15mm 18mm 15mm;
    @bottom-center {{
      content: "หน้า " counter(page) " / " counter(pages);
      font-family: {FONT_STACK};
      font-size: 9pt;
      color: #64748b;
    }}
  }}
  * {{ box-sizing: border-box; }}
  body {{
    font-family: {FONT_STACK};
    font-size: 10pt;
    line-height: 1.55;
    color: #0f172a;
    margin: 0;
  }}
  .doc-header {{
    border-bottom: 2px solid {accent};
    padding-bottom: 10px;
    margin-bottom: 16px;
  }}
  .badge {{
    display: inline-block;
    background: {accent};
    color: #ffffff;
    font-size: 8.5pt;
    font-weight: 700;
    padding: 2px 8px;
    border-radius: 4px;
    margin-bottom: 6px;
  }}
  h1 {{ font-size: 17pt; margin: 0 0 4px 0; color: #0f172a; }}
  .subtitle {{ font-size: 9.5pt; color: #475569; margin: 0; }}
  .meta-bar {{
    margin-top: 8px;
    font-size: 9pt;
    color: #334155;
    display: flex;
    justify-content: space-between;
  }}
  h2 {{
    font-size: 13pt;
    color: {accent};
    border-left: 4px solid {accent};
    padding-left: 8px;
    margin: 14px 0 10px 0;
  }}
  .question-block, .passage-box {{
    break-inside: avoid;
    page-break-inside: avoid;
    border: 1px solid #e2e8f0;
    border-radius: 6px;
    padding: 10px 12px;
    margin-bottom: 10px;
    background: #ffffff;
  }}
  .passage-box {{
    background: #f8fafc;
    border-left: 4px solid {accent};
  }}
  .q-header {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 4px;
  }}
  .q-num {{ font-weight: 700; color: #0f172a; font-size: 10.5pt; }}
  .q-domain {{
    font-size: 8pt;
    color: #475569;
    background: #f1f5f9;
    padding: 2px 6px;
    border-radius: 4px;
  }}
  .q-stem {{ margin: 4px 0 8px 0; text-align: left; }}
  .svg-figure {{
    margin: 8px 0;
    padding: 8px;
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 4px;
    text-align: center;
  }}
  .svg-figure svg {{
    max-width: 100%;
    height: auto;
    display: block;
    margin: 0 auto;
  }}
  .fig-cap {{
    font-size: 8.5pt;
    color: #475569;
    margin-top: 4px;
  }}
  .code-box {{
    font-family: {MONO_STACK};
    font-size: 8.8pt;
    line-height: 1.45;
    background: #f8fafc;
    border: 1px solid #cbd5e1;
    border-radius: 4px;
    padding: 8px 10px;
    margin: 6px 0 8px 0;
    white-space: pre-wrap;
    word-break: break-word;
    color: #0f172a;
  }}
  .opt-list {{ list-style: none; padding: 0; margin: 0; }}
  .opt {{ margin-bottom: 3px; padding-left: 26px; text-indent: -26px; }}
  .opt-key {{ font-weight: 700; color: {accent}; display: inline-block; width: 24px; text-indent: 0; }}
  .work-box {{
    margin-top: 8px;
    border: 1px dashed #cbd5e1;
    border-radius: 4px;
    min-height: 70px;
    padding: 6px 8px;
    color: #94a3b8;
    font-size: 8.5pt;
  }}
  .answer-line {{ margin-top: 8px; font-size: 9.5pt; color: #334155; }}
  .page-break {{ page-break-before: always; break-before: page; }}
  table.matrix {{ width: 100%; border-collapse: collapse; margin-bottom: 8px; font-size: 9.5pt; }}
  table.matrix th, table.matrix td {{ border: 1px solid #cbd5e1; padding: 5px 8px; text-align: left; }}
  table.matrix th {{ background: #f1f5f9; color: #0f172a; }}
  .ans-cell {{ font-weight: 700; color: {accent}; text-align: center !important; width: 85px; }}
  .tally {{
    font-size: 9pt;
    color: #334155;
    background: #f8fafc;
    border: 1px solid #e2e8f0;
    padding: 6px 10px;
    border-radius: 4px;
    margin-bottom: 14px;
  }}
  .explain-block {{
    break-inside: avoid;
    page-break-inside: avoid;
    border-left: 3px solid {accent};
    background: #f8fafc;
    padding: 9px 12px;
    margin-bottom: 10px;
    border-radius: 0 6px 6px 0;
  }}
  .ex-header {{ font-weight: 700; margin-bottom: 4px; color: #0f172a; }}
  .ex-key {{ color: {accent}; }}
  .dist-box {{ margin-top: 4px; font-size: 9.2pt; color: #334155; }}
  .sub-label {{ font-weight: 700; margin-bottom: 2px; }}
  .dist-box ul, .rubric-list {{ margin: 2px 0 4px 18px; padding: 0; font-size: 9.2pt; }}
  .pearl-box {{
    margin-top: 6px;
    background: #ecfdf5;
    border: 1px solid #a7f3d0;
    padding: 5px 8px;
    border-radius: 4px;
    font-size: 9.2pt;
    color: #065f46;
  }}
"""


def _render_options(options: dict) -> str:
    keys = [k for k in KEYS_5 if k in options]
    items = "\n".join(
        f'<li class="opt"><span class="opt-key">({k})</span> <span>{esc(options.get(k, ""))}</span></li>'
        for k in keys
    )
    return f'<ul class="opt-list">{items}</ul>'


def _render_rubric(rubric: object) -> str:
    if isinstance(rubric, list) and rubric:
        lis = "".join(f"<li>{esc(r)}</li>" for r in rubric)
        return f'<div class="dist-box"><div class="sub-label">Rubric / เกณฑ์ให้คะแนน</div><ul class="rubric-list">{lis}</ul></div>'
    if isinstance(rubric, dict) and rubric:
        lis = "".join(f"<li><strong>{esc(k)}:</strong> {esc(v)}</li>" for k, v in rubric.items())
        return f'<div class="dist-box"><div class="sub-label">Rubric / เกณฑ์ให้คะแนน</div><ul class="rubric-list">{lis}</ul></div>'
    return ""


def build_html(data: dict, track: str, base_dir: Path) -> str:
    accents = {"medical": "#0f766e", "engineering": "#1d4ed8", "language": "#7c3aed"}
    accent = accents[track]
    default_titles = {
        "medical": "Clinical Reasoning Practice Exam",
        "engineering": "Engineering Problem-Solving Set",
        "language": "Language Reading & Writing Exam",
    }
    title = esc(data.get("title", default_titles[track]))
    badge = esc(data.get("submode", track.upper()))
    if track == "language" and data.get("register"):
        badge = f"{badge} &bull; {esc(data['register']).upper()}"
    subtitle = esc(data.get("subtitle", ""))
    questions = data.get("questions", [])
    passages = data.get("passages", {}) or {}

    paper_parts = []
    matrix_rows = []
    explain_parts = []
    key_counts: Counter[str] = Counter()

    if track == "language" and passages:
        paper_parts.append("<h3>Reading Passages</h3>")
        for pid, ptext in passages.items():
            paper_parts.append(
                f'<div class="passage-box"><div class="q-num">Passage {esc(pid)}</div><p>{esc(ptext)}</p></div>'
            )

    for idx, q in enumerate(questions, start=1):
        qid = q.get("id", idx)
        qtype = str(q.get("type", "mcq" if track != "language" else "reading_mcq")).lower()
        domain = esc(q.get("domain", qtype))
        stem = esc(q.get("stem", q.get("prompt", "")))
        fig_html = _load_svg_html(q, base_dir)
        code_html = _render_code(q)

        if qtype in {"mcq", "reading_mcq"} and isinstance(q.get("options"), dict):
            inline_p = f'<div class="passage-box" style="margin:6px 0;">{esc(q["passage"])}</div>' if q.get("passage") else ""
            body_html = f'{inline_p}<p class="q-stem">{stem}</p>{fig_html}{code_html}{_render_options(q["options"])}'
            ans = str(q.get("answer", "")).strip().upper()
            key_counts[ans] += 1
            matrix_rows.append(f"<tr><td>{esc(qid)}</td><td class='ans-cell'>{esc(ans)}</td><td>{domain}</td></tr>")
            dist_notes = q.get("distractor_notes", {}) or {}
            dist_lis = "".join(
                f"<li><strong>({k}):</strong> {esc(dist_notes[k])}</li>"
                for k in KEYS_5
                if k in dist_notes and k != ans and dist_notes[k]
            )
            dist_block = (
                f'<div class="dist-box"><div class="sub-label">วิเคราะห์ตัวลวง (Distractor Pitfalls)</div><ul>{dist_lis}</ul></div>'
                if dist_lis
                else ""
            )
            pearl = f'<div class="pearl-box"><strong>Clinical Pearl:</strong> {esc(q["clinical_pearl"])}</div>' if q.get("clinical_pearl") else ""
            explain_parts.append(
                f'<div class="explain-block"><div class="ex-header">ข้อที่ {esc(qid)} &mdash; เฉลย: <span class="ex-key">({esc(ans)})</span> <span class="q-domain">{domain}</span></div>'
                f'<div><strong>เหตุผล:</strong> {esc(q.get("rationale", ""))}</div>{dist_block}{pearl}</div>'
            )

        elif qtype == "numeric":
            unit = esc(q.get("unit", ""))
            tol = esc(q.get("tolerance", ""))
            body_html = (
                f'<p class="q-stem">{stem}</p>{fig_html}{code_html}'
                f'<div class="answer-line">คำตอบ: ________________________ {unit}</div>'
                f'<div class="work-box">พื้นที่แสดงวิธีทำ (Show your work &amp; units)</div>'
            )
            ans_str = f"{esc(q.get('answer', ''))} {unit}".strip()
            if tol:
                ans_str += f" (±{tol})"
            matrix_rows.append(f"<tr><td>{esc(qid)}</td><td class='ans-cell'>{ans_str}</td><td>{domain}</td></tr>")
            steps = q.get("steps") or []
            steps_html = (
                "<ol>" + "".join(f"<li>{esc(s)}</li>" for s in steps) + "</ol>"
                if isinstance(steps, list)
                else f"<p>{esc(steps)}</p>"
            )
            explain_parts.append(
                f'<div class="explain-block"><div class="ex-header">ข้อที่ {esc(qid)} &mdash; คำตอบ: <span class="ex-key">{ans_str}</span> <span class="q-domain">{domain}</span></div>'
                f'<div><strong>วิธีทำทีละขั้น:</strong>{steps_html}</div></div>'
            )

        elif qtype in {"derivation", "design", "debug", "problem"}:
            assump = ""
            if q.get("assumptions"):
                a = q["assumptions"]
                assump = f'<div class="sub-label" style="margin-top:4px;">Assumptions: {esc(", ".join(a) if isinstance(a, list) else a)}</div>'
            body_html = (
                f'<p class="q-stem">{stem}</p>{fig_html}{code_html}{assump}'
                f'<div class="work-box" style="min-height:110px;">พื้นที่แสดงวิธีทำ / ออกแบบ / วิเคราะห์จุดบกพร่อง</div>'
            )
            matrix_rows.append(f"<tr><td>{esc(qid)}</td><td class='ans-cell'>Rubric</td><td>{domain}</td></tr>")
            steps = q.get("steps") or q.get("sample_solution", "")
            steps_html = (
                "<ol>" + "".join(f"<li>{esc(s)}</li>" for s in steps) + "</ol>"
                if isinstance(steps, list)
                else f"<p>{esc(steps)}</p>"
            )
            explain_parts.append(
                f'<div class="explain-block"><div class="ex-header">ข้อที่ {esc(qid)} &mdash; <span class="ex-key">{esc(qtype.upper())}</span> <span class="q-domain">{domain}</span></div>'
                f'{_render_rubric(q.get("rubric"))}<div><strong>แนวทางเฉลย:</strong>{steps_html}</div></div>'
            )

        elif qtype in {"reading_tfng", "reading_short"}:
            body_html = f'<p class="q-stem">{stem}</p>{fig_html}<div class="answer-line">คำตอบ: ________________________________</div>'
            ans_str = esc(q.get("answer", ""))
            matrix_rows.append(f"<tr><td>{esc(qid)}</td><td class='ans-cell'>{ans_str}</td><td>{domain}</td></tr>")
            explain_parts.append(
                f'<div class="explain-block"><div class="ex-header">ข้อที่ {esc(qid)} &mdash; เฉลย: <span class="ex-key">{ans_str}</span> <span class="q-domain">{domain}</span></div>'
                f'<div><strong>เหตุผล:</strong> {esc(q.get("rationale", ""))}</div></div>'
            )

        elif qtype in {"writing", "writing_task"}:
            wc = q.get("word_count_range")
            wc_note = f"ความยาวแนะนำ: {wc[0]}–{wc[1]} คำ" if isinstance(wc, list) and len(wc) == 2 else ""
            body_html = (
                f'<p class="q-stem">{stem}</p>{fig_html}'
                f'<div class="answer-line"><strong>{wc_note}</strong></div>'
                f'<div class="work-box" style="min-height:140px;">พื้นที่เขียนตอบ (Writing Response)</div>'
            )
            matrix_rows.append(f"<tr><td>{esc(qid)}</td><td class='ans-cell'>Writing</td><td>{domain}</td></tr>")
            model_ans = f'<div><strong>Sample / Model Response Notes:</strong> {esc(q["sample_answer"])}</div>' if q.get("sample_answer") else ""
            explain_parts.append(
                f'<div class="explain-block"><div class="ex-header">ข้อที่ {esc(qid)} &mdash; <span class="ex-key">WRITING TASK</span> <span class="q-domain">{domain}</span></div>'
                f'{_render_rubric(q.get("rubric"))}{model_ans}</div>'
            )
        else:
            body_html = f'<p class="q-stem">{stem}</p>{fig_html}{code_html}'

        paper_parts.append(
            f'<div class="question-block"><div class="q-header"><span class="q-num">ข้อที่ {esc(qid)}</span><span class="q-domain">{domain}</span></div>{body_html}</div>'
        )

    tally_html = ""
    if key_counts:
        tally_text = " | ".join(f"{k}: {key_counts[k]}" for k in sorted(key_counts.keys()))
        tally_html = f'<div class="tally"><strong>MCQ Key Distribution Tally:</strong> {tally_text}</div>'

    return f"""<!DOCTYPE html>
<html lang="th">
<head>
<meta charset="utf-8"/>
<title>{title}</title>
<style>{_base_css(accent)}</style>
</head>
<body>
  <div class="doc-header">
    <div class="badge">{badge}</div>
    <h1>{title}</h1>
    {f'<p class="subtitle">{subtitle}</p>' if subtitle else ''}
    <div class="meta-bar">
      <span>จำนวนข้อ: {len(questions)} ข้อ | Track: {track}</span>
      <span>ชื่อ-สกุล: ________________________ วันที่: ____________</span>
    </div>
  </div>

  <h2>ส่วนที่ 1: ชุดข้อสอบ (Exam Paper)</h2>
  {"".join(paper_parts)}

  <div class="page-break"></div>
  <h2>ส่วนที่ 2: ตารางเฉลย เกณฑ์การให้คะแนน และคำอธิบาย (Answer Key &amp; Rubric)</h2>
  <table class="matrix">
    <thead><tr><th style="width:70px;">ข้อที่</th><th style="width:95px;text-align:center;">เฉลย</th><th>หมวด / Type</th></tr></thead>
    <tbody>{"".join(matrix_rows)}</tbody>
  </table>
  {tally_html}
  {"".join(explain_parts)}
</body>
</html>
"""


def main() -> int:
    parser = argparse.ArgumentParser(description="Render multi-discipline exam JSON to Thai/CJK-safe printable PDF.")
    parser.add_argument("exam_json", type=Path, help="Path to audited exam JSON")
    parser.add_argument("--track", choices=sorted(VALID_TRACKS), default=None, help="Override track in JSON")
    parser.add_argument("--out", type=Path, required=True, help="Output PDF path")
    args = parser.parse_args()

    try:
        from weasyprint import HTML
    except ImportError:
        print("ERROR: weasyprint is required. Install with: pip install weasyprint", file=sys.stderr)
        return 1

    try:
        data = json.loads(args.exam_json.read_text(encoding="utf-8"))
    except Exception as exc:
        print(f"ERROR: Failed to read JSON: {exc}", file=sys.stderr)
        return 1

    track = (args.track or str(data.get("track", "medical"))).strip().lower()
    if track not in VALID_TRACKS:
        print(f"ERROR: Unsupported track {track!r}.", file=sys.stderr)
        return 1

    html_content = build_html(data, track, args.exam_json.parent)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    HTML(string=html_content).write_pdf(str(args.out))
    print(f"OK: Wrote {track} PDF to {args.out} ({len(data.get('questions', []))} items)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
