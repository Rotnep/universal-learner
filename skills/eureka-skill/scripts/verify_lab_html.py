#!/usr/bin/env python3
"""Deterministic pre-output validator for Eureka Skill single-file HTML labs."""

import io
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, io.UnsupportedOperation):
        pass


def validate_html(html_path: Path) -> list[str]:
    errors: list[str] = []
    warnings: list[str] = []

    if not html_path.is_file():
        return [f"File not found: {html_path}"]

    text = html_path.read_text(encoding="utf-8")

    # 1. Preview safety: disallow ES module importmaps
    if re.search(r'<script[^>]+type=["\']importmap["\']', text, re.IGNORECASE):
        errors.append("Found <script type='importmap'> which often fails in sandboxed HTML previews.")

    # 2. Clean-room license hygiene: disallow proprietary Geist/Vercel references
    if re.search(r"(?:\b(?:geist-ui|GeistVF|GeistMonoVF)\b|@vercel/geist\b)", text, re.IGNORECASE):
        errors.append("Found proprietary Geist/Vercel asset reference; keep labs 100% clean-room OSS.")

    # 3. Thai font coverage check
    has_thai = bool(re.search(r"[\u0E00-\u0E7F]", text))
    has_thai_font = bool(re.search(r"(IBM[ +]Plex[ +]Sans[ +]Thai|Noto[ +]Sans[ +]Thai|Sarabun|Prompt)", text, re.IGNORECASE))
    if has_thai and not has_thai_font:
        errors.append("Thai characters detected, but no Thai-capable font (e.g. IBM Plex Sans Thai / Noto Sans Thai) is declared.")

    # 4. Interactive controls & state persistence check
    if not re.search(r"<(input|button|select)\b", text, re.IGNORECASE):
        errors.append("No interactive controls (<input>, <button>, <select>) found.")
    if "localStorage" not in text:
        warnings.append("No localStorage persistence detected for learner progress.")

    # 5. HiDPI Canvas check when <canvas> is used
    if "<canvas" in text.lower() and "devicePixelRatio" not in text:
        warnings.append("<canvas> detected without devicePixelRatio scaling; plots may look blurry on HiDPI screens.")

    # 6. Three.js r128 vs r150+ API drift warning
    if "three@0.128.0" in text and re.search(r"\b(outputColorSpace|CapsuleGeometry)\b", text):
        warnings.append("Three.js r128 detected alongside r150+ API (outputColorSpace / CapsuleGeometry).")

    # 7. Inline JS syntax verification via node --check (if node is available)
    js_scripts: list[tuple[str, str]] = []
    for match in re.finditer(r"<script([^>]*)>(.*?)</script>", text, re.DOTALL | re.IGNORECASE):
        attrs, body = match.group(1), match.group(2)
        if re.search(r"\bsrc\s*=", attrs, re.IGNORECASE):
            continue
        type_match = re.search(r'\btype\s*=\s*["\']?([^"\'\s>]+)["\']?', attrs, re.IGNORECASE)
        script_type = type_match.group(1).lower() if type_match else ""
        if script_type not in ("", "text/javascript", "application/javascript", "module"):
            continue
        stripped = body.strip()
        if not stripped:
            continue
        suffix = ".mjs" if script_type == "module" else ".js"
        js_scripts.append((suffix, stripped))

    node_bin = shutil.which("node")
    if js_scripts and node_bin:
        for idx, (suffix, stripped) in enumerate(js_scripts, start=1):
            with tempfile.NamedTemporaryFile("w", suffix=suffix, encoding="utf-8", delete=False) as tmp:
                tmp.write(stripped)
                tmp_path = Path(tmp.name)
            try:
                proc = subprocess.run(
                    [node_bin, "--check", str(tmp_path)],
                    capture_output=True,
                    text=True,
                    check=False,
                )
                if proc.returncode != 0:
                    errors.append(f"Inline <script> #{idx} JS syntax error:\n{proc.stderr.strip()}")
            finally:
                tmp_path.unlink(missing_ok=True)
    elif js_scripts and not node_bin:
        warnings.append("node binary not found; skipped JS syntax check.")

    for w in warnings:
        print(f"[WARN] {w}")

    return errors


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: python3 verify_lab_html.py <path-to-lab.html>", file=sys.stderr)
        return 2

    target = Path(sys.argv[1])
    errors = validate_html(target)
    if errors:
        for e in errors:
            print(f"[FAIL] {e}", file=sys.stderr)
        return 1

    print(f"[PASS] {target.name} passed Eureka Skill pre-output QA.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
