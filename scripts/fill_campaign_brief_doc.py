#!/usr/bin/env python3
"""Fill a live Campaign Brief Google Doc from briefs/<slug>/brief.json via gog.

Safety:
  Default is dry-run (prints the plan, writes nothing).
  --confirm is required to mutate the Doc.
  Never fills the Launch Checklist or Ad Previews tabs.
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
NEVER_FILL_TABS = frozenset({"Launch Checklist", "Ad Previews"})
DOC_ID_RE = re.compile(r"/document/d/([a-zA-Z0-9_-]+)")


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
    lines = []
    for item in items or []:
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
# Geometry copied from the live Simply Solar Doc after Mitchell corrected the GAds
# landing-page and copy tables (Search — Solar / DGen — Homeowners, 2026-08-14).
# Total ~611.25pt is wider than the 468pt text frame and is what looks flush.
HEADER_BG = "#000000"
HEADER_TEXT = "#FFFFFF"
FULL_TABLE_WIDTH = 611.25
KEYWORD_WIDTH = 237.75
NEGATIVE_WIDTH = 237.0

MADS_TABLES = [
    {"values": [["Landing Page"], [""]], "widths": [611.2]},
    {"values": [["Primary texts", "Headlines", "Descriptions"], ["", "", ""]], "widths": [334.5, 136.5, 140.2]},
]
SEARCH_TABLES = [
    {"values": [["Landing Page"], [""]], "widths": [FULL_TABLE_WIDTH]},
    {"values": [["Short Headlines", "Descriptions"], ["", ""]], "widths": [195.75, 415.5]},
    {"values": [["Keywords"], [""]], "widths": [KEYWORD_WIDTH]},
    {"values": [["Negative Keywords"], [""]], "widths": [NEGATIVE_WIDTH]},
]
DGEN_TABLES = [
    {"values": [["Landing Page"], [""]], "widths": [FULL_TABLE_WIDTH]},
    {"values": [["Short Headlines", "Long Headlines", "Descriptions"], ["", "", ""]], "widths": [191.25, 214.5, 205.5]},
]


def strip_unit_label(name: str) -> str:
    return re.sub(r"^(Ad set|Ad group):\s*", "", (name or "").strip(), flags=re.I)


def after_pipe(name: str) -> str:
    if "|" in (name or ""):
        return name.split("|", 1)[1].strip()
    return (name or "").strip()


def mads_tab_title(aset: dict) -> str:
    return f"MAds — {strip_unit_label(aset.get('name') or aset.get('audience') or 'Ad set')}"


def search_tab_title(group: dict) -> str:
    name = group.get("name") or ""
    theme = after_pipe(name) or strip_unit_label(name) or "Search"
    return f"Search — {theme}"


def dgen_tab_title(pool: dict) -> str:
    name = pool.get("name") or pool.get("ad_group") or pool.get("audience") or "Audience"
    return f"DGen — {strip_unit_label(str(name))}"


def pmax_tab_title(pool: dict) -> str:
    name = pool.get("name") or pool.get("audience") or "Audience"
    return f"PMax — {strip_unit_label(str(name))}"


def kw_lines(items, *, keywords: bool) -> str:
    if keywords:
        return bullets([{"text": fmt_kw(k)} for k in (items or [])])
    return bullets([{"text": k.get("text", k) if isinstance(k, dict) else k} for k in (items or [])])


def append_ensure(ops: list, tab: str, tables: list, rebuild: bool = False) -> None:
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


def build_ops(brief: dict, fill_map: dict) -> list[Op]:
    cover = brief.get("cover") or {}
    targeting = brief.get("targeting") or {}
    copy = brief.get("copy") or {}
    search = brief.get("search") or {}
    budget = brief.get("budget") or {}
    ab = brief.get("ab_schedule") or copy.get("ab_schedule") or []
    tabs = fill_map["tabs"]
    remove_unused = bool(fill_map.get("remove_unused", True))
    ops: list[Op] = []

    cover_tab = tabs["Campaign Brief"]
    cover_values = {
        "client_name": cover.get("client_name") or "",
        "campaign_goal": cover.get("campaign_goal") or "",
        "ad_budget": cover.get("ad_budget") or "",
        "strategy_due_date": cover.get("strategy_due_date") or "",
        "estimated_flight": flight_md(cover.get("estimated_flight") or {}),
        "platforms": platforms_md(cover),
        "new_ad_accounts": enum_other(cover.get("new_ad_accounts") or "", cover.get("new_ad_accounts_other") or ""),
        "whatconverts": enum_other(cover.get("whatconverts") or "", cover.get("whatconverts_other") or ""),
        "audience_targeting_details": cover.get("audience_targeting_details") or "",
        "offer_or_promo": cover.get("offer_or_promo") or "",
        "call_to_action": cover.get("call_to_action") or copy.get("cta_label") or "",
        "creative_assets_url": cover.get("creative_assets_url") or "",
        "lead_follow_up": lead_follow_up_md(cover.get("lead_follow_up") or {}),
        "notes_or_requests": cover.get("notes_or_requests") or "",
    }
    for key, row in cover_tab["rows"].items():
        ops.append(
            Op(
                "cell",
                "Campaign Brief",
                key,
                cover_values.get(key, ""),
                table=cover_tab["table_index"],
                row=row,
                col=cover_tab["value_col"],
            )
        )

    btab = tabs["Budget Breakdown"]
    for tier in budget.get("tiers") or []:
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
            ops.append(Op("cell", "Budget Breakdown", f"{name} {field}", values[field], table=btab["table_index"], row=row, col=col))
    if remove_unused:
        # The tab is the Good/Better/Best table only. Formulas live in budget.json.
        ops.append(Op("delete_after_table", "Budget Breakdown", "remove content below the budget table", "Math and notes belong in budget.json."))

    ttab = tabs["Targeting/Audience"]
    ops.append(
        Op(
            "insert_after",
            "Targeting/Audience",
            "client_description",
            targeting.get("client_description") or "",
            anchor=ttab["client_description_anchor"],
        )
    )

    def fill_audience_table(tab_name, table_index, rows_map, block, skip_label, platform):
        skipped = skip_if_needed(block, skip_label)
        audiences = platform_audiences(block) if not skipped else []
        for field, row in rows_map.items():
            if skipped:
                content = skipped if field == next(iter(rows_map)) else ""
            else:
                content = audience_field(audiences, field)
            ops.append(
                Op(
                    "cell",
                    tab_name,
                    f"{skip_label} {field}",
                    content,
                    table=table_index,
                    row=row,
                    col=2,
                    platform=platform,
                    field=field,
                )
            )

    platform_specs = [
        ("shared", ttab["tables"]["shared"], ttab["shared_meta_tiktok_rows"], targeting.get("shared") or {}, "shared"),
        ("linkedin", ttab["tables"]["linkedin"], ttab["linkedin_rows"], targeting.get("linkedin") or {}, "LinkedIn"),
        ("google", ttab["tables"]["google"], ttab["google_rows"], targeting.get("google") or {}, "Google"),
        ("lsa", ttab["tables"]["lsa"], ttab["lsa_rows"], targeting.get("lsa") or {}, "LSA"),
        ("meta", ttab["tables"]["meta"], ttab["shared_meta_tiktok_rows"], targeting.get("meta") or {}, "Meta"),
        ("tiktok", ttab["tables"]["tiktok"], ttab["shared_meta_tiktok_rows"], targeting.get("tiktok") or {}, "TikTok"),
    ]
    # Removals run before the writes below: deleting a section shifts every later table index.
    if remove_unused:
        for key, _table, _rows, block, label in platform_specs:
            if key == "shared" or not skip_if_needed(block, label):
                continue
            ops.append(
                Op(
                    "delete_section",
                    "Targeting/Audience",
                    f"remove {label} section",
                    f"In-Platform | {label} (not on this flight)",
                    platform=key,
                    heading=f"In-Platform | {label}",
                )
            )
    for key, table_index, rows_map, block, label in platform_specs:
        if key != "shared" and skip_if_needed(block, label):
            if not remove_unused:
                fill_audience_table("Targeting/Audience", table_index, rows_map, block, label, key)
            continue
        fill_audience_table("Targeting/Audience", table_index, rows_map, block, label, key)

    fixed = copy.get("fixed") or {}
    ftab = tabs["Fixed Ad Copy"]
    if fixed.get("status") == "skipped" or not (fixed.get("variants") or []):
        if remove_unused:
            ops.append(Op("delete_tab", "Fixed Ad Copy", "remove unused tab", "Fixed ad copy is only produced for LinkedIn and TikTok."))
    else:
        ops.append(
            Op(
                "cell",
                "Fixed Ad Copy",
                "landing_page",
                fixed.get("landing_page") or "",
                table=ftab["landing_page_table"],
                row=ftab["landing_page_row"],
                col=ftab["landing_page_col"],
            )
        )

    mads = copy.get("mads") or {}
    ad_sets = mads.get("ad_sets") or ([mads] if mads.get("primary_text") else [])
    units_cfg = fill_map.get("copy_units") or {}
    # Copy lives on one child tab per ad set / ad group, so the generic template tabs are dead weight.
    for tab in units_cfg.get("unused_template_tabs") or []:
        if remove_unused:
            ops.append(Op("delete_tab", tab, "remove unused tab", "Copy lives on the child tabs under Ad Copy."))
    plat = cover.get("platforms") or {}
    gplat = plat.get("google_ads") or {}
    if plat.get("meta", True):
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
    ad_groups = search.get("ad_groups") or ([search["ad_group"]] if search.get("ad_group") else [])

    search_hl = search_pool.get("headlines") or search_pool.get("short_headlines")
    search_desc = search_pool.get("descriptions")
    if gplat.get("search", bool(ad_groups)):
        for group in ad_groups:
            tab = search_tab_title(group)
            append_ensure(ops, tab, SEARCH_TABLES)
            landing = group.get("landing_page") or search_pool.get("landing_page") or gads.get("landing_page") or ""
            ops.append(Op("cell", tab, "landing_page", landing, table=1, row=2, col=1))
            ops.append(Op("cell", tab, "short_headlines", copy_lines(search_hl), table=2, row=2, col=1))
            ops.append(Op("cell", tab, "descriptions", copy_lines(search_desc), table=2, row=2, col=2))
            ops.append(Op("cell", tab, "keywords", kw_lines(group.get("keywords"), keywords=True), table=3, row=2, col=1))
            ops.append(Op("cell", tab, "negative_keywords", kw_lines(group.get("negative_keywords"), keywords=False), table=4, row=2, col=1))

    if gplat.get("dgen", bool(dgen_pool)) and dgen_pool:
        tab = dgen_tab_title(dgen_pool)
        append_ensure(ops, tab, DGEN_TABLES)
        ops.append(Op("cell", tab, "landing_page", dgen_pool.get("landing_page") or gads.get("landing_page") or "", table=1, row=2, col=1))
        ops.append(Op("cell", tab, "short_headlines", copy_lines(dgen_pool.get("headlines") or dgen_pool.get("short_headlines")), table=2, row=2, col=1))
        ops.append(Op("cell", tab, "long_headlines", copy_lines(dgen_pool.get("long_headlines"), title_case=True), table=2, row=2, col=2))
        ops.append(Op("cell", tab, "descriptions", copy_lines(dgen_pool.get("descriptions")), table=2, row=2, col=3))

    if gplat.get("pmax") and pmax_pool:
        tab = pmax_tab_title(pmax_pool)
        append_ensure(ops, tab, DGEN_TABLES)
        ops.append(Op("cell", tab, "landing_page", pmax_pool.get("landing_page") or gads.get("landing_page") or "", table=1, row=2, col=1))
        ops.append(Op("cell", tab, "short_headlines", copy_lines(pmax_pool.get("headlines") or pmax_pool.get("short_headlines")), table=2, row=2, col=1))
        ops.append(Op("cell", tab, "long_headlines", copy_lines(pmax_pool.get("long_headlines"), title_case=True), table=2, row=2, col=2))
        ops.append(Op("cell", tab, "descriptions", copy_lines(pmax_pool.get("descriptions")), table=2, row=2, col=3))

    univ = search.get("universal") or {}
    utab = tabs["GAds - Universal Keywords"]
    univ_pos = bullets([{"text": fmt_kw(k)} for k in univ.get("keywords") or []])
    univ_neg = bullets([{"text": k.get("text", k) if isinstance(k, dict) else k} for k in univ.get("negative_keywords") or []])
    ops.append(Op("cell", "GAds - Universal Keywords", "keywords", univ_pos, table=utab["keywords_table"], row=utab["keywords_row"], col=1))
    ops.append(Op("cell", "GAds - Universal Keywords", "negative_keywords", univ_neg, table=utab["negatives_table"], row=utab["negatives_row"], col=1))

    assets = search.get("assets") or {}
    atab = tabs["GAds - Assets & Extensions"]
    # These cells mix a plain title with a bullet list. Replacement text inherits the
    # bold/bullet styling already in the cell, so clear it before writing.
    ops.append(Op("cell", "GAds - Assets & Extensions", "callouts", bullets(assets.get("callouts")), table=atab["table_index"], row=atab["rows"]["callouts"], col=atab["value_col"], reset_style=True))
    ops.append(Op("cell", "GAds - Assets & Extensions", "structured_snippets", snippets_md(assets.get("structured_snippets") or []), table=atab["table_index"], row=atab["rows"]["structured_snippets"], col=atab["value_col"], reset_style=True))
    ops.append(Op("cell", "GAds - Assets & Extensions", "sitelinks", sitelinks_md(assets.get("sitelinks") or []), table=atab["table_index"], row=atab["rows"]["sitelinks"], col=atab["value_col"], reset_style=True))

    stab = tabs["A/B Schedule"]
    by_week = {item.get("week"): item for item in ab}
    for week, row in stab["week_rows"].items():
        item = by_week.get(week) or {}
        ops.append(Op("cell", "A/B Schedule", f"{week} title", item.get("title") or "", table=stab["table_index"], row=row, col=stab["cols"]["title"]))
        ops.append(Op("cell", "A/B Schedule", f"{week} description", item.get("description") or "", table=stab["table_index"], row=row, col=stab["cols"]["description"]))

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
        if tab in tables_by_tab:
            drift.extend(header_drift(tab, tables_by_tab[tab], expected))

    for op in ops:
        if op.kind in ("ensure_tab", "ensure_tables"):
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
    print("skip: Launch Checklist, Ad Previews")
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
    return any(s in text for s in ("quota", "rate limit", "429", "resource_exhausted", "userratelimit"))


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
    proc = run_gog(["docs", "list-tabs", doc_id, "-j", "--results-only"], account)
    titles = flatten_tab_titles(json.loads(proc.stdout or "null"))
    if op.tab in titles:
        return
    args = ["docs", "add-tab", doc_id, f"--title={op.tab}"]
    parent = op.kwargs.get("parent")
    if parent and parent in titles:
        args.append(f"--parent-tab={parent}")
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
        )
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
    # gog only takes text styling one cell at a time.
    for col in range(1, cols + 1):
        run_gog(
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
        )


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


def main() -> int:
    parser = argparse.ArgumentParser(description="Fill a live Campaign Brief Google Doc (confirmation required to write).")
    parser.add_argument("slug")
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
    args = parser.parse_args()

    if args.confirm and args.dry_run:
        print("use either --confirm or --dry-run, not both", file=sys.stderr)
        return 2

    write = bool(args.confirm)
    fill_map = load_json(ROOT / "template/doc-fill-map.json")
    never = set(fill_map.get("never_fill_tabs") or []) | set(NEVER_FILL_TABS)

    brief_path = ROOT / "briefs" / args.slug / "brief.json"
    if not brief_path.exists():
        print(f"missing {brief_path}", file=sys.stderr)
        return 1
    brief = load_json(brief_path)

    intake_p = ROOT / "intake" / f"{args.slug}.json"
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
    ops = build_ops(brief, fill_map)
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
    print_plan(ops, doc_id, args.slug, notes)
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
            slug=args.slug,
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
