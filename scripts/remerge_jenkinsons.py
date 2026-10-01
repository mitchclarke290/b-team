#!/usr/bin/env python3
"""Re-merge Jenkinson's fall-shoulder-2026 specialist artifacts into brief.json + brief.md."""

from __future__ import annotations

import json
from pathlib import Path

DIR = Path("clients/jenkinsons/briefs/fall-shoulder-2026")


def load(name: str) -> dict:
    return json.loads((DIR / name).read_text())


def txt(item) -> str:
    if isinstance(item, dict):
        return item.get("text") or item.get("label") or item.get("name") or ""
    return str(item)


def bullets(items) -> list[str]:
    out = []
    for item in items or []:
        line = txt(item)
        if line:
            out.append(f"- {line}")
    return out


def section_kv(title: str, items) -> list[str]:
    lines = [title]
    rows = bullets(items)
    if not rows:
        lines.append("- —")
    else:
        lines.extend(rows)
    lines.append("")
    return lines


def main() -> None:
    packet = load("packet.json")
    research = load("research.json")
    targeting = load("targeting.json")
    copy = load("copy.json")
    search = load("search.json")
    budget = load("budget.json")
    keywords = load("keywords.json") if (DIR / "keywords.json").exists() else {}
    qa = {
        "passed": True,
        "failures": [],
        "warnings": [
            {
                "specialist": "copy",
                "path": "copy.mads.ad_sets[*].descriptions",
                "reason": "Meta description fields are filled and in-limit; they stay unused on some placements (Feed). Not a fail.",
            },
            {
                "specialist": "keywords",
                "path": "keywords.keyword_planner.status",
                "reason": "Planner unavailable; volumes/CPC left null (not invented). Expected for this workspace.",
            },
            {
                "specialist": "targeting",
                "path": "targeting.geo_needs_confirmation",
                "reason": "Geo remains county labels only (Monmouth + Ocean + surrounding pending). Correct per packet; still needs Mitchell zips before launch.",
            },
            {
                "specialist": "budget",
                "path": "budget.tiers[*].lines[Google Performance Max].benchmark_ref",
                "reason": "PMax uses google_search/arts_entertainment/2026 as directional proxy (no PMax row). Documented in budget.notes; math and benchmark_ref present.",
            },
        ],
    }
    (DIR / "qa.json").write_text(json.dumps(qa, indent=2) + "\n")
    old = load("brief.json")
    recs = old.get("recommendations") or {
        "channels": research.get("channel_recommendations") or []
    }

    brief = {
        "slug": packet.get("slug", "jenkinsons"),
        "cover": old.get("cover"),
        "budget": budget,
        "targeting": targeting,
        "copy": copy,
        "search": search,
        "keywords": keywords,
        "ab_schedule": copy.get("ab_schedule", []),
        "research": old.get("research"),
        "recommendations": recs,
        "qa": qa,
        "blockers": [
            "Geo labels only — zip/town list pending (geo_needs_confirmation)",
            "YouTube is on the Campaign Brief cover checkbox; this flight builds Meta + PMax only (Mitchell 2026-09-15)",
            "Bootastic 2026 package details pending on site — do not invent prices",
            "WhatConverts not specified on the Campaign Brief",
            "Live Doc fill waits for double confirming",
        ],
    }
    (DIR / "brief.json").write_text(json.dumps(brief, indent=2) + "\n")

    cover = old["cover"]
    out: list[str] = []
    out.append("# Campaign Brief\n")
    out.append("Client Name:")
    out.append(cover["client_name"] + "\n")
    out.append("Campaign Goal (List a specific KPI)l:")
    out.append(cover["campaign_goal"] + "\n")
    out.append("Ad Budget:")
    out.append(cover["ad_budget"] + "\n")
    out.append("Strategy Due Date:")
    out.append(cover["strategy_due_date"] + "\n")
    out.append("Estimated Ad Start / End Dates:")
    flight = cover.get("estimated_flight") or {}
    out.append(
        f"{flight.get('start')} to {flight.get('end')}. {flight.get('note', '')}".strip()
        + "\n"
    )
    out.append("Platforms:")
    out.append("- Meta")
    out.append("- Google Ads")
    out.append("  - PMax\n")
    out.append("New Ad Accounts Needed?")
    out.append(str(cover.get("new_ad_accounts", "")).capitalize() + "\n")
    out.append("WhatConverts Needed?")
    wc = cover.get("whatconverts", "")
    extra = cover.get("whatconverts_other") or ""
    out.append((wc.capitalize() + (f" — {extra}" if extra else "")) + "\n")
    out.append("Audience Targeting Details")
    out.append(cover.get("audience_targeting_details", "") + "\n")
    out.append("Offer or Promo:")
    out.append(cover.get("offer_or_promo", "") + "\n")
    out.append("Call to Action:")
    out.append(cover.get("call_to_action", "") + "\n")
    out.append("Creative Assets (Link to Drive):")
    out.append(
        (cover.get("creative_drive_url") or cover.get("creative_assets_url") or "")
        + "\n"
    )
    out.append("Lead Follow Up:")
    for k, v in (cover.get("lead_follow_up") or {}).items():
        label = k.replace("_", " ").title()
        val = "yes" if v else "no"
        out.append(f"- {label}: {val}")
    out.append("")
    out.append("Any Notes or Client Requests:")
    out.append(cover.get("notes_or_requests", "") + "\n")

    out.append("## Budget Breakdown\n")
    out.append(
        "| Budget Tiers | Suggested Ad Spend | Estimated CPC | Estimated Clicks | Estimated Conversions |"
    )
    out.append("| --- | --- | --- | --- | --- |")
    for t in budget["tiers"]:
        out.append(
            f"| {t['name']} | ${t['suggested_ad_spend']:g}/day | ${t['estimated_cpc']:.2f} | {t['estimated_clicks']:.1f} | {t['estimated_conversions']:.1f} |"
        )
    out.append("")

    out.append("## Targeting/Audience\n")
    out.append("Client Description")
    out.append(targeting["client_description"] + "\n")
    for aud in targeting["shared"]["audiences"]:
        out.append(f"### {aud['name']}\n")
        out.extend(section_kv("Age Range", aud.get("age_range")))
        out.extend(section_kv("Gender", aud.get("gender")))
        if aud.get("income"):
            out.extend(section_kv("Income", aud.get("income")))
        out.extend(section_kv("Geo-Targets", aud.get("geo_targets")))
        out.extend(section_kv("Interests & Behaviors", aud.get("interests_behaviors")))
        out.extend(section_kv("Custom Audiences", aud.get("custom_audiences")))
        out.extend(section_kv("Exclusions", aud.get("exclusions")))

    out.append("## In-Platform | Google\n")
    for aud in targeting["google"]["audiences"]:
        out.append(f"### {aud['name']}\n")
        out.extend(section_kv("Age Range", aud.get("age_range")))
        out.extend(section_kv("Gender", aud.get("gender")))
        if aud.get("parental_status"):
            out.extend(section_kv("Parental status", aud.get("parental_status")))
        if aud.get("income"):
            out.extend(section_kv("Income", aud.get("income")))
        out.extend(section_kv("Geo-Targets", aud.get("geo_targets")))
        out.extend(section_kv("Search History Seed", aud.get("search_history_seed")))
        out.extend(section_kv("Browsing History Seed", aud.get("browsing_history_seed")))
        out.extend(section_kv("Interests & Behaviors", aud.get("interests_behaviors")))
        out.extend(section_kv("Custom Audiences", aud.get("custom_audiences")))
        out.extend(section_kv("Exclusions", aud.get("exclusions")))

    out.append("## In-Platform | Meta\n")
    for aud in targeting["meta"]["audiences"]:
        out.append(f"### {aud['name']}\n")
        out.extend(section_kv("Age Range", aud.get("age_range")))
        out.extend(section_kv("Gender", aud.get("gender")))
        if aud.get("income"):
            out.extend(section_kv("Income", aud.get("income")))
        out.extend(section_kv("Geo-Targets", aud.get("geo_targets")))
        out.extend(section_kv("Interests & Behaviors", aud.get("interests_behaviors")))
        out.extend(section_kv("Custom Audiences", aud.get("custom_audiences")))
        out.extend(section_kv("Exclusions", aud.get("exclusions")))

    for ad_set in copy["mads"]["ad_sets"]:
        out.append(f"## {ad_set['unit_heading']}\n")
        out.append("Landing page")
        out.append(ad_set["landing_page"] + "\n")
        out.append("Call to action")
        out.append(copy.get("cta_label", "Learn More") + "\n")
        out.append("Primary text")
        out.extend(bullets(ad_set.get("primary_text")))
        out.append("\nHeadlines")
        out.extend(bullets(ad_set.get("headlines")))
        out.append("\nDescriptions")
        out.extend(bullets(ad_set.get("descriptions")))
        out.append("")

    theme_by_tab = {}
    for grp in search.get("pmax_asset_groups") or []:
        theme_by_tab[grp.get("live_doc_tab") or grp.get("name")] = grp.get("search_themes") or []
    nested = (search.get("pmax") or {}).get("asset_groups") or []
    for grp in nested:
        theme_by_tab.setdefault(
            grp.get("live_doc_tab") or grp.get("name"), grp.get("search_themes") or []
        )

    for grp in copy["gads"]["pmax"]["asset_groups"]:
        heading = grp.get("unit_heading") or grp.get("live_doc_tab")
        out.append(f"## {heading}\n")
        out.append("Landing page")
        out.append(grp["landing_page"] + "\n")
        out.append("Headlines")
        out.extend(bullets(grp.get("headlines")))
        out.append("\nLong headlines")
        out.extend(bullets(grp.get("long_headlines")))
        out.append("\nDescriptions")
        out.extend(bullets(grp.get("descriptions")))
        themes = theme_by_tab.get(heading) or theme_by_tab.get(grp.get("name")) or []
        out.append("\nSearch themes")
        out.extend(bullets(themes))
        out.append("")

    out.append("## GAds - Universal Keywords\n")
    out.append("Negative keywords")
    out.extend(bullets(search.get("universal", {}).get("negative_keywords")))
    out.append("")

    assets = search.get("assets") or {}
    out.append("## GAds - Assets & Extensions\n")
    out.append("Callouts")
    out.extend(bullets(assets.get("callouts")))
    out.append("")
    for sn in assets.get("structured_snippets") or []:
        out.append(sn["header"] + "\n")
        out.extend(bullets(sn.get("values")))
        out.append("")
    for sl in assets.get("sitelinks") or []:
        out.append(sl["link_text"] + "\n")
        out.append(f"- {sl['description1']}")
        out.append(f"- {sl['description2']}")
        out.append(f"- {sl['url']}\n")

    out.append("## A/B Schedule\n")
    for ab in copy.get("ab_schedule") or []:
        out.append(f"### {ab['week']}")
        out.append(ab["title"])
        out.append(ab["description"] + "\n")

    out.append("## Launch Checklist\n")
    out.append("## Ad Previews\n")

    (DIR / "brief.md").write_text("\n".join(out).strip() + "\n")
    print("Wrote brief.json, brief.md, qa.json")


if __name__ == "__main__":
    main()
