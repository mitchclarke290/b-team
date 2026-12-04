#!/usr/bin/env python3
"""Fill a live Campaign Brief Google Doc from briefs/<slug>/brief.json via gog.

Safety:
  Default is dry-run (prints the plan, writes nothing).
  --confirm is required to mutate the Doc.
  Never fills the Campaign Brief cover tab, Launch Checklist, Ad Previews, or Live Ad Screenshots.
  Refuses the blank template Doc unless --allow-template is set.

Usage:
  python3 scripts/fill_campaign_brief_doc.py simply-solar
  python3 scripts/fill_campaign_brief_doc.py simply-solar --dry-run
  python3 scripts/fill_campaign_brief_doc.py simply-solar --confirm

Quota: short retries, then wait 3 minutes and retry. Resume command always includes the slug.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shlex
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from copy_text import title_case_headline

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE_DOC_ID = "1IxPmVt1OoRmy2Q3s4Ma1qlwVMYoRrUWLJ10OD-glswQ"
NEVER_FILL_TABS = frozenset({"Campaign Brief", "Launch Checklist", "Ad Previews", "Live Ad Screenshots"})
# Root tabs that must stay at the end. New tabs are inserted before this pair.
END_ROOT_TABS = ("Launch Checklist", "Live Ad Screenshots")
DOC_ID_RE = re.compile(r"/document/d/([a-zA-Z0-9_-]+)")
COPY_ONLY_PREFIXES = (
    "MAds |",
    "GAds |",
    "TAds |",
    "LAds |",
    "RAds |",
    "Search |",
    "PMax |",
    "DGen |",
    "YouTube |",
    "MAds —",
    "Search —",
    "PMax —",
    "DGen —",
    "YouTube —",
)
COPY_ONLY_TABS = frozenset({"A/B Schedule"})


def is_copy_only_op(op: "Op") -> bool:
    if op.tab in COPY_ONLY_TABS:
        return True
    return any(op.tab.startswith(prefix) for prefix in COPY_ONLY_PREFIXES)


def load_json(path: Path):
    return json.loads(path.read_text())


def gog_cmd(args: list[str], account: str) -> list[str]:
    cmd = ["gog", *args]
    if account:
        cmd.extend(["-a", account])
    return cmd


def run_gog(args: list[str], account: str, *, check: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(
        gog_cmd(args, account),
        check=check,
        capture_output=True,
        text=True,
    )


def bullets(items) -> str:
    if items is None or items == "":
        return ""
    if isinstance(items, str):
        items = [items]
    elif not isinstance(items, (list, tuple)):
        items = [items]
    lines = []
    for item in items:
        if item is None or item == "":
            continue
        if isinstance(item, dict):
            text = item.get("label") or item.get("name") or item.get("text") or item.get("url") or ""
            if item.get("min") is not None and item.get("max") is not None and not item.get("label"):
                text = f"{item['min']}–{item['max']}"
        else:
            text = str(item)
        if text:
            lines.append(f"- {text}")
    return "\n".join(lines) if lines else ""


def fmt_kw(kw: dict) -> str:
    text = kw.get("text", "")
    match = kw.get("match")
    if match == "EXACT":
        return f"[{text}]"
    if match == "PHRASE":
        return f'"{text}"'
    return text


def copy_lines(items, *, title_case: bool = False) -> str:
    rows = []
    for item in items or []:
        text = item if isinstance(item, str) else item.get("text", "")
        if title_case:
            text = title_case_headline(text)
        rows.append({"text": text})
    return bullets(rows)


def pmax_themes_for_pool(pool: dict, tab: str, groups: list) -> list:
    """Match search.json pmax_asset_groups to a copy unit. Prefer tab/name/topic — not audience alone."""
    pool_tab = pool.get("live_doc_tab") or tab
    pool_name = pool.get("name")
    pool_topic = pool.get("topic") or pool.get("theme")
    for g in groups or []:
        if g.get("live_doc_tab") in {pool_tab, tab}:
            return g.get("search_themes") or []
    for g in groups or []:
        if pool_name and g.get("name") == pool_name:
            return g.get("search_themes") or []
    for g in groups or []:
        if pool_topic and (g.get("topic") == pool_topic or g.get("theme") == pool_topic):
            return g.get("search_themes") or []
    return []


def pmax_negatives_for_pool(pool: dict, tab: str, groups: list, search: dict) -> list:
    """Campaign-level PMax negatives. Prefer the matching asset group, then flight list, then universal."""
    pool_tab = pool.get("live_doc_tab") or tab
    pool_name = pool.get("name")
    pool_topic = pool.get("topic") or pool.get("theme")
    for g in groups or []:
        if g.get("live_doc_tab") in {pool_tab, tab} and g.get("negative_keywords"):
            return g.get("negative_keywords") or []
    for g in groups or []:
        if pool_name and g.get("name") == pool_name and g.get("negative_keywords"):
            return g.get("negative_keywords") or []
    for g in groups or []:
        if pool_topic and (g.get("topic") == pool_topic or g.get("theme") == pool_topic) and g.get("negative_keywords"):
            return g.get("negative_keywords") or []
    return (
        search.get("pmax_negative_keywords")
        or (search.get("universal") or {}).get("negative_keywords")
        or []
    )



def yes_no(value: bool) -> str:
    return "yes" if value else "no"


def platforms_md(cover: dict) -> str:
    p = cover.get("platforms") or {}
    lines = []
    if p.get("meta"):
        lines.append("- Meta")
    g = p.get("google_ads") or {}
    if g.get("enabled") or any(g.get(k) for k in ("search", "pmax", "dgen", "youtube")):
        lines.append("- Google Ads")
        if g.get("search"):
            lines.append("  - Search")
        if g.get("pmax"):
            lines.append("  - PMax")
        if g.get("dgen"):
            lines.append("  - DGen")
        if g.get("youtube"):
            lines.append("  - YouTube")
    for key, label in (("linkedin", "LinkedIn"), ("tiktok", "TikTok"), ("reddit", "Reddit"), ("pinterest", "Pinterest"), ("lsa", "LSA")):
        if p.get(key):
            lines.append(f"- {label}")
    if p.get("other"):
        lines.append(f"- Other: {p['other']}")
    return "\n".join(lines)


def enum_other(value: str, other: str = "") -> str:
    labels = {"yes": "Yes", "no": "No", "other": "Other"}
    out = labels.get(value, value or "")
    if value == "other" and other:
        out = f"Other — {other}"
    elif value == "no" and other:
        out = f"No — {other}"
    return out


def lead_follow_up_md(lf: dict) -> str:
    lf = lf or {}
    return "\n".join(
        [
            f"- Retargeting Ad: {yes_no(bool(lf.get('retargeting_ad')))}",
            f"- Email Automation: {yes_no(bool(lf.get('email_automation')))}",
            f"- SMS Automation: {yes_no(bool(lf.get('sms_automation')))}",
        ]
    )


def flight_md(flight: dict) -> str:
    flight = flight or {}
    parts = [p for p in (flight.get("start"), flight.get("end")) if p]
    note = flight.get("note") or ""
    if parts and note:
        return f"{' / '.join(parts)}\n{note}"
    if parts:
        return " / ".join(parts)
    return note


def audience_field(audiences: list, field: str) -> str:
    chunks = []
    for aud in audiences or []:
        name = aud.get("name")
        values = aud.get(field) or []
        body = bullets(values)
        if name and len(audiences) > 1:
            chunks.append(f"**{name}**\n{body}" if body else f"**{name}**")
        elif body:
            chunks.append(body)
    return "\n\n".join(c for c in chunks if c)


def platform_audiences(block: dict) -> list:
    if not block or block.get("status") == "skipped":
        return []
    if block.get("audiences"):
        return block["audiences"]
    return [block] if block.get("interests_behaviors") or block.get("age_range") else []


def skip_if_needed(block: dict, label: str) -> str | None:
    if not block or block.get("status") == "skipped":
        return f"Skipped — {label} is not on this flight."
    return None


def find_named_audience(block: dict, name: str) -> dict:
    for aud in platform_audiences(block or {}):
        if aud.get("name") == name:
            return aud
    return {}


def audience_age(aud: dict) -> str | list:
    if not aud:
        return []
    if aud.get("age_range"):
        return aud["age_range"]
    lo, hi = aud.get("age_min"), aud.get("age_max")
    if lo is not None and hi is not None:
        return f"{lo}–{hi}"
    if lo is not None:
        return f"{lo}+"
    if hi is not None:
        return f"Up to {hi}"
    return []


def audience_field_value(aud: dict, key: str):
    if not aud:
        return []
    if key == "age_range":
        return audience_age(aud)
    if key == "interests_behaviors":
        items = list(aud.get("interests_behaviors") or [])
        for company in aud.get("company_targeting") or []:
            label = company.get("label") if isinstance(company, dict) else str(company)
            if label:
                items.append({"label": f"Company: {label}"})
        for title in aud.get("job_titles") or aud.get("job_attributes") or []:
            label = title.get("label") if isinstance(title, dict) else str(title)
            if label:
                items.append({"label": f"Job title: {label}"})
        return items
    if key == "job_attributes":
        return aud.get("job_attributes") or aud.get("job_titles") or []
    val = aud.get(key)
    if val is None or val == "":
        return []
    return val


GOOGLE_ONLY_SEED_FIELDS = {"search_history_seed", "browsing_history_seed"}
PLATFORM_TARGETING_TABS = (
    ("google", "Targeting — Google"),
    ("meta", "Targeting — Meta"),
    ("linkedin", "Targeting — LinkedIn"),
    ("tiktok", "Targeting — TikTok"),
)


def google_ads_wanted(gads_on) -> bool:
    if not gads_on:
        return False
    if isinstance(gads_on, dict):
        return bool(gads_on.get("enabled")) or any(
            gads_on.get(k) for k in ("search", "pmax", "dgen", "youtube")
        )
    return bool(gads_on)


def merge_profile_blocks(targeting: dict, name: str, blocks: tuple[str, ...], *, allow_seeds: bool) -> dict:
    """One audience dict from named blocks. Lists combine; scalars last non-empty wins."""
    merged: dict = {"name": name}
    list_keys = {"interests_behaviors", "search_history_seed", "browsing_history_seed", "job_attributes"}
    for key in (
        "age_range",
        "gender",
        "income",
        "geo_targets",
        "interests_behaviors",
        "custom_audiences",
        "search_history_seed",
        "browsing_history_seed",
        "exclusions",
        "job_attributes",
    ):
        if key in GOOGLE_ONLY_SEED_FIELDS and not allow_seeds:
            merged[key] = []
            continue
        values: list | str = []
        for block_name in blocks:
            found = find_named_audience(targeting.get(block_name) or {}, name)
            val = audience_field_value(found, key)
            if not val:
                continue
            if key in list_keys:
                if not isinstance(values, list) or values == []:
                    values = []
                incoming = val if isinstance(val, list) else [val]
                for item in incoming:
                    if item not in values:
                        values.append(item)
            else:
                values = val
        merged[key] = values
    return merged


def merge_profile(targeting: dict, name: str) -> dict:
    """Legacy mixed profile (Google seeds included). Prefer profile_for_platform."""
    return merge_profile_blocks(targeting, name, ("shared", "google", "meta", "linkedin"), allow_seeds=True)


def profile_for_platform(targeting: dict, name: str, platform: str) -> dict:
    return merge_profile_blocks(
        targeting,
        name,
        (platform,),
        allow_seeds=(platform == "google"),
    )


def platform_targeting_fields(platform: str) -> list[tuple[str, str]]:
    if platform == "google":
        return PROFILE_TARGETING_FIELDS[:]
    if platform == "linkedin":
        return CLIENT_TARGETING_FIELDS[:] + [("job_attributes", "Job Attributes")]
    return CLIENT_TARGETING_FIELDS[:]


def client_description_profile(targeting: dict) -> dict:
    table = targeting.get("client_description_table")
    if isinstance(table, dict) and table:
        return table
    return client_desire_audience(targeting)


def append_targeting_profile_cells(ops: list, tab: str, targeting: dict, packages: list[str], platform: str | None) -> None:
    fields = platform_targeting_fields(platform or "google") if platform else CLIENT_DESCRIPTION_FIELDS
    if platform:
        for pi, name in enumerate(packages, start=1):
            profile = profile_for_platform(targeting, name, platform)
            for ri, (field, _label) in enumerate(fields, start=2):
                ops.append(
                    Op(
                        "cell",
                        tab,
                        f"{name} {field}",
                        audience_field([profile], field),
                        table=pi,
                        row=ri,
                        col=2,
                    )
                )
        return
    profile = client_description_profile(targeting)
    for i, (field, _label) in enumerate(CLIENT_DESCRIPTION_FIELDS, start=2):
        ops.append(
            Op(
                "cell",
                tab,
                f"client description {field}",
                audience_field([profile], field),
                table=1,
                row=i,
                col=2,
            )
        )


def client_desire_audience(targeting: dict) -> dict:
    """Initial targeting table: one ICP reading, not stacked per-profile cells."""
    packages = targeting.get("audience_packages") or []
    primary = (packages[0] or {}).get("name") if packages else ""
    if primary:
        return merge_profile(targeting, primary)
    shared = platform_audiences(targeting.get("shared") or {})
    return shared[0] if shared else {}


def money(n) -> str:
    if n is None or n == "":
        return ""
    try:
        return f"${float(n):g}" if float(n) == int(float(n)) else f"${float(n):.2f}"
    except (TypeError, ValueError):
        return str(n)


def num(n) -> str:
    if n is None or n == "":
        return ""
    return str(n)


def sitelinks_md(sitelinks: list) -> str:
    """Title as a plain paragraph (not a bullet, not markdown bold — gog turns **x** into a list item)."""
    blocks = []
    for s in sitelinks or []:
        title = (s.get("link_text") or "").strip()
        blocks.append(
            "\n".join(
                [
                    title,
                    "",
                    f"- {s.get('description1', '')}",
                    f"- {s.get('description2', '')}",
                    f"- {s.get('url', '')}",
                ]
            )
        )
    return "\n\n".join(blocks)


def snippets_md(snippets: list) -> str:
    """Header as a plain paragraph, values as bullets under it."""
    blocks = []
    for sn in snippets or []:
        header = (sn.get("header") or "").strip()
        vals = bullets(sn.get("values") or [])
        blocks.append(f"{header}\n\n{vals}" if vals else header)
    return "\n\n".join(blocks)


COPY_PARENT_TAB = "Ad Copy"
# Copy tables sit in the text frame (US Letter / 1" margins ≈ 468pt). The old 611pt
# overflow pushed them past the right margin. Keep Simply Solar column *ratios*,
# scaled to page content width so the table is centered on the page.
HEADER_BG = "#000000"
HEADER_TEXT = "#FFFFFF"
PAGE_CONTENT_WIDTH = 468.0
LABEL_COL_WIDTH = 140.0


def scale_widths(parts: list[float], total: float = PAGE_CONTENT_WIDTH) -> list[float]:
    s = sum(parts) or 1.0
    scaled = [round(total * w / s, 2) for w in parts]
    scaled[-1] = round(total - sum(scaled[:-1]), 2)
    return scaled


FULL_TABLE_WIDTH = PAGE_CONTENT_WIDTH
MADS_TABLES = [
    {"values": [["Landing Page"], [""]], "widths": [FULL_TABLE_WIDTH]},
    {"values": [["Primary texts", "Headlines", "Descriptions"], ["", "", ""]], "widths": scale_widths([334.5, 136.5, 140.2])},
]
SEARCH_TABLES = [
    {"values": [["Landing Page"], [""]], "widths": [FULL_TABLE_WIDTH]},
    {"values": [["Short Headlines", "Descriptions"], ["", ""]], "widths": scale_widths([195.75, 415.5])},
    {"values": [["Keywords"], [""]], "widths": [FULL_TABLE_WIDTH]},
    {"values": [["Negative Keywords"], [""]], "widths": [FULL_TABLE_WIDTH]},
]
DGEN_TABLES = [
    {"values": [["Landing Page"], [""]], "widths": [FULL_TABLE_WIDTH]},
    {"values": [["Short Headlines", "Long Headlines", "Descriptions"], ["", "", ""]], "widths": scale_widths([191.25, 214.5, 205.5])},
]
PMAX_TABLES = DGEN_TABLES + [
    {"values": [["Search Themes"], [""]], "widths": [FULL_TABLE_WIDTH]},
    {"values": [["Negative Keywords"], [""]], "widths": [FULL_TABLE_WIDTH]},
]
UNIV_TABLES = [
    {"values": [["Keywords"], [""]], "widths": [FULL_TABLE_WIDTH]},
    {"values": [["Negative Keywords"], [""]], "widths": [FULL_TABLE_WIDTH]},
]
ASSETS_TABLES = [
    {"values": [["Type", "Details"], ["Callouts", ""], ["Structured snippets", ""], ["Sitelinks", ""]], "widths": scale_widths([90, 378])},
]
AB_TABLES = [
    {"values": [["", "Title", "Description"], ["Week 0", "", ""], ["Week 2", "", ""], ["Week 4", "", ""]], "widths": scale_widths([80, 140, 248])},
]
FIXED_LANDING_TABLES = [
    {"values": [["Landing Page"], [""]], "widths": [FULL_TABLE_WIDTH]},
]
TADS_COPY_WIDTHS = scale_widths([234, 234])


def creative_name_only(variant: dict) -> str:
    """Creative Image column: filename only, hyperlinked when a URL exists."""
    name = (variant.get("creative_name") or "").strip()
    if not name:
        raw = str(variant.get("creative_image") or variant.get("creative") or "").strip()
        name = raw.split()[0] if raw else ""
        name = name.rstrip(":—,-")
    url = (variant.get("creative_url") or variant.get("creative_link") or "").strip()
    if name and url:
        return f"[{name}]({url})"
    return name


def tads_tab_title(variant: dict, fallback_audience: str = "Audience") -> str:
    existing = str(variant.get("unit_heading") or "")
    audience = variant.get("audience") or fallback_audience
    return copy_child_tab_title(
        abbr="TAds",
        campaign=str(variant.get("campaign_type") or "Video"),
        audience=str(audience),
        topic=str(variant.get("topic") or ""),
        existing=existing,
    )


def group_tads_variants(variants: list, default_platform: str = "") -> dict[str, list]:
    groups: dict[str, list] = {}
    default_platform = (default_platform or "").lower()
    for variant in variants or []:
        heading = str(variant.get("unit_heading") or "")
        platform = str(variant.get("platform") or default_platform).lower()
        if heading.startswith("TAds") or platform == "tiktok":
            groups.setdefault(tads_tab_title(variant), []).append(variant)
    return groups


def append_tads_copy_ops(ops: list, fixed: dict) -> None:
    """TikTok copy lives on TAds | Video | {audience} [| topic] child tabs."""
    variants = fixed.get("variants") or []
    groups = group_tads_variants(variants, fixed.get("platform") or "")
    landing = fixed.get("landing_page") or ""
    for tab, rows in groups.items():
        table = {
            "values": [["Creative Image:", "Ad Copy:"]] + [["", ""] for _ in rows],
            "widths": TADS_COPY_WIDTHS,
        }
        ops.append(Op("ensure_tab", tab, "use TAds copy tab", tab, parent=COPY_PARENT_TAB))
        ops.append(
            Op(
                "ensure_tables",
                tab,
                "rebuild TAds copy tables",
                "2 tables",
                tables=FIXED_LANDING_TABLES + [table],
                rebuild=True,
            )
        )
        ops.append(Op("cell", tab, "landing_page", landing, table=1, row=2, col=1))
        ops.append(Op("style_header", tab, "landing header", "", table=1, cols=1, widths=[FULL_TABLE_WIDTH]))
        ops.append(
            Op(
                "style_header",
                tab,
                "variants header",
                "",
                table=2,
                cols=2,
                widths=TADS_COPY_WIDTHS,
            )
        )
        for i, variant in enumerate(rows, start=2):
            creative = creative_name_only(variant)
            ad_copy = variant.get("ad_copy") or variant.get("text") or ""
            ops.append(Op("cell", tab, f"variant {i - 1} creative", creative, table=2, row=i, col=1))
            ops.append(Op("cell", tab, f"variant {i - 1} text", ad_copy, table=2, row=i, col=2))


def append_lads_copy_ops(ops: list, fixed: dict, variants: list) -> None:
    """LinkedIn copy lives on LAds child tabs. Headline | Intro is the starting table, not a Fixed Ad Copy tab."""
    groups: dict[str, list] = {}
    for variant in variants or []:
        tab = copy_child_tab_title(
            abbr="LAds",
            campaign=str(variant.get("campaign_type") or "Single Image"),
            audience=str(variant.get("audience") or "Audience"),
            topic=str(variant.get("topic") or ""),
            existing=str(variant.get("unit_heading") or ""),
        )
        groups.setdefault(tab, []).append(variant)
    landing = fixed.get("landing_page") or ""
    for tab, rows in groups.items():
        table = {
            "values": [["Headline", "Intro"]] + [["", ""] for _ in rows],
            "widths": scale_widths([160, 308]),
        }
        ops.append(Op("ensure_tab", tab, "use LAds copy tab", tab, parent=COPY_PARENT_TAB))
        ops.append(
            Op(
                "ensure_tables",
                tab,
                "rebuild LAds copy tables",
                "2 tables",
                tables=FIXED_LANDING_TABLES + [table],
                rebuild=True,
            )
        )
        ops.append(Op("cell", tab, "landing_page", landing or rows[0].get("landing_page") or "", table=1, row=2, col=1))
        ops.append(Op("style_header", tab, "landing header", "", table=1, cols=1, widths=[FULL_TABLE_WIDTH]))
        ops.append(Op("style_header", tab, "variants header", "", table=2, cols=2, widths=scale_widths([160, 308])))
        for i, variant in enumerate(rows, start=2):
            ops.append(Op("cell", tab, f"variant {i - 1} headline", variant.get("headline") or "", table=2, row=i, col=1))
            ops.append(
                Op(
                    "cell",
                    tab,
                    f"variant {i - 1} text",
                    variant.get("text") or variant.get("ad_copy") or "",
                    table=2,
                    row=i,
                    col=2,
                )
            )


BUDGET_TABLES = [
    {
        "values": [["Budget Tiers", "Suggested Ad Spend", "Estimated CPC", "Estimated Clicks", "Estimated Conversions"], ["Good", "", "", "", ""], ["Better", "", "", "", ""], ["Best", "", "", "", ""]],
        "widths": scale_widths([90, 95, 90, 95, 98]),
    },
]
CLIENT_DESCRIPTION_FIELDS = [
    ("age_range", "Age Range"),
    ("gender", "Gender"),
    ("income", "Income"),
    ("geo_targets", "Geo-Targets"),
    ("interests_behaviors", "Interests & Behaviors"),
    ("exclusions", "Exclusions"),
    ("notes", "Notes"),
]
CLIENT_TARGETING_FIELDS = [
    ("age_range", "Age Range"),
    ("gender", "Gender"),
    ("income", "Income"),
    ("geo_targets", "Geo-Targets"),
    ("interests_behaviors", "Interests & Behaviors"),
    ("custom_audiences", "Custom Audiences"),
    ("exclusions", "Exclusions"),
]
PROFILE_TARGETING_FIELDS = CLIENT_TARGETING_FIELDS[:] + [
    ("search_history_seed", "Search History Seed"),
    ("browsing_history_seed", "Browsing History Seed"),
]


def strip_unit_label(name: str) -> str:
    return re.sub(r"^(Ad set|Ad group):\s*", "", (name or "").strip(), flags=re.I)


def after_pipe(name: str) -> str:
    if "|" in (name or ""):
        return name.split("|", 1)[1].strip()
    return (name or "").strip()


def copy_child_tab_title(*, abbr: str, campaign: str = "", audience: str = "", topic: str = "", existing: str = "") -> str:
    """Platform | Campaign type | Audience | Topic — omit unused segments; keep existing live names."""
    text = strip_unit_label(str(existing or "").strip())
    if text:
        return text
    parts = [p for p in (abbr, campaign, audience, topic) if p]
    return " | ".join(parts)


def mads_tab_title(aset: dict) -> str:
    existing = aset.get("unit_heading") or aset.get("live_doc_tab") or ""
    audience = strip_unit_label(str(aset.get("name") or aset.get("audience") or "Audience"))
    campaign = aset.get("campaign_type") or "Leads"
    topic = aset.get("topic") or ""
    return copy_child_tab_title(abbr="MAds", campaign=campaign, audience=audience, topic=topic, existing=existing)


def search_tab_title(group) -> str:
    if isinstance(group, dict):
        existing = group.get("live_doc_tab") or group.get("unit_heading") or ""
        name = group.get("name") or group.get("theme") or ""
        audience = strip_unit_label(str(group.get("audience") or ""))
        topic = strip_unit_label(str(group.get("theme") or group.get("topic") or name))
        if existing:
            return copy_child_tab_title(abbr="GAds", existing=existing)
        if str(name).startswith("GAds |") or str(name).startswith("Search —") or str(name).startswith("Search -"):
            return strip_unit_label(str(name))
        if audience and topic and audience.lower() != topic.lower():
            return copy_child_tab_title(abbr="GAds", campaign="Search", audience=audience, topic=topic)
        return copy_child_tab_title(abbr="GAds", campaign="Search", audience=topic or audience or "Search")
    if isinstance(group, str):
        name = group
    else:
        name = str(group or "")
    theme = after_pipe(name) or strip_unit_label(name) or "Search"
    if theme.startswith("GAds |") or theme.startswith("Search —") or theme.startswith("Search -"):
        return strip_unit_label(theme)
    return copy_child_tab_title(abbr="GAds", campaign="Search", audience=theme)


def dgen_tab_title(pool: dict) -> str:
    existing = pool.get("unit_heading") or pool.get("live_doc_tab") or ""
    name = pool.get("name") or pool.get("ad_group") or pool.get("audience") or "Audience"
    return copy_child_tab_title(abbr="GAds", campaign="DGen", audience=strip_unit_label(str(name)), topic=pool.get("topic") or "", existing=existing)


def pmax_tab_title(pool: dict) -> str:
    existing = pool.get("unit_heading") or pool.get("live_doc_tab") or ""
    name = pool.get("name") or pool.get("audience") or "Audience"
    return copy_child_tab_title(abbr="GAds", campaign="PMax", audience=strip_unit_label(str(name)), topic=pool.get("topic") or "", existing=existing)


def youtube_tab_title(pool: dict) -> str:
    existing = pool.get("unit_heading") or pool.get("live_doc_tab") or ""
    name = pool.get("name") or pool.get("audience") or "Audience"
    return copy_child_tab_title(abbr="GAds", campaign="YouTube", audience=strip_unit_label(str(name)), topic=pool.get("topic") or "", existing=existing)


def nested_copy_units(pool: dict) -> list:
    if not isinstance(pool, dict):
        return []
    for key in ("asset_groups", "ad_groups"):
        units = pool.get(key)
        if isinstance(units, list) and units:
            return units
    if pool.get("status") == "skipped":
        return []
    if pool.get("headlines") or pool.get("long_headlines") or pool.get("short_headlines"):
        return [pool]
    return []


def match_search_copy(group: dict, search_pool: dict) -> dict:
    copies = (search_pool or {}).get("ad_groups") or []
    name = group.get("name") or ""
    theme = group.get("theme") or after_pipe(name)
    tab = search_tab_title(group)
    for cg in copies:
        if isinstance(cg, str):
            if cg == name or after_pipe(cg) == theme or search_tab_title(cg) == tab:
                return {"name": cg}
            continue
        if isinstance(cg, dict):
            if cg.get("name") == name or cg.get("theme") == theme or after_pipe(cg.get("name") or "") == theme:
                return cg
            if search_tab_title(cg) == tab:
                return cg
    return {}


def group_key(group) -> str:
    if isinstance(group, str):
        return group.strip().lower()
    if not isinstance(group, dict):
        return str(group or "").strip().lower()
    tab = search_tab_title(group).lower()
    name = group.get("name") or ""
    theme = group.get("theme") or after_pipe(name) or strip_unit_label(name)
    return (tab or theme or name or "").strip().lower()


def merge_search_group(base: dict, copy_group) -> dict:
    """Keep keywords/negatives from the researched Search group, copy from copy.json."""
    merged = dict(base or {})
    if isinstance(copy_group, dict):
        merged.update(copy_group)
    elif isinstance(copy_group, str):
        merged.setdefault("name", copy_group)
    for key in ("keywords", "negative_keywords"):
        if key in (base or {}) and key not in (copy_group if isinstance(copy_group, dict) else {}):
            merged[key] = base[key]
    return merged


def active_search_groups(search: dict, search_pool: dict) -> tuple[list[dict], list[dict]]:
    """Return Search groups to write plus researched groups removed from copy.

    When copy.json carries an explicit ad_groups list, that list is the source of
    truth for copy-tab creation. This lets a copy-only rewrite intentionally drop
    an old ad group (e.g. Boo at the Boardwalk) without rebuilding it from the
    keyword artifact. Keywords/negatives are preserved by matching back to the
    researched Search group when present.
    """
    base_groups = (search or {}).get("ad_groups") or ([search["ad_group"]] if (search or {}).get("ad_group") else [])
    if not base_groups and (search or {}).get("campaigns"):
        for c in (search or {}).get("campaigns") or []:
            if c.get("ad_groups"):
                base_groups = c.get("ad_groups")
                break
    copy_groups = (search_pool or {}).get("ad_groups") or []
    if not copy_groups:
        return base_groups, []

    by_key = {group_key(g): g for g in base_groups}
    by_tab = {search_tab_title(g): g for g in base_groups}
    by_name = {g.get("name"): g for g in base_groups if isinstance(g, dict) and g.get("name")}
    active: list[dict] = []
    active_tabs: set[str] = set()
    for cg in copy_groups:
        base = by_key.get(group_key(cg)) or by_tab.get(search_tab_title(cg)) or {}
        if not base and isinstance(cg, dict):
            base = by_name.get(cg.get("name") or "") or {}
        merged = merge_search_group(base, cg)
        active.append(merged)
        active_tabs.add(search_tab_title(merged))
    removed = [g for g in base_groups if search_tab_title(g) not in active_tabs]
    return active, removed


def kw_lines(items, *, keywords: bool) -> str:
    if keywords:
        return bullets([{"text": fmt_kw(k)} for k in (items or [])])
    return bullets([{"text": k.get("text", k) if isinstance(k, dict) else k} for k in (items or [])])


def append_ensure(ops: list, tab: str, tables: list, rebuild: bool = True) -> None:
    ops.append(Op("ensure_tab", tab, "create tab", tab, parent=COPY_PARENT_TAB))
    ops.append(Op("ensure_tables", tab, "create tables", f"{len(tables)} tables", tables=tables, rebuild=rebuild))


class Op:
    def __init__(self, kind: str, tab: str, label: str, content: str, **kwargs):
        self.kind = kind
        self.tab = tab
        self.label = label
        self.content = content or ""
        self.kwargs = kwargs
        self.skip_reason: str | None = None
        self.adjusted: tuple | None = None

    def preview(self, n: int = 90) -> str:
        flat = self.content.replace("\n", " / ")
        return flat[:n] + ("…" if len(flat) > n else "")


def build_ops(brief: dict, fill_map: dict, *, skip_budget: bool = False) -> list[Op]:
    cover = brief.get("cover") or {}
    targeting = brief.get("targeting") or {}
    copy = brief.get("copy") or {}
    search = brief.get("search") or {}
    budget = brief.get("budget") or {}
    ab = brief.get("ab_schedule") or copy.get("ab_schedule") or []
    tabs = fill_map["tabs"]
    remove_unused = bool(fill_map.get("remove_unused", True))
    ops: list[Op] = []

    # Never write the Campaign Brief cover tab — intake only.

    if skip_budget or budget.get("status") == "skipped":
        if remove_unused:
            ops.append(Op("delete_tab", "Budget Breakdown", "remove unused tab", "Budget breakdown tab is not used for this flight."))
    else:
        btab = tabs["Budget Breakdown"]
        expansion = budget.get("tiers_expansion") or []
        budget_specs = list(BUDGET_TABLES)
        if expansion:
            budget_specs = list(BUDGET_TABLES) + list(BUDGET_TABLES)
        ops.append(Op("ensure_tab", "Budget Breakdown", "create tab", "Budget Breakdown"))
        ops.append(
            Op(
                "ensure_tables",
                "Budget Breakdown",
                "rebuild canonical budget table(s)",
                f"{len(budget_specs)} table",
                tables=budget_specs,
                rebuild=True,
            )
        )

        def write_budget_tiers(tiers: list, table_index: int, label_prefix: str) -> None:
            for tier in tiers:
                name = tier.get("name")
                row = btab["tier_rows"].get(name)
                if not row:
                    continue
                period = "/day" if budget.get("period") == "daily" else ""
                values = {
                    "suggested_ad_spend": f"{money(tier.get('suggested_ad_spend'))}{period}",
                    "estimated_cpc": money(tier.get("estimated_cpc")),
                    "estimated_clicks": num(tier.get("estimated_clicks")),
                    "estimated_conversions": num(tier.get("estimated_conversions")),
                }
                for field, col in btab["cols"].items():
                    ops.append(
                        Op(
                            "cell",
                            "Budget Breakdown",
                            f"{label_prefix} {name} {field}",
                            values[field],
                            table=table_index,
                            row=row,
                            col=col,
                        )
                    )
            ops.append(
                Op(
                    "style_header",
                    "Budget Breakdown",
                    f"{label_prefix} header row",
                    "black header / white text",
                    table=table_index,
                    cols=5,
                    widths=scale_widths([90, 95, 90, 95, 98]),
                )
            )

        write_budget_tiers(budget.get("tiers") or [], 1, "brief range")
        if expansion:
            write_budget_tiers(expansion, 2, "expansion range")
        if remove_unused:
            # The tab is the Good/Better/Best table(s) only. Formulas live in budget.json.
            ops.append(Op("delete_after_table", "Budget Breakdown", "remove content below the budget table", "Math and notes belong in budget.json."))

    packages = [p.get("name") for p in (targeting.get("audience_packages") or []) if p.get("name")]
    ops.append(
        Op(
            "rebuild_targeting",
            "Targeting/Audience",
            "rebuild Client Description table",
            targeting.get("client_description") or "",
            packages=[],
            field_pairs=CLIENT_DESCRIPTION_FIELDS,
            intro="Client Description",
        )
    )
    append_targeting_profile_cells(ops, "Targeting/Audience", targeting, packages, None)
    cover_plats = cover.get("platforms") or brief.get("platforms") or {}
    want_google = False
    want_meta = False
    want_linkedin = False
    want_tiktok = False
    if isinstance(cover_plats, dict):
        want_google = google_ads_wanted(cover_plats.get("google_ads"))
        want_meta = bool(cover_plats.get("meta", False))
        want_linkedin = bool(cover_plats.get("linkedin", False))
        want_tiktok = bool(cover_plats.get("tiktok", False))
    elif isinstance(cover_plats, list):
        plats_low = [str(x).lower() for x in cover_plats]
        want_google = any(p.startswith("google") or p in ("youtube", "pmax", "dgen", "search") for p in plats_low)
        want_meta = any("meta" in p for p in plats_low)
        want_linkedin = any("linkedin" in p for p in plats_low)
        want_tiktok = any("tiktok" in p for p in plats_low)
    for platform, tab_title in PLATFORM_TARGETING_TABS:
        if platform == "google" and not want_google:
            if remove_unused:
                ops.append(Op("delete_tab", tab_title, "remove unused platform targeting tab", "Google not on this flight."))
            continue
        if platform == "meta" and not want_meta:
            if remove_unused:
                ops.append(Op("delete_tab", tab_title, "remove unused platform targeting tab", "Meta not on this flight."))
            continue
        if platform == "linkedin" and not want_linkedin:
            if remove_unused:
                ops.append(Op("delete_tab", tab_title, "remove unused platform targeting tab", "LinkedIn not on this flight."))
            continue
        if platform == "tiktok" and not want_tiktok:
            if remove_unused:
                ops.append(Op("delete_tab", tab_title, "remove unused platform targeting tab", "TikTok not on this flight."))
            continue
        fields = platform_targeting_fields(platform)
        platform_packages = [
            name for name in packages
            if find_named_audience(targeting.get(platform) or {}, name)
        ]
        if not platform_packages:
            platform_packages = [
                aud.get("name")
                for aud in platform_audiences(targeting.get(platform) or {})
                if aud.get("name")
            ]
        ops.append(Op("ensure_tab", tab_title, "create platform targeting tab", tab_title, parent="Targeting/Audience"))
        ops.append(
            Op(
                "rebuild_targeting",
                tab_title,
                f"rebuild {platform} profile tables",
                ", ".join(platform_packages) or platform,
                packages=platform_packages,
                field_pairs=fields,
                intro=tab_title.replace("Targeting — ", ""),
            )
        )
        append_targeting_profile_cells(ops, tab_title, targeting, platform_packages, platform)

    fixed = copy.get("fixed") or {}
    variants = fixed.get("variants") or []
    tads_groups = group_tads_variants(variants, fixed.get("platform") or "") if variants and fixed.get("status") != "skipped" else {}
    linkedin_variants = []
    if variants and fixed.get("status") != "skipped":
        tads_ids = {id(v) for rows in tads_groups.values() for v in rows}
        linkedin_variants = [
            v
            for v in variants
            if id(v) not in tads_ids
            and (
                str(v.get("unit_heading") or "").startswith("LAds")
                or str(v.get("platform") or fixed.get("platform") or "").lower() == "linkedin"
            )
        ]
        if not tads_groups and not linkedin_variants and (fixed.get("platform") or "").lower() == "linkedin":
            linkedin_variants = variants
    if remove_unused:
        ops.append(Op("delete_tab", "Fixed Ad Copy", "remove unused tab", "Fixed Ad Copy is a table guideline, not a live tab. Copy lives on MAds/GAds/TAds/LAds child tabs."))

    mads = copy.get("mads") or copy.get("meta") or {}
    ad_sets = mads.get("ad_sets") or ([mads] if mads.get("primary_text") else [])
    units_cfg = fill_map.get("copy_units") or {}
    ops.append(Op("ensure_tab", COPY_PARENT_TAB, "create Ad Copy parent", COPY_PARENT_TAB))
    if tads_groups and fixed.get("status") != "skipped":
        append_tads_copy_ops(ops, fixed)
    if linkedin_variants and fixed.get("status") != "skipped":
        append_lads_copy_ops(ops, fixed, linkedin_variants)
    if remove_unused:
        for tab in ["Meta Ad Previews/Copy", "Google Ads - Ad Group"] + list(units_cfg.get("unused_template_tabs") or []):
            ops.append(Op("delete_tab", tab, "remove unused tab", "Copy lives on the child tabs under Ad Copy."))
    plat_raw = cover.get("platforms")
    if isinstance(plat_raw, list):
        plat = {
            "meta": "meta" in plat_raw,
            "google_ads": {
                "search": any(p in plat_raw for p in ("google_search", "search")),
                "pmax": any(p in plat_raw for p in ("google_pmax", "pmax")),
                "dgen": any(p in plat_raw for p in ("google_dgen", "dgen", "demand_gen")),
                "youtube": any(p in plat_raw for p in ("google_youtube", "youtube")),
            },
            "tiktok": "tiktok" in plat_raw,
            "linkedin": "linkedin" in plat_raw,
        }
    elif isinstance(plat_raw, dict):
        plat = plat_raw
    else:
        plat = {}
    gplat = plat.get("google_ads") or {}
    google_on = google_ads_wanted(gplat)
    if google_on:
        ops.append(Op("ensure_tab", "GAds - Universal Keywords", "create tab", "GAds - Universal Keywords"))
        ops.append(Op("ensure_tables", "GAds - Universal Keywords", "create tables", "2 tables", tables=UNIV_TABLES, rebuild=True))
        ops.append(Op("ensure_tab", "GAds - Assets & Extensions", "create tab", "GAds - Assets & Extensions"))
        ops.append(Op("ensure_tables", "GAds - Assets & Extensions", "create tables", "1 table", tables=ASSETS_TABLES, rebuild=True))
    elif remove_unused:
        ops.append(Op("delete_tab", "GAds - Universal Keywords", "remove unused tab", "Google not on this flight."))
        ops.append(Op("delete_tab", "GAds - Assets & Extensions", "remove unused tab", "Google not on this flight."))
    if not ab or getattr(copy, "get", lambda k: None)("ab_schedule") == "skipped" or (brief.get("ab_schedule") == "skipped"):
        if remove_unused:
            ops.append(Op("delete_tab", "A/B Schedule", "remove unused tab", "A/B schedule is not used for this flight."))
    else:
        ops.append(Op("ensure_tab", "A/B Schedule", "create tab", "A/B Schedule"))
        ops.append(Op("ensure_tables", "A/B Schedule", "create tables", "1 table", tables=AB_TABLES, rebuild=True))
    if plat.get("meta"):
        for aset in ad_sets:
            tab = mads_tab_title(aset)
            append_ensure(ops, tab, MADS_TABLES)
            ops.append(Op("cell", tab, "landing_page", aset.get("landing_page") or mads.get("landing_page") or "", table=1, row=2, col=1))
            ops.append(Op("cell", tab, "primary_text", copy_lines(aset.get("primary_text")), table=2, row=2, col=1))
            ops.append(Op("cell", tab, "headlines", copy_lines(aset.get("headlines")), table=2, row=2, col=2))
            ops.append(Op("cell", tab, "descriptions", copy_lines(aset.get("descriptions")), table=2, row=2, col=3))

    gads = copy.get("gads") or {}
    search_pool = gads.get("search") or {}
    dgen_pool = gads.get("dgen") or {}
    pmax_pool = gads.get("pmax") or {}
    ad_groups, removed_search_groups = active_search_groups(search, search_pool)

    search_hl = search_pool.get("headlines") or search_pool.get("short_headlines")
    search_desc = search_pool.get("descriptions")
    if gplat.get("search", bool(ad_groups)):
        for group in ad_groups:
            tab = search_tab_title(group)
            cg = match_search_copy(group, search_pool)
            hl = cg.get("headlines") or cg.get("short_headlines") or search_hl
            desc = cg.get("descriptions") or search_desc
            append_ensure(ops, tab, SEARCH_TABLES)
            landing = group.get("landing_page") or cg.get("landing_page") or search_pool.get("landing_page") or gads.get("landing_page") or ""
            ops.append(Op("cell", tab, "landing_page", landing, table=1, row=2, col=1))
            ops.append(Op("cell", tab, "short_headlines", copy_lines(hl), table=2, row=2, col=1))
            ops.append(Op("cell", tab, "descriptions", copy_lines(desc), table=2, row=2, col=2))
            ops.append(Op("cell", tab, "keywords", kw_lines(group.get("keywords"), keywords=True), table=3, row=2, col=1))
            ops.append(Op("cell", tab, "negative_keywords", kw_lines(group.get("negative_keywords"), keywords=False), table=4, row=2, col=1))
        if remove_unused:
            for group in removed_search_groups:
                ops.append(Op("delete_tab", search_tab_title(group), "remove skipped Search copy tab", "Search ad group removed from this copy rewrite."))

    if gplat.get("dgen", bool(dgen_pool)) and dgen_pool:
        for pool in nested_copy_units(dgen_pool) or ([dgen_pool] if dgen_pool else []):
            tab = dgen_tab_title(pool)
            append_ensure(ops, tab, DGEN_TABLES)
            ops.append(Op("cell", tab, "landing_page", pool.get("landing_page") or gads.get("landing_page") or "", table=1, row=2, col=1))
            ops.append(Op("cell", tab, "short_headlines", copy_lines(pool.get("headlines") or pool.get("short_headlines")), table=2, row=2, col=1))
            ops.append(Op("cell", tab, "long_headlines", copy_lines(pool.get("long_headlines"), title_case=True), table=2, row=2, col=2))
            ops.append(Op("cell", tab, "descriptions", copy_lines(pool.get("descriptions")), table=2, row=2, col=3))
        if remove_unused and not pmax_pool:
            for pool in nested_copy_units(dgen_pool) or ([dgen_pool] if dgen_pool else []):
                p_title = pmax_tab_title(pool)
                d_title = dgen_tab_title(pool)
                if p_title != d_title:
                    ops.append(Op("delete_tab", p_title, "remove renamed PMax copy tab", "PMax renamed to DGen for this flight."))

    if gplat.get("pmax"):
        pmax_search = (search.get("pmax") or {}) if isinstance(search.get("pmax"), dict) else {}
        pmax_theme_groups = (
            search.get("pmax_asset_groups")
            or pmax_search.get("asset_groups")
            or pmax_search.get("pmax_asset_groups")
            or []
        )
        for pool in nested_copy_units(pmax_pool):
            tab = pmax_tab_title(pool)
            append_ensure(ops, tab, PMAX_TABLES)
            ops.append(Op("cell", tab, "landing_page", pool.get("landing_page") or gads.get("landing_page") or "", table=1, row=2, col=1))
            ops.append(Op("cell", tab, "short_headlines", copy_lines(pool.get("headlines") or pool.get("short_headlines")), table=2, row=2, col=1))
            ops.append(Op("cell", tab, "long_headlines", copy_lines(pool.get("long_headlines"), title_case=True), table=2, row=2, col=2))
            ops.append(Op("cell", tab, "descriptions", copy_lines(pool.get("descriptions")), table=2, row=2, col=3))
            themes = pmax_themes_for_pool(pool, tab, pmax_theme_groups) or pool.get("search_themes") or []
            ops.append(Op("cell", tab, "search_themes", bullets(themes), table=3, row=2, col=1))
            ops.append(Op("style_header", tab, "search themes header", "", table=3, cols=1, widths=[FULL_TABLE_WIDTH]))
            negs = pmax_negatives_for_pool(pool, tab, pmax_theme_groups, search)
            ops.append(Op("cell", tab, "negative_keywords", kw_lines(negs, keywords=False), table=4, row=2, col=1))
            ops.append(Op("style_header", tab, "pmax negatives header", "", table=4, cols=1, widths=[FULL_TABLE_WIDTH]))

    youtube = copy.get("youtube") or {}
    if gplat.get("youtube"):
        for pool in nested_copy_units(youtube):
            tab = youtube_tab_title(pool)
            append_ensure(ops, tab, DGEN_TABLES)
            ops.append(Op("cell", tab, "landing_page", pool.get("landing_page") or youtube.get("landing_page") or gads.get("landing_page") or "", table=1, row=2, col=1))
            ops.append(Op("cell", tab, "short_headlines", copy_lines(pool.get("headlines") or pool.get("short_headlines")), table=2, row=2, col=1))
            ops.append(Op("cell", tab, "long_headlines", copy_lines(pool.get("long_headlines"), title_case=True), table=2, row=2, col=2))
            ops.append(Op("cell", tab, "descriptions", copy_lines(pool.get("descriptions")), table=2, row=2, col=3))
    if remove_unused:
        if not gplat.get("search"):
            for title in (
                "Search — Amusement Park",
                "Search — Aquarium + Arcade",
                "Search — Birthday Parties / Groups",
                "Search — Boo at the Boardwalk",
                "GAds | Search | Amusement Park",
                "GAds | Search | Aquarium + Arcade",
                "GAds | Search | Birthday Parties / Groups",
            ):
                ops.append(Op("delete_tab", title, "remove unused Search copy tab", "GAds is not Search this flight."))
        if not gplat.get("youtube"):
            for title in (
                "YouTube — Moms with Kids",
                "YouTube — New boardwalk visitors",
                "YouTube — Past visitors / first-party",
                "GAds | YouTube | Moms with Kids",
                "GAds | YouTube | New boardwalk visitors",
                "GAds | YouTube | Past visitors",
            ):
                ops.append(Op("delete_tab", title, "remove unused YouTube copy tab", "GAds is PMax only this flight."))
        if not gplat.get("dgen"):
            for title in (
                "DGen — Moms with Kids",
                "DGen — New boardwalk visitors",
                "DGen — Past visitors / first-party",
                "GAds | DGen | Moms with Kids",
                "GAds | DGen | New boardwalk visitors",
                "GAds | DGen | Past visitors",
            ):
                ops.append(Op("delete_tab", title, "remove unused DGen copy tab", "Demand Gen is not on this flight."))

    if google_on:
        univ = search.get("universal") or {}
        utab = tabs["GAds - Universal Keywords"]
        univ_pos = bullets([{"text": fmt_kw(k)} for k in univ.get("keywords") or []])
        univ_neg = bullets([{"text": k.get("text", k) if isinstance(k, dict) else k} for k in univ.get("negative_keywords") or []])
        ops.append(Op("style_header", "GAds - Universal Keywords", "keywords header", "", table=1, cols=1, widths=[FULL_TABLE_WIDTH]))
        ops.append(Op("style_header", "GAds - Universal Keywords", "negatives header", "", table=2, cols=1, widths=[FULL_TABLE_WIDTH]))
        ops.append(Op("cell", "GAds - Universal Keywords", "keywords", univ_pos, table=utab["keywords_table"], row=utab["keywords_row"], col=1))
        ops.append(Op("cell", "GAds - Universal Keywords", "negative_keywords", univ_neg, table=utab["negatives_table"], row=utab["negatives_row"], col=1))

        assets = search.get("assets") or {}
        atab = tabs["GAds - Assets & Extensions"]
        ops.append(Op("style_header", "GAds - Assets & Extensions", "header row", "", table=1, cols=2, widths=scale_widths([90, 378])))
        # These cells mix a plain title with a bullet list. Replacement text inherits the
        # bold/bullet styling already in the cell, so clear it before writing.
        ops.append(Op("cell", "GAds - Assets & Extensions", "callouts", bullets(assets.get("callouts")), table=atab["table_index"], row=atab["rows"]["callouts"], col=atab["value_col"], reset_style=True))
        ops.append(Op("cell", "GAds - Assets & Extensions", "structured_snippets", snippets_md(assets.get("structured_snippets") or []), table=atab["table_index"], row=atab["rows"]["structured_snippets"], col=atab["value_col"], reset_style=True))
        ops.append(Op("cell", "GAds - Assets & Extensions", "sitelinks", sitelinks_md(assets.get("sitelinks") or []), table=atab["table_index"], row=atab["rows"]["sitelinks"], col=atab["value_col"], reset_style=True))

    if ab and brief.get("ab_schedule") != "skipped" and copy.get("ab_schedule") != "skipped":
        stab = tabs["A/B Schedule"]
        ops.append(Op("style_header", "A/B Schedule", "header row", "", table=1, cols=3, widths=scale_widths([80, 140, 248])))
        by_week = {item.get("week"): item for item in ab}
        for week, row in stab["week_rows"].items():
            item = by_week.get(week) or {}
            ops.append(Op("cell", "A/B Schedule", f"{week} title", item.get("title") or "", table=stab["table_index"], row=row, col=stab["cols"]["title"]))
            ops.append(Op("cell", "A/B Schedule", f"{week} description", item.get("description") or "", table=stab["table_index"], row=row, col=stab["cols"]["description"]))

    concepts = brief.get("landing_page_concepts") or []
    lp_tab = "Suggested LP Concepts"
    if concepts:
        concept_table = {
            "values": [["Concept", "Audience / use", "Purpose", "Notes"]] + [["", "", "", ""] for _ in concepts],
            "widths": scale_widths([110, 110, 120, 128]),
        }
        ops.append(Op("ensure_tab", lp_tab, "create suggested landing page concepts tab", lp_tab))
        ops.append(Op("ensure_tables", lp_tab, "create concepts table", "1 table", tables=[concept_table], rebuild=True))
        ops.append(
            Op(
                "style_header",
                lp_tab,
                "header row",
                "",
                table=1,
                cols=4,
                widths=scale_widths([110, 110, 120, 128]),
            )
        )
        for i, concept in enumerate(concepts, start=2):
            ops.append(Op("cell", lp_tab, f"concept {i - 1} name", concept.get("name") or concept.get("concept") or "", table=1, row=i, col=1))
            ops.append(Op("cell", lp_tab, f"concept {i - 1} audience", concept.get("audience") or "", table=1, row=i, col=2))
            ops.append(Op("cell", lp_tab, f"concept {i - 1} purpose", concept.get("purpose") or "", table=1, row=i, col=3))
            ops.append(Op("cell", lp_tab, f"concept {i - 1} notes", concept.get("notes") or "", table=1, row=i, col=4))
    elif remove_unused:
        ops.append(Op("delete_tab", lp_tab, "remove unused LP concepts tab", "No suggested landing page concepts on this flight."))

    for op in ops:
        if op.tab in NEVER_FILL_TABS:
            raise RuntimeError(f"refusing to build an op for never-fill tab {op.tab}")
    return ops


TARGETING_TAB = "Targeting/Audience"
TARGETING_ROW_LABELS = {
    "Age Range": "age_range",
    "Gender": "gender",
    "Income": "income",
    "Geo-Targets": "geo_targets",
    "Interests & Behaviors": "interests_behaviors",
    "Custom Audiences": "custom_audiences",
    "Exclusions": "exclusions",
    "Search History Seed": "search_history_seed",
    "Browsing History Seed": "browsing_history_seed",
    "Job Attributes": "job_attributes",
    "Categories": "categories",
}
PLATFORM_HEADING_RE = re.compile(r"^In-Platform\s*\|\s*(.+)$")


def list_tables(doc_id: str, tab: str, account: str) -> list[dict]:
    proc = run_gog(["docs", "tables", "list", doc_id, f"--tab={tab}", "-j", "--results-only"], account, check=False)
    if proc.returncode != 0:
        return []
    try:
        data = json.loads(proc.stdout or "null")
    except json.JSONDecodeError:
        return []
    if isinstance(data, dict):
        for key in ("tables", "items", "result"):
            if isinstance(data.get(key), list):
                data = data[key]
                break
    return data if isinstance(data, list) else []


def parse_targeting_sections(text: str) -> list[tuple[str, list[str]]]:
    """Sections in document order: the shared table, then each In-Platform table."""
    sections: list[tuple[str, list[str]]] = []
    key = "shared"
    fields: list[str] = []
    for line in (text or "").splitlines():
        stripped = line.strip()
        heading = PLATFORM_HEADING_RE.match(stripped)
        if heading:
            sections.append((key, fields))
            key = heading.group(1).strip().lower()
            fields = []
            continue
        field = TARGETING_ROW_LABELS.get(stripped)
        if field and field not in fields:
            fields.append(field)
    sections.append((key, fields))
    return sections


def resolve_targeting_layout(doc_id: str, account: str) -> dict[str, dict]:
    """Map platform -> live table index and row numbers, since Docs vary per client."""
    tables = list_tables(doc_id, TARGETING_TAB, account)
    if not tables:
        return {}
    proc = run_gog(["docs", "cat", doc_id, f"--tab={TARGETING_TAB}"], account, check=False)
    if proc.returncode != 0:
        return {}
    sections = parse_targeting_sections(proc.stdout or "")
    indexes = [t.get("index") for t in tables if t.get("index")]
    layout: dict[str, dict] = {}
    for (key, fields), table_index in zip(sections, indexes):
        if not fields:
            continue
        layout[key] = {"table": table_index, "rows": {f: i + 1 for i, f in enumerate(fields)}}
    return layout


def normalize_label(text: str) -> str:
    return re.sub(r"\s+", " ", str(text or "")).strip().rstrip(":").lower()


def header_drift(tab: str, tables: list[dict], expected: dict) -> list[str]:
    """Compare live header rows with the headers this build expects."""
    found = {t.get("index"): t.get("header") or [] for t in tables}
    drift = []
    for index_key, cells in (expected or {}).items():
        index = int(index_key)
        live = found.get(index)
        if live is None:
            drift.append(f"{tab}: table {index} is missing")
            continue
        for col, want in enumerate(cells):
            if not want:
                continue
            got = live[col] if col < len(live) else ""
            if normalize_label(got) != normalize_label(want):
                drift.append(f"{tab}: table {index} col {col + 1} header is {got!r}, build expects {want!r}")
    return drift


def preflight(ops: list[Op], doc_id: str, account: str, fill_map: dict) -> tuple[list[str], list[str]]:
    """Align ops with the live Doc.

    Returns (notes, drift). Ops with no home in the Doc are marked skipped, and any
    difference between the live structure and this build is reported as drift.
    """
    notes: list[str] = []
    drift: list[str] = []
    resolved = 0
    dropped_placeholders = 0

    def homeless(op: Op, reason: str) -> None:
        """Missing destinations only block the write when real content would be lost."""
        nonlocal dropped_placeholders
        op.skip_reason = reason
        body = op.content.strip()
        if body and not body.startswith("Skipped —"):
            drift.append(f"{op.tab}: {op.label} has content but {reason}")
        else:
            dropped_placeholders += 1

    proc = run_gog(["docs", "list-tabs", doc_id, "-j", "--results-only"], account)
    live_tabs = flatten_tab_titles(json.loads(proc.stdout or "null"))
    created_tabs = {op.tab for op in ops if op.kind == "ensure_tab"}
    provisioned = {op.tab: len(op.kwargs.get("tables") or []) for op in ops if op.kind == "ensure_tables"}
    rebuild_tabs = {op.tab for op in ops if op.kind == "rebuild_targeting"}
    rebuilt_table_tabs = {op.tab for op in ops if op.kind == "ensure_tables" and op.kwargs.get("rebuild")}
    for op in ops:
        if op.kind == "rebuild_targeting":
            provisioned[op.tab] = max(1, len(op.kwargs.get("packages") or []))

    layout = resolve_targeting_layout(doc_id, account) if TARGETING_TAB in live_tabs else {}
    if layout:
        notes.append(f"{TARGETING_TAB}: matched tables for {', '.join(sorted(layout))}")

    tables_by_tab: dict[str, list[dict]] = {}
    for tab in {op.tab for op in ops if op.kind == "cell"} & live_tabs:
        tables_by_tab[tab] = list_tables(doc_id, tab, account)
    dims = {
        tab: {t["index"]: (int(t.get("rows") or 0), int(t.get("columns") or 0)) for t in tables if t.get("index")}
        for tab, tables in tables_by_tab.items()
    }

    for tab, expected in (fill_map.get("expected_headers") or {}).items():
        if tab in tables_by_tab and tab not in rebuilt_table_tabs and tab not in rebuild_tabs:
            drift.extend(header_drift(tab, tables_by_tab[tab], expected))

    for op in ops:
        if op.kind in ("ensure_tab", "ensure_tables", "rebuild_targeting", "style_header"):
            continue
        if op.kind == "delete_tab":
            if op.tab not in live_tabs:
                op.skip_reason = "tab already gone"
            continue
        if op.kind == "delete_section":
            if op.kwargs.get("platform") not in layout:
                op.skip_reason = "section already gone"
            continue
        if op.tab not in live_tabs:
            if op.tab not in created_tabs:
                homeless(op, "tab not in this Doc")
            continue
        platform = op.kwargs.get("platform")
        if platform and layout:
            target = layout.get(platform)
            row = (target or {}).get("rows", {}).get(op.kwargs.get("field"))
            if not target or not row:
                homeless(op, f"no {platform} table in this Doc")
                continue
            planned = (op.kwargs["table"], op.kwargs["row"])
            if planned != (target["table"], row):
                op.adjusted = (*planned, target["table"], row)
                resolved += 1
            op.kwargs["table"] = target["table"]
            op.kwargs["row"] = row
        if op.kind != "cell":
            continue
        if op.tab in rebuild_tabs or op.tab in rebuilt_table_tabs:
            continue
        size = dims.get(op.tab, {}).get(op.kwargs.get("table"))
        if not size:
            if op.kwargs.get("table", 0) <= provisioned.get(op.tab, 0):
                continue
            homeless(op, f"table {op.kwargs.get('table')} not in this tab")
            continue
        rows, cols = size
        if op.kwargs.get("row", 0) > rows or op.kwargs.get("col", 0) > cols:
            op.skip_reason = f"cell r{op.kwargs.get('row')}c{op.kwargs.get('col')} outside {rows}x{cols} table"
            drift.append(
                f"{op.tab}: {op.label} needs r{op.kwargs.get('row')}c{op.kwargs.get('col')} "
                f"but table {op.kwargs.get('table')} is {rows}x{cols}"
            )

    if resolved:
        notes.append(f"{resolved} targeting cells re-aimed at the tables the live Doc actually has")
    if dropped_placeholders:
        notes.append(f"{dropped_placeholders} placeholder ops dropped (no matching tab/table, no real content)")
    return notes, drift


def doc_id_from_url(url: str) -> str:
    m = DOC_ID_RE.search(url or "")
    return m.group(1) if m else ""


def print_plan(ops: list[Op], doc_id: str, slug: str, notes: list[str] | None = None) -> None:
    writes = sum(1 for op in ops if not op.skip_reason)
    print(f"slug: {slug}")
    print(f"doc:  https://docs.google.com/document/d/{doc_id}/edit")
    print(f"ops:  {writes} writes of {len(ops)} planned")
    print("skip: Campaign Brief cover, Launch Checklist, Ad Previews")
    for note in notes or []:
        print(f"note: {note}")
    print()
    for i, op in enumerate(ops, 1):
        loc = op.kind
        if op.kind == "cell":
            loc = f"table {op.kwargs.get('table')} r{op.kwargs.get('row')}c{op.kwargs.get('col')}"
        elif op.kind == "insert_after":
            loc = f"after {op.kwargs.get('anchor')!r}"
        elif op.kind == "insert_end":
            loc = "end of tab"
        elif op.kind == "ensure_tab":
            loc = f"parent {op.kwargs.get('parent')!r}"
        elif op.kind == "ensure_tables":
            loc = f"{len(op.kwargs.get('tables') or [])} tables"
        elif op.kind == "delete_tab":
            loc = "delete tab"
        elif op.kind == "delete_section":
            loc = f"delete {op.kwargs.get('heading')!r} + its table"
        elif op.kind == "delete_after_table":
            loc = "delete content below the last table"
        flag = f"SKIP ({op.skip_reason}) " if op.skip_reason else ""
        print(f"{i:3}. {flag}[{op.tab}] {op.label} ({loc})")
        print(f"     {op.preview()}")
    print()
    print("Dry-run only. Re-run with --confirm to write the live Doc.")


RESET_TOKEN = "BTEAM-RESET-TOKEN"


def reset_cell_style(op: Op, doc_id: str, account: str) -> None:
    """Strip inherited bold/bullets so a written title stays a plain paragraph."""
    cell = [
        f"--table-index={op.kwargs['table']}",
        f"--row={op.kwargs['row']}",
        f"--col={op.kwargs['col']}",
        f"--tab={op.tab}",
    ]
    run_gog(["docs", "cell-update", *cell, "--format=plain", f"--content={RESET_TOKEN}", doc_id], account)
    run_gog(
        [
            "docs",
            "format",
            doc_id,
            f"--tab={op.tab}",
            f"--match={RESET_TOKEN}",
            "--no-bold",
            "--no-italic",
            "--no-underline",
            "--no-bullets",
        ],
        account,
    )


def apply_cell(op: Op, doc_id: str, account: str) -> None:
    if op.kwargs.get("reset_style"):
        reset_cell_style(op, doc_id, account)
    with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False) as tmp:
        tmp.write(op.content)
        path = tmp.name
    try:
        run_gog(
            [
                "docs",
                "cell-update",
                f"--table-index={op.kwargs['table']}",
                f"--row={op.kwargs['row']}",
                f"--col={op.kwargs['col']}",
                "--format=markdown",
                f"--content-file={path}",
                f"--tab={op.tab}",
                doc_id,
            ],
            account,
        )
    finally:
        Path(path).unlink(missing_ok=True)


def find_range_end(doc_id: str, text: str, tab: str, account: str) -> int | None:
    proc = run_gog(["docs", "find-range", doc_id, text, f"--tab={tab}", "-j", "--results-only", "--fail-empty"], account, check=False)
    if proc.returncode != 0:
        return None
    try:
        data = json.loads(proc.stdout or "null")
    except json.JSONDecodeError:
        return None
    if isinstance(data, list) and data:
        first = data[0]
        return first.get("endIndex") or first.get("end") or first.get("end_index")
    if isinstance(data, dict):
        ranges = data.get("ranges") or data.get("matches") or []
        if ranges:
            first = ranges[0]
            return first.get("endIndex") or first.get("end") or first.get("end_index")
        if "endIndex" in data:
            return data["endIndex"]
    return None


def apply_insert_after(op: Op, doc_id: str, account: str) -> None:
    end = find_range_end(doc_id, op.kwargs["anchor"], op.tab, account)
    content = "\n" + op.content.strip() + "\n"
    with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False) as tmp:
        tmp.write(content)
        path = tmp.name
    args = ["docs", "insert", doc_id, f"--tab={op.tab}", "--markdown", f"--file={path}"]
    if end:
        args.extend([f"--index={end}"])
    try:
        run_gog(args, account)
    finally:
        Path(path).unlink(missing_ok=True)


def apply_insert_end(op: Op, doc_id: str, account: str) -> None:
    content = "\n" + op.content.strip() + "\n"
    with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False) as tmp:
        tmp.write(content)
        path = tmp.name
    try:
        run_gog(["docs", "insert", doc_id, f"--tab={op.tab}", "--markdown", f"--file={path}"], account)
    finally:
        Path(path).unlink(missing_ok=True)


def is_quota_error(exc: subprocess.CalledProcessError) -> bool:
    text = f"{exc.stderr or ''}\n{exc.stdout or ''}".lower()
    return any(s in text for s in ("quota", "rate limit", "429", "resource_exhausted", "userratelimit", "revision id", "latest revision"))


def is_silent_error(exc: subprocess.CalledProcessError) -> bool:
    return not (exc.stderr or "").strip() and not (exc.stdout or "").strip()


def failure_details(exc: subprocess.CalledProcessError) -> str:
    output = (exc.stderr or exc.stdout or "").strip()
    command = shlex.join(str(part) for part in (exc.cmd or []))
    lines = [f"gog exited with code {exc.returncode}"]
    if output:
        lines.append(output)
    else:
        lines.append("gog returned no error text")
    if command:
        lines.append(f"command: {command}")
    return "\n".join(lines)


def load_tab_records(doc_id: str, account: str) -> list[dict]:
    proc = run_gog(["docs", "list-tabs", doc_id, "-j", "--results-only"], account)
    data = json.loads(proc.stdout or "null")
    if isinstance(data, dict):
        data = data.get("tabs") or data.get("items") or []
    return data if isinstance(data, list) else []


def root_tab_records(records: list[dict]) -> list[dict]:
    roots = [
        tab
        for tab in records
        if not tab.get("parentTabId") and int(tab.get("nestingLevel") or 0) == 0
    ]
    return sorted(roots, key=lambda tab: int(tab.get("index") or 0))


def end_tab_insert_index(records: list[dict]) -> int | None:
    """Index of the first end tab, so a new root tab is inserted in front of the pair."""
    indexes = [
        int(tab["index"])
        for tab in root_tab_records(records)
        if tab.get("title") in END_ROOT_TABS
    ]
    return min(indexes) if indexes else None


def root_tab_order_problems(records: list[dict]) -> list[str]:
    """Launch Checklist then Live Ad Screenshots must be the last root tabs, in that order."""
    titles = [tab.get("title") for tab in root_tab_records(records)]
    present = [name for name in END_ROOT_TABS if name in titles]
    if not present:
        return []
    if len(present) == 2:
        if titles[-2:] != list(END_ROOT_TABS):
            return [
                "root tabs must end with Launch Checklist then Live Ad Screenshots; "
                f"last two are {titles[-2:]!r}"
            ]
        return []
    if titles[-1:] != present:
        return [f"{present[0]} must be the last root tab; last tab is {titles[-1]!r}"]
    return []


def place_content_tabs_before_end_pair(doc_id: str, account: str) -> list[str]:
    """Move root tabs that landed after the end pair back in front of it.

    New tabs should already be inserted with --index. This repairs a Doc where
    content was appended after Launch Checklist / Live Ad Screenshots.
    """
    moved: list[str] = []
    for _ in range(30):
        records = load_tab_records(doc_id, account)
        if not root_tab_order_problems(records):
            return moved
        roots = root_tab_records(records)
        anchor = next((tab for tab in roots if tab.get("title") == END_ROOT_TABS[0]), None)
        if anchor is None:
            anchor = next((tab for tab in roots if tab.get("title") in END_ROOT_TABS), None)
        if anchor is None:
            return moved
        anchor_index = int(anchor["index"])
        late = [
            tab
            for tab in roots
            if int(tab.get("index") or 0) > anchor_index and tab.get("title") not in END_ROOT_TABS
        ]
        if not late:
            _order_end_pair(doc_id, account, roots)
            moved.append("end-pair order")
            continue
        tab = late[0]
        _set_root_tab_index(doc_id, account, str(tab.get("id") or ""), anchor_index)
        moved.append(str(tab.get("title") or ""))
    return moved


def _order_end_pair(doc_id: str, account: str, roots: list[dict]) -> None:
    """Put the end pair in order when nothing else sits after them."""
    by_title = {tab.get("title"): tab for tab in roots}
    last = len(roots) - 1
    screenshots = by_title.get(END_ROOT_TABS[1])
    checklist = by_title.get(END_ROOT_TABS[0])
    if screenshots and int(screenshots.get("index") or 0) != last:
        _set_root_tab_index(doc_id, account, str(screenshots.get("id") or ""), last)
    if checklist and int(checklist.get("index") or 0) != last - (1 if screenshots else 0):
        records = load_tab_records(doc_id, account)
        roots = root_tab_records(records)
        target = len(roots) - (2 if any(tab.get("title") == END_ROOT_TABS[1] for tab in roots) else 1)
        checklist = next(tab for tab in roots if tab.get("title") == END_ROOT_TABS[0])
        _set_root_tab_index(doc_id, account, str(checklist.get("id") or ""), target)


def _set_root_tab_index(doc_id: str, account: str, tab_id: str, index: int) -> None:
    if not tab_id:
        raise RuntimeError("cannot move a tab with no id")
    body = {
        "requests": [
            {
                "updateDocumentTabProperties": {
                    "tabProperties": {
                        "tabId": tab_id,
                        "index": index,
                    },
                    "fields": "index",
                }
            }
        ]
    }
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as handle:
        json.dump(body, handle)
        path = handle.name
    run_gog(
        [
            "api",
            "call",
            "docs",
            "v1",
            "docs.documents.batchUpdate",
            "--allow-write",
            "-y",
            "--no-input",
            f"--params={json.dumps({'documentId': doc_id})}",
            f"--body=@{path}",
        ],
        account,
    )


def flatten_tab_titles(data) -> set[str]:
    titles: set[str] = set()

    def walk(node):
        if isinstance(node, list):
            for item in node:
                walk(item)
            return
        if not isinstance(node, dict):
            return
        props = node.get("tabProperties") or node.get("tab_properties") or {}
        title = node.get("title") or props.get("title") or node.get("tabTitle")
        if title:
            titles.add(title)
        for key in ("childTabs", "child_tabs", "children", "tabs"):
            if node.get(key):
                walk(node[key])

    walk(data)
    return titles


def apply_ensure_tab(op: Op, doc_id: str, account: str) -> None:
    records = load_tab_records(doc_id, account)
    titles = {tab.get("title") for tab in records}
    if op.tab in titles:
        return
    args = ["docs", "add-tab", doc_id, f"--title={op.tab}"]
    parent = op.kwargs.get("parent")
    if parent and parent in titles:
        args.append(f"--parent-tab={parent}")
    else:
        # Insert in front of Launch Checklist / Live Ad Screenshots so those stay last.
        index = end_tab_insert_index(records)
        if index is not None:
            args.append(f"--index={index}")
    run_gog(args, account)


def count_tables(doc_id: str, tab: str, account: str) -> int:
    proc = run_gog(["docs", "tables", "list", doc_id, f"--tab={tab}", "-j", "--results-only"], account, check=False)
    if proc.returncode != 0:
        return 0
    try:
        data = json.loads(proc.stdout or "null")
    except json.JSONDecodeError:
        return 0
    if isinstance(data, list):
        return len(data)
    if isinstance(data, dict):
        for key in ("tables", "items", "result"):
            if isinstance(data.get(key), list):
                return len(data[key])
    return 0


def table_styles(doc_id: str, tab: str, account: str) -> list[dict]:
    """Column widths and header shading for each table in a tab."""
    proc = run_gog(["docs", "raw", doc_id, f"--tab={tab}", "-j"], account, check=False)
    if proc.returncode != 0:
        return []
    try:
        raw = json.loads(proc.stdout or "null")
    except json.JSONDecodeError:
        return []
    tables: list[dict] = []

    def walk(node) -> None:
        if isinstance(node, list):
            for item in node:
                walk(item)
        elif isinstance(node, dict):
            if isinstance(node.get("table"), dict):
                tables.append(node["table"])
            for value in node.values():
                walk(value)

    walk(raw)
    styles = []
    for table in tables:
        props = (table.get("tableStyle") or {}).get("tableColumnProperties") or []
        widths = [(p.get("width") or {}).get("magnitude") for p in props]
        rows = table.get("tableRows") or []
        cells = (rows[0].get("tableCells") or []) if rows else []
        # An empty rgbColor is black, which is what the template header rows use.
        shaded = all(
            ((c.get("tableCellStyle") or {}).get("backgroundColor") or {}).get("color", {}).get("rgbColor") == {}
            for c in cells
        ) and bool(cells)
        styles.append({"widths": widths, "header_shaded": shaded})
    return styles


def style_table(op: Op, doc_id: str, account: str, index: int, spec: dict, current: dict | None) -> None:
    widths = spec.get("widths") or []
    have = (current or {}).get("widths") or []
    for col, width in enumerate(widths, 1):
        existing = have[col - 1] if len(have) >= col else None
        if existing is not None and abs(existing - width) < 0.5:
            continue
        proc = run_gog(
            [
                "docs",
                "table-column-width",
                doc_id,
                f"--table-index={index}",
                f"--col={col}",
                f"--width={width}",
                f"--tab={op.tab}",
            ],
            account,
            check=False,
        )
        if proc.returncode != 0:
            err = f"{proc.stderr or ''}{proc.stdout or ''}".lower()
            if "revision id" in err or "latest revision" in err:
                import time
                time.sleep(2)
                # Retry once on revision error
                run_gog(
                    [
                        "docs",
                        "table-column-width",
                        doc_id,
                        f"--table-index={index}",
                        f"--col={col}",
                        f"--width={width}",
                        f"--tab={op.tab}",
                    ],
                    account,
                    check=False,
                )
            else:
                proc.check_returncode()
    if (current or {}).get("header_shaded"):
        return
    cols = len(widths) or len((spec.get("values") or [[]])[0]) or 1
    run_gog(
        [
            "docs",
            "cell-style",
            doc_id,
            f"--table-index={index}",
            "--row=1",
            "--col=1",
            f"--col-span={cols}",
            f"--background-color={HEADER_BG}",
            f"--tab={op.tab}",
        ],
        account,
    )
    # gog only takes text styling one cell at a time. Empty header cells have no
    # editable text, so skip those without failing the whole fill.
    for col in range(1, cols + 1):
        proc = run_gog(
            [
                "docs",
                "cell-style",
                doc_id,
                f"--table-index={index}",
                "--row=1",
                f"--col={col}",
                f"--text-color={HEADER_TEXT}",
                "--bold",
                f"--tab={op.tab}",
            ],
            account,
            check=False,
        )
        err = f"{proc.stderr or ''}{proc.stdout or ''}".lower()
        if proc.returncode != 0 and "no editable text" not in err:
            proc.check_returncode()


def clear_tab_tables(doc_id: str, tab: str, account: str) -> None:
    """Delete every table on a tab so insert-table can start from a clean page width."""
    elements = doc_structure(doc_id, tab, account)
    tables = [e for e in elements if e.get("elemType") == "table"]
    if not tables:
        return
    start = tables[0]["startIndex"]
    end = tables[-1]["endIndex"]
    if end <= start:
        return
    run_gog(
        ["docs", "delete", doc_id, f"--tab={tab}", f"--start={start}", f"--end={end}", "-y", "--no-input"],
        account,
    )


def insert_markdown(doc_id: str, tab: str, account: str, text: str, index: int) -> None:
    with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False) as tmp:
        tmp.write(text)
        path = tmp.name
    try:
        run_gog(
            ["docs", "insert", doc_id, f"--tab={tab}", f"--index={index}", "--markdown", f"--file={path}"],
            account,
        )
    finally:
        Path(path).unlink(missing_ok=True)


def wipe_tab_body(doc_id: str, tab: str, account: str) -> None:
    elements = doc_structure(doc_id, tab, account)
    if not elements:
        return
    start = elements[0].get("startIndex") or 1
    end = (elements[-1].get("endIndex") or start) - 1
    if end > start:
        run_gog(
            ["docs", "delete", doc_id, f"--tab={tab}", f"--start={start}", f"--end={end}", "-y", "--no-input"],
            account,
        )


def apply_rebuild_targeting(op: Op, doc_id: str, account: str) -> None:
    packages = op.kwargs.get("packages") or []
    field_pairs = op.kwargs.get("field_pairs") or (PROFILE_TARGETING_FIELDS if packages else CLIENT_DESCRIPTION_FIELDS)
    intro = op.kwargs.get("intro") or "Client Description"
    wipe_tab_body(doc_id, op.tab, account)
    labels = [label for _f, label in field_pairs]
    value_w = round(PAGE_CONTENT_WIDTH - LABEL_COL_WIDTH, 2)
    widths = [LABEL_COL_WIDTH, value_w]

    def add_table(header: str, table_labels: list[str]) -> None:
        values = [["Parameter", header]] + [[lab, ""] for lab in table_labels]
        run_gog(
            [
                "docs",
                "insert-table",
                f"--rows={len(values)}",
                f"--cols=2",
                "--at-end",
                f"--values-json={json.dumps(values)}",
                f"--tab={op.tab}",
                doc_id,
            ],
            account,
        )

    if packages:
        insert_markdown(doc_id, op.tab, account, f"{intro}\n\n", 1)
        for name in packages:
            elements = doc_structure(doc_id, op.tab, account)
            idx = max(1, (elements[-1].get("endIndex") or 2) - 1) if elements else 1
            insert_markdown(doc_id, op.tab, account, f"{name}\n\n", idx)
            add_table(name, labels)
        n_tables = len(packages)
    else:
        add_table("Client Description", labels)
        n_tables = 1
    for index in range(1, n_tables + 1):
        style_table(op, doc_id, account, index, {"widths": widths}, None)


def apply_style_header(op: Op, doc_id: str, account: str) -> None:
    widths = op.kwargs.get("widths") or []
    cols = int(op.kwargs.get("cols") or len(widths) or 1)
    if not widths:
        widths = [round(PAGE_CONTENT_WIDTH / cols, 2)] * cols
        widths[-1] = round(PAGE_CONTENT_WIDTH - sum(widths[:-1]), 2)
    style_table(op, doc_id, account, int(op.kwargs.get("table") or 1), {"widths": widths}, None)


def apply_ensure_tables(op: Op, doc_id: str, account: str) -> None:
    specs = op.kwargs.get("tables") or []
    if op.kwargs.get("rebuild"):
        clear_tab_tables(doc_id, op.tab, account)
    existing = count_tables(doc_id, op.tab, account)
    for spec in specs[existing:]:
        values = spec["values"]
        run_gog(
            [
                "docs",
                "insert-table",
                f"--rows={len(values)}",
                f"--cols={len(values[0]) if values else 1}",
                "--at-end",
                f"--values-json={json.dumps(values)}",
                f"--tab={op.tab}",
                doc_id,
            ],
            account,
        )
    styles = table_styles(doc_id, op.tab, account)
    for index, spec in enumerate(specs, 1):
        current = styles[index - 1] if len(styles) >= index else None
        style_table(op, doc_id, account, index, spec, current)


def doc_structure(doc_id: str, tab: str, account: str) -> list[dict]:
    proc = run_gog(["docs", "structure", doc_id, f"--tab={tab}", "-j", "--results-only"], account, check=False)
    if proc.returncode != 0:
        return []
    try:
        data = json.loads(proc.stdout or "null")
    except json.JSONDecodeError:
        return []
    return data if isinstance(data, list) else []


def apply_delete_tab(op: Op, doc_id: str, account: str) -> None:
    proc = run_gog(["docs", "list-tabs", doc_id, "-j", "--results-only"], account)
    if op.tab not in flatten_tab_titles(json.loads(proc.stdout or "null")):
        return
    run_gog(["docs", "delete-tab", doc_id, f"--tab={op.tab}", "-y", "--no-input"], account)


def apply_delete_section(op: Op, doc_id: str, account: str) -> None:
    """Delete an In-Platform heading and the table beneath it."""
    elements = doc_structure(doc_id, op.tab, account)
    heading = op.kwargs["heading"]
    for i, element in enumerate(elements):
        if element.get("elemType") != "paragraph" or (element.get("text") or "").strip() != heading:
            continue
        table = next((e for e in elements[i + 1 :] if e.get("elemType") == "table"), None)
        if not table:
            return
        run_gog(
            [
                "docs",
                "delete",
                doc_id,
                f"--tab={op.tab}",
                f"--start={element['startIndex']}",
                f"--end={table['endIndex']}",
                "-y",
                "--no-input",
            ],
            account,
        )
        return


def apply_delete_after_table(op: Op, doc_id: str, account: str) -> None:
    """Drop anything left below the last table on a tab, keeping the trailing paragraph."""
    elements = doc_structure(doc_id, op.tab, account)
    tables = [e for e in elements if e.get("elemType") == "table"]
    if not tables or not elements:
        return
    start = tables[-1]["endIndex"] + 1
    end = elements[-1]["endIndex"] - 1
    if end <= start:
        return
    run_gog(["docs", "delete", doc_id, f"--tab={op.tab}", f"--start={start}", f"--end={end}", "-y", "--no-input"], account)


class LiveLayout:
    """Targeting table indices shift as sections are deleted, so resolve them lazily."""

    def __init__(self) -> None:
        self._layout: dict | None = None

    def get(self, doc_id: str, account: str) -> dict:
        if self._layout is None:
            self._layout = resolve_targeting_layout(doc_id, account)
        return self._layout

    def invalidate(self) -> None:
        self._layout = None


def apply_one(op: Op, doc_id: str, account: str, layout: LiveLayout | None = None) -> None:
    if layout and op.kind == "cell" and op.kwargs.get("platform"):
        target = layout.get(doc_id, account).get(op.kwargs["platform"])
        row = (target or {}).get("rows", {}).get(op.kwargs.get("field"))
        if target and row:
            op.kwargs["table"], op.kwargs["row"] = target["table"], row
    if op.kind == "cell":
        apply_cell(op, doc_id, account)
    elif op.kind == "insert_after":
        apply_insert_after(op, doc_id, account)
    elif op.kind == "insert_end":
        apply_insert_end(op, doc_id, account)
    elif op.kind == "ensure_tab":
        apply_ensure_tab(op, doc_id, account)
    elif op.kind == "ensure_tables":
        apply_ensure_tables(op, doc_id, account)
    elif op.kind == "rebuild_targeting":
        apply_rebuild_targeting(op, doc_id, account)
    elif op.kind == "style_header":
        apply_style_header(op, doc_id, account)
    elif op.kind == "delete_tab":
        apply_delete_tab(op, doc_id, account)
    elif op.kind == "delete_section":
        apply_delete_section(op, doc_id, account)
        if layout:
            layout.invalidate()
    elif op.kind == "delete_after_table":
        apply_delete_after_table(op, doc_id, account)
    else:
        raise RuntimeError(f"unknown op {op.kind}")


def resume_cmd(slug: str, i: int) -> str:
    return f"python3 scripts/fill_campaign_brief_doc.py {slug} --confirm --from {i}"


def apply_ops(
    ops: list[Op],
    doc_id: str,
    account: str,
    *,
    slug: str,
    start_from: int,
    sleep_s: float,
    retries: int,
    quota_pause_s: float,
    quota_pauses: int,
) -> None:
    import time

    if start_from < 1 or start_from > len(ops) + 1:
        raise RuntimeError(f"--from must be 1..{len(ops) + 1}, got {start_from}")
    if start_from > 1:
        print(f"resuming from {start_from}/{len(ops)} (skipping {start_from - 1} already-written ops)")
    pauses_used = 0
    layout = LiveLayout()
    for i, op in enumerate(ops, 1):
        if i < start_from:
            continue
        if op.skip_reason:
            print(f"skipping {i}/{len(ops)} [{op.tab}] {op.label} — {op.skip_reason}", flush=True)
            continue
        print(f"writing {i}/{len(ops)} [{op.tab}] {op.label}", flush=True)
        attempt = 0
        while True:
            try:
                apply_one(op, doc_id, account, layout)
                break
            except subprocess.CalledProcessError as exc:
                quota_error = is_quota_error(exc)
                silent_error = is_silent_error(exc)
                if quota_error or silent_error:
                    attempt += 1
                    if attempt <= retries:
                        wait = min(60, 5 * (2 ** (attempt - 1)))
                        reason = "quota hit" if quota_error else "gog failed without error text"
                        print(f"{reason} on {i}/{len(ops)}; retry {attempt}/{retries} in {wait}s", flush=True)
                        time.sleep(wait)
                        continue
                    pauses_used += 1
                    unlimited = quota_pauses <= 0
                    # Silent failures get one long retry; persistent unknown errors
                    # should stop with diagnostics instead of looping forever.
                    pause_allowed = (
                        (quota_error and (unlimited or pauses_used <= quota_pauses))
                        or (silent_error and pauses_used <= 1)
                    )
                    if quota_pause_s > 0 and pause_allowed:
                        label = f"{pauses_used}" if unlimited else f"{pauses_used}/{quota_pauses}"
                        wait_s = int(quota_pause_s)
                        reason = "quota still hit" if quota_error else "gog still failing silently"
                        print(
                            f"{reason} on {i}/{len(ops)}; waiting {wait_s}s then retrying (pause {label})",
                            flush=True,
                        )
                        print(f"  if you stop: {resume_cmd(slug, i)}", flush=True)
                        time.sleep(quota_pause_s)
                        attempt = 0
                        continue
                print(
                    f"failed at {i}/{len(ops)}.\n{failure_details(exc)}\n"
                    f"Resume with:\n  {resume_cmd(slug, i)}",
                    file=sys.stderr,
                )
                raise
        if sleep_s and i < len(ops):
            time.sleep(sleep_s)
    moved = place_content_tabs_before_end_pair(doc_id, account)
    if moved:
        print(f"placed tabs before Launch Checklist / Live Ad Screenshots: {', '.join(moved)}", flush=True)


def resolve_doc_fill_paths(target: str) -> tuple[Path, Path, str]:
    """Resolve brief.json and intake packet paths from target identifier, path, or legacy slug."""
    p = Path(target)
    if p.is_dir():
        brief_p = p / "brief.json"
        packet_p = p / "packet.json"
        if not packet_p.exists():
            client_slug = p.parent.parent.name if p.parent.name == "briefs" else p.name
            legacy_intake = ROOT / "intake" / f"{client_slug}.json"
            packet_p = legacy_intake if legacy_intake.exists() else packet_p
        return brief_p, packet_p, p.name

    if (p.parent != Path(".")) and (ROOT / p / "brief.json").exists():
        cand = ROOT / p
        packet_p = cand / "packet.json"
        if not packet_p.exists():
            client_slug = cand.parent.parent.name if cand.parent.name == "briefs" else cand.name
            legacy_intake = ROOT / "intake" / f"{client_slug}.json"
            packet_p = legacy_intake if legacy_intake.exists() else packet_p
        return cand / "brief.json", packet_p, cand.name

    # Check under clients/<client>/briefs/<flight>
    parts = Path(target).parts
    if len(parts) >= 2:
        candidate = ROOT / "clients" / parts[0] / "briefs" / parts[1]
        if candidate.is_dir():
            packet_p = candidate / "packet.json"
            if not packet_p.exists():
                legacy_intake = ROOT / "intake" / f"{parts[0]}.json"
                packet_p = legacy_intake if legacy_intake.exists() else packet_p
            return candidate / "brief.json", packet_p, candidate.name

    # Check direct match in clients/
    client_matches = list((ROOT / "clients").glob(f"{target}/briefs/*"))
    if client_matches:
        candidate = sorted(client_matches)[0]
        packet_p = candidate / "packet.json"
        if not packet_p.exists():
            legacy_intake = ROOT / "intake" / f"{target}.json"
            packet_p = legacy_intake if legacy_intake.exists() else packet_p
        return candidate / "brief.json", packet_p, target

    # Fallback to legacy briefs/<slug>
    return ROOT / "briefs" / target / "brief.json", ROOT / "intake" / f"{target}.json", target


def main() -> int:
    parser = argparse.ArgumentParser(description="Fill a live Campaign Brief Google Doc (confirmation required to write).")
    parser.add_argument("target", help="Brief path or slug (e.g. clients/eat-clean-bro/briefs/back-to-school-2026 or eat-clean-bro)")
    parser.add_argument("--doc-id", default="", help="Google Doc id (default: intake campaign_brief_url)")
    parser.add_argument("--account", default="", help="Google account for gog (default: GOG_ACCOUNT)")
    parser.add_argument("--dry-run", action="store_true", help="Print the plan and exit (default)")
    parser.add_argument("--confirm", action="store_true", help="Required to write the live Doc")
    parser.add_argument("--allow-template", action="store_true", help="Allow writing the blank template Doc")
    parser.add_argument("--from", dest="start_from", type=int, default=1, help="1-based op to resume from (skip earlier writes)")
    parser.add_argument("--sleep", type=float, default=1.2, help="Seconds to wait between writes (Docs allows ~60 writes/min/user)")
    parser.add_argument("--retries", type=int, default=4, help="Short quota retries per write before a longer pause")
    parser.add_argument("--quota-pause", type=float, default=180.0, help="Seconds to wait after short retries are exhausted (default 180)")
    parser.add_argument("--quota-pauses", type=int, default=0, help="Max long pauses per run (0 = unlimited)")
    parser.add_argument("--no-preflight", dest="preflight", action="store_false", help="Skip live layout checks (use the static map as-is)")
    parser.add_argument("--accept-doc-layout", action="store_true", help="Write even though the live Doc structure differs from this build")
    parser.add_argument("--keep-unused", action="store_true", help="Keep tabs and platform sections this flight does not use (default: delete them)")
    parser.add_argument(
        "--no-budget",
        "--remove-budget",
        dest="no_budget",
        action="store_true",
        help="Delete the Budget Breakdown tab from the Doc and skip budget cell writes",
    )
    parser.add_argument(
        "--only-copy",
        action="store_true",
        help="Write MAds/Search/PMax/DGen/YouTube copy tabs + A/B Schedule only (skip budget, targeting, keywords assets, deletions)",
    )
    args = parser.parse_args()

    if args.confirm and args.dry_run:
        print("use either --confirm or --dry-run, not both", file=sys.stderr)
        return 2

    write = bool(args.confirm)
    fill_map = load_json(ROOT / "template/doc-fill-map.json")
    never = set(fill_map.get("never_fill_tabs") or []) | set(NEVER_FILL_TABS)

    brief_path, intake_p, slug = resolve_doc_fill_paths(args.target)
    if not brief_path.exists():
        print(f"missing {brief_path}", file=sys.stderr)
        return 1
    brief = load_json(brief_path)

    intake = load_json(intake_p) if intake_p.exists() else {}
    doc_id = args.doc_id or doc_id_from_url(intake.get("campaign_brief_url") or "")
    if not doc_id:
        print("pass --doc-id or set campaign_brief_url on the intake packet", file=sys.stderr)
        return 1
    if doc_id == TEMPLATE_DOC_ID and not args.allow_template:
        print("refusing to write the blank template Doc. Pass --allow-template to override.", file=sys.stderr)
        return 1

    if args.keep_unused:
        fill_map["remove_unused"] = False
    ops = build_ops(brief, fill_map, skip_budget=args.no_budget)
    if args.only_copy:
        ops = [op for op in ops if is_copy_only_op(op)]
    for op in ops:
        if op.tab in never:
            print(f"internal error: op targets never-fill tab {op.tab}", file=sys.stderr)
            return 1

    account = args.account or os.environ.get("GOG_ACCOUNT", "")
    notes: list[str] = []
    drift: list[str] = []
    verified = False
    if args.preflight:
        try:
            notes, drift = preflight(ops, doc_id, account, fill_map)
            verified = True
        except FileNotFoundError:
            notes = ["preflight skipped — gog not found"]
        except (subprocess.CalledProcessError, json.JSONDecodeError):
            notes = ["preflight skipped — could not read the live Doc layout"]
        if verified and not drift:
            notes.append("live Doc structure matches this build")
    if args.only_copy:
        notes.append(f"only-copy: {len(ops)} ops (ad copy tabs + A/B; budget/targeting/assets skipped)")
    print_plan(ops, doc_id, slug, notes)
    if not write:
        return 0

    if args.preflight and not verified:
        print(
            "refusing to write: could not re-read the live Doc to confirm its structure.\n"
            "Fix access (or pass --no-preflight to write against the static map anyway).",
            file=sys.stderr,
        )
        return 3
    if drift and not args.accept_doc_layout:
        print(
            f"refusing to write: the live Doc structure does not match this build ({len(drift)} differences).",
            file=sys.stderr,
        )
        for line in drift:
            print(f"  - {line}", file=sys.stderr)
        print(
            "\nNothing was written. Review the Doc, then re-run with --accept-doc-layout to\n"
            "write the ops that do line up (SKIP ops stay unwritten).",
            file=sys.stderr,
        )
        return 3

    print("CONFIRMATION RECEIVED — writing live Doc (Launch Checklist and Ad Previews untouched).")
    try:
        apply_ops(
            ops,
            doc_id,
            account,
            slug=slug,
            start_from=args.start_from,
            sleep_s=args.sleep,
            retries=args.retries,
            quota_pause_s=args.quota_pause,
            quota_pauses=args.quota_pauses,
        )
    except FileNotFoundError:
        print("gog not found — brew install gogcli", file=sys.stderr)
        return 1
    except subprocess.CalledProcessError as exc:
        print(failure_details(exc), file=sys.stderr)
        return 1
    print(f"done. {len(ops)} writes → https://docs.google.com/document/d/{doc_id}/edit")
    return 0


if __name__ == "__main__":
    sys.exit(main())
