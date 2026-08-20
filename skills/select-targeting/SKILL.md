---
name: select-targeting
description: Fill Targeting/Audience tables. Meta + Google from catalogs; other Brief-listed platforms from researched labels.
---

# Select targeting

Read the packet + `briefs/<slug>/research.json`. Write `briefs/<slug>/targeting.json` using **template field names**.

## Law

- Google age/gender/income: only IDs in `catalogs/google/targeting-schema.json`.
- Google interests & behaviors (affinity / in-market / detailed demo): only `catalogs/google/targeting-catalog.json`. If pending, set that block `"status": "pending"` and put names in `suggestions_not_in_catalog`.
- Meta age/gender: `catalogs/meta/targeting-schema.json`. Interests/behaviors: `catalogs/meta/targeting-catalog.json` (same pending rule).
- **Audience packages:** Use the names in `research.audience_packages`. One or many. Every in-platform block, Meta ad set, and Search ad group is labeled with that audience name. Do not invent a second package just to look complete.
- **Geo-targets:** if zips are pending, use labels only (`Included service area (list pending)`). Do not invent cities, zips, or addresses. Set `geo_needs_confirmation: true`.
- **Google campaign types** (Search / PMax / DGen / YouTube) come from the packet only.
- Do not propose Meta detailed-targeting exclusions (removed). Packet `exclusions_notes` still go in `exclusions` as narrative.
- **Search History Seed:** ≥ **50** unique seeds per Google audience. Keyword, competitor, and complementary query space (not a match-type keyword list).
- **Browsing History Seed:** ≥ **25** unique URLs per Google audience. Competitors + complementary only. **Never include the client website** (any URL on the packet domain).
- **Display names:** brief.md lists **only the final parameter** (e.g. `Homeowners`), never the catalog path. JSON may keep `id` for QA.
- **Non-catalog / other platforms listed on the Brief** (YouTube topics, placements, video keywords; LinkedIn; TikTok; etc.): do **not** skip and do **not** invent. Use labels and attributes from `research.non_catalog_targeting_clues` (or other cited research). If nothing sourced exists, write a high-level demographics profile (age/gender/geo/parental from the ICP) and set `nothing_else_found: true` with a one-line flag.
- Platforms **not** on the packet: `"status": "skipped"`.

`client_description` and the shared Targeting/Audience table describe the ICP; in-platform tables are the actual buys, nested under each audience name.

Every Meta/Google catalog pick in JSON must include `id` (for QA) plus `label` (paste name). Non-catalog labels have `label` + `source` and no fake `id`.

## Output shape

```json
{
  "client_description": "",
  "audience_packages": [{ "name": "Homeowners", "rationale": "" }],
  "shared": { "status": "ok", "audiences": [{ "name": "Homeowners" }] },
  "google": { "status": "ok", "audiences": [{ "name": "Homeowners" }] },
  "meta": { "status": "ok", "audiences": [{ "name": "Homeowners" }] },
  "youtube_content": {
    "status": "ok|nothing_else_found|skipped",
    "topics": [],
    "placements": [],
    "video_keywords": [],
    "nothing_else_found": false,
    "flag": ""
  },
  "linkedin": { "status": "skipped" },
  "lsa": { "status": "skipped" },
  "tiktok": { "status": "skipped" }
}
```
