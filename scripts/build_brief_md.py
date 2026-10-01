#!/usr/bin/env python3
"""Merge espresso-mio flight-1 specialist artifacts into brief.json + brief.md."""

from __future__ import annotations

import json
from pathlib import Path

DIR = Path("clients/espresso-mio/briefs/flight-1")


def load(name: str) -> dict:
    return json.loads((DIR / name).read_text())


def txt(item) -> str:
    if isinstance(item, dict):
        return item.get("text") or item.get("label") or item.get("name") or ""
    return str(item)


def bullets(items, prefix="- ") -> list[str]:
    out = []
    for item in items or []:
        line = txt(item) if not isinstance(item, str) else item
        if line:
            out.append(f"{prefix}{line}")
    return out


def kw_line(item) -> str:
    if isinstance(item, str):
        return f"- {item}"
    text = item.get("text") or ""
    match = (item.get("match") or "").upper()
    if match == "EXACT":
        return f"- [{text}]"
    if match == "PHRASE":
        return f'- "{text}"'
    return f"- {text}"


def labels(items) -> list[str]:
    out = []
    for item in items or []:
        if isinstance(item, dict):
            out.append(item.get("label") or item.get("name") or txt(item))
        else:
            out.append(str(item))
    return [x for x in out if x]


def section_list(title: str, items) -> list[str]:
    lines = [title]
    if not items:
        lines.append("- —")
        lines.append("")
        return lines
    if not isinstance(items, list):
        items = [items]
    for item in items:
        if isinstance(item, dict):
            line = item.get("label") or item.get("name") or item.get("text") or txt(item)
        else:
            line = str(item)
        if line:
            lines.append(f"- {line}")
    if len(lines) == 1:
        lines.append("- —")
    lines.append("")
    return lines


def merge_json() -> dict:
    existing = load("brief.json")
    packet = load("packet.json")
    research = load("research.json")
    targeting = load("targeting.json")
    copy = load("copy.json")
    search = load("search.json")
    budget = load("budget.json")
    qa = load("qa.json")

    recs = existing.get("recommendations") or {}
    channels = research.get("channel_recommendations") or recs.get("channels") or []
    recommendations = {
        "channels": channels,
        "posted_to_slack": True,
    }

    cover = existing.get("cover") or {}
    platforms = cover.get("platforms") or {}
    gtypes = packet.get("google_campaign_types") or {}
    gads = platforms.get("google_ads") or {}
    gads.update(
        {
            "enabled": True,
            "search": bool(gtypes.get("search")),
            "pmax": bool(gtypes.get("pmax")),
            "dgen": bool(gtypes.get("dgen")),
            "youtube": bool(gtypes.get("youtube")),
        }
    )
    packet_platforms = set(packet.get("platforms") or [])
    platforms["meta"] = "meta" in packet_platforms
    platforms["google_ads"] = gads
    platforms["linkedin"] = "linkedin" in packet_platforms
    platforms["tiktok"] = "tiktok" in packet_platforms
    platforms["lsa"] = "lsa" in packet_platforms
    cover["platforms"] = platforms
    cover.setdefault("client_name", packet.get("client_name"))
    cover.setdefault("ad_budget", (packet.get("budget_range") or {}).get("label"))
    cover.setdefault("campaign_goal", packet.get("campaign_goal"))
    cover.setdefault("strategy_due_date", packet.get("strategy_due_date"))
    cover.setdefault("estimated_flight", packet.get("estimated_flight") or {})
    cover.setdefault("new_ad_accounts", packet.get("new_ad_accounts"))
    cover.setdefault("whatconverts", packet.get("whatconverts"))
    cover.setdefault("offer_or_promo", packet.get("offer"))
    cover.setdefault("call_to_action", packet.get("call_to_action"))
    cover.setdefault("creative_assets_url", packet.get("creative_assets_url"))
    cover.setdefault("lead_follow_up", packet.get("lead_follow_up"))

    merged = {
        "$schema": "template/output-schema.json",
        "slug": "espresso-mio",
        "cover": cover,
        "budget": budget,
        "targeting": targeting,
        "copy": copy,
        "search": search,
        "qa": qa,
        "recommendations": recommendations,
        "geo_needs_confirmation": True,
    }
    (DIR / "brief.json").write_text(json.dumps(merged, indent=2) + "\n")
    return merged


def write_md(brief: dict) -> None:
    cover = brief["cover"]
    budget = brief["budget"]
    targeting = brief["targeting"]
    copy = brief["copy"]
    search = brief["search"]
    lines: list[str] = []

    lines.append("# Campaign Brief")
    lines.append("")
    lines.append("Client Name:")
    lines.append(cover.get("client_name", "Espresso Mio"))
    lines.append("")
    lines.append("Campaign Goal (List a specific KPI)l:")
    lines.append(cover.get("campaign_goal", ""))
    lines.append("")
    lines.append("Ad Budget:")
    lines.append(cover.get("ad_budget", ""))
    lines.append("")
    lines.append("Strategy Due Date:")
    lines.append(cover.get("strategy_due_date", ""))
    lines.append("")
    flight = cover.get("estimated_flight") or {}
    start = flight.get("start") or ""
    end = flight.get("end") or ""
    lines.append("Estimated Ad Start / End Dates:")
    if end:
        lines.append(f"{start} to {end}. Ads should be launched Monday-Thursday for quality assurance.")
    else:
        lines.append(f"{start}. Ads should be launched Monday-Thursday for quality assurance.")
    lines.append("")
    platforms = cover.get("platforms") or {}
    gads_flags = platforms.get("google_ads") or {}
    lines.append("Platforms:")
    if platforms.get("linkedin"):
        lines.append("- LinkedIn")
    if gads_flags.get("enabled"):
        lines.append("- Google Ads")
        if gads_flags.get("search"):
            lines.append("  - Search")
        if gads_flags.get("pmax"):
            lines.append("  - Performance Max")
        if gads_flags.get("dgen"):
            lines.append("  - Demand Gen")
        if gads_flags.get("youtube"):
            lines.append("  - YouTube")
    if platforms.get("meta"):
        lines.append("- Meta")
    lines.append("")
    lines.append("New Ad Accounts Needed?")
    lines.append((cover.get("new_ad_accounts") or "").capitalize())
    lines.append("")
    lines.append("WhatConverts Needed?")
    lines.append((cover.get("whatconverts") or "").capitalize())
    lines.append("")
    lines.append("Audience Targeting Details")
    lines.append(cover.get("audience_targeting_details") or "")
    lines.append("")
    lines.append("Offer or Promo:")
    lines.append(cover.get("offer_or_promo") or "")
    lines.append("")
    lines.append("Call to Action:")
    lines.append(cover.get("call_to_action") or "")
    lines.append("")
    lines.append("Creative Assets (Link to Drive):")
    lines.append(cover.get("creative_assets_url") or "")
    lines.append("")
    lines.append("Lead Follow Up:")
    lfu = cover.get("lead_follow_up") or {}
    lines.append(f"- Retargeting Ad: {'yes' if lfu.get('retargeting_ad') else 'no'}")
    lines.append(f"- Email Automation: {'yes' if lfu.get('email_automation') else 'no'}")
    lines.append(f"- SMS Automation: {'yes' if lfu.get('sms_automation') else 'no'}")
    lines.append("")
    lines.append("Any Notes or Client Requests:")
    lines.append(cover.get("notes_or_requests") or "")
    lines.append("")

    lines.append("## Budget Breakdown")
    lines.append("")
    lines.append("| Budget Tiers | Suggested Ad Spend | Estimated CPC | Estimated Clicks | Estimated Conversions |")
    lines.append("| --- | --- | --- | --- | --- |")
    def write_budget_table(tiers: list) -> None:
        for t in tiers or []:
            spend = f"${t.get('suggested_ad_spend', 0):,.2f}/mo"
            cpc = f"${t.get('estimated_cpc', 0):.2f}"
            clicks = f"{t.get('estimated_clicks', 0):,.1f}"
            conv = f"{t.get('estimated_conversions', 0):,.1f}"
            lines.append(f"| {t.get('name')} | {spend} | {cpc} | {clicks} | {conv} |")

    write_budget_table(budget.get("tiers"))
    if budget.get("tiers_expansion"):
        lines.append("")
        lines.append("| Budget Tiers | Suggested Ad Spend | Estimated CPC | Estimated Clicks | Estimated Conversions |")
        lines.append("| --- | --- | --- | --- | --- |")
        write_budget_table(budget.get("tiers_expansion"))
    lines.append("")

    lines.append("## Targeting/Audience")
    lines.append("")
    table = targeting.get("client_description_table") or {}
    rows = [
        ("age_range", "Age Range"),
        ("gender", "Gender"),
        ("income", "Income"),
        ("geo_targets", "Geo-Targets"),
        ("interests_behaviors", "Interests & Behaviors"),
        ("exclusions", "Exclusions"),
        ("notes", "Notes"),
    ]
    lines.append("| Parameter | Client Description |")
    lines.append("| --- | --- |")
    for field, label in rows:
        vals = labels(table.get(field))
        cell = "; ".join(vals).replace("|", "/") if vals else ""
        lines.append(f"| {label} | {cell} |")
    lines.append("")

    def write_linkedin_audience(aud: dict) -> None:
        lines.append(f"### {aud.get('name')}")
        lines.append("")
        lines.extend(section_list("Geo-Targets", aud.get("geo_targets")))
        lines.extend(section_list("Job titles", labels(aud.get("job_titles"))))
        lines.extend(section_list("Seniority", labels(aud.get("seniority"))))
        lines.extend(section_list("Industries", labels(aud.get("industries"))))
        lines.extend(section_list("Company size", labels(aud.get("company_size"))))
        if aud.get("company_match"):
            lines.extend(section_list("Company match", labels(aud.get("company_match"))))
        lines.extend(section_list("Exclusions", aud.get("exclusions")))

    linkedin = targeting.get("linkedin") or {}
    if linkedin.get("status") != "skipped" and linkedin.get("audiences"):
        lines.append("## In-Platform | LinkedIn")
        lines.append("")
        for aud in linkedin.get("audiences") or []:
            write_linkedin_audience(aud)

    lines.append("## In-Platform | Google")
    lines.append("")
    for aud in (targeting.get("google") or {}).get("audiences", []):
        lines.append(f"### {aud.get('name')}")
        lines.append("")
        lines.extend(section_list("Age Range", aud.get("age_range")))
        lines.extend(section_list("Gender", aud.get("gender")))
        if aud.get("income"):
            lines.extend(section_list("Income", aud.get("income")))
        lines.extend(section_list("Geo-Targets", aud.get("geo_targets")))
        lines.append("Search History Seed")
        for s in aud.get("search_history_seed") or []:
            lines.append(f"- {s}")
        lines.append("")
        lines.append("Browsing History Seed")
        for s in aud.get("browsing_history_seed") or []:
            lines.append(f"- {s}")
        lines.append("")
        lines.extend(section_list("Interests & Behaviors", aud.get("interests_behaviors")))
        lines.extend(section_list("Custom Audiences", aud.get("custom_audiences")))
        lines.extend(section_list("Exclusions", aud.get("exclusions")))

    lines.append("## In-Platform | Meta")
    lines.append("")
    for aud in (targeting.get("meta") or {}).get("audiences", []):
        lines.append(f"### {aud.get('name')}")
        lines.append("")
        if aud.get("age_min") is not None:
            lines.append("Age Range")
            lines.append(f"- {aud.get('age_min')}–{aud.get('age_max')}")
            lines.append("")
        elif aud.get("age_range"):
            lines.extend(section_list("Age Range", aud.get("age_range")))
        lines.extend(section_list("Gender", aud.get("gender") if isinstance(aud.get("gender"), list) else [aud.get("gender") or "All"]))
        if aud.get("income"):
            lines.extend(section_list("Income", aud.get("income")))
        lines.extend(section_list("Geo-Targets", aud.get("geo_targets")))
        lines.extend(section_list("Interests & Behaviors", aud.get("interests_behaviors")))
        lines.extend(section_list("Custom Audiences", aud.get("custom_audiences")))
        lines.extend(section_list("Exclusions", aud.get("exclusions")))

    def match_search_group(ag: dict) -> dict:
        groups = search.get("ad_groups") or []
        name = ag.get("name") or ""
        theme = ag.get("theme") or ""
        by_name = {g.get("name"): g for g in groups}
        if name in by_name:
            return by_name[name]
        cafe = "Cafe" in name or "Cafe" in theme or "Independent Cafe" in name
        facility = "Facility" in name or "Facility" in theme or "Commercial & Facility" in name
        preventative = "Preventative" in name or "Preventative" in theme
        emergency = "Emergency" in name or "Emergency" in theme
        for sg in groups:
            sn = sg.get("name") or ""
            if preventative and "Preventative" not in sn:
                continue
            if emergency and "Emergency" not in sn:
                continue
            if cafe and "Independent Cafe" in sn:
                return sg
            if facility and "Commercial & Facility" in sn:
                return sg
        return {}

    def match_pmax_themes(asset: dict) -> list:
        audience = asset.get("audience") or asset.get("name") or ""
        for group in (search.get("pmax") or {}).get("asset_groups") or []:
            if group.get("audience") == audience or audience in (group.get("name") or ""):
                return group.get("search_themes") or []
        return search.get("search_themes") or []

    fixed = copy.get("fixed") or {}
    if fixed.get("status") != "skipped" and fixed.get("variants"):
        lines.append("## Fixed Ad Copy")
        lines.append("")
        lines.append("Landing page")
        lines.append(fixed.get("landing_page") or "")
        lines.append("")
        for variant in fixed.get("variants") or []:
            lines.append("Headline")
            lines.extend(bullets([variant.get("headline")]))
            lines.append("")
            lines.append("Description")
            lines.extend(bullets([variant.get("description")]))
            lines.append("")
            lines.append("Ad copy")
            lines.extend(bullets([variant.get("ad_copy")]))
            lines.append("")
            if variant.get("creative_text"):
                lines.append("Creative text")
                lines.extend(bullets([variant.get("creative_text")]))
                lines.append("")

    for ad_set in (copy.get("mads") or {}).get("ad_sets", []):
        heading = ad_set.get("unit_heading") or f"MAds — {ad_set.get('name')}"
        lines.append(f"## {heading}")
        lines.append("")
        lines.append("Landing page")
        lines.append(ad_set.get("landing_page") or "")
        lines.append("")
        lines.append("Call to action")
        lines.append("Contact Us")
        lines.append("")
        lines.append("Primary text")
        lines.extend(bullets(ad_set.get("primary_text")))
        lines.append("")
        lines.append("Headlines")
        lines.extend(bullets(ad_set.get("headlines")))
        lines.append("")
        lines.append("Descriptions")
        lines.extend(bullets(ad_set.get("descriptions")))
        lines.append("")

    for ag in (copy.get("gads") or {}).get("search", {}).get("ad_groups", []):
        heading = ag.get("unit_heading") or f"Search — {ag.get('theme') or ag.get('name')}"
        lines.append(f"## {heading}")
        lines.append("")
        lines.append("Landing page")
        lines.append(ag.get("landing_page") or "")
        lines.append("")
        lines.append("Headlines")
        lines.extend(bullets(ag.get("headlines")))
        lines.append("")
        lines.append("Descriptions")
        lines.extend(bullets(ag.get("descriptions")))
        lines.append("")
        sg = match_search_group(ag)
        lines.append("Keywords")
        for k in sg.get("keywords") or []:
            lines.append(kw_line(k))
        lines.append("")
        lines.append("Negative keywords")
        for k in sg.get("negative_keywords") or []:
            lines.append(kw_line(k))
        lines.append("")

    for asset in (copy.get("gads") or {}).get("dgen", {}).get("asset_groups") or []:
        heading = asset.get("unit_heading") or f"DGen — {asset.get('audience') or asset.get('name')}"
        lines.append(f"## {heading}")
        lines.append("")
        lines.append("Landing page")
        lines.append(asset.get("landing_page") or "")
        lines.append("")
        lines.append("Headlines")
        lines.extend(bullets(asset.get("headlines")))
        lines.append("")
        lines.append("Long headlines")
        lines.extend(bullets(asset.get("long_headlines")))
        lines.append("")
        lines.append("Descriptions")
        lines.extend(bullets(asset.get("descriptions")))
        lines.append("")

    for asset in (copy.get("gads") or {}).get("pmax", {}).get("asset_groups") or []:
        heading = asset.get("unit_heading") or f"PMax — {asset.get('audience') or asset.get('name')}"
        lines.append(f"## {heading}")
        lines.append("")
        lines.append("Landing page")
        lines.append(asset.get("landing_page") or "")
        lines.append("")
        lines.append("Headlines")
        lines.extend(bullets(asset.get("headlines")))
        lines.append("")
        lines.append("Long headlines")
        lines.extend(bullets(asset.get("long_headlines")))
        lines.append("")
        lines.append("Descriptions")
        lines.extend(bullets(asset.get("descriptions")))
        lines.append("")
        lines.append("Search themes")
        for theme in match_pmax_themes(asset):
            lines.append(f"- {theme}")
        lines.append("")

    lines.append("## GAds - Universal Keywords")
    lines.append("")
    lines.append("Negative keywords")
    for k in (search.get("universal") or {}).get("negative_keywords") or []:
        lines.append(kw_line(k))
    lines.append("")

    assets = search.get("assets") or {}
    lines.append("## GAds - Assets & Extensions")
    lines.append("")
    lines.append("Callouts")
    for c in assets.get("callouts") or []:
        lines.append(f"- {txt(c)}")
    lines.append("")
    for snip in assets.get("structured_snippets") or []:
        lines.append(snip.get("header") or "Service catalog")
        lines.append("")
        for val in snip.get("values") or []:
            lines.append(f"- {val}")
        lines.append("")
    for sl in assets.get("sitelinks") or []:
        title = sl.get("link_text") or sl.get("title") or ""
        lines.append(title)
        lines.append("")
        lines.append(f"- {sl.get('description1') or sl.get('description_1') or ''}")
        lines.append(f"- {sl.get('description2') or sl.get('description_2') or ''}")
        lines.append(f"- {sl.get('url') or ''}")
        lines.append("")
    call = assets.get("call_extension") or {}
    if call:
        lines.append("Call")
        lines.append("")
        lines.append(f"- {call.get('phone_number')}")
        lines.append(f"- {call.get('schedule')}")
        lines.append("")

    lines.append("## A/B Schedule")
    lines.append("")
    for row in copy.get("ab_schedule") or []:
        week = row.get("week") or ""
        title = row.get("title") or ""
        desc = row.get("description") or ""
        lines.append(f"### {week}")
        lines.append(title)
        lines.append(desc)
        lines.append("")

    (DIR / "brief.md").write_text("\n".join(lines).rstrip() + "\n")


def main() -> None:
    brief = merge_json()
    write_md(brief)
    print("Wrote brief.json and brief.md")
    print("platforms", brief["cover"]["platforms"])
    print("meta ad sets", [a.get("name") for a in brief["copy"]["mads"]["ad_sets"]])
    print("search groups", [a.get("name") for a in brief["copy"]["gads"]["search"]["ad_groups"]])
    print("pmax groups", [a.get("name") for a in brief["copy"]["gads"].get("pmax", {}).get("asset_groups", [])])
    print("dgen groups", [a.get("name") for a in brief["copy"]["gads"].get("dgen", {}).get("asset_groups", [])])
    print("linkedin packages", [a.get("name") for a in (brief["targeting"].get("linkedin") or {}).get("audiences", [])])
    print("recs", [c.get("channel") for c in brief.get("recommendations", {}).get("channels", [])])


if __name__ == "__main__":
    main()
