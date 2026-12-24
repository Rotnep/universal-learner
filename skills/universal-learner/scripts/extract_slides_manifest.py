#!/usr/bin/env python3
"""Extract a deterministic slide/page inventory manifest, count, or compact summary from PDF, PPTX, DOCX, or MD.

Features:
- --count-only : Print only total slide/page/section count.
- --summary    : Print a token-efficient summary (total count, suggested module ranges,
                 and flagged visual/scanned pages) instead of dumping full JSON to stdout.
- --out FILE   : Save full JSON manifest to disk (can be combined with --summary).
- Recurses into PowerPoint Group Shapes so nested images, tables, and text are counted accurately.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path


def scan_pdf(path: Path, low_text_threshold: int) -> dict:
    from pypdf import PdfReader

    reader = PdfReader(str(path))
    units = []
    flagged = []
    for i, page in enumerate(reader.pages, start=1):
        text = (page.extract_text() or "").strip()
        try:
            num_images = len(page.images)
        except Exception:
            num_images = 0
        first_line = next((ln.strip()[:80] for ln in text.splitlines() if ln.strip()), "")
        needs_vis = num_images > 0 or len(text) < low_text_threshold
        if needs_vis:
            flagged.append(i)
        units.append({
            "index": i,
            "label": f"หน้า {i}",
            "title_preview": first_line,
            "char_count": len(text),
            "image_count": num_images,
            "needs_visual_inspection": needs_vis,
        })
    return {
        "file": str(path),
        "type": "pdf",
        "unit_label": "pages",
        "total_units": len(units),
        "total_pages": len(units),
        "flagged_visual_count": len(flagged),
        "needs_visual_inspection": flagged,
        "units": units,
    }


def _walk_pptx_shapes(shapes, texts: list[str], counts: dict[str, int]) -> None:
    for shape in shapes:
        if shape.shape_type == 6 and hasattr(shape, "shapes"):  # GROUP
            _walk_pptx_shapes(shape.shapes, texts, counts)
            continue
        if shape.has_text_frame:
            t = shape.text_frame.text.strip()
            if t:
                texts.append(t)
        if shape.shape_type == 13:  # PICTURE
            counts["images"] += 1
        if shape.has_table:
            counts["tables"] += 1


def scan_pptx(path: Path, low_text_threshold: int) -> dict:
    from pptx import Presentation

    prs = Presentation(str(path))
    units = []
    flagged = []
    notes_count = 0
    for i, slide in enumerate(prs.slides, start=1):
        texts: list[str] = []
        counts = {"images": 0, "tables": 0}
        _walk_pptx_shapes(slide.shapes, texts, counts)

        notes = ""
        if slide.has_notes_slide and slide.notes_slide.notes_text_frame:
            notes = slide.notes_slide.notes_text_frame.text.strip()
        if notes:
            notes_count += 1
        joined = "\n".join(texts)
        first_line = texts[0].splitlines()[0][:80] if texts else ""
        needs_vis = counts["images"] > 0 or len(joined) < low_text_threshold
        if needs_vis:
            flagged.append(i)
        units.append({
            "index": i,
            "label": f"Slide {i}",
            "title_preview": first_line,
            "char_count": len(joined),
            "image_count": counts["images"],
            "table_count": counts["tables"],
            "has_speaker_notes": bool(notes),
            "notes_char_count": len(notes),
            "needs_visual_inspection": needs_vis,
        })
    return {
        "file": str(path),
        "type": "pptx",
        "unit_label": "slides",
        "total_units": len(units),
        "total_slides": len(units),
        "speaker_notes_slides": notes_count,
        "flagged_visual_count": len(flagged),
        "needs_visual_inspection": flagged,
        "units": units,
    }


def scan_docx(path: Path, low_text_threshold: int) -> dict:
    from docx import Document

    doc = Document(str(path))
    headings = []
    total_chars = 0
    for p in doc.paragraphs:
        t = p.text.strip()
        total_chars += len(t)
        if p.style and p.style.name.lower().startswith("heading"):
            headings.append({"style": p.style.name, "text": t[:100]})
    num_tables = len(doc.tables)
    num_images = len(doc.inline_shapes)
    return {
        "file": str(path),
        "type": "docx",
        "unit_label": "headings",
        "total_units": len(headings) if headings else 1,
        "total_paragraphs": len(doc.paragraphs),
        "total_chars": total_chars,
        "table_count": num_tables,
        "image_count": num_images,
        "headings": headings,
        "needs_visual_inspection": num_images > 0 or total_chars < low_text_threshold,
    }


def scan_markdown(path: Path) -> dict:
    text = path.read_text(encoding="utf-8", errors="replace")
    headings = []
    for line_no, line in enumerate(text.splitlines(), start=1):
        m = re.match(r"^(#{1,6})\s+(.*)$", line.strip())
        if m:
            headings.append({"line": line_no, "level": len(m.group(1)), "text": m.group(2)[:100]})
    return {
        "file": str(path),
        "type": "md",
        "unit_label": "sections",
        "total_units": len(headings) if headings else 1,
        "total_chars": len(text),
        "total_lines": len(text.splitlines()),
        "headings": headings,
        "needs_visual_inspection": False,
    }


def _compress_ranges(nums: list[int]) -> str:
    if not nums:
        return "none"
    nums = sorted(set(nums))
    ranges = []
    start = prev = nums[0]
    for n in nums[1:]:
        if n == prev + 1:
            prev = n
        else:
            ranges.append(f"{start}-{prev}" if start != prev else f"{start}")
            start = prev = n
    ranges.append(f"{start}-{prev}" if start != prev else f"{start}")
    return ", ".join(ranges)


def format_summary(manifest: dict, chunk_size: int) -> str:
    fname = Path(manifest["file"]).name
    ftype = manifest["type"]
    total = manifest["total_units"]
    label = manifest["unit_label"]
    lines = [f"File: {fname} ({ftype}) | Total: {total} {label}"]

    if ftype in {"pdf", "pptx"}:
        flagged = manifest.get("needs_visual_inspection", [])
        lines.append(f"Visual/Scanned Flagged ({len(flagged)}): {_compress_ranges(flagged)}")
        if ftype == "pptx":
            lines.append(f"Speaker Notes: {manifest.get('speaker_notes_slides', 0)} slides")
        units = manifest.get("units", [])
        lines.append(f"Suggested Chunks (size={chunk_size}):")
        for start in range(0, len(units), chunk_size):
            chunk = units[start : start + chunk_size]
            c_start, c_end = chunk[0]["index"], chunk[-1]["index"]
            c_flagged = [u["index"] for u in chunk if u.get("needs_visual_inspection")]
            first_title = next((u["title_preview"] for u in chunk if u.get("title_preview")), "(no title)")
            lines.append(
                f"  - {c_start}–{c_end}: \"{first_title[:45]}\" | visual={_compress_ranges(c_flagged)}"
            )
    else:
        headings = manifest.get("headings", [])
        lines.append(f"Tables: {manifest.get('table_count', 0)} | Images: {manifest.get('image_count', 0)}")
        if headings:
            lines.append("Top Headings:")
            for h in headings[:20]:
                lines.append(f"  - {h.get('text', '')[:60]}")
            if len(headings) > 20:
                lines.append(f"  ... (+{len(headings) - 20} more)")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Extract slide/page count, compact summary, or manifest JSON.")
    parser.add_argument("input_file", type=Path, help="Input .pdf, .pptx, .docx, or .md file")
    parser.add_argument("--out", type=Path, default=None, help="Output JSON manifest path")
    parser.add_argument("--count-only", action="store_true", help="Print only the total slide/page/section count")
    parser.add_argument("--summary", action="store_true", help="Print compact chunked summary instead of full JSON")
    parser.add_argument("--chunk-size", type=int, default=20, help="Units per suggested module chunk in --summary")
    parser.add_argument("--low-text-threshold", type=int, default=80, help="Flag pages/slides below this char count")
    args = parser.parse_args()

    if not args.input_file.exists():
        print(f"ERROR: File not found: {args.input_file}", file=sys.stderr)
        return 1

    ext = args.input_file.suffix.lower()
    if ext == ".pdf":
        manifest = scan_pdf(args.input_file, args.low_text_threshold)
    elif ext == ".pptx":
        manifest = scan_pptx(args.input_file, args.low_text_threshold)
    elif ext == ".docx":
        manifest = scan_docx(args.input_file, args.low_text_threshold)
    elif ext in {".md", ".markdown"}:
        manifest = scan_markdown(args.input_file)
    else:
        print(f"ERROR: Unsupported extension {ext!r}. Use .pdf, .pptx, .docx, or .md.", file=sys.stderr)
        return 1

    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

    if args.count_only:
        print(f"{manifest['total_units']} {manifest['unit_label']}")
        return 0

    if args.summary:
        print(format_summary(manifest, max(1, args.chunk_size)))
        if args.out:
            print(f"Manifest saved: {args.out}")
        return 0

    if args.out:
        print(
            f"OK: {manifest['total_units']} {manifest['unit_label']} found in {args.input_file.name} "
            f"(flagged visual: {manifest.get('flagged_visual_count', 0)}) -> {args.out}"
        )
    else:
        print(json.dumps(manifest, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
