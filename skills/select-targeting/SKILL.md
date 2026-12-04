---
name: select-targeting
description: Fill Targeting/Audience tables. Meta + Google from catalogs; other Brief-listed platforms from researched labels.
---

# Select targeting

Read the packet + `research.json` + `~/.openclaw/workspaces/clients/<client-slug>/briefs/<flight-slug>/BRIEF_MEMORY.md` and `~/.openclaw/workspaces/clients/<client-slug>/CLIENT_MEMORY.md`. Write `targeting.json` in the active brief directory using **template field names**.

## Law

- Google age/gender/income: only IDs in `catalogs/google/targeting-schema.json`.
- Google interests & behaviors (affinity / in-market / detailed demo): only `catalogs/google/targeting-catalog.json`. If pending, set that block `"status": "pending"` and put names in `suggestions_not_in_catalog`.
- Meta age/gender: `catalogs/meta/targeting-schema.json`. Interests/behaviors: `catalogs/meta/targeting-catalog.json` (same pending rule).
- **Audience packages:** Use the names in `research.audience_packages`. One or many. Every in-platform block, Meta ad set, and Search ad group is labeled with that audience name. Do not invent a second package just to look complete.
- **Geo-targets:** If Brief/CX/packet lists counties, towns, or zips, use those (labels only if zips pending). If geo was **not** explicit, use `research.recommended_geo_radius` as included geo (e.g. `X-mile radius around {address}`) — do not invent a zip list. Set `geo_needs_confirmation: true` when inferred. **Included areas only** in this field. Put `Excluded service area (list pending)` and other exclude notes in `exclusions` — never in both.
- **Pixel:** Always assume a pixel (or tag) exists. Fill `custom_audiences` with remarketing layers (site visitors, video viewers, Page/IG engagers) inside the same named package, not a second audience. Do not invent pixel IDs. Do not write “none until pixel” or “if a pixel exists.”
- **Google campaign types** (Search / PMax / DGen / YouTube) come from the packet only.
- Do not propose Meta detailed-targeting exclusions (removed). Packet `exclusions_notes` still go in `exclusions` as narrative.
- **Search History Seed:** ≥ **50** unique seeds per Google audience. Keyword, competitor, and complementary query space (not a match-type keyword list).
- **Browsing History Seed:** ≥ **25** unique URLs per Google audience. Competitors + complementary only. **Never include the client website** (any URL on the packet domain).
- **Display names:** brief.md lists **only the final parameter** (e.g. `Homeowners`), never the catalog path. JSON may keep `id` for QA.
- **Non-catalog / other platforms listed on the Brief** (YouTube topics, placements, video keywords; LinkedIn; TikTok; etc.): do **not** skip and do **not** invent. Use labels and attributes from `research.non_catalog_targeting_clues` (or other cited research). If nothing sourced exists, write a high-level demographics profile (age/gender/geo/parental from the ICP) and set `nothing_else_found: true` with a one-line flag.
- Platforms **not** on the packet: `"status": "skipped"`.

`client_description` is the source paragraph (cover + CX + AM + BRIEF_MEMORY). Also write `client_description_table` with exactly these keys: `age_range`, `gender`, `income`, `geo_targets`, `interests_behaviors`, `exclusions`, `notes`. Translate the paragraph as closely as possible into those rows (plain language, not catalog IDs or pixels). Anything that does not fit a row goes in `notes`. **All table cells, especially Notes, are client-facing.** Do not write internal observations (cover/CX didn’t specify, treat gender as All, do not buy until confirmed, catalog/pixel caveats). Put those in BRIEF_MEMORY.md. The parent Targeting/Audience tab is **only** that table — no second Client/ICP table, no Custom Audiences. In-platform buys (including pixel remarketing) live under named packages on Targeting — Meta / Google / etc. Do not repeat the same targeting fact in two cells.

Every Meta/Google catalog pick in JSON must include `id` (for QA) plus `label` (paste name). Non-catalog labels have `label` + `source` and no fake `id`.

## Output shape

```json
{
  "client_description": "",
  "client_description_table": {
    "age_range": [],
    "gender": [],
    "income": [],
    "geo_targets": [],
    "interests_behaviors": [],
    "exclusions": [],
    "notes": []
  },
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
- **Active-platform targeting & tabs only:** Only generate audience targeting and create/keep `Targeting — <Platform>` tabs for the ad platforms actually getting ads in the brief being worked on; delete any unused `Targeting — <Platform>` tabs.
