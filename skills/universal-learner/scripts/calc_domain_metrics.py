#!/usr/bin/env python3
"""Multi-discipline verified calculator CLI for Medical/PT, Engineering/STEM, and Language.

Subcommands by domain:
- Medical / PT:
    karvonen   : HRmax, HRR, target HR zone
    rpp        : Rate Pressure Product (HR * SBP)
    mets       : VO2 <-> METs conversion (1 MET = 3.5 mL/kg/min)
    1rm        : Estimated 1RM (Epley & Brzycki)
    diag       : 2x2 diagnostic stats (Sn, Sp, PPV, NPV, LR+, LR-, post-test prob)
    bmi        : Body Mass Index & WHO category
- Engineering / STEM / CS:
    eval       : Safe arithmetic/scientific expression evaluator (AST-based)
    unit       : Common engineering unit conversion
    ohms       : Ohm's law & power solver (provide any 2 of V, I, R, P; guards zero/negative domain)
    torque     : Moment/torque (tau = F * d * sin(theta)) & safety factor
    stats      : Descriptive stats (mean, median, sample stdev, min, max, z-score)
- Language (Reading / Writing):
    text_stats : Multilingual stats (Latin word count, CJK/Thai char count, sentences, TTR, target range)
"""
from __future__ import annotations

import argparse
import ast
import json
import math
import operator
import re
import statistics
import sys
from pathlib import Path

# ---------- Medical / PT ----------

def cmd_karvonen(args: argparse.Namespace) -> dict:
    hrmax = args.hrmax if args.hrmax is not None else (220 - args.age)
    hrr = hrmax - args.rhr
    return {
        "formula": "Karvonen (HRR)",
        "hrmax": hrmax,
        "rhr": args.rhr,
        "hrr": hrr,
        "intensity_range": [args.low, args.high],
        "target_hr_range_bpm": [round(hrr * args.low + args.rhr, 1), round(hrr * args.high + args.rhr, 1)],
    }


def cmd_rpp(args: argparse.Namespace) -> dict:
    return {"formula": "RPP = HR * SBP", "hr": args.hr, "sbp": args.sbp, "rpp": args.hr * args.sbp}


def cmd_mets(args: argparse.Namespace) -> dict:
    if args.vo2 is not None:
        return {"vo2_ml_kg_min": args.vo2, "mets": round(args.vo2 / 3.5, 2)}
    return {"mets": args.mets, "vo2_ml_kg_min": round(args.mets * 3.5, 2)}


def cmd_1rm(args: argparse.Namespace) -> dict:
    w, r = args.weight, args.reps
    epley = round(w * (1 + r / 30.0), 2)
    brzycki = round(w * 36.0 / (37.0 - r), 2) if r < 37 else None
    return {"weight": w, "reps": r, "epley_1rm": epley, "brzycki_1rm": brzycki}


def cmd_diag(args: argparse.Namespace) -> dict:
    tp, fp, fn, tn = args.tp, args.fp, args.fn, args.tn
    sn = tp / (tp + fn) if (tp + fn) else None
    sp = tn / (tn + fp) if (tn + fp) else None
    ppv = tp / (tp + fp) if (tp + fp) else None
    npv = tn / (tn + fn) if (tn + fn) else None
    lr_pos = (sn / (1 - sp)) if (sn is not None and sp is not None and sp < 1) else None
    lr_neg = ((1 - sn) / sp) if (sn is not None and sp is not None and sp > 0) else None
    out = {
        "counts": {"TP": tp, "FP": fp, "FN": fn, "TN": tn},
        "sensitivity": round(sn, 4) if sn is not None else None,
        "specificity": round(sp, 4) if sp is not None else None,
        "ppv": round(ppv, 4) if ppv is not None else None,
        "npv": round(npv, 4) if npv is not None else None,
        "lr_plus": round(lr_pos, 3) if lr_pos is not None else None,
        "lr_minus": round(lr_neg, 3) if lr_neg is not None else None,
    }
    if args.pretest is not None and 0 < args.pretest < 1:
        pre_odds = args.pretest / (1 - args.pretest)
        if lr_pos is not None:
            p = pre_odds * lr_pos
            out["post_test_prob_positive"] = round(p / (1 + p), 4)
        if lr_neg is not None:
            p = pre_odds * lr_neg
            out["post_test_prob_negative"] = round(p / (1 + p), 4)
    return out


def cmd_bmi(args: argparse.Namespace) -> dict:
    if args.height_cm <= 0:
        raise ValueError("height_cm must be > 0")
    h_m = args.height_cm / 100.0
    bmi = args.weight_kg / (h_m ** 2)
    if bmi < 18.5:
        cat = "Underweight"
    elif bmi < 25.0:
        cat = "Normal"
    elif bmi < 30.0:
        cat = "Overweight"
    else:
        cat = "Obese"
    return {"weight_kg": args.weight_kg, "height_cm": args.height_cm, "bmi": round(bmi, 2), "who_category": cat}


# ---------- Engineering / STEM / CS ----------

_SAFE_OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.Mod: operator.mod,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}
_SAFE_FUNCS = {
    "sqrt": math.sqrt,
    "sin": math.sin,
    "cos": math.cos,
    "tan": math.tan,
    "asin": math.asin,
    "acos": math.acos,
    "atan": math.atan,
    "log": math.log,
    "log10": math.log10,
    "log2": math.log2,
    "exp": math.exp,
    "abs": abs,
    "radians": math.radians,
    "degrees": math.degrees,
    "pi": math.pi,
    "e": math.e,
}


def _safe_eval_node(node: ast.AST) -> float:
    if isinstance(node, ast.Expression):
        return _safe_eval_node(node.body)
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return float(node.value)
    if isinstance(node, ast.Name) and node.id in _SAFE_FUNCS and isinstance(_SAFE_FUNCS[node.id], float):
        return _SAFE_FUNCS[node.id]
    if isinstance(node, ast.BinOp) and type(node.op) in _SAFE_OPS:
        return float(_SAFE_OPS[type(node.op)](_safe_eval_node(node.left), _safe_eval_node(node.right)))
    if isinstance(node, ast.UnaryOp) and type(node.op) in _SAFE_OPS:
        return float(_SAFE_OPS[type(node.op)](_safe_eval_node(node.operand)))
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and callable(_SAFE_FUNCS.get(node.func.id)):
        args = [_safe_eval_node(a) for a in node.args]
        return float(_SAFE_FUNCS[node.func.id](*args))
    raise ValueError(f"Unsupported expression element: {type(node).__name__}")


def cmd_eval(args: argparse.Namespace) -> dict:
    tree = ast.parse(args.expr, mode="eval")
    val = _safe_eval_node(tree)
    return {"expr": args.expr, "result": round(val, args.round)}


_LINEAR_UNITS = {
    ("deg", "rad"): lambda x: math.radians(x),
    ("rad", "deg"): lambda x: math.degrees(x),
    ("psi", "kpa"): lambda x: x * 6.894757,
    ("kpa", "psi"): lambda x: x / 6.894757,
    ("bar", "kpa"): lambda x: x * 100.0,
    ("kpa", "bar"): lambda x: x / 100.0,
    ("mmhg", "pa"): lambda x: x * 133.322,
    ("pa", "mmhg"): lambda x: x / 133.322,
    ("hp", "w"): lambda x: x * 745.699872,
    ("w", "hp"): lambda x: x / 745.699872,
    ("c", "f"): lambda x: x * 9.0 / 5.0 + 32.0,
    ("f", "c"): lambda x: (x - 32.0) * 5.0 / 9.0,
    ("c", "k"): lambda x: x + 273.15,
    ("k", "c"): lambda x: x - 273.15,
    ("m", "ft"): lambda x: x * 3.28084,
    ("ft", "m"): lambda x: x / 3.28084,
    ("n", "lbf"): lambda x: x * 0.224809,
    ("lbf", "n"): lambda x: x / 0.224809,
}


def cmd_unit(args: argparse.Namespace) -> dict:
    key = (args.from_unit.lower(), args.to_unit.lower())
    if key not in _LINEAR_UNITS:
        supported = ", ".join(f"{a}->{b}" for a, b in sorted(_LINEAR_UNITS))
        raise ValueError(f"Unsupported conversion {key[0]}->{key[1]}. Supported: {supported}")
    out = _LINEAR_UNITS[key](args.value)
    return {"value": args.value, "from": key[0], "to": key[1], "result": round(out, 6)}


def cmd_ohms(args: argparse.Namespace) -> dict:
    v, i, r, p = args.v, args.i, args.r, args.p
    given = [x is not None for x in (v, i, r, p)]
    if sum(given) != 2:
        raise ValueError("Provide exactly 2 of --v, --i, --r, --p")
    if r is not None and r <= 0:
        raise ValueError("Resistance R must be > 0")
    if p is not None and p < 0:
        raise ValueError("Power P must be >= 0")

    if v is not None and i is not None:
        if i == 0:
            raise ValueError("Current I cannot be 0 when solving for R from V and I")
        r, p = v / i, v * i
    elif v is not None and r is not None:
        i, p = v / r, (v ** 2) / r
    elif v is not None and p is not None:
        if v == 0 or p == 0:
            raise ValueError("V and P must be non-zero to determine I and R uniquely")
        i, r = p / v, (v ** 2) / p
    elif i is not None and r is not None:
        v, p = i * r, (i ** 2) * r
    elif i is not None and p is not None:
        if i == 0:
            raise ValueError("Current I cannot be 0 when solving from I and P")
        v, r = p / i, p / (i ** 2)
    elif r is not None and p is not None:
        v, i = math.sqrt(p * r), math.sqrt(p / r)
    return {"V": round(v, 6), "I": round(i, 6), "R": round(r, 6), "P": round(p, 6)}


def cmd_torque(args: argparse.Namespace) -> dict:
    tau = args.force * args.arm * math.sin(math.radians(args.angle_deg))
    out = {"force_N": args.force, "arm_m": args.arm, "angle_deg": args.angle_deg, "torque_Nm": round(tau, 4)}
    if args.max_torque is not None and tau != 0:
        out["safety_factor"] = round(args.max_torque / abs(tau), 3)
    return out


def cmd_stats(args: argparse.Namespace) -> dict:
    vals = args.values
    mean = statistics.mean(vals)
    med = statistics.median(vals)
    sd = statistics.stdev(vals) if len(vals) > 1 else 0.0
    out = {
        "n": len(vals),
        "mean": round(mean, 4),
        "median": round(med, 4),
        "stdev_sample": round(sd, 4),
        "min": min(vals),
        "max": max(vals),
    }
    if args.z_of is not None and sd > 0:
        out["z_score"] = round((args.z_of - mean) / sd, 4)
    return out


# ---------- Language (Reading / Writing) ----------

_CJK_THAI_RE = re.compile(r"[\u0E00-\u0E7F\u3040-\u30FF\u3400-\u4DBF\u4E00-\u9FFF\uAC00-\uD7AF]")


def cmd_text_stats(args: argparse.Namespace) -> dict:
    text = Path(args.file).read_text(encoding="utf-8") if args.file else (args.text or "")
    latin_words = re.findall(r"[A-Za-z0-9'\-]+", text)
    cjk_thai_chars = _CJK_THAI_RE.findall(text)
    chars_no_ws = len(re.sub(r"\s+", "", text))
    sentences = [s.strip() for s in re.split(r"[.!?。！？]+", text) if s.strip()]
    unique_latin = {w.lower() for w in latin_words}

    wc_latin = len(latin_words)
    cjk_thai_n = len(cjk_thai_chars)
    is_non_space_script = cjk_thai_n > wc_latin

    # Primary count used for range check: Latin words for space-delimited scripts, non-whitespace chars for CJK/Thai
    primary_count = cjk_thai_n if is_non_space_script else wc_latin
    basis = "cjk_thai_chars" if is_non_space_script else "latin_words"
    sc = len(sentences)

    out = {
        "count_basis": basis,
        "word_count": wc_latin,
        "cjk_thai_char_count": cjk_thai_n,
        "char_count_no_whitespace": chars_no_ws,
        "sentence_count": sc,
        "avg_units_per_sentence": round(primary_count / sc, 2) if sc else 0,
        "lexical_diversity_ttr_latin": round(len(unique_latin) / wc_latin, 3) if wc_latin else None,
        "est_reading_time_min": round(primary_count / (400.0 if is_non_space_script else 200.0), 2),
    }
    if args.min_words is not None or args.max_words is not None:
        in_range = True
        if args.min_words is not None and primary_count < args.min_words:
            in_range = False
        if args.max_words is not None and primary_count > args.max_words:
            in_range = False
        out["target_range"] = [args.min_words, args.max_words]
        out["within_target_range"] = in_range
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description="Multi-discipline calculator (Medical/PT, Engineering, Language).")
    sub = parser.add_subparsers(dest="cmd", required=True)

    # Medical / PT
    p_k = sub.add_parser("karvonen", help="[Medical/PT] Target HR via Karvonen HRR")
    p_k.add_argument("--age", type=float, default=None)
    p_k.add_argument("--hrmax", type=float, default=None)
    p_k.add_argument("--rhr", type=float, required=True)
    p_k.add_argument("--low", type=float, default=0.6)
    p_k.add_argument("--high", type=float, default=0.8)

    p_r = sub.add_parser("rpp", help="[Medical/PT] Rate Pressure Product")
    p_r.add_argument("--hr", type=float, required=True)
    p_r.add_argument("--sbp", type=float, required=True)

    p_m = sub.add_parser("mets", help="[Medical/PT] Convert VO2 <-> METs")
    grp = p_m.add_mutually_exclusive_group(required=True)
    grp.add_argument("--vo2", type=float)
    grp.add_argument("--mets", type=float)

    p_1 = sub.add_parser("1rm", help="[Medical/PT] Estimate 1RM (Epley & Brzycki)")
    p_1.add_argument("--weight", type=float, required=True)
    p_1.add_argument("--reps", type=int, required=True)

    p_d = sub.add_parser("diag", help="[Medical/PT] 2x2 diagnostic psychometrics")
    p_d.add_argument("--tp", type=int, required=True)
    p_d.add_argument("--fp", type=int, required=True)
    p_d.add_argument("--fn", type=int, required=True)
    p_d.add_argument("--tn", type=int, required=True)
    p_d.add_argument("--pretest", type=float, default=None)

    p_b = sub.add_parser("bmi", help="[Medical/PT] BMI & WHO category")
    p_b.add_argument("--weight-kg", type=float, required=True)
    p_b.add_argument("--height-cm", type=float, required=True)

    # Engineering / STEM
    p_e = sub.add_parser("eval", help="[Engineering] Safe AST math expression evaluator")
    p_e.add_argument("expr", type=str)
    p_e.add_argument("--round", type=int, default=6)

    p_u = sub.add_parser("unit", help="[Engineering] Common unit conversion")
    p_u.add_argument("value", type=float)
    p_u.add_argument("--from", dest="from_unit", required=True)
    p_u.add_argument("--to", dest="to_unit", required=True)

    p_o = sub.add_parser("ohms", help="[Engineering] Ohm's law & power solver (any 2 of V, I, R, P)")
    p_o.add_argument("--v", type=float, default=None)
    p_o.add_argument("--i", type=float, default=None)
    p_o.add_argument("--r", type=float, default=None)
    p_o.add_argument("--p", type=float, default=None)

    p_t = sub.add_parser("torque", help="[Engineering/PT] Torque (F*d*sin theta) & safety factor")
    p_t.add_argument("--force", type=float, required=True)
    p_t.add_argument("--arm", type=float, required=True)
    p_t.add_argument("--angle-deg", type=float, default=90.0)
    p_t.add_argument("--max-torque", type=float, default=None)

    p_s = sub.add_parser("stats", help="[Engineering/Science] Descriptive stats & z-score")
    p_s.add_argument("--values", type=float, nargs="+", required=True)
    p_s.add_argument("--z-of", type=float, default=None)

    # Language
    p_ts = sub.add_parser("text_stats", help="[Language] Multilingual Reading/Writing stats (Latin/CJK/Thai)")
    tg = p_ts.add_mutually_exclusive_group(required=True)
    tg.add_argument("--text", type=str)
    tg.add_argument("--file", type=str)
    p_ts.add_argument("--min-words", type=int, default=None)
    p_ts.add_argument("--max-words", type=int, default=None)

    args = parser.parse_args()
    if args.cmd == "karvonen" and args.hrmax is None and args.age is None:
        parser.error("karvonen requires either --age or --hrmax")

    handlers = {
        "karvonen": cmd_karvonen,
        "rpp": cmd_rpp,
        "mets": cmd_mets,
        "1rm": cmd_1rm,
        "diag": cmd_diag,
        "bmi": cmd_bmi,
        "eval": cmd_eval,
        "unit": cmd_unit,
        "ohms": cmd_ohms,
        "torque": cmd_torque,
        "stats": cmd_stats,
        "text_stats": cmd_text_stats,
    }
    try:
        result = handlers[args.cmd](args)
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
