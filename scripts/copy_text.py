"""Shared copy helpers. Long headlines are always title case."""

from __future__ import annotations

import re

SMALL = frozenset(
    {"a", "an", "the", "and", "but", "or", "for", "nor", "on", "at", "to", "from", "by", "of", "in"}
)


def _cap_token(token: str, *, force: bool) -> str:
    match = re.match(r"^([^\w$]*)(.*?)([^\w]*)$", token, re.S)
    if not match:
        return token
    pre, core, post = match.groups()
    if not core:
        return token
    parts = []
    for piece in core.split("-"):
        if not piece:
            parts.append(piece)
            continue
        lower = piece.lower()
        if piece.startswith("$") or piece[:1].isdigit():
            numbered = re.match(r"^(\$?[\d,]+)([A-Za-z].*)?$", piece)
            if numbered and numbered.group(2):
                parts.append(numbered.group(1) + numbered.group(2).capitalize())
            else:
                parts.append(piece)
            continue
        if piece.isalpha() and piece.isupper() and 2 <= len(piece) <= 4:
            parts.append(piece)
            continue
        if not force and lower in SMALL:
            parts.append(lower)
            continue
        if "'" in piece:
            head, tail = piece.split("'", 1)
            parts.append(head[:1].upper() + head[1:].lower() + "'" + tail.lower())
        else:
            parts.append(piece[:1].upper() + piece[1:].lower())
    return pre + "-".join(parts) + post


def title_case_headline(text: str) -> str:
    words = (text or "").split(" ")
    if not words:
        return text or ""
    last = len(words) - 1
    return " ".join(_cap_token(word, force=(i == 0 or i == last)) for i, word in enumerate(words))


def is_title_case(text: str) -> bool:
    return title_case_headline(text) == (text or "")
