#!/usr/bin/env python3
"""Multi-discipline deterministic exam auditor for JSON exams.

Tracks (--track or JSON field "track"):
- medical     : Clinical Reasoning (PT / Medicine / Health). 5-option MCQs (A-E),
                strict key balance, streak check, banned options, length bias, distractor notes.
- engineering : Problem Solving / Quantitative / Design / Debug (Engineering / CS / STEM).
                Supports mcq (4-5 options), numeric (value+unit+tolerance), derivation/design/debug.
- language    : Reading & Writing (IELTS / JLPT / CEFR / TOPIK), register: academic | non-academic.
                Checks TFNG vs YNNG consistency and writing_task sample_answer word count range.

Also validates optional inline/file SVG figures ("figure_svg") across all tracks.
Exit code 0 = PASS (no errors; warnings still printed), 1 = FAIL (errors found).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

KEYS_5 = ["A", "B", "C", "D", "E"]
KEYS_4 = ["A", "B", "C", "D"]
VALID_TRACKS = {"medical", "engineering", "language"}
VALID_REGISTERS = {"academic", "non-academic"}

BANNED_PATTERNS = [
    r"\ball\s+of\s+the\s+above\b",
    r"\bnone\s+of\s+the\s+above\b",
    r"\bboth\s+[a-e]\s+and\s+[a-e]\b",
    r"^\s*[a-e]\s+and\s+[a-e]\s*$",
    r"^\s*[a-e]\s*,\s*[a-e]\s*(and|&)\s*[a-e]\s*$",
    r"ถูกทุกข้อ",
    r"ผิดทุกข้อ",
    r"ไม่มีข้อถูก",
    r"ไม่มีข้อใดถูก",
    r"ข้อ\s*[a-e]\s*และ\s*[a-e]",
    r"ทั้ง\s*[a-e]\s*และ\s*[a-e]",
]
COMPILED_BANNED = [re.compile(p, re.IGNORECASE) for p in BANNED_PATTERNS]


def _audit_figure_svg(q: dict, qid: object, base_dir: Path, errors: list[str], warnings: list[str]) -> None:
    svg_val = q.get("figure_svg")
    if not svg_val:
        return
    s = str(svg_val).strip()
    if s.startswith("<"):
        svg_text = s
    else:
        p = Path(s)
        if not p.is_absolute():
            p = base_dir / p
        if not p.exists():
            errors.append(f"Q{qid}: figure_svg file not found: {s}")
            return
        svg_text = p.read_text(encoding="utf-8", errors="replace")

    if "<svg" not in svg_text.lower() or "</svg>" not in svg_text.lower():
        errors.append(f"Q{qid}: figure_svg does not contain valid <svg>...</svg> markup.")
    if re.search(r"<script\b", svg_text, re.IGNORECASE):
        errors.append(f"Q{qid}: figure_svg must not contain <script> tags.")
    if "viewbox" not in svg_text.lower():
        warnings.append(f"Q{qid}: figure_svg is missing a 'viewBox' attribute (recommended for clean PDF scaling).")


def _audit_mcq_item(
    q: dict,
    qid: object,
    valid_keys: list[str],
    length_ratio_warn: float,
    require_distractor_notes: bool,
    errors: list[str],
    warnings: list[str],
    key_counts: Counter[str],
) -> str | None:
    options = q.get("options")
    if not isinstance(options, dict):
        errors.append(f"Q{qid}: 'options' must be a dict with keys {valid_keys}.")
        return None

    opt_keys = sorted(options.keys())
    if opt_keys != valid_keys:
        errors.append(f"Q{qid}: Options must be exactly {valid_keys}, got {opt_keys}.")

    for k in valid_keys:
        text = str(options.get(k, "")).strip()
        if not text:
            errors.append(f"Q{qid} ({k}): Empty option text.")
            continue
        for pat in COMPILED_BANNED:
            if pat.search(text):
                errors.append(f"Q{qid} ({k}): Banned option pattern matched ({pat.pattern!r}) in {text!r}.")

    ans = str(q.get("answer", "")).strip().upper()
    if ans not in valid_keys:
        errors.append(f"Q{qid}: Invalid answer key {ans!r}; must be one of {valid_keys}.")
        return None

    key_counts[ans] += 1

    if all(str(options.get(k, "")).strip() for k in valid_keys):
        ans_len = len(str(options[ans]).strip())
        dist_lens = [len(str(options[k]).strip()) for k in valid_keys if k != ans]
        avg_dist = sum(dist_lens) / len(dist_lens) if dist_lens else 0
        if avg_dist > 0 and ans_len / avg_dist >= length_ratio_warn and (ans_len - avg_dist) >= 20:
            warnings.append(
                f"Q{qid}: Possible length bias — answer ({ans}) has {ans_len} chars vs distractor avg "
                f"{avg_dist:.1f} chars (ratio {ans_len / avg_dist:.2f}x)."
            )

    if not str(q.get("rationale", "")).strip():
        warnings.append(f"Q{qid}: Missing 'rationale'.")

    dist_notes = q.get("distractor_notes")
    if require_distractor_notes:
        if isinstance(dist_notes, dict):
            missing = [k for k in valid_keys if k != ans and not str(dist_notes.get(k, "")).strip()]
            if missing:
                warnings.append(f"Q{qid}: Missing distractor_notes for {missing}.")
        else:
            warnings.append(f"Q{qid}: Missing 'distractor_notes' dict for wrong options.")

    return ans


def _check_key_balance(
    mcq_total: int,
    valid_keys: list[str],
    key_counts: Counter[str],
    strict_balance: bool,
    errors: list[str],
    warnings: list[str],
) -> int:
    if mcq_total == 0:
        return 0
    counts = [key_counts[k] for k in valid_keys]
    spread = max(counts) - min(counts)
    n_keys = len(valid_keys)
    target_list = errors if strict_balance else warnings
    if mcq_total >= n_keys and spread > 1:
        target_list.append(
            f"Answer key imbalance: {dict(key_counts)} (spread={spread}; recommended <= 1 across {valid_keys})."
        )
    elif strict_balance and mcq_total % n_keys == 0 and spread != 0:
        errors.append(
            f"Answer key must be strictly equal when MCQ count ({mcq_total}) is divisible by {n_keys}: {dict(key_counts)}."
        )
    return spread


def audit_medical(questions: list[dict], base_dir: Path, length_ratio_warn: float) -> tuple[list[str], list[str], dict]:
    errors, warnings = [], []
    key_counts: Counter[str] = Counter({k: 0 for k in KEYS_5})
    seen_ids = set()
    prev_key, streak = None, 0

    for idx, q in enumerate(questions, start=1):
        qid = q.get("id", idx)
        if qid in seen_ids:
            errors.append(f"Q{idx}: Duplicate question id '{qid}'.")
        seen_ids.add(qid)
        if not str(q.get("stem", "")).strip():
            errors.append(f"Q{qid}: Missing or empty 'stem'.")
        _audit_figure_svg(q, qid, base_dir, errors, warnings)
        ans = _audit_mcq_item(q, qid, KEYS_5, length_ratio_warn, True, errors, warnings, key_counts)
        if ans:
            if ans == prev_key:
                streak += 1
                if streak >= 3:
                    warnings.append(f"Q{qid}: Answer key '{ans}' repeats {streak} times consecutively.")
            else:
                prev_key, streak = ans, 1

    spread = _check_key_balance(len(questions), KEYS_5, key_counts, True, errors, warnings)
    return errors, warnings, {"mcq_count": len(questions), "key_distribution": dict(key_counts), "spread": spread}


def audit_engineering(questions: list[dict], base_dir: Path, length_ratio_warn: float) -> tuple[list[str], list[str], dict]:
    errors, warnings = [], []
    key_counts: Counter[str] = Counter()
    type_counts: Counter[str] = Counter()
    seen_ids = set()
    mcq_keys_used: set[str] = set()

    for idx, q in enumerate(questions, start=1):
        qid = q.get("id", idx)
        if qid in seen_ids:
            errors.append(f"Q{idx}: Duplicate question id '{qid}'.")
        seen_ids.add(qid)

        qtype = str(q.get("type", "mcq")).strip().lower()
        type_counts[qtype] += 1
        _audit_figure_svg(q, qid, base_dir, errors, warnings)

        if not str(q.get("stem", q.get("prompt", ""))).strip():
            errors.append(f"Q{qid}: Missing or empty 'stem'/'prompt'.")

        if qtype == "mcq":
            opts = q.get("options") or {}
            valid_keys = KEYS_5 if len(opts) == 5 else KEYS_4
            for k in valid_keys:
                key_counts.setdefault(k, 0)
                mcq_keys_used.add(k)
            _audit_mcq_item(q, qid, valid_keys, length_ratio_warn, False, errors, warnings, key_counts)

        elif qtype == "numeric":
            if "answer" not in q or not isinstance(q.get("answer"), (int, float)):
                errors.append(f"Q{qid} (numeric): 'answer' must be a number.")
            if not str(q.get("unit", "")).strip():
                warnings.append(f"Q{qid} (numeric): Missing 'unit' (always check units in engineering problems).")
            if "tolerance" not in q:
                warnings.append(f"Q{qid} (numeric): Missing 'tolerance' (e.g. 0.01 or 2%).")
            if not q.get("steps"):
                warnings.append(f"Q{qid} (numeric): Missing step-by-step 'steps' solution.")

        elif qtype in {"derivation", "design", "debug", "problem"}:
            rubric = q.get("rubric")
            if not isinstance(rubric, list) or not rubric:
                errors.append(f"Q{qid} ({qtype}): Must include non-empty 'rubric' list of grading checkpoints.")
            if not q.get("steps") and not str(q.get("sample_solution", "")).strip():
                warnings.append(f"Q{qid} ({qtype}): Missing 'steps' or 'sample_solution'.")
            if qtype in {"design", "derivation"} and not q.get("assumptions"):
                warnings.append(f"Q{qid} ({qtype}): Consider listing explicit 'assumptions' / boundary conditions.")

        else:
            errors.append(
                f"Q{qid}: Unsupported engineering question type {qtype!r}. "
                f"Use mcq, numeric, derivation, design, debug, or problem."
            )

    mcq_total = type_counts["mcq"]
    ordered_keys = sorted(mcq_keys_used) if mcq_keys_used else []
    spread = _check_key_balance(mcq_total, ordered_keys, key_counts, False, errors, warnings) if ordered_keys else 0
    return errors, warnings, {
        "question_types": dict(type_counts),
        "mcq_count": mcq_total,
        "key_distribution": dict(key_counts) if mcq_total else {},
        "spread": spread,
    }


def audit_language(data: dict, questions: list[dict], base_dir: Path, length_ratio_warn: float) -> tuple[list[str], list[str], dict]:
    errors, warnings = [], []
    register = str(data.get("register", "")).strip().lower()
    if register not in VALID_REGISTERS:
        errors.append(f"Language track requires 'register' to be 'academic' or 'non-academic', got {register!r}.")

    key_counts: Counter[str] = Counter()
    type_counts: Counter[str] = Counter()
    mcq_keys_used: set[str] = set()
    tfng_styles: set[str] = set()
    seen_ids = set()
    passages = data.get("passages", {})

    for idx, q in enumerate(questions, start=1):
        qid = q.get("id", idx)
        if qid in seen_ids:
            errors.append(f"Q{idx}: Duplicate question id '{qid}'.")
        seen_ids.add(qid)

        qtype = str(q.get("type", "reading_mcq")).strip().lower()
        type_counts[qtype] += 1
        _audit_figure_svg(q, qid, base_dir, errors, warnings)

        if qtype in {"reading_mcq", "mcq"}:
            if not str(q.get("stem", "")).strip():
                errors.append(f"Q{qid}: Missing 'stem'.")
            has_passage = bool(str(q.get("passage", "")).strip()) or (
                q.get("passage_id") is not None and str(q.get("passage_id")) in {str(k) for k in passages.keys()}
            )
            if qtype == "reading_mcq" and not has_passage:
                warnings.append(f"Q{qid} (reading_mcq): No inline 'passage' or valid 'passage_id' linked.")
            opts = q.get("options") or {}
            valid_keys = KEYS_5 if len(opts) == 5 else KEYS_4
            for k in valid_keys:
                key_counts.setdefault(k, 0)
                mcq_keys_used.add(k)
            _audit_mcq_item(q, qid, valid_keys, length_ratio_warn, False, errors, warnings, key_counts)

        elif qtype in {"reading_tfng", "reading_short"}:
            if not str(q.get("stem", "")).strip():
                errors.append(f"Q{qid}: Missing 'stem'.")
            if not str(q.get("answer", "")).strip():
                errors.append(f"Q{qid} ({qtype}): Missing 'answer'.")
            if qtype == "reading_tfng":
                ans = str(q.get("answer", "")).strip().upper()
                if ans in {"TRUE", "FALSE"}:
                    tfng_styles.add("TFNG")
                elif ans in {"YES", "NO"}:
                    tfng_styles.add("YNNG")
                elif ans != "NOT GIVEN":
                    errors.append(
                        f"Q{qid} (reading_tfng): Invalid answer {ans!r}; use TRUE/FALSE/NOT GIVEN or YES/NO/NOT GIVEN."
                    )

        elif qtype in {"writing", "writing_task"}:
            if not str(q.get("prompt", q.get("stem", ""))).strip():
                errors.append(f"Q{qid} (writing): Missing writing 'prompt'.")
            wc = q.get("word_count_range")
            valid_wc = isinstance(wc, list) and len(wc) == 2 and all(isinstance(x, int) for x in wc) and wc[0] <= wc[1]
            if not valid_wc:
                warnings.append(f"Q{qid} (writing): Recommend 'word_count_range': [min_words, max_words].")
            elif q.get("sample_answer"):
                sample_words = len(re.findall(r"[A-Za-z0-9'\-]+", str(q["sample_answer"])))
                if sample_words > 0 and not (wc[0] <= sample_words <= wc[1]):
                    warnings.append(
                        f"Q{qid} (writing): sample_answer has {sample_words} words, outside target range {wc}."
                    )
            rubric = q.get("rubric")
            if not isinstance(rubric, (list, dict)) or not rubric:
                errors.append(f"Q{qid} (writing): Must include scoring 'rubric' (e.g. Task Response, Coherence, Lexical, Grammar).")

        else:
            errors.append(
                f"Q{qid}: Unsupported language question type {qtype!r}. "
                f"Use reading_mcq, reading_tfng, reading_short, or writing_task."
            )

    if len(tfng_styles) > 1:
        errors.append("Inconsistent reading_tfng answers: do not mix TRUE/FALSE with YES/NO in the same set.")

    mcq_total = type_counts["reading_mcq"] + type_counts["mcq"]
    ordered_keys = sorted(mcq_keys_used) if mcq_keys_used else []
    spread = _check_key_balance(mcq_total, ordered_keys, key_counts, False, errors, warnings) if ordered_keys else 0
    return errors, warnings, {
        "register": register or "unspecified",
        "question_types": dict(type_counts),
        "mcq_count": mcq_total,
        "key_distribution": dict(key_counts) if mcq_total else {},
        "spread": spread,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Multi-discipline exam JSON auditor (medical / engineering / language).")
    parser.add_argument("exam_json", type=Path, help="Path to exam JSON file")
    parser.add_argument("--track", choices=sorted(VALID_TRACKS), default=None, help="Override track in JSON")
    parser.add_argument("--expected-count", type=int, default=None, help="Expected total number of items")
    parser.add_argument("--length-ratio-warn", type=float, default=1.6, help="Warn if answer len / avg distractor len >= ratio")
    parser.add_argument("--strict-warnings", action="store_true", help="Exit 1 if warnings exist")
    args = parser.parse_args()

    try:
        data = json.loads(args.exam_json.read_text(encoding="utf-8"))
    except Exception as exc:
        print(f"ERROR: Failed to read JSON: {exc}", file=sys.stderr)
        return 1

    questions = data.get("questions")
    if not isinstance(questions, list) or not questions:
        print("ERROR: 'questions' must be a non-empty list.", file=sys.stderr)
        return 1

    track = (args.track or str(data.get("track", "medical"))).strip().lower()
    if track not in VALID_TRACKS:
        print(f"ERROR: Unsupported track {track!r}. Use medical, engineering, or language.", file=sys.stderr)
        return 1

    base_dir = args.exam_json.parent
    errors: list[str] = []
    warnings: list[str] = []
    if args.expected_count is not None and len(questions) != args.expected_count:
        errors.append(f"Question count mismatch: got {len(questions)}, expected {args.expected_count}.")

    if track == "medical":
        e, w, info = audit_medical(questions, base_dir, args.length_ratio_warn)
    elif track == "engineering":
        e, w, info = audit_engineering(questions, base_dir, args.length_ratio_warn)
    else:
        e, w, info = audit_language(data, questions, base_dir, args.length_ratio_warn)

    errors.extend(e)
    warnings.extend(w)

    print(f"=== Exam Audit Summary (track: {track}) ===")
    print(f"Total Items     : {len(questions)}")
    for k, v in info.items():
        print(f"{k:16}: {v}")
    print(f"Errors          : {len(errors)}")
    print(f"Warnings        : {len(warnings)}")

    if errors:
        print("\n[ERRORS]")
        for msg in errors:
            print(f"  - {msg}")
    if warnings:
        print("\n[WARNINGS]")
        for msg in warnings:
            print(f"  - {msg}")

    if errors or (args.strict_warnings and warnings):
        print("\nRESULT: FAIL")
        return 1
    print("\nRESULT: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
