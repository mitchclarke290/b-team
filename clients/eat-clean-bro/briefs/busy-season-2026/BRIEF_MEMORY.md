# BRIEF_MEMORY.md — Eat Clean Bro / busy-season-2026

Campaign-local working memory. Consult before research, specialist drafting, QA, merge, dry-run planning, and confirmed live-Doc fill.

## Read-Only Campaign Brief Cover-Tab Findings
- **Client:** Eat Clean Bro
- **Live Doc:** https://docs.google.com/document/d/1FipJYvIjlvEiOK628QjYLrUybtkM1JLXZwSMo5QrBOs/edit
- **Website (Mitchell):** https://eatcleanbro.com/
- **Goal:** New Customers
- **Budget (Brief):** Google $400/day; Meta $50/day. Use these Brief numbers only.
- **Flight:** Ads Mon–Thu launch QA note. Estimated Oct 3 – Nov 30.
- **Platforms labels on cover (ticks not in Docs API):** Meta, Google PMAXX.
- **Build list (Mitchell 2026-09-28):** Meta and Google PMax only. No Search, YouTube, LinkedIn, TikTok, etc. until added to the plan.
- **Google Ads CID:** 283-763-7005 (`2837637005`).
- **Audience:** Same targeting as BETTERWITHBRO (cover), with geo override below.
- **Geo (Mitchell 2026-09-28):** Eastern half of the United States. Labels only — do not invent zips or city lists. `geo_needs_confirmation: true` until research sources a buyable eastern-US state/region list.
- **Offer:** Busy with school, sports, dinners, holiday prep? Eat Clean Bro has you covered. Focus on convenience during “Busy Season.” 30% off for new customers.
- **Language notes (cover):** Stay consistent. Even though it’s the end of year, hit your goals. Life gets busy, we got you covered. Code: focus on the convenience aspect.
- **CTA:** Order Now
- **Creative:** Pending from client. Size References HERE.
- **Landing page:** https://eatcleanbro.com/
- **Lead follow-up:** Retargeting Ad, Email Automation, SMS Automation
- **Notes/requests cell:** empty

## Research & Strategy Findings
- Research persisted 2026-09-28 to `research.json` (research subagent could not write files; parent saved output).
- Vertical: DTC fresh prepared meal delivery / healthy meal prep.
- Industry TOV (client + Factor, CookUnity, Clean Eatz Kitchen, Trifecta): energetic, direct, flavor-first, utility/macros, time-reclamation. Sources in research.json.
- Named packages: High-Protein Achievers; Time-Starved Professionals; Active Health-Conscious Households; plus PMax overlay **Best Sellers & Introductory Offer** (keywords intro/brand group; mapped to best-sellers LP).
- Geo sourced as eastern-US state labels (CT, DE, FL, GA, IN, KY, ME, MD, MA, MI, NH, NJ, NY, NC, OH, PA, RI, SC, TN, VT, VA, WV, DC) plus secondary AL, MS, IL, WI. Still `geo_needs_confirmation: true` pending courier/carrier boundary.
- LPs: homepage, best-sellers, high-protein, all-meals collections.
- Channel recs only (do not build): TikTok ~15%, YouTube Demand Gen/Shorts ~10%, LinkedIn ~5%.

## Copy-Angle Findings For This Flight
- Fall busy-season convenience / time reclaim (ready in ~2 minutes, no prep/dishes).
- Flavor-first comfort food cleaned up (Chicken Parm / Bro-BQ / Korean Beef; 40–60g protein).
- Dietitian-approved macro precision (label macros, RD portions).
- Intro 30% off new customers; no long-term lock-in claim only if still true on site/cover.

## Keywords
- Persisted 2026-09-28 to `keywords.json` (keywords subagent could not write files; parent saved output).
- Search skipped. PMax: 4 asset groups × 50 themes. Planner unavailable (testing CID deactivated); no invented volumes/CPCs. Client CID 2837637005 recorded.
- Parent swapped universal negative `crack` → `warez` so Bro-BQ Crack brand themes are not blocked.

## Decisions, Open Questions & Notes
- Intake locked 2026-09-28. Research spawn: `research` / eat-clean-bro / busy-season-2026.
- Geo: eastern half of the US (Mitchell). Research may source a named eastern-US state set; do not invent zips. Confirm if Meta past-purchaser exclusion from the BTS flight still applies (cover notes cell empty).
- 2026-09-28 specialists (targeting/copy/search/budget) returned JSON in-chat (no sandbox writes). Parent persisted targeting.json, search.json, budget.json, then copy.json from the respawned copy specialist (4 Meta packages + 4 PMax asset groups). QA: PMax long headlines title-cased to catalog rules; Bro-BQ preserved; sitelink[1] description1 trimmed to 35-char limit. Validator passed (serp_notes warning only). Shipped `brief.json` + `brief.md`.
- 2026-09-29 Mitchell “double confirming” → live Doc fill completed (`fill_campaign_brief_doc.py --confirm`, 205/205). Cover, Launch Checklist, Ad Previews not written. Built: Budget, Client Description, Targeting Google+Meta, Meta copy ×4, PMax copy ×4, Universal Keywords (100 negatives), Assets & Extensions. Unused Search/YouTube/DGen/LP tabs were already gone.
- Households PMax LP stays homepage per keywords.json (not low-calorie). Search themes copied from keywords.json, not invented.
- Prior BTS flight Doc was a different URL (`1RD9N8lb-ZVqXXJLZH3ScAj4A1gqDWxzF-rVBgMXWVzQ`). This flight uses the new Doc only.

## Sources
- Campaign Brief cover (`gog docs cat` Campaign Brief tab, 2026-09-28)
- Mitchell Slack 2026-09-28
- `clients/eat-clean-bro/CLIENT_MEMORY.md`

---
*Durable reusable client facts and learnings belong in `../../CLIENT_MEMORY.md`.*
