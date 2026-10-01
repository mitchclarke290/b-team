# BRIEF_MEMORY.md — Love Prevails / flight-1

Campaign-local working memory. Consult before research, specialist drafting, QA, merge, dry-run planning, and confirmed live-Doc fill.

## Read-Only Campaign Brief Cover-Tab Findings
- **Client:** Love Prevails
- **Live Doc:** https://docs.google.com/document/d/1tcRFWdGlugs3BLnyVzkyg4lq4PXvoYGQgvCbIdB34ks/edit
- **CX Doc:** https://docs.google.com/document/d/1l_ObXDK1WwoGvDUjt7cYETqlATN6L02uLHYz83SVkIg/edit
- **Goal:** Getting viable leads (paying customers) in the door
- **Budget (Brief, not CX internal math):** $1,000 / month
- **Platforms labels on cover (all printed, ticks not in Docs API):** Meta, Google Ads, LinkedIn, TikTok, YouTube, Reddit, Pinterest.
- **Checked (Mitchell 2026-09-28, source of truth):** LinkedIn **unchecked**. This-flight build: Meta, Google Search, YouTube. **Skip LinkedIn, TikTok, Reddit, Pinterest** until checked on the cover (recommend only).
- **Google types (Mitchell 2026-09-28):** Search for now. YouTube on. No PMax, no Demand Gen.
- **Google Ads CID:** 778-474-2160 (`7784742160`).
- **Second package:** People Seeking Sober Support — Sober Companion units only (first-person / recipient). Mitchell 2026-09-28: Intervention **and Sober Transport** speak to families of the person needing the service (Families Seeking Help).
- **Keywords:** `keywords.json` (2026-09-28). Groups: Families Seeking Help | Intervention, Sober Transport, Sober Companion. Planner unavailable (testing CID deactivated). SERP-only volumes not invented.
- **Audience:** Older (50+) watching a loved one (spouse, child, parent, sibling) struggle with addiction/abuse; hopeless; need immediate help. CO and CA; services nationwide.
- **Offer/Promo cell:** empty. CX/cover notes: focus Intervention, Sober Transport, Sober Companion.
- **CTA:** Get help today / Speak with someone who understands
- **Landing page URL cell:** empty. Site has no working lead form (CX). Research should flag dedicated CPC LP.
- **Lead follow-up:** Retargeting Ad, Email Automation, SMS Automation (checked)
- **Tone request:** calm, reassuring, compassionate, confident
- **Creative Drive:** cover cell empty / Size References link only
- **Dates:** launch Mon–Thu for QA; start/end empty
- **Approvals:** Tairah. Reports/meetings: Tairah & Devin
- **CRM:** HubSpot. Email list ~595. No current form submissions.
- **CX competitors (unconfirmed spellings):** Drug Whisperer, Orka, Todd Zokins? Many others — CX said ASK DANI FOR LIST
- **Do not use as inspiration:** https://www.instagram.com/dr._cali_estes/
- **Internal CX math (not Brief budget):** year +$500k / ~$42k/mo / 8,400 site visitors — ignore for spend splits

## Research & Strategy Findings
- Artifact: `research.json` (2026-09-28). Vertical: family addiction intervention + sober transport/companion/peer, family support, case management. Benchmark slug `personal_services`. Not a licensed rehab/detox.
- HQ overlay: Parker, CO (Recovery.com Cottonwood Dr., Parker, CO 80134 — no invented house number). Packet geo remains CO + CA + nationwide travel; `geo_needs_confirmation: true`. 40-mile Front Range overlay is local sober-peer only, not a substitute for statewide/national labels.
- CX names: Drug Whisperer → A Drunk Whisperer (Amy Moore); Orka → ORCA Recovery; Todd Zokins → Todd Zalkins. Dani competitor list still missing.
- Competitors size-ranked: smaller Quiet Recovery, Noble Mentors, Melissa Moore concierge, Recovery Guides; same Drunk Whisperer, WellBeing Corp, G3, Tyler Fahey; bigger ORCA, Zalkins, Family First.
- Packages: **Families Seeking Help** (Intervention + Sober Transport; family voice) and **People Seeking Sober Support** (Sober Companion only). Better mix ~85/15 of Search/Meta/YouTube. LinkedIn skipped.
- LPs: Wix forms weak/empty; dedicated CPC LP recommended. Use-now weak booking URLs: intervention-guidance, sober-transport-assistance, book-online.
- Policy (not Doc special ad category): Google addiction-services / LegitScript; Meta addiction-treatment + written permission. Do not claim ads are currently cert-cleared.
- Channel rec (non-Doc): Google Search only after Mitchell confirms Search **and** certification. Concentrate YouTube + Meta if ads allowed; LinkedIn/TikTok/Reddit/Pinterest constrained.
- Ad libraries (Meta, LinkedIn, TikTok, Pinterest, Google Transparency): SPA/403/empty — `nothing_else_found`; patterns from competitor sites + official policies, not copied ads.
- Do not claim current Sober Peer cert or 501(c)(3). Do not use Dr. Cali Estes as inspiration. NCIP/CPFS letters as on homepage only.

## Copy-Angle Findings For This Flight
- You are not alone / family as the client (calm; no parent-shame).
- Lived experience / Tairah as proof of understanding, not trauma dump.
- Love-based / invitational vs confrontational — do not steal Love First / competitor slogans.
- Risk reduction: don’t wait for rock bottom — urgency without sensational 90% claims.
- Process map: consult → plan → intervention → transport → aftercare; CTA speak-with-someone.
- Sober transport as the gap after “yes.”
- Continuity after treatment (peer/companion/case management) — campaign-specific; no current Sober Peer claim.

## Decisions, Open Questions & Notes
- Keywords: `keywords.json` written 2026-09-28. Three Search groups (Intervention / Sober Transport / Sober Companion). Planner unavailable (testing CID deactivated). SERP-only; no invented volumes.
- Client Google Ads CID: 778-474-2160 (intake). Planner still may use testing CID for research tools. Planner testing CID `1657939311` / MCC `5671434588`.
- Geo: CO + CA named; nationwide services — labels only, no invented zips.
- Confirm CA = family-location targeting, travel-to-family, or both.
- Special ad category: NONE. Addiction ads need extra platform permission — flag in memory, not restricted-category Doc targeting unless Mitchell says otherwise.
- Dedicated CPC landing page still recommended.
- Live Doc fill waits for **double confirming** (fresh phrase per write).
- **2026-09-28 live-Doc gap (closed):** Prior fills died at op 108 and left `GAds - Universal Keywords` / `GAds - Assets & Extensions` as empty shells. Resumed `--from 108` after Mitchell double-confirm (recall succeeded). Account-level negatives + callouts/snippets/sitelinks written.
- QA 2026-09-28 after YouTube long-headline title-case patch: `qa.json` passed. `validate_brief.py` still reports empty campaign-level Search/YouTube pools (copy lives on nested ad groups). Merged `brief.json` / `brief.md` include the patched lines.

## Sources
- Campaign Brief cover; CX Growth Acceleration notes; Mitchell Slack 2026-09-28

---
*Durable reusable client facts and learnings belong in `../../CLIENT_MEMORY.md`.*
