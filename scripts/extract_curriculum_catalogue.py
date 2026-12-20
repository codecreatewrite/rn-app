#!/usr/bin/env python3
"""Extract a provisional nursing course catalogue from a curriculum transcription.

This deliberately inventories headings only. It does not infer semester, topic mapping,
course equivalence, current scope, or official status.
"""
from __future__ import annotations
import argparse
import json
import re
from collections import OrderedDict
from pathlib import Path

COURSE_HEADING = re.compile(
    r"^\\s*([A-Z][A-Z0-9/-]{1,12}\\s+\\d{3})\\s*[:\\-]\\s*(.+?)\\s*$"
)

def extract(path: Path) -> dict:
    grouped = OrderedDict()
    for line_number, line in enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
        match = COURSE_HEADING.match(line)
        if not match:
            continue
        code, title = match.group(1).strip(), match.group(2).strip()
        grouped.setdefault(code, []).append({"title": title, "source_line": line_number})
    entries = []
    for code, occurrences in grouped.items():
        entries.append({
            "course_code": code,
            "transcribed_titles": occurrences,
            "duplicate_or_conflicting_entries": len(set(item["title"] for item in occurrences)) > 1,
            "mapping_verified": False,
            "sequence_verified": False,
            "current_400_level_scope_verified": False,
            "content_status": "inventory_only",
        })
    return {
        "catalogue_name": "Provisional nursing curriculum transcription catalogue",
        "source_file": path.name,
        "source_status": "Transcription; not independently verified against the official curriculum",
        "entries": entries,
        "limitations": [
            "OCR/transcription issues and repeated entries may be present.",
            "Course code alone does not establish current semester or current 400-level scope.",
            "Titles, sequence, credits, objectives and outcomes require academic validation.",
            "Do not infer course-to-NMCN equivalence or exam weighting from this catalogue.",
        ],
    }

def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="text transcription of curriculum")
    parser.add_argument("-o", "--output", type=Path, default=Path("provisional_course_catalogue.json"))
    args = parser.parse_args()
    result = extract(args.source)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\\n", encoding="utf-8")
    print(f"Extracted {len(result['entries'])} unique course codes to {args.output}")
    print("Catalogue is provisional; no academic mapping or sequencing is asserted.")

if __name__ == "__main__":
    main()
