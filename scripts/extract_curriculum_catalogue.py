#!/usr/bin/env python3
"""Extract a provisional nursing course catalogue from a curriculum transcription.

The extractor inventories headings and table rows only. It does not infer semester,
topic mapping, course equivalence, current scope, or official status.
"""
from __future__ import annotations

import argparse
import json
import re
from collections import OrderedDict
from pathlib import Path

# Course prefixes may contain a department slash (including inconsistent spaces)
# or a hyphen used as a separator before the three-digit course number.
PREFIX = r"([A-Z][A-Z0-9]*(?:\s*/\s*[A-Z][A-Z0-9]*)?)"
INSTITUTION_HEADING = re.compile(
    rf"^\s*(DELSU)\s*[–—-]\s*{PREFIX}\s+(\d{{3}})\s*[:：\-–]\s*(.*?)\s*$"
)
HEADING = re.compile(
    rf"^\s*{PREFIX}\s*[- ]\s*(\d{{3}})\s*[:：\-–]?\s*(.*?)\s*$"
)
STANDARD_HEADING = re.compile(
    rf"^\s*{PREFIX}\s+(\d{{3}})\s*[:：\-–]\s*(.*?)\s*$"
)
CODE_ONLY = re.compile(rf"^\s*{PREFIX}\s+(\d{{3}})\s*[:：]\s*$")
TABLE_ROW = re.compile(
    rf"^\s*\d+\s+{PREFIX}\s+(\d{{3}})\s+(.+?)\s+\d+\s+[A-Z]\s+.*$"
)

def normalize_code(prefix: str, number: str) -> str:
    prefix = re.sub(r"\s*/\s*", "/", prefix.strip())
    return f"{prefix} {number}"

def extract(path: Path) -> dict:
    grouped = OrderedDict()
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    for line_number, line in enumerate(lines, 1):
        institution = None
        match = INSTITUTION_HEADING.match(line)
        if match:
            institution, prefix, number, title = match.groups()
        else:
            match = STANDARD_HEADING.match(line)
            if match:
                prefix, number, title = match.groups()
            else:
                match = HEADING.match(line)
                if match:
                    prefix, number, title = match.groups()
                else:
                    match = CODE_ONLY.match(line)
                    if match:
                        prefix, number, title = match.groups()
                    else:
                        match = TABLE_ROW.match(line)
                        if not match:
                            continue
                        prefix, number, title = match.groups()

        code = normalize_code(prefix, number)
        title = title.strip()
        grouped.setdefault(code, []).append({
            "title": title or None,
            "source_line": line_number,
            "entry_type": "heading" if title else "code_only_heading",
            "institution_qualifier": institution,
            "source_excerpt": line.strip(),
        })

    entries = []
    for code, occurrences in grouped.items():
        variants = list(OrderedDict((item["title"], None) for item in occurrences))
        entries.append({
            "course_code": code,
            "transcribed_titles": occurrences,
            "duplicate_or_conflicting_entries": len(variants) > 1,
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
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Extracted {len(result['entries'])} unique course codes to {args.output}")
    print("Catalogue is provisional; no academic mapping or sequencing is asserted.")

if __name__ == "__main__":
    main()
