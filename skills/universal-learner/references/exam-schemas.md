# Multi-Discipline Exam JSON Schemas & Golden Examples

Use these exact schemas when creating `exam.json` for `scripts/audit_exam_json.py` and `scripts/render_exam_pdf.py`.

## Shared Optional Visual & Code Fields (Any Track)
- `"figure_svg"`: Inline `<svg viewBox="0 0 W H" ...>...</svg>` string **or** path to a local `.svg` file.
  - **Use SVG for:** Free-body diagrams (FBD), biomechanical lever/moment-arm schematics, circuits, graphs/curves, schematic ECG/spirograms, flowcharts, and IELTS Academic Task 1 charts/diagrams.
  - **Rules:** Always set `viewBox`, use clean strokes (`#0f172a`, `#0f766e`, `#1d4ed8`), readable `font-size` (11–14px), and **never** include `<script>` tags or external URLs.
  - **Do NOT use SVG for:** Photorealistic clinical photos, real MRI/CT/X-ray scans, or complex photorealistic anatomy (describe findings clinically in text like NBME/NPTE vignettes, or use `image_gen` for standalone illustrative teaching aids).
- `"figure_caption"`: Short caption displayed below the SVG figure.
- `"code_snippet"`: Raw code string rendered in a monospace block (especially for `engineering` `debug` questions).

---

## 1. Medical / PT Track (`"track": "medical"`)
- Strict 5 options (`A`–`E`), balanced answer keys (spread ≤ 1; exact equality if divisible by 5), no banned options, distractor pitfalls for all 4 wrong options.

```json
{
  "track": "medical",
  "submode": "[สอบ]",
  "title": "PT Clinical Reasoning Mock Exam",
  "subtitle": "Cardiopulmonary & Biomechanics",
  "questions": [
    {
      "id": 1,
      "domain": "Cardiopulmonary",
      "stem": "ผู้ป่วยชายอายุ 60 ปี มี Resting HR 68 bpm ไม่ได้ใช้ยา beta-blocker ต้องการฝึก aerobic exercise ที่ความหนัก 60–80% HRR ตามสูตร Karvonen ช่วง Target HR ที่เหมาะสมคือข้อใด",
      "options": {
        "A": "123–142 bpm",
        "B": "116–134 bpm",
        "C": "96–128 bpm",
        "D": "132–150 bpm",
        "E": "108–126 bpm"
      },
      "answer": "A",
      "rationale": "HRmax = 220 - 60 = 160 bpm, HRR = 160 - 68 = 92 bpm; 60% HRR = 92(0.6) + 68 = 123.2 bpm และ 80% HRR = 92(0.8) + 68 = 141.6 bpm",
      "distractor_notes": {
        "B": "คำนวณ HRmax หรือ RHR คลาดเคลื่อน",
        "C": "ใช้ %HRmax ตรงๆ โดยไม่บวก RHR กลับ",
        "D": "ประเมินความหนักสูงเกินช่วง 80% HRR",
        "E": "ประเมินความหนักต่ำเกินช่วง 60% HRR"
      },
      "clinical_pearl": "หากผู้ป่วยใช้ beta-blocker ควรใช้ RPE (Borg scale) ร่วมด้วยแทนการพึ่งพาสูตร HRmax ทำนายจากอายุเพียงอย่างเดียว"
    }
  ]
}
```

---

## 2. Engineering Track (`"track": "engineering"`)
- Question `type`: `"mcq"` (4–5 options), `"numeric"` (`answer`, `unit`, `tolerance`, `steps`), or `"derivation"` / `"design"` / `"debug"` / `"problem"` (`rubric`, `assumptions`, `steps`, optional `code_snippet` / `figure_svg`).

```json
{
  "track": "engineering",
  "submode": "PROBLEM SOLVING",
  "title": "Robotics Mechanics & Debugging Set",
  "questions": [
    {
      "id": 1,
      "type": "numeric",
      "domain": "Statics & Torque",
      "stem": "แขนกลยาว 0.5 m รับน้ำหนักแนวดิ่ง 20 N ที่ปลายแขนในแนวราบ (มุม 90°) แรงบิดที่ข้อต่อฐานมีค่าเท่าใด",
      "figure_svg": "<svg viewBox='0 0 320 110' xmlns='http://www.w3.org/2000/svg'><line x1='40' y1='40' x2='240' y2='40' stroke='#0f172a' stroke-width='4'/><circle cx='40' cy='40' r='6' fill='#1d4ed8'/><line x1='240' y1='40' x2='240' y2='90' stroke='#dc2626' stroke-width='3'/><text x='120' y='30' font-size='12'>d = 0.5 m</text><text x='248' y='72' font-size='12' fill='#dc2626'>F = 20 N</text></svg>",
      "figure_caption": "แผนภาพ Free-Body Diagram ของแขนกล",
      "answer": 10.0,
      "unit": "N·m",
      "tolerance": 0.1,
      "steps": ["tau = F * d * sin(90°)", "tau = 20 * 0.5 * 1 = 10.0 N·m"]
    },
    {
      "id": 2,
      "type": "debug",
      "domain": "Embedded Control",
      "stem": "ระบุบั๊กในโค้ด PID controller ด้านล่างและอธิบายผลกระทบต่อระบบเมื่อ dt มีค่าน้อยมาก",
      "code_snippet": "integral += error\nderivative = (error - prev_error) / dt\noutput = kp*error + ki*integral + kd*derivative",
      "assumptions": ["Fixed-rate loop may experience jitter"],
      "rubric": [
        "ชี้ได้ว่า integral ไม่ได้คูณ dt ทำให้ค่าขึ้นกับ sampling rate",
        "ชี้ได้ว่าไม่มี anti-windup clamp และไม่มีการป้องกัน dt == 0",
        "เสนอแนวทางแก้ไขที่ถูกต้อง"
      ],
      "steps": [
        "แก้ integral += error * dt พร้อมจำกัดค่า (anti-windup)",
        "ป้องกัน dt <= 0 ก่อนหาร และใส่ low-pass filter ให้ derivative term"
      ]
    }
  ]
}
```

---

## 3. Language Track (`"track": "language"`)
- Requires `"register"`: `"academic"` or `"non-academic"`.
- Question `type`: `"reading_mcq"`, `"reading_tfng"` (keep consistent `TRUE/FALSE/NOT GIVEN` **or** `YES/NO/NOT GIVEN` across the set), `"reading_short"`, or `"writing_task"` (`prompt`, `word_count_range`, `rubric`, optional `sample_answer`).

```json
{
  "track": "language",
  "register": "academic",
  "submode": "READING & WRITING",
  "title": "IELTS Academic Practice Mini-Set",
  "passages": {
    "1": "Urban green roofs lower building cooling demand and reduce peak stormwater runoff during heavy rainfall."
  },
  "questions": [
    {
      "id": 1,
      "type": "reading_tfng",
      "passage_id": "1",
      "domain": "Reading Comprehension",
      "stem": "Green roofs eliminate the need for air conditioning in urban buildings.",
      "answer": "FALSE",
      "rationale": "The passage says green roofs 'lower' cooling demand, not 'eliminate' it."
    },
    {
      "id": 2,
      "type": "writing_task",
      "domain": "Academic Essay",
      "prompt": "Some argue that cities should subsidize green roofs on new commercial buildings. To what extent do you agree or disagree?",
      "word_count_range": [250, 320],
      "rubric": {
        "Task Response": "Clear position supported by specific arguments",
        "Coherence & Cohesion": "Logical progression and varied linking devices",
        "Lexical Resource": "Precise academic vocabulary and collocations",
        "Grammatical Range": "Accurate complex structures with minimal errors"
      }
    }
  ]
}
```
