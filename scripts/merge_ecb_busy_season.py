#!/usr/bin/env python3
"""Merge Eat Clean Bro busy-season-2026 specialist artifacts into brief.json + brief.md."""

from __future__ import annotations

import json
from pathlib import Path

DIR = Path(__file__).resolve().parents[1] / "clients/eat-clean-bro/briefs/busy-season-2026"


def load(name: str) -> dict:
    return json.loads((DIR / name).read_text())


def txt(item) -> str:
    if isinstance(item, dict):
        return item.get("text") or item.get("label") or item.get("name") or ""
    return str(item)


def bullets(items) -> list[str]:
    out = []
    for item in items or []:
        line = txt(item) if not isinstance(item, str) else item
        if line:
            out.append(f"- {line}")
    return out


def heading_list(title: str, items) -> list[str]:
    lines = [title]
    rows = bullets(items)
    lines.extend(rows or ["- —"])
    lines.append("")
    return lines


def main() -> None:
    packet = load("packet.json")
    research = load("research.json")
    targeting = load("targeting.json")
    copy = load("copy.json")
    search = load("search.json")
    budget = load("budget.json")
    qa = load("qa.json")

    recs = []
    for row in research.get("channel_recommendations") or []:
        recs.append(
            {
                "channel": row.get("channel"),
                "suggested_budget": row.get("suggested_budget_share"),
                "rationale": row.get("rationale"),
                "source": "research.json channel_recommendations",
                "status": row.get("status", "recommendation_only"),
            }
        )

    cover = {
        "client_name": packet["client_name"],
        "campaign_goal": packet["campaign_goal"],
        "ad_budget": packet["budget_range"]["label"],
        "strategy_due_date": packet.get("strategy_due_date") or "",
        "estimated_flight": {
            "start": packet["estimated_flight"]["start"],
            "end": packet["estimated_flight"]["end"],
            "note": "Ads should be launched Monday-Thursday for quality assurance.",
        },
        "platforms": {
            "meta": True,
            "google_ads": {
                "enabled": True,
                "search": False,
                "pmax": True,
                "dgen": False,
                "youtube": False,
            },
            "linkedin": False,
            "tiktok": False,
            "reddit": False,
            "pinterest": False,
            "lsa": False,
        },
        "new_ad_accounts": "other",
        "whatconverts": "no",
        "audience_targeting_details": targeting.get("client_description") or "",
        "offer_or_promo": packet.get("offer") or "",
        "call_to_action": packet.get("call_to_action") or copy.get("cta_label") or "",
        "creative_assets_url": packet.get("creative_assets_url") or "",
        "lead_follow_up": packet.get("lead_follow_up") or {},
        "notes_or_requests": packet.get("am_notes") or "",
    }

    brief = {
        "slug": packet["slug"],
        "flight_slug": "busy-season-2026",
        "cover": cover,
        "budget": budget,
        "targeting": targeting,
        "copy": copy,
        "search": search,
        "ab_schedule": copy.get("ab_schedule") or [],
        "research": {
            "vertical": research.get("vertical"),
            "tone_of_voice": research.get("tone_of_voice"),
            "audience_packages": research.get("audience_packages"),
        },
        "recommendations": {"channels": recs, "posted_to_slack": False},
        "qa": qa,
        "blockers": [
            "geo_needs_confirmation: eastern-US state labels; zips/courier boundary pending",
            "Keyword Planner unavailable (testing CID deactivated); no invented volumes",
            "Creative pending from client",
        ],
    }
    (DIR / "brief.json").write_text(json.dumps(brief, indent=2) + "\n")

    out: list[str] = []
    out.append("# Campaign Brief\n")
    out.append("Client Name:")
    out.append(cover["client_name"] + "\n")
    out.append("Campaign Goal (List a specific KPI)l:")
    out.append(cover["campaign_goal"] + "\n")
    out.append("Ad Budget:")
    out.append(cover["ad_budget"] + "\n")
    out.append("Strategy Due Date:")
    out.append((cover["strategy_due_date"] or "—") + "\n")
    out.append("Estimated Ad Start / End Dates:")
    flight = cover["estimated_flight"]
    out.append(f"{flight['start']} to {flight['end']}. {flight['note']}\n")
    out.append("Platforms:")
    out.append("- Meta")
    out.append("- Google Ads")
    out.append("  - PMax\n")
    out.append("New Ad Accounts Needed?")
    out.append(str(cover["new_ad_accounts"]).capitalize() + "\n")
    out.append("WhatConverts Needed?")
    out.append(str(cover["whatconverts"]).capitalize() + "\n")
    out.append("Audience Targeting Details")
    out.append(cover["audience_targeting_details"] + "\n")
    out.append("Offer or Promo:")
    out.append(cover["offer_or_promo"] + "\n")
    out.append("Call to Action:")
    out.append(cover["call_to_action"] + "\n")
    out.append("Creative Assets (Link to Drive):")
    out.append(cover["creative_assets_url"] + "\n")
    out.append("Lead Follow Up:")
    for key, val in cover["lead_follow_up"].items():
        label = key.replace("_", " ").title()
        out.append(f"- {label}: {'yes' if val else 'no'}")
    out.append("")
    out.append("Any Notes or Client Requests:")
    out.append(cover["notes_or_requests"] + "\n")

    out.append("## Budget Breakdown\n")
    out.append("| Budget Tiers | Suggested Ad Spend | Estimated CPC | Estimated Clicks | Estimated Conversions |")
    out.append("| --- | --- | --- | --- | --- |")
    for tier in budget["tiers"]:
        spend = tier["suggested_ad_spend"]
        out.append(
            f"| {tier['name']} | ${spend:g}/day | ${tier['estimated_cpc']:.2f} | "
            f"{tier['estimated_clicks']:.1f} | {tier['estimated_conversions']:.1f} |"
        )
    out.append("")

    table = targeting["client_description_table"]
    out.append("## Targeting/Audience\n")
    out.append("| Parameter | Client Description |")
    out.append("| --- | --- |")
    for row in (
        "age_range",
        "gender",
        "income",
        "geo_targets",
        "interests_behaviors",
        "exclusions",
        "notes",
    ):
        label = row.replace("_", " ").title().replace("Geo Targets", "Geo-Targets").replace("Interests Behaviors", "Interests & Behaviors")
        if row == "age_range":
            label = "Age Range"
        elif row == "geo_targets":
            label = "Geo-Targets"
        elif row == "interests_behaviors":
            label = "Interests & Behaviors"
        out.append(f"| {label} | {table.get(row, '')} |")
    out.append("")

    out.append("## In-Platform | Google\n")
    for aud in targeting["google"]["audiences"]:
        out.append(f"### {aud['name']}\n")
        out.extend(heading_list("Age Range", aud.get("age_range")))
        out.extend(heading_list("Gender", aud.get("gender")))
        if aud.get("parental_status"):
            out.extend(heading_list("Parental status", aud.get("parental_status")))
        out.extend(heading_list("Income", aud.get("income")))
        out.extend(heading_list("Geo-Targets", aud.get("geo_targets")))
        out.extend(heading_list("Search History Seed", aud.get("search_history_seed")))
        out.extend(heading_list("Browsing History Seed", aud.get("browsing_history_seed")))
        out.extend(heading_list("Interests & Behaviors", aud.get("interests_behaviors")))
        out.extend(heading_list("Custom Audiences", aud.get("custom_audiences")))
        if aud.get("first_party_audiences"):
            out.extend(heading_list("First-party audiences", aud.get("first_party_audiences")))
        out.extend(heading_list("Exclusions", aud.get("exclusions")))

    out.append("## In-Platform | Meta\n")
    for aud in targeting["meta"]["audiences"]:
        out.append(f"### {aud['name']}\n")
        out.extend(heading_list("Age Range", aud.get("age_range")))
        out.extend(heading_list("Gender", aud.get("gender")))
        out.extend(heading_list("Income", aud.get("income")))
        out.extend(heading_list("Geo-Targets", aud.get("geo_targets")))
        out.extend(heading_list("Interests & Behaviors", aud.get("interests_behaviors")))
        out.extend(heading_list("Custom Audiences", aud.get("custom_audiences")))
        out.extend(heading_list("Exclusions", aud.get("exclusions")))

    for ad_set in copy["mads"]["ad_sets"]:
        out.append(f"## {ad_set['unit_heading']}\n")
        out.append("Landing page")
        out.append(ad_set["landing_page"] + "\n")
        out.append("Call to action")
        out.append(copy["cta_label"] + "\n")
        out.extend(heading_list("Primary text", ad_set.get("primary_text")))
        out.extend(heading_list("Headlines", ad_set.get("headlines")))
        out.extend(heading_list("Descriptions", ad_set.get("descriptions")))

    themes_by_name = {g["name"]: g for g in search.get("pmax_asset_groups") or []}
    for group in copy["gads"]["pmax"]["asset_groups"]:
        out.append(f"## {group['unit_heading']}\n")
        out.append("Landing page")
        out.append(group["landing_page"] + "\n")
        out.extend(heading_list("Headlines", group.get("headlines")))
        out.extend(heading_list("Long headlines", group.get("long_headlines")))
        out.extend(heading_list("Descriptions", group.get("descriptions")))
        st = (themes_by_name.get(group["name"]) or {}).get("search_themes") or []
        out.extend(heading_list("Search themes", st))
        negs = (themes_by_name.get(group["name"]) or {}).get("negative_keywords") or []
        if negs:
            out.extend(heading_list("Negative keywords", negs))

    out.append("## GAds - Universal Keywords\n")
    out.extend(heading_list("Negative keywords", search["universal"]["negative_keywords"]))

    assets = search["assets"]
    out.append("## GAds - Assets & Extensions\n")
    out.extend(heading_list("Callouts", assets.get("callouts")))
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
        out.append(ab.get("title") or "")
        out.append((ab.get("what_changes") or ab.get("description") or "") + "\n")

    (DIR / "brief.md").write_text("\n".join(out).strip() + "\n")
    print("Wrote brief.json and brief.md")


if __name__ == "__main__":
    main()
