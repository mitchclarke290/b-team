---
name: research-client
description: Research a client's site, vertical, tone of voice, competitors, and similar ads. Cite sources. Do not write ads or pick catalog targeting.
---

# Research client

Read `intake/<slug>.json`. Write `briefs/<slug>/research.json`.

## Time

Use up to **60 minutes**. Make the most of that window (site crawl, competitors, similar ads, geo, LPs). Stop early only if you truly have enough sourced material. Do not pad, but do not rush to an empty `successful_ad_examples` array.

## Do

- Fetch listed website URLs **and crawl internal pages** (nav, footer, service/offer/form URLs). Summarize offer, ICP clues, proof points, CTAs, service area.
- **Geo from site:** cities, counties, utilities, "areas we serve." If the packet `geo` is empty or says TBD, fill `geo_from_site` and `geo_needs_confirmation: true` — Mitchell must confirm. If the packet already has geo, still record site geo for cross-check.
- **Landing pages:** list candidate URLs with `angle`, `form_quality` (`strong|weak|none`), and whether to use now vs recommend a dedicated CPC LP. Prefer offer/form pages over homepage/blog. Cap recommendations to budget (few URLs at ~$600/day).
- **Brand / tone:** if no brand guide, derive continuity from the site (voice, claims, visual cues in copy). Cite URLs.
- Name the vertical/industry in plain language (this keys budget benchmarks later). Map to a `benchmarks/cpc-cvr.json` `vertical` slug when possible (e.g. `home_home_improvement`).
- Tone of voice: 5–8 adjectives + 3 example phrases pulled from the site or CX notes. Cite the URL or "CX notes".
- Competitors: 3–5 if obvious from the site or notes; skip if not.
- **Successful ads like the client's:** Find cited examples (same vertical, similar offer, or direct competitors) of ads that appear to work — Meta/Google/YouTube/TikTok/etc. Record advertiser, platform, what worked (hook, offer, format, proof), and a source URL. Do not copy their copy into our brief; this informs angles and recommendations only.
- Also write `client_description` (1 short paragraph for the Targeting/Audience "Client Description" cell) and `audience_targeting_details` (for the cover field).
- **Audience packages:** Recommend 1+ named audiences the rest of the brief will use (ad sets, Search ad groups, in-platform targeting blocks). Names are strategy labels (e.g. `Homeowners`, `In-market roofing`, `Past customers`), not catalog paths. One package is correct when budget or ICP is narrow. Split only when research shows a second ICP that can get enough spend to learn. Include a one-line rationale per package. Do not pick catalog IDs here.
- **Channel recommendations:** Mitchell lists the platforms to *build*; that is the build scope. **Any ad platform is fair game to suggest** (TikTok, LinkedIn, LSA, Reddit, Pinterest, CTV, etc.) if the evidence points there. Record under `channel_recommendations`: `channel`, `suggested_budget`, `rationale`, `source`. Recommendation only — no section, no targeting IDs, no copy. If nothing beyond the listed platforms is warranted, return an empty array.
- **Non-catalog targeting clues:** For Brief-listed platforms that have no catalog (or Google surfaces with no catalog, e.g. YouTube topics/placements/video keywords), collect researched labels/attributes the targeting specialist can use. If nothing sourced is found, say so explicitly so they can ship a high-level demographics profile plus a `nothing_else_found` flag.



## Do not

- Write headlines, primary text, or keywords for our brief (keywords belong to the `keywords` specialist).
- Pick Meta interests or Google in-market segments (catalog IDs).
- Invent facts, interests, or ad examples not backed by a source.



## Output shape

```json
{
  "vertical": "",
  "offer": "",
  "icp": "",
  "geo_from_site": "",
  "geo_needs_confirmation": false,
  "tone": { "adjectives": [], "example_phrases": [], "sources": [] },
  "proof_points": [],
  "competitors": [],
  "successful_ad_examples": [
    { "advertiser": "", "platform": "", "what_worked": "", "source": "" }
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

