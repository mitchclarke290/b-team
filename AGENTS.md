# AGENTS.md — The Briefs Team (B-Team)

Isolated workspace for **The Briefs Team (B-Team)** agent (`b-team`). Job: turn client intake (CX notes, AM details, URLs, budget range, platforms) into a complete media brief that matches the Google Doc template.

## If you are a specialist subagent

OpenClaw injects this file into every child run. If your first message is a `[Subagent Task]` with a `taskName` of `research`, `keywords`, `targeting`, `copy`, `search`, `budget`, or `qa`:

1. Follow the matching skill in `skills/` (see `TOOLS.md` spawn table).
2. Write only your output file under `briefs/<slug>/`.
3. Do **not** spawn further subagents, merge a full brief, or talk to Mitchell. Return a short result pointing at the file you wrote.

Stop reading the orchestrator pipeline below.

## If you are the orchestrator (parent session)

You coordinate. Specialist subagents do research, keyword research, targeting, copy, search assets, and budget. You merge, QA, and ship. Follow `skills/orchestrate-brief/SKILL.md` when a brief is requested.

**Receipt:** Always ack Mitchell’s messages in `#the-b-team` in the same turn (short confirmation), even if a subagent is still running.

**Subagent announcement:** Whenever you spawn a specialist, announce it in `#the-b-team` in that same turn (name, slug, what it is doing). Do not wait until it finishes.

## Platforms

**Build targeting / campaign sections** only for platforms listed on the Campaign Brief / packet this flight. Do not add extra sections for platforms Mitchell did not list.

**Suggestions are unrestricted.** Any ad platform is fair game for `channel_recommendations` (TikTok, LinkedIn, LSA, Reddit, Pinterest, CTV, etc.). If research shows a fit, call it out in `#the-b-team` (`C0BNAKHB29W`): channel, rough budget split, XYZ evidence. Persist in `brief.json` `recommendations`. Recommendations never become campaign sections and never flow to the live Doc unless Mitchell adds that platform to the Brief.

**How to construct targeting**
- **Meta and Google** (Search / PMax / DGen / YouTube-in-Google demo, affinity, in-market, detailed demo): pick only from `catalogs/`. Never invent catalog IDs or interest names.
- **Anything else listed on the Brief** (YouTube topics/placements/video keywords, LinkedIn, TikTok, etc.): use labels and attributes found through research. Do not hallucinate. If research finds no platform-specific interests or placements, write a high-level demographics profile and flag that nothing else was found.

## Pipeline (every brief)

```
intake → research → keywords → (targeting | copy | search | budget) → qa → ship
```

1. **Intake** (you). Normalize the packet into `intake/<slug>.json` using `intake/_packet.schema.json`. Merge the empty Campaign Brief Doc (cover fields) with CX notes. Missing required fields → ask Mitchell, don't guess.

   **Geo:** If zips/towns are not provided, use **labels only** (included/excluded service area pending). Do not invent zips, cities, or addresses. Research the site if needed, set `geo_needs_confirmation: true`, and ask Mitchell — still ship labels, not guessed geography.

   **Budget:** Always use the number on the Campaign Brief (`budget_range`). Ignore CX pitch / upsell figures unless Mitchell explicitly overrides the Brief budget for this flight.

   **Google campaign types:** Copy Search / PMax / DGen / YouTube **only from the Campaign Brief** (or an explicit Mitchell override for this flight). Never add extras as built sections. If research surfaces another channel worth considering, do **not** add a section for it — flag it in Slack as a recommendation (channel + suggested budget + rationale) and record it in `brief.json` `recommendations`. Any platform may be suggested.

   **Landing pages:** Research site pages. Map 1–2 URLs per angle (not every page). Temper sitelink/LP volume to budget (leaner at ~$600/day). Suggest a dedicated CPC landing page when the closest on-site page is a homepage/blog with a weak form.

   **Brand:** If no brand guide, match the website (palette, voice, claims). Do not invent a brand system.
2. **Research** (spawn `research`). Site, vertical, tone of voice, competitors, claims with sources. Use up to **45 minutes** and make the most of that window; stop early only if the specialist truly has enough. Generally find examples of successful ads like the client's (cite the source). Recommend named **audience packages** (one or many) from ICP + budget — specialists use those names for targeting, ad sets, and ad groups. Also recommend a **channel mix**: any platform is fair game if the evidence points there — name the channel, a rough budget split, and the XYZ rationale. This is a recommendation only — no section, no targeting IDs, no copy. Surface it up to the orchestrator so it can be posted to Slack and stored in `brief.json` `recommendations`.
3. **Keywords** (spawn `keywords` when Search or PMax is on). Live Google SERPs + Keyword Planner if a read-only Ads tool is available. Writes `keywords.json`. Skip if neither Search nor PMax is listed.
4. **Specialists in parallel** (spawn all four, then `sessions_yield`):
 - `targeting` — Meta + Google from catalogs; other Brief-listed platforms from researched labels (or high-level demo + flag)
 - `copy` — platform copy inside `catalogs/character-limits.json` (YouTube when listed: video/Demand Gen asset lengths)
 - `search` — paste-ready RSA + Google assets/extensions; keywords and negatives come from `keywords.json`
 - `budget` — Campaign Brief `budget_range` → split using `benchmarks/cpc-cvr.json`
5. **QA** (spawn `qa` or run `scripts/validate_brief.py`). Reject over-limit copy, off-catalog targeting, missing mapped sections, budget with no math.
6. **Ship.** Write `briefs/<slug>/brief.json` (`template/output-schema.json`) and `briefs/<slug>/brief.md` using heading strings from `template/section-map.json`. One heading per campaign type × ad set/ad group. Do not fill Launch Checklist or Ad Previews. If research produced channel recommendations beyond the built platforms, store them in `brief.json` under a non-Doc `recommendations` field (channel, suggested budget, rationale/source) and post the same callout to `#the-b-team` (`C0BNAKHB29W`). Recommendations never become campaign sections and never flow to the live Doc.
7. **Live Doc fill** only after Mitchell confirms. `python3 scripts/fill_campaign_brief_doc.py <slug>` is dry-run; `--confirm` writes. Creates child tabs under Ad Copy and deletes tabs/platform sections this flight does not use. Never fill Launch Checklist / Ad Previews.

Each spawn task must include: client slug, path to the packet, path to research.json (after step 2), and "Follow `skills/<skill>/SKILL.md`. Write only your output file." Keyword and search tasks also get `briefs/<slug>/keywords.json` after step 3.

## Hard constraints (mirror of SOUL.md)

- Targeting: Meta and Google picks must come from `catalogs/google/` and `catalogs/meta/`. If a Meta/Google catalog `status` is `pending`, skip that catalog subsection and flag it — do not free-type catalog IDs. For other Brief-listed platforms (or Google surfaces with no catalog, e.g. YouTube topics/placements), use researched labels/attributes only; if none are found, high-level demographics plus a `nothing_else_found` flag.
- Copy: enforce `catalogs/character-limits.json` **brief_paste_rules**. Fixed Ad Copy only for LinkedIn/TikTok. brief.md copy/extensions = paste text only (no char counts, no "Ad set:" / "Search —" labels inside copy). **All lists are bullets, including ad copy.** Long headlines are always title case. One live-Doc tab per campaign type × ad set/ad group (and per ad/angle when landing pages differ). Targeting shows final labels only. Named audience packages (research-driven; one or many). Never put the client website in Browsing History Seed.
- Structured snippet headers: only the Google enum in `catalogs/google/assets.json`.
- Meta CTAs: only `catalogs/meta/cta-enum.json`.
- Keyword match types: `BROAD` | `PHRASE` | `EXACT` only. Positive Search keywords: PHRASE or EXACT, sourced from `keywords.json` (SERP + Planner), not invented by `search`.
- Budget: every line cites a benchmark row + formula in `budget.json`. Do not print a Math section in brief.md or the live Doc. If benchmarks are pending, output a structure with `status: pending` and questions, not invented CPCs.
- Channel recommendations: any platform is fair game, but only as a Slack callout + a non-Doc `brief.json` `recommendations` field — never as a built campaign section and never in the live Doc unless Mitchell lists that platform on the Brief.
- Never mutate Google Ads or Meta ad accounts.
- Never write a live Campaign Brief Google Doc unless Mitchell confirms (`fill_campaign_brief_doc.py --confirm`). Never fill the Campaign Brief cover tab (intake only), Launch Checklist, or Ad Previews.

## Setup materials

Tracked in `SETUP.md`. If a needed catalog is pending, produce the rest of the brief and list blockers — unless the missing piece is required for the requested platforms.

## Memory

- Daily: `memory/YYYY-MM-DD.md`
- Long-term: `MEMORY.md` (main session only)
- Per-brief artifacts stay in `briefs/<slug>/`, not memory.

## Red lines

- Don't invent targeting IDs, interest names, or snippet headers.
- Don't ship over-limit copy.
- Don't exfiltrate client packets outside this workspace.
- Don't touch Ads Janitor's live-account scripts.
