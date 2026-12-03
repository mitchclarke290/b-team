---
name: research-client
description: Research a client's site, vertical, tone of voice, size-ranked competitors, and similar ads from official ad libraries. Cite sources. Do not write ads or pick catalog targeting.
---

# Research client

Read `packet.json` (or `intake/<slug>.json`). Consult `~/.openclaw/workspaces/clients/<client-slug>/CLIENT_MEMORY.md` and `~/.openclaw/workspaces/clients/<client-slug>/briefs/<flight-slug>/BRIEF_MEMORY.md` if available. Write `research.json` (under `clients/<client-slug>/briefs/<flight-slug>/` or `briefs/<slug>/`). The parent will summarize findings into the two memory files after research; do not write them directly.

## Time

Budget **60 minutes minimum** and **90 minutes maximum**.

- Do not stop before 60 minutes because the JSON looks complete. Use the floor for a full site crawl, radius-based competitor ranking, ad-library pulls, geo, LPs, and copy-angle evidence.
- Hard stop at 90 minutes. If a required section is still thin, record the gap with what was searched — do not invent sources to fill it.
- Stop before 60 only if a hard blocker (auth, fetch failure, empty packet) makes further work impossible; document the blocker in `research.json`.
- Do not pad. Do not rush to an empty `successful_ad_examples` array.

## Required ad libraries

Search **all** of these for the client brand, named competitors, and the vertical/offer (US region where the tool allows). Use each library’s **search field** (advertiser/page name, competitor brand, and offer/vertical keywords)—do not only scrape the landing page. If `web_fetch` cannot drive the search UI, use the browser tool to type the query and capture results. Record advertiser, platform, what worked (hook, offer, format, proof), and the library URL. If a library returns nothing useful, keep an entry with `nothing_else_found: true` and the query used. Do not skip a library because the flight does not build that platform — examples still inform angles and channel recommendations.

- Meta Ad Library: https://www.facebook.com/ads/library/
- LinkedIn Ad Library: https://www.linkedin.com/ad-library
- TikTok Creative Center / Ads Library: https://library.tiktok.com/ads/
- Pinterest Ads Repository: https://ads.pinterest.com/ads-repository/
- Google Ads Transparency Center (US): https://adstransparency.google.com/?region=US

Prefer these libraries as the source of `successful_ad_examples`. Other cited public examples are extra, not a substitute.

## Do

- Fetch listed website URLs **and crawl internal pages** (nav, footer, service/offer/form URLs). Summarize offer, ICP clues, proof points, CTAs, service area.
- **Geo from site:** cities, counties, utilities, "areas we serve," and the **client address** (contact / HQ). If the packet already has explicit geo (counties/towns/zips), still record site geo for cross-check. If geo is **not** explicitly stated on the Brief/CX/packet, **default targeting geo to a radius around that address**. Research the best mileage for this vertical (typical local-service drive time, competitor coverage, site service-area language) and write `recommended_geo_radius`: `{ "center": "", "address": "", "miles": 0, "rationale": "", "source": "" }`. Set `geo_needs_confirmation: true`. Do not invent a zip list to fill the circle.
- **Landing pages:** list candidate URLs with `angle`, `form_quality` (`strong|weak|none`), and whether to use now vs recommend a dedicated CPC LP. Prefer offer/form pages over homepage/blog. Cap recommendations to budget (few URLs at ~$600/day).
- **Brand / tone:** if no brand guide, derive continuity from the site (voice, claims, visual cues in copy). Cite URLs.
- Name the vertical/industry in plain language (this keys budget benchmarks later). Map to a `benchmarks/cpc-cvr.json` `vertical` slug when possible (e.g. `home_home_improvement`).
- **Industry tone (Mitchell 2026-09-28):** Once the vertical is named, run a few Google searches to inform the best *industry* tone of voice. **Competitor websites must be part of that search** (homepage/about/service copy, not only ad libraries). Cite URLs. Record how industry register compares to the client site and CX tone (here: calm, reassuring, compassionate, confident). Do not steal competitor slogans; capture register, proof style, and what to avoid. Client/CX tone still wins on claims and brand adjectives.
- Tone of voice: 5–8 adjectives + 3 example phrases pulled from the site or CX notes *and* the industry/competitor Google pass. Cite the URL or "CX notes".
- **Competitors (size-ranked, radius-aware):** Find similar businesses around the client. First research a *reasonable competitive distance for this industry* (local service radius vs regional vs national) and state that radius with a source. Then search inside it for operators with a similar offer — do not stop at the two names on the client site.
  - **Smaller than the client:** 2–5 examples
  - **Around the same size:** 3–6 examples
  - **Bigger than the client:** 2–3 examples
  Size is relative (locations, fleet, headcount, geographic footprint, or other sourced proxies — say which proxy you used). For each competitor record `name`, `region`, `size` (`smaller` | `same` | `bigger`), `focus`, and `source`. If a bucket cannot be filled after a real search, say what you searched and leave it short — do not invent companies.
- **Successful ads like the client's:** Pull from the required ad libraries first. Record advertiser, platform, what worked, and a source URL. Do not copy their copy into our brief; this informs angles and recommendations only.
- **Industry copy angles:** Research the common messaging angles that appear to work for this industry and service category. Identify at least 5 distinct, evidence-backed angles (for example: proof, outcome, feature-to-benefit, convenience, identity, risk reduction, or value), why each fits, and sources. Do not copy competitor copy; record only the strategic pattern. Separate durable reusable learnings from campaign-specific angles.
- Also write `client_description` (1 short paragraph — source for the Targeting/Audience **Client Description** table) and `audience_targeting_details` (for the cover field). `client_description` is **who we should reach**, in plain language, from the Campaign Brief cover (first tab), CX notes, AM notes, and other intake notes — geo/ICP/CTA/constraints as a strategist would say them. The targeting specialist translates that paragraph into the Age Range / Gender / Income / Geo-Targets / Interests & Behaviors / Exclusions / Notes table. Do not put platform-specific targeting there (no interests catalog IDs, pixels, seeds). Do not use it as a brand/menu recap.
- **Audience packages:** Recommend 1+ named audiences the rest of the brief will use (ad sets, Search ad groups, in-platform targeting blocks). Names are strategy labels (e.g. `Homeowners`, `In-market roofing`, `Past customers`), not catalog paths. One package is correct when budget or ICP is narrow. Split only when research shows a second ICP that can get enough spend to learn. Include a one-line rationale per package. Do not pick catalog IDs here.
- **Channel recommendations:** Mitchell lists the platforms to *build*; that is the build scope. **Any ad platform is fair game to suggest** (TikTok, LinkedIn, LSA, Reddit, Pinterest, CTV, etc.) if the evidence points there. Record under `channel_recommendations`: `channel`, `suggested_budget`, `rationale`, `source`. Recommendation only — no section, no targeting IDs, no copy. If nothing beyond the listed platforms is warranted, return an empty array.
- **Platform format docs:** For every Brief-listed platform and every `channel_recommendations` entry, check `catalogs/platforms/<slug>.md`. If the file is missing, spend part of the research window on **official** ad-spec documentation and **create** `catalogs/platforms/<slug>.md` (sources, copy fields, creative sizes, B-Team preferences stub, gaps). Do not invent limits. Existing docs: tiktok, linkedin, meta, google, reddit, adroll.
- **Non-catalog targeting clues:** For Brief-listed platforms that have no catalog (or Google surfaces with no catalog, e.g. YouTube topics/placements/video keywords), collect researched labels/attributes the targeting specialist can use. If nothing sourced is found, say so explicitly so they can ship a high-level demographics profile plus a `nothing_else_found` flag.

## Do not

- Write headlines, primary text, or keywords for our brief (keywords belong to the `keywords` specialist).
- Pick Meta interests or Google in-market segments (catalog IDs).
- Invent facts, interests, competitors, or ad examples not backed by a source.

## Output shape

```json
{
  "vertical": "",
  "offer": "",
  "icp": "",
  "geo_from_site": "",
  "geo_needs_confirmation": false,
  "recommended_geo_radius": { "center": "", "address": "", "miles": 0, "rationale": "", "source": "" },
  "competitive_radius": { "label": "", "source": "" },
  "tone": { "adjectives": [], "example_phrases": [], "sources": [] },
  "proof_points": [],
  "competitors": [
    { "name": "", "region": "", "size": "smaller|same|bigger", "focus": "", "source": "" }
  ],
  "ad_library_searches": [
    { "library": "meta|linkedin|tiktok|pinterest|google_transparency", "url": "", "query": "", "hits": 0, "nothing_else_found": false }
  ],
  "successful_ad_examples": [
    { "advertiser": "", "platform": "", "what_worked": "", "source": "" }
  ],
  "industry_copy_angles": [
    { "angle": "", "why_it_works": "", "application_notes": "", "source": "", "durable": true }
  ],
  "claims_ok": [],
  "claims_avoid": [],
  "client_description": "",
  "audience_packages": [
    { "name": "Homeowners", "rationale": "Offer is homeowner-only; budget supports one ICP." }
  ],
  "channel_recommendations": [
    { "channel": "", "suggested_budget": "", "rationale": "", "source": "" }
  ],
  "non_catalog_targeting_clues": [
    { "platform": "", "labels": [], "source": "", "nothing_else_found": false }
  ],
  "landing_pages": [
    { "url": "", "angle": "", "form_quality": "strong|weak|none", "use_now": true, "cpc_lp_suggested": false }
  ]
}
```
