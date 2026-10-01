# BRIEF_MEMORY.md — Jenkinson's Boardwalk (fall-shoulder-2026)

## Campaign & Flight Facts
- **Client:** Jenkinson's Boardwalk
- **Flight Slug:** `fall-shoulder-2026`
- **Campaign Goal (cover):** Increase website traffic; conversion tracking on all GBPs.
- **Budget Range:** Campaign Brief **$8,000 until November 1st** (≈ $145/day, Sep 8–Nov 1). Not CX $26k.
- **Platforms (Mitchell 2026-09-15 override):** **Meta + Google PMax only.** Do not build Search, DGen, or YouTube campaign sections. Cover still lists YouTube as a platform checkbox — treat GAds as PMax only until Mitchell says otherwise.
- **CTA:** Learn More (cover CTA cell empty; prior confirm).
- **Landing page (cover):** https://jenkinsons.com/
- **Creative Drive:** https://drive.google.com/drive/folders/1MHcnXVnn_gOT0slOvT_Et48sCiPtjGnv

## Read-Only Campaign Brief Cover-Tab Findings — Offer or Promo
Promote these local-summer / fall items (verbatim structure from cover):

1. **Boo at the Boardwalk Event** — no cost associated. Creatives for Boo. LP: https://jenkinsons.com/booattheboardwalk/
2. **Amusement Park Open Weekends** — half-priced rides. LP: https://jenkinsons.com/amusement-park/
3. **Arcade + Aquarium Open Daily** — open year-round. Arcade Daily Happy Hour | Half Priced Games. Sweet Shop year-round — maybe one or two headlines if they share assets.
4. **Birthday Parties + Group Events** — call out Arcade Birthday Parties. LP: https://jenkinsons.com/groups-parties/

## Boo 2026 (site, 2026-09-15)
- Live LP: https://jenkinsons.com/booattheboardwalk/
- Dates: **October 17, 18, 24, and 25, 2026**, 12:00pm–4:00pm (afternoon, family-friendly — not a haunt).
- Half-price rides 12–5pm those days; also listed for other fall park days on that page.
- Trick-or-treating, characters, concerts/magic, aquarium activities. Some parts weather permitting.
- Bootastic Package: on-site Oct 17/18/24/25 12–4pm — **full details coming soon**. Do not invent 2026 package prices. Do not use 2025 $25 / $34.95 as live offers.
- Do not use the 2025 blog as the primary LP.

## Copy redo (Mitchell 2026-09-15)
- Keep the **same general ad copy** already written (weekend park, daily aquarium/arcade, parties).
- Prior pass explicitly skipped Boo (“No seasonal scare-event unit”). **Add Boo now.**
- Focus more on the four Offer/Promo rows (especially Boo).

## Copy + targeting redo (Mitchell 2026-09-16)
- Drop broad multi-audience messaging (Moms / New visitors / Past visitors as separate copy groups).
- **One ICP only: Parents with kids** (not three audience packages). Remarketing stays a layer inside that package, not a second ICP.
- Copy is **four Offer/Promo events only**, each with its own LP and Meta + PMax unit:
  1. Boo at the Boardwalk — **keep existing Boo copy**. Reuse live tabs `MAds | Moms with Kids | Boo` and `GAds | PMax | Moms with Kids | Boo`.
  2. Amusement Park open weekends / half-priced rides — **new** unit. LP `https://jenkinsons.com/amusement-park/`
  3. Arcade + Aquarium open daily; Arcade Daily Happy Hour | Half Priced Games; Sweet Shop 1–2 headlines if assets share — **new** unit. Prefer arcade LP `https://jenkinsons.com/arcades/` (happy hour is the offer); aquarium `https://jenkinsons.com/aquarium/` as supporting claim, not a second audience.
  4. Birthday parties + group events, call out Arcade birthday parties — **new** unit. LP `https://jenkinsons.com/groups-parties/`
- Do not invent 2026 Bootastic prices. Do not promote expired Labor Day / through-Sep-7 weekday ride specials.
- Live Doc fill still waits for **double confirming**.

## Research & Strategy Findings
- Existing `research.json` still applies as vertical/ad-library evidence. **Flight targeting (2026-09-16):** one named package **Parents with kids** (all parents, 25–54). New boardwalk visitors and Past visitors / first-party dropped as packages; remarketing is a layer inside Parents with kids.
- $145/day + PMax-only: Boo, weekend rides, arcade/aquarium, and parties are topics/LPs on that one package — not extra audiences.

## Copy-Angle Findings
- Boo = Kids Boo Fest energy (afternoon trick-or-treat), not Six Flags Fright Fest.
- Site voice: spook-tacular / Boo-tastic — fine in moderation; do not steal other parks’ slogans.
- General copy stays as-is.

## Unresolved Notes & Follow-ups
- Geo still labels only (Monmouth + Ocean + surrounding).
- YouTube on cover vs Mitchell “GAds just PMax” — YouTube not built this redo.
- Bootastic 2026 package details pending on site.
- Live Doc fill waits for **double confirming**.

## Copy title-case (2026-09-15)
- QA rejected PMax long headlines for small-word title case (`and/the/on/for/a/to/in/from/at/or`, `Trick-or-Treat`).
- Copy specialist rewrote all PMax long headlines (75–90). Boo line 4 is `October 17, 18, 24, and 25, Noon to Four: Boo at the Boardwalk for Families` (avoids `4Pm`).
- Optional: Boo shorts no longer use Kids Boo Fest product echo (`Jenkinson's Boo Day`, `Afternoon Boo Fun`, `Kid Cheers on the Boards`).
- Merged into `brief.json` / `brief.md`. Search / DGen / YouTube sections omitted this flight.

## Copy four events (2026-09-16)
- `copy.json` now has four Offer/Promo units only (Meta + PMax). Search / DGen / YouTube / Fixed skipped.
- Boo copy kept verbatim; live tabs remain `MAds | Moms with Kids | Boo` and `GAds | PMax | Moms with Kids | Boo`.
- New units: Weekend Rides (amusement-park LP), Arcade Aquarium (arcade LP; happy hour + aquarium + sweet shop), Birthday Parties (groups-parties LP; arcade birthdays). Audience on those three: Parents with kids.
- Dropped general / New visitors / Past visitors copy groups.

## Budget redo (2026-09-16)
- `budget.json` rebuilt to one ICP: Parents with kids. Meta 60% / PMax 40% at every tier. Four Offer/Promo events share the split (copy/asset groups, not extra spend lines).
- Better = Brief $145/day ($87 Meta / $58 PMax). Good $116 · Best $181.25. Blended CPC $1.25.
- Merged into `brief.json` / `brief.md`. `validate_brief.py` passed. Live Doc still waits for **double confirming**.

## Search / PMax themes (2026-09-16)
- Search RSA skipped (`ad_groups: []`). PMax only.
- Four asset groups, 50 search themes each, copied from `keywords.json` (shortfall from `serp_notes` only). Universal negatives: 100 unique.
- Tabs/LPs: `GAds | PMax | Moms with Kids | Boo` → booattheboardwalk; `GAds | PMax | Weekend Rides` → amusement-park; `GAds | PMax | Arcade Aquarium` → arcades; `GAds | PMax | Birthday Parties` → groups-parties.
- Snippet headers `Types` and `Destinations` from `catalogs/google/assets.json`.
- Merged into `brief.json` / `brief.md`. `validate_brief.py` passed.

## Live Doc fill (2026-09-16)
- Resume `--from 93` completed (PMax Weekend Rides cells + Arcade Aquarium + Birthday Parties PMax + keywords/assets/A/B).
- Deleted leftover three-audience copy tabs (Moms / New visitors / Past visitors Meta + PMax). Kept Boo tabs.
- Doc: https://docs.google.com/document/d/1jpA1daj3kJK3Ry9vwYNAIIm24fbP5nuIINFlQ_Diayo/edit
- 2026-09-16 late: PMax Search Themes cells were empty because fill looked at `search.pmax.asset_groups` instead of `pmax_asset_groups`. Script fixed; 50 themes written on all four PMax tabs.
- Mitchell 2026-09-16: search themes cannot be questions. Dropped 21 PAA-style themes; refilled to 50 phrases per asset group; live Doc cells rewritten.
- Mitchell 2026-09-17: PMax tabs must include campaign negatives (100). Copied universal list onto each `pmax_asset_groups[].negative_keywords` + `pmax_negative_keywords`. Fill script adds a Negative Keywords table on PMax tabs. **Do not write the live Doc until a fresh double confirming.**

## Arcade Aquarium copy refresh (2026-09-29)
- Mitchell: Meta + Google Arcade Aquarium copy should match Open All Year Graphics (`Game On All Year Long` / `Explore All Year Long` / `Sweeten Every Season`).
- Rewrote `MAds | Arcade Aquarium` and `GAds | PMax | Arcade Aquarium` only. Year-round is the lead; Daily Happy Hour stays supporting. QA passed. Live Doc still needs a fresh **double confirming**.
