# BRIEF_MEMORY.md — The Waterproofing Pros / rain-trigger

## Campaign & Flight Facts
- **Client:** The Waterproofing Pros
- **Flight slug:** `rain-trigger`
- **Goal (cover):** Inspections booked
- **Platforms to build (Mitchell 2026-09-30):** Google PMax and Meta website leads only. Cover platform labels are not checkboxes.
- **Landing page:** https://thewaterproofingpros.com/ (Mitchell confirmed this message). Cover said “Same one we are using in all campaigns.”
- **CTA:** Contact us now
- **Offer:** empty on the cover
- **Flight start on cover:** 9/25. No end date. Launch note: Monday–Thursday for QA.
- **Creative on cover:** https://youtube.com/shorts/uxQJJCX1ZxU and https://youtube.com/shorts/SMu9bfsRkJw
- **Accounts:** Google Ads CID `1173238911`. Meta ad account `660415213082390`. Keyword Planner host stays `3077854578` / MCC `5671434588`.
- **Campaign names the scripts require:** Google `Rain | PMax`. Meta `Rain | Website Leads`. Build them paused, each with its own budget (not shared).

## Budget
- Cover: “Include as part of their current budgets.”
- Mitchell 2026-09-30: this is not new spend. When rain mode starts, other campaigns on that platform pause, and the rain campaign’s daily budget is set to the current overall daily budget. When rain mode ends, those campaigns turn back on and the rain campaign pauses.
- Live Google read 2026-09-30 (customer `1173238911`, login MCC `5671434588`), ENABLED daily budgets:
  - Search `The Waterproofing Pros` `22443512049`: $75.75
  - PMax `Basement Waterproofing Service` `22038128058`: $88.63
  - LSA `LocalServicesCampaign:SystemGenerated:00063f8ff5f08abe` `23045604477`: $378.00
- Google Ads Scripts cannot pause Local Services. Script-controlled Google total is **$164.38/day**. LSA keeps spending unless someone pauses it outside the script. Account spend is not flat on rainy days unless LSA is handled separately.
- Meta daily total was not read. The secret store has no Meta token. The Meta script sums ACTIVE campaign daily budgets at runtime.

## Geo & weather rule
- Center: 5007 Industrial Road, Wall Township, NJ 07727 (Nominatim 2026-09-30: 40.1910359, -74.1179163).
- Universe: 106 Census county subdivisions (municipalities) with centroids within 30 miles. File: `towns.json`. CDPs left out so neighborhoods are not double-targeted.
- Turn on when chance of rain is **above 40%** in the **next 24 hours**. Sample forecast in 0.2-degree buckets (15 buckets) via api.weather.gov, then apply the result to every town in the bucket.
- Geotarget while on: a 5-mile circle on each wet town’s centroid. Dry towns are left out. Large townships are represented by their center, not their border.
- Google location option for the rain campaign must be Presence (people in or regularly in the locations). Meta rain ad set should not use Advantage+ audience expansion, or the circles will not hold.

## Scripts
- `scripts/google-ads-rain-trigger.js` — paste into Google Ads Scripts. `APPLY` defaults to false.
- `scripts/meta-rain-trigger.py` — Marketing API. Requires `RAIN_APPLY=1` and `META_ACCESS_TOKEN`.
- Neither script has been executed against the live accounts.
- State: Google uses labels `wp-rain-paused`, `wp-rain-active`, and `wp-rain-budget-<cents>`. Meta writes `scripts/meta-rain-state.json` (gitignored).

## Read-Only Campaign Brief Cover-Tab Findings
- Doc: https://docs.google.com/document/d/1tiwY1UwrR5B97QMedZjaZ6FDjwH1lxvvmzjHaGOpl_Y/edit
- Audience Targeting Details: “Homeowners experiencing heavy rain in NJ”
- Lead follow-up labels are listed (Retargeting Ad, Email Automation, SMS Automation) with no extra note. Not treated as a confirmed build.
- Any Notes cell was empty.

## Decisions, Open Questions & Notes
- Mitchell 2026-09-30: leave LSA as-is. Do not edit LSA, do not pause it from the rain script, and do not fold the $378/day into the rain budget. Script-controlled Google total stays $164.38/day (Search + existing PMax). Account spend can rise on rainy days because LSA keeps running.
- Meta system user exists on Mitchell’s side. Token is not in this machine’s secret store yet.
- Rain campaigns do not exist yet. Scripts no-op, and do not pause anything, until the exact campaign name exists.
- Prior flight `monmouth-meta` stays as-is. Do not reuse that brief’s $500 Meta boost plan.

## Research & Strategy Findings
## Research status
- 2026-09-30 first research spawn returned chat JSON only and did not write `research.json`. Rejected.
- 2026-09-30 second research spawn also returned chat JSON only (no write tools). Parent wrote `research.json`.
- Mitchell 2026-09-30: LSA stays as-is. No script edits, no budget fold-in.
- Mitchell 2026-09-30: fresh research pass. Third spawn again returned chat JSON only. Parent re-fetched live pages and merged additions. Web search HTTP 402. Ad libraries not re-counted (Meta 403, LinkedIn 403, TikTok empty, Pinterest and Google Transparency shells).
- Later the same day another research spawn returned a homepage recap only and could not write `research.json`. Parent did not overwrite the file. No new approved claim, competitor, or geo change. The 30-year carbon-fiber mention in reviews stays inside claims_avoid until Buffy/Mitchell confirm a warranty line.
- Kept: storm-trigger geo, one audience package (`Reactive Storm-Triggered Homeowners`), claims_avoid (warranty, 0% financing, same-day), age 35–65+, homepage LP with a dedicated storm page recommended but not treated as live.
- Added 2026-09-30 from live pages: Vulcan (bigger; rain-anxiety register, since 1947, 850k claim); Quality 1st also in Foundation Supportworks, offices Cliffwood/Woodstown/Lansdale/Elkton, `dryguys.com` still redirects there; Down Under heavy-rain / groundwater / clay-soil copy; Blue Umbrella 500+ Google 5-star plus a materials/0% promo (do not copy); homepage 5.0 / 200+ reviews reconfirmed.
- Dropped again: Rightway (not re-verified; prior pass was Philadelphia). Homepage culture lines stay internal, not ad copy.
- Channel recommendations unchanged: leave LSA at $378/day; Nextdoor only with incremental budget.
- Copy was not rewritten. Storm, inspection, and local-family angles were already in the brief. No new claim is approved for ads.
- Copy guardrail for this flight: no mold-disease claims, no warranty year, no 0% financing, no same-day inspection.
- 2026-09-30 16:13 research specialist wrote `research.json` (15:21–16:21 EDT). The completion payload failed: CLI JSONL output exceeded 8,388,608 characters, so the parent got no chat summary. The file on disk is the source of truth.
- That pass re-read the site, sitemap, and all five ad libraries. Competitor set is 5 smaller / 5 same / 3 bigger (Healthy Way, Crawl Space Solutions, Meridian, Premier, Down Under; Blue Umbrella, Basement Waterproofing Specialists, A-1, Jersey Shore Crawlspace, Basements Love Us; Quality 1st, Groundworks, RDC). Vulcan and Rightway are not in this set.
- Audience package stays one: `Reactive Storm-Triggered Homeowners`. Homepage is still the live LP and still has no form.
- New claim guardrail from this pass: LinkedIn lists the company as founded in 2024, so ads do not use years-in-business. LSA “Open 24 hours” conflicts with the Google Business Profile (closes 5 PM).
- Channel notes from this pass (recommendations only, build stays PMax + Meta): leave LSA at $378; consider keeping the existing Search campaign live during rain mode instead of pausing it; Nextdoor only with incremental budget.
- Open research gap: Staten Island is inside the 30-mile town list and the scripts, while the site service area is NJ + Eastern PA. Do not add it to ads until Mitchell decides.

## Copy-Angle Findings
## Copy angles (this flight)
- Mitchell 2026-09-30 rewrite: lead with rain is coming, or rain is here and is the house safe. Check now and call. Supporting angles stay under that line.
- Creative review of the cover Shorts (frames; no public caption track): `uxQJJCX1ZxU` (17s) is the spokesperson outside in a storm, lightning, wet street, no on-screen line. `SMu9bfsRkJw` (12s) is the same person in a basement/crawl space with the overlay "WE COME BY, YOU STAY DRY".
- Impending storm / sump readiness — only while rain chance is >=40%.
- Early moisture signs, still educational. No medical mold claims.
- Protect finished below-grade space.
- Free inspection, CTA Contact us now.
- Local family-owned vs national marketers, without naming competitors.
- Mitchell double-confirmed 2026-09-30 20:55 EDT. Live Doc copy tabs rewritten with `--only-copy` (44 ops). Doc: https://docs.google.com/document/d/1tiwY1UwrR5B97QMedZjaZ6FDjwH1lxvvmzjHaGOpl_Y/edit

## Specialist handoff (2026-09-30)
- Targeting, copy, search, and budget returned chat JSON only (no write tools). Parent wrote the four files.
- Meta and Google picks were remapped to catalog IDs. Numeric Meta IDs in the chat payload were not in `catalogs/meta/`.
- Google CPC corrected to `google_search/home_home_improvement/2026` (8.33 / 0.0805). The chat payload used 6.55, which is not in the benchmark file.
- Call extension uses (732) 500-2616 from the contact page. The chat payload’s 732-555-0199 was dropped.
- Sitelinks use live pages only: homepage, basement waterproofing, contact, about, service area.
- Callouts omit 24/7 and same-day dispatch.
- QA passed. Warning: `keywords.serp_notes` is empty because Keyword Planner and web search were unavailable.

## Keywords
- 2026-09-30 16:18 keywords specialist wrote `keywords.json`. Planner status ok on host CID `3077854578` (MCC `5671434588`) via KeywordPlanIdeaService.GenerateKeywordIdeas.
- Search is off. PMax is on for `Reactive Storm-Triggered Homeowners`: 55 phrase search themes, each with New Jersey Planner volume, plus 100 account/PMax negatives.
- Themes must not carry warranty terms, 0% financing, same-day, 24/7, years-in-business, or mold-disease claims.
- Morning targeting, copy, search, and budget files (12:50) predate this research and keyword pass. Specialists respawned to overwrite them.
- 2026-09-30 targeting, search, and budget rewrote their files after the keyword pass.
- Copy on openai/gpt-6-sol had no workspace file tools and did not write. The session-model respawn wrote `copy.json` (`MAds | Leads | Storm Homeowners`, `GAds | PMax | Storm Homeowners`). `scripts/validate_brief.py` passed.
- Search asset-group tab title was aligned to `GAds | PMax | Storm Homeowners` so PMax themes attach to that copy unit.
- Parent merged `brief.json` and `brief.md` from the refreshed specialist files. Live Doc fill still waits for Mitchell.

## Sources
- Cover cat via `gog docs cat` on 2026-09-30
- Google Ads campaign read, same day
- Census 2024 Gazetteer county subdivisions
- Nominatim for the street address
