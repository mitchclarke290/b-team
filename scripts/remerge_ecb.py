#!/usr/bin/env python3
"""Re-merge ECB Back-to-School brief into brief.json and brief.md."""

from __future__ import annotations

import json
from pathlib import Path

DIRPATH = Path("clients/eat-clean-bro/briefs/back-to-school-2026")

def main():
    packet = json.loads((DIRPATH / "packet.json").read_text())
    research = json.loads((DIRPATH / "research.json").read_text())
    targeting = json.loads((DIRPATH / "targeting.json").read_text())
    copy = json.loads((DIRPATH / "copy.json").read_text())
    search = json.loads((DIRPATH / "search.json").read_text())
    budget = json.loads((DIRPATH / "budget.json").read_text())
    qa = json.loads((DIRPATH / "qa.json").read_text())
    old_brief = json.loads((DIRPATH / "brief.json").read_text())

    # Build brief.json
    brief_json = {
        "slug": packet.get("slug", "eat-clean-bro"),
        "cover": old_brief.get("cover"),
        "budget": budget,
        "targeting": targeting,
        "copy": copy,
        "search": search,
        "ab_schedule": copy.get("ab_schedule", []),
        "research": old_brief.get("research"),
        "recommendations": old_brief.get("recommendations", {"channels": research.get("channel_recommendations", [])}),
        "qa": qa,
        "blockers": old_brief.get("blockers", [])
    }
    (DIRPATH / "brief.json").write_text(json.dumps(brief_json, indent=2) + "\n")
    print("Wrote brief.json")

    # Build brief.md
    out = []
    cover = old_brief["cover"]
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
    out.append(cover["estimated_flight"]["start"] + " to " + cover["estimated_flight"]["end"] + ". " + cover["estimated_flight"]["note"] + "\n")
    out.append("Platforms:")
    out.append("- Meta")
    out.append("- Google Ads")
    out.append("  - PMax\n")
    out.append("New Ad Accounts Needed?")
    out.append(cover["new_ad_accounts"].capitalize() + "\n")
    out.append("WhatConverts Needed?")
    out.append(cover["whatconverts"].capitalize() + "\n")
    out.append("Audience Targeting Details")
    out.append(cover["audience_targeting_details"] + "\n")
    out.append("Offer or Promo:")
    out.append(cover["offer_or_promo"] + "\n")
    out.append("Call to Action:")
    out.append(cover["call_to_action"] + "\n")
    out.append("Creative Assets (Link to Drive):")
    out.append(cover["creative_assets_url"] + "\n")
    out.append("Lead Follow Up:")
    for k, v in cover["lead_follow_up"].items():
        label = k.replace("_", " ").title()
        val = "yes" if v else "no"
        out.append(f"- {label}: {val}")
    out.append("")
    out.append("Any Notes or Client Requests:")
    out.append(cover["notes_or_requests"] + "\n")

    # Budget Breakdown
    out.append("## Budget Breakdown\n")
    out.append("| Budget Tiers | Suggested Ad Spend | Estimated CPC | Estimated Clicks | Estimated Conversions |")
    out.append("| --- | --- | --- | --- | --- |")
    for t in budget["tiers"]:
        out.append(f"| {t['name']} | ${t['suggested_ad_spend']:g}/day | ${t['estimated_cpc']:.2f} | {t['estimated_clicks']:.1f} | {t['estimated_conversions']:.1f} |")
    out.append("")

    # Targeting/Audience
    out.append("## Targeting/Audience\n")
    out.append("Client Description")
    out.append(targeting["client_description"] + "\n")
    shared_aud = targeting["shared"]["audiences"][0]
    out.append(f"### {shared_aud['name']}\n")
    out.append("Age Range")
    for a in shared_aud["age_range"]:
        out.append(f"- {a}")
    out.append("\nGender")
    for g in shared_aud["gender"]:
        out.append(f"- {g}")
    out.append("\nIncome")
    for inc in shared_aud["income"]:
        out.append(f"- {inc}")
    out.append("\nGeo-Targets")
    for gt in shared_aud["geo_targets"]:
        out.append(f"- {gt}")
    out.append("\nInterests & Behaviors")
    for ib in shared_aud["interests_behaviors"]:
        name = ib.get("name") if isinstance(ib, dict) else ib
        out.append(f"- {name}")
    out.append("")

    # In-Platform | Google
    out.append("## In-Platform | Google\n")
    g_aud = targeting["google"]["audiences"][0]
    out.append(f"### {g_aud['name']}\n")
    out.append("Age Range")
    for a in g_aud["age_range"]:
        out.append(f"- {a}")
    out.append("\nGender")
    for g in g_aud["gender"]:
        out.append(f"- {g}")
    if g_aud.get("parental_status"):
        out.append("\nParental status")
        for ps in g_aud["parental_status"]:
            out.append(f"- {ps}")
    out.append("\nIncome")
    for inc in g_aud["income"]:
        out.append(f"- {inc}")
    out.append("\nGeo-Targets")
    for gt in g_aud["geo_targets"]:
        out.append(f"- {gt}")
    out.append("\nSearch History Seed")
    for sh in g_aud["search_history_seed"]:
        out.append(f"- {sh}")
    out.append("\nBrowsing History Seed")
    for bh in g_aud["browsing_history_seed"]:
        out.append(f"- {bh}")
    out.append("\nInterests & Behaviors")
    for ib in g_aud["interests_behaviors"]:
        name = ib.get("name") if isinstance(ib, dict) else ib
        out.append(f"- {name}")
    out.append("\nCustom Audiences")
    for ca in g_aud.get("custom_audiences", []):
        out.append(f"- {ca}")
    out.append("\nExclusions")
    for ex in g_aud.get("exclusions", []):
        out.append(f"- {ex}")
    out.append("")

    # In-Platform | Meta
    out.append("## In-Platform | Meta\n")
    m_aud = targeting["meta"]["audiences"][0]
    out.append(f"### {m_aud['name']}\n")
    out.append("Age Range")
    for a in m_aud["age_range"]:
        out.append(f"- {a}")
    out.append("\nGender")
    for g in m_aud["gender"]:
        out.append(f"- {g}")
    out.append("\nIncome")
    for inc in m_aud["income"]:
        out.append(f"- {inc}")
    out.append("\nGeo-Targets")
    for gt in m_aud["geo_targets"]:
        out.append(f"- {gt}")
    out.append("\nInterests & Behaviors")
    for ib in m_aud["interests_behaviors"]:
        name = ib.get("name") if isinstance(ib, dict) else ib
        out.append(f"- {name}")
    out.append("\nCustom Audiences")
    for ca in m_aud.get("custom_audiences", []):
        out.append(f"- {ca}")
    out.append("\nExclusions")
    for ex in m_aud.get("exclusions", []):
        out.append(f"- {ex}")
    out.append("")

    # MAds
    for ad_set in copy["mads"]["ad_sets"]:
        out.append(f"## {ad_set['unit_heading']}\n")
        out.append("Landing page")
        out.append(ad_set["landing_page"] + "\n")
        out.append("Call to action")
        out.append(copy["cta_label"] + "\n")
        out.append("Primary text")
        for pt in ad_set["primary_text"]:
            text = pt.get("text") if isinstance(pt, dict) else pt
            out.append(f"- {text}")
        out.append("\nHeadlines")
        for hl in ad_set["headlines"]:
            text = hl.get("text") if isinstance(hl, dict) else hl
            out.append(f"- {text}")
        out.append("\nDescriptions")
        for d in ad_set["descriptions"]:
            text = d.get("text") if isinstance(d, dict) else d
            out.append(f"- {text}")
        out.append("")

    # PMax
    pmax = copy["gads"]["pmax"]
    out.append(f"## {pmax['unit_heading']}\n")
    out.append("Landing page")
    out.append(pmax["landing_page"] + "\n")
    out.append("Headlines")
    for hl in pmax["headlines"]:
        text = hl.get("text") if isinstance(hl, dict) else hl
        out.append(f"- {text}")
    out.append("\nLong headlines")
    for lhl in pmax["long_headlines"]:
        text = lhl.get("text") if isinstance(lhl, dict) else lhl
        out.append(f"- {text}")
    out.append("\nDescriptions")
    for d in pmax["descriptions"]:
        text = d.get("text") if isinstance(d, dict) else d
        out.append(f"- {text}")
    out.append("\nSearch themes")
    st = search["pmax_asset_groups"][0]["search_themes"]
    for theme in st:
        out.append(f"- {theme}")
    out.append("")

    # GAds - Universal Keywords
    out.append("## GAds - Universal Keywords\n")
    out.append("Negative keywords")
    for nkw in search["universal"]["negative_keywords"]:
        text = nkw.get("text") if isinstance(nkw, dict) else nkw
        out.append(f"- {text}")
    out.append("")

    # GAds - Assets & Extensions
    out.append("## GAds - Assets & Extensions\n")
    out.append("Callouts")
    for co in search["assets"]["callouts"]:
        text = co.get("text") if isinstance(co, dict) else co
        out.append(f"- {text}")
    out.append("")
    for sn in search["assets"]["structured_snippets"]:
        out.append(sn["header"] + "\n")
        for val in sn["values"]:
            out.append(f"- {val}")
        out.append("")
    for sl in search["assets"]["sitelinks"]:
        out.append(sl["link_text"] + "\n")
        out.append(f"- {sl['description1']}")
        out.append(f"- {sl['description2']}")
        out.append(f"- {sl['url']}\n")

    # A/B Schedule
    out.append("## A/B Schedule\n")
    for ab in copy["ab_schedule"]:
        out.append(f"### {ab['week']}")
        out.append(ab["title"])
        out.append(ab["description"] + "\n")

    md_content = "\n".join(out).strip() + "\n"
    (DIRPATH / "brief.md").write_text(md_content)
    print("Wrote brief.md")

if __name__ == "__main__":
    main()
