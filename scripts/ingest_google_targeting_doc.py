#!/usr/bin/env python3
"""Parse Mitchell's Google targeting Doc export into targeting-catalog.json."""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "catalogs/google/_targeting-doc-source.txt"
OUT = ROOT / "catalogs/google/targeting-catalog.json"


def slug(s: str) -> str:
    s = s.lower().strip()
    s = re.sub(r"[^\w\s-]", "", s)
    s = re.sub(r"\s+", "_", s)
    return s[:80]


def entry(seg_type: str, category: str, label: str) -> dict:
    type_label = {
        "detailed_demographics": "Detailed demographics",
        "affinity": "Affinity",
        "in_market": "In-market",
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


def expand_parenthetical(item: str) -> list[str]:
    """Expand 'Eyewear (Sunglasses)' -> ['Eyewear', 'Sunglasses'] or keep leaf names."""
    m = re.match(r"^(.+?)\s*\((.+)\)$", item.strip())
    if not m:
        return [item.strip()]
    parent, inner = m.group(1).strip(), m.group(2).strip()
    subs = [s.strip() for s in re.split(r",\s*", inner)]
    return [f"{parent} ({sub})" if "(" not in sub else sub for sub in subs]


def parse_detailed_demo(lines: list[str]) -> list[dict]:
    rows: list[dict] = []
    category = ""
    for line in lines:
        line = line.rstrip()
        if not line.strip():
            continue
        if line.startswith("* ") and not line.startswith(" * "):
            category = line[2:].strip()
            continue
        if line.startswith(" * "):
            label = line[3:].strip()
            rows.append(entry("detailed_demographics", category, label))
    return rows


def parse_segment_items(segment: str) -> list[str]:
    """Parse one comma/period segment that may mix flat items and Group (a, b, c) tails."""
    segment = segment.strip().rstrip(".")
    grouped: list[str] = []
    while segment:
        m = re.search(r"(?:^|,\s*)([^,(]+?)\s*\(([^)]+)\)\s*$", segment)
        if m:
            prefix = segment[: m.start()].strip().rstrip(",").strip()
            name = m.group(1).strip()
            subs = [f"{name} ({sub.strip()})" for sub in split_items(m.group(2))]
            grouped = subs + grouped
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
    type_label = {
        "affinity": "Affinity",
        "in_market": "In-market",
    }[seg_type]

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
    text = RAW.read_text()
    parts = re.split(r"\n(?=\d+\.\s)", text)
    detailed: list[dict] = []
    affinity: list[dict] = []
    in_market: list[dict] = []
    for part in parts:
        part = part.strip()
        if part.startswith("1."):
            detailed = parse_detailed_demo(part.splitlines()[1:])
        elif part.startswith("2."):
            affinity = parse_colon_sections(part.splitlines()[1:], "affinity")
        elif part.startswith("3."):
            in_market = parse_colon_sections(part.splitlines()[1:], "in_market")

    catalog = {
        "status": "filled",
        "source_doc": "https://docs.google.com/document/d/1QNTtUDurc7gW79aMMs_7_5d66zchXARtc23_hVSNvMc/edit",
        "notes": "Allowed pick-list for the targeting specialist. IDs are stable path slugs; replace with numeric Google resource names if you export IDs from Ads Manager later.",
        "detailed_demographics": detailed,
        "affinity": affinity,
        "in_market": in_market,
        "life_events": [],
        "custom_segment_recipes": [],
        "counts": {
            "detailed_demographics": len(detailed),
            "affinity": len(affinity),
            "in_market": len(in_market),
        },
    }
    OUT.write_text(json.dumps(catalog, indent=2) + "\n")
    print(json.dumps(catalog["counts"], indent=2))


if __name__ == "__main__":
    main()
