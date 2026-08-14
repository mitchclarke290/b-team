#!/usr/bin/env python3
"""Parse Mitchell's Meta targeting Doc export into targeting-catalog.json."""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "catalogs/meta/_targeting-doc-source.txt"
OUT = ROOT / "catalogs/meta/targeting-catalog.json"

SOURCE_DOC = (
    "https://docs.google.com/document/d/1H87kZMJ3pBbgMx9X7S7peG1qivl6smZCZWW6Gl9kA40/edit"
)


def slug(s: str) -> str:
    s = s.lower().strip()
    s = re.sub(r"[^\w\s-]", "", s)
    s = re.sub(r"\s+", "_", s)
    return s[:80]


def split_items(blob: str) -> list[str]:
    """Split comma-separated items respecting parentheses."""
    items: list[str] = []
    depth = 0
    cur: list[str] = []
    for ch in blob:
        if ch == "(":
            depth += 1
            cur.append(ch)
        elif ch == ")":
            depth -= 1
            cur.append(ch)
        elif ch == "," and depth == 0:
            part = "".join(cur).strip()
            if part:
                items.append(part)
            cur = []
        else:
            cur.append(ch)
    tail = "".join(cur).strip()
    if tail:
        items.append(tail)
    return items


def expand_group(name: str, inner: str) -> list[str]:
    """Expand Group (a, b, c); keep descriptive parentheticals intact."""
    inner = inner.strip()
    if "available by specific countries" in inner.lower():
        return [f"{name} ({inner})"]
    return [f"{name} ({sub.strip()})" for sub in split_items(inner)]


def entry(seg_type: str, category: str, label: str) -> dict:
    type_label = {
        "demographics": "Demographics",
        "interests": "Interests",
        "behaviors": "Behaviors",
    }[seg_type]
    cat = category.strip()
    name = label.strip().rstrip(".")
    display = f"{type_label} / {cat} / {name}"
    eid = f"{seg_type}/{slug(cat)}/{slug(name)}"
    return {
        "id": eid,
        "name": display,
        "type": seg_type,
        "category": cat,
        "label": name,
    }


def parse_segment_items(segment: str) -> list[str]:
    """Parse one comma/period segment that may mix flat items and Group (a, b, c) tails."""
    segment = segment.strip().rstrip(".")
    grouped: list[str] = []
    while segment:
        m = re.search(r"(?:^|,\s*)([^,(]+?)\s*\(([^)]+)\)\s*$", segment)
        if m:
            prefix = segment[: m.start()].strip().rstrip(",").strip()
            name = m.group(1).strip()
            grouped = expand_group(name, m.group(2)) + grouped
            segment = prefix
            if not segment:
                break
            continue
        flat: list[str] = []
        for part in split_items(segment):
            part = part.strip()
            if not part:
                continue
            if "(" in part and ")" in part:
                flat.extend(parse_segment_items(part))
            else:
                flat.append(part)
        return flat + grouped
    return grouped


def parse_colon_sections(lines: list[str], seg_type: str) -> list[dict]:
    rows: list[dict] = []
    for line in lines:
        line = line.strip()
        if not line.startswith("* "):
            continue
        body = line[2:].strip().rstrip(".")
        if ":" not in body:
            continue
        category, rest = body.split(":", 1)
        category = category.strip()

        segments = re.split(r"\.\s+(?=[A-Z])", rest.strip())
        for segment in segments:
            for label in parse_segment_items(segment):
                rows.append(entry(seg_type, category, label))
    return rows


def main() -> None:
    text = RAW.read_text(encoding="utf-8-sig")
    parts = re.split(r"\n(?=\d+\.\s)", text)
    demographics: list[dict] = []
    interests: list[dict] = []
    behaviors: list[dict] = []
    for part in parts:
        part = part.strip()
        if part.startswith("1."):
            demographics = parse_colon_sections(part.splitlines()[1:], "demographics")
        elif part.startswith("2."):
            interests = parse_colon_sections(part.splitlines()[1:], "interests")
        elif part.startswith("3."):
            behaviors = parse_colon_sections(part.splitlines()[1:], "behaviors")

    catalog = {
        "status": "filled",
        "source_doc": SOURCE_DOC,
        "notes": (
            "Allowed pick-list for the targeting specialist. IDs are stable path slugs; "
            "replace with numeric Meta interest/behavior IDs from Ads Manager or the "
            "Targeting Search API when you have them."
        ),
        "demographics": demographics,
        "interests": interests,
        "behaviors": behaviors,
        "life_events": [],
        "counts": {
            "demographics": len(demographics),
            "interests": len(interests),
            "behaviors": len(behaviors),
        },
    }
    OUT.write_text(json.dumps(catalog, indent=2) + "\n")
    print(json.dumps(catalog["counts"], indent=2))


if __name__ == "__main__":
    main()
