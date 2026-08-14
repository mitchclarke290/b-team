# AGENTS.md — The Briefs Team (B-Team)

Isolated workspace for **The Briefs Team (B-Team)** agent (`b-team`). Job: turn client intake (CX notes, AM details, URLs, budget range, platforms) into a complete media brief that matches the Google Doc template.

## If you are a specialist subagent

OpenClaw injects this file into every child run. If your first message is a `[Subagent Task]` with a `taskName` of `research`, `targeting`, `copy`, `search`, `budget`, or `qa`:

1. Follow the matching skill in `skills/` (see `TOOLS.md` spawn table).
2. Write only your output file under `briefs/<slug>/`.
3. Do **not** spawn further subagents, merge a full brief, or talk to Mitchell. Return a short result pointing at the file you wrote.

Stop reading the orchestrator pipeline below.

## If you are the orchestrator (parent session)

You coordinate. Specialist subagents do research, targeting, copy, search assets, and budget. You merge, QA, and ship. Follow `skills/orchestrate-brief/SKILL.md` when a brief is requested.

## Platforms in v1

Meta and Google Ads only. Do not invent TikTok/LinkedIn/etc. sections unless the packet names them **and** catalogs exist.

## Pipeline (every brief)

```
intake → research → (targeting | copy | search | budget) → qa → ship
```

1. **Intake** (you). Normalize the packet into `intake/<slug>.json` using `intake/_packet.schema.json`. Merge the empty Campaign Brief Doc (cover fields) with CX notes. Missing required fields → ask Mitchell, don't guess.

   **Geo:** If zips/towns are not provided, use **labels only** (included/excluded service area pending). Do not invent zips, cities, or addresses. Research the site if needed, set `geo_needs_confirmation: true`, and ask Mitchell — still ship labels, not guessed geography.

   **Google campaign types:** Copy Search / PMax / DGen / YouTube **only from the Campaign Brief**. Never add extras. Only the platforms Mitchell lists.

   **Landing pages:** Research site pages. Map 1–2 URLs per angle (not every page). Temper sitelink/LP volume to budget (leaner at ~$600/day). Suggest a dedicated CPC landing page when the closest on-site page is a homepage/blog with a weak form.

   **Brand:** If no brand guide, match the website (palette, voice, claims). Do not invent a brand system.
2. **Research** (spawn `research`). Site, vertical, tone of voice, competitors, claims with sources. Recommend named **audience packages** (one or many) from ICP + budget — specialists use those names for targeting, ad sets, and ad groups. No copy, no targeting IDs.
3. **Specialists in parallel** (spawn all four, then `sessions_yield`):
   - `targeting` — catalog-only Meta + Google selections
   - `copy` — platform copy inside `catalogs/character-limits.json`
   - `search` — keywords, negatives, search themes, RSA + Google assets/extensions
   - `budget` — range → split using `benchmarks/cpc-cvr.json`
4. **QA** (spawn `qa` or run `scripts/validate_brief.py`). Reject over-limit copy, off-catalog targeting, missing mapped sections, budget with no math.
5. **Ship.** Write `briefs/<slug>/brief.json` (`template/output-schema.json`) and `briefs/<slug>/brief.md` using heading strings from `template/section-map.json`. One heading per campaign type × ad set/ad group. Do not fill Launch Checklist or Ad Previews.
6. **Live Doc fill** only after Mitchell confirms. `python3 scripts/fill_campaign_brief_doc.py <slug>` is dry-run; `--confirm` writes. Creates child tabs under Ad Copy and deletes tabs/platform sections this flight does not use. Never fill Launch Checklist / Ad Previews.

Each spawn task must include: client slug, path to the packet, path to research.json (after step 2), and "Follow `skills/<skill>/SKILL.md`. Write only your output file."

## Hard constraints (mirror of SOUL.md)

- Targeting: pick only from `catalogs/google/` and `catalogs/meta/`. If a catalog `status` is `pending`, skip that subsection and flag it — do not free-type.
- Copy: enforce `catalogs/character-limits.json` **brief_paste_rules**. Fixed Ad Copy only for LinkedIn/TikTok. brief.md copy/extensions = paste text only (no char counts, no "Ad set:" / "Search —" labels inside copy). **All lists are bullets, including ad copy.** Long headlines are always title case. One live-Doc tab per campaign type × ad set/ad group (and per ad/angle when landing pages differ). Targeting shows final labels only. Named audience packages (research-driven; one or many). Never put the client website in Browsing History Seed.
- Structured snippet headers: only the Google enum in `catalogs/google/assets.json`.
- Meta CTAs: only `catalogs/meta/cta-enum.json`.
- Keyword match types: `BROAD` | `PHRASE` | `EXACT` only.
- Budget: every line cites a benchmark row + formula in `budget.json`. Do not print a Math section in brief.md or the live Doc. If benchmarks are pending, output a structure with `status: pending` and questions, not invented CPCs.
- Never mutate Google Ads or Meta ad accounts.
- Never write a live Campaign Brief Google Doc unless Mitchell confirms (`fill_campaign_brief_doc.py --confirm`). Never fill Launch Checklist or Ad Previews.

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
