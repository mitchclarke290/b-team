---
name: orchestrate-brief
description: Run the B-Team brief pipeline. Intake, research, keyword research, then four specialists in parallel, QA, merge, ship JSON+markdown.
---

# Orchestrate a brief

Use this when Mitchell (or Slack) asks for a client brief.

## Pipeline

```
intake → research → keywords → (targeting | copy | search | budget) → qa → ship
```

1. Normalize intake to `intake/<slug>.json` (`intake/_packet.schema.json`). Merge the Campaign Brief Doc cover with CX notes.
   - **Budget:** Always use the number on the Campaign Brief (`budget_range`). Ignore CX pitch / upsell figures unless Mitchell explicitly overrides the Brief budget for this flight.
   - **Google types** (Search / PMax / DGen / YouTube) come only from the platforms Mitchell lists / Campaign Brief checkboxes (or an explicit override). Do not add extras as built sections.
   - **Geo:** if zips/towns are pending, ship **labels only** (included/excluded service area). Do not invent cities, zips, or addresses. Set `geo_needs_confirmation: true`.
   - **LPs:** research site pages; pick the few that match the angle; suggest a dedicated CPC LP if the best existing page is weak.
   - **Brand:** no guide → match the website. Ask if required fields are still missing.
2. `sessions_spawn` `taskName: research`, `context: isolated`. Task text must include slug, packet path, "Follow `skills/research-client/SKILL.md`. Write only `briefs/<slug>/research.json`." and a reminder to use up to 45 minutes (successful-ad examples, full site crawl). **Announce the spawn in `#the-b-team` in the same turn** (specialist, slug, what it is doing). Then `sessions_yield`. When research returns, capture any `channel_recommendations` — see step 6.5.
3. If the packet includes `google_search` or `google_pmax`, spawn `keywords` (`skills/research-keywords/SKILL.md` → `briefs/<slug>/keywords.json`). Task text must include slug, packet path, research.json path, and "Follow `skills/research-keywords/SKILL.md`. Write only `briefs/<slug>/keywords.json`. Review live Google SERPs; use Keyword Planner if a read-only Ads tool is available." Announce in `#the-b-team`, then `sessions_yield`. Skip this step when Search and PMax are both off.
4. Spawn all four in one turn. Announce each activation in `#the-b-team`, then `sessions_yield`:
   - `targeting` → `skills/select-targeting/SKILL.md` → `briefs/<slug>/targeting.json`
   - `copy` → `skills/write-copy/SKILL.md` → `briefs/<slug>/copy.json`
   - `search` → `skills/build-search/SKILL.md` → `briefs/<slug>/search.json` (must read `keywords.json` when Search/PMax is on)
   - `budget` → `skills/plan-budget/SKILL.md` → `briefs/<slug>/budget.json`
   Each task gets slug, packet path, and research.json path. Search also gets the keywords.json path.
5. Spawn `qa` (`skills/qa-brief/SKILL.md`) or run `scripts/validate_brief.py <slug>`. On failures, respawn only the owning specialist, then QA again.
6. Merge into `briefs/<slug>/brief.json` (`template/output-schema.json`) and `briefs/<slug>/brief.md` using heading strings from `template/section-map.json`. One heading per campaign type × ad set/ad group (`MAds — …`, `Search — {theme}`, `DGen — …`, `PMax — …`, `YouTube — …`). Copy lists are paste text only — no `Ad set:` / `Search —` labels inside them. No Budget Math section. Leave Launch Checklist and Ad Previews empty.
6.5. **Channel recommendations (any platform not built this flight).** If `research.json` `channel_recommendations` is non-empty, copy them into `brief.json` under `recommendations.channels` (channel, suggested_budget, rationale, source), then post one callout to `#the-b-team` (`C0BNAKHB29W`): per channel, the suggested budget and the XYZ evidence. Set `posted_to_slack: true` after posting. These are recommendations only — never add a campaign section, never write them to the live Doc. If the array is empty, skip this step.
7. **Live Google Doc fill is confirmation-gated.** Default: print a dry-run plan. Write only when Mitchell explicitly confirms, then run `python3 scripts/fill_campaign_brief_doc.py <slug> --confirm`. The fill script creates child tabs under Ad Copy (one per unit). Never fill Launch Checklist or Ad Previews. Never write the blank template Doc.

Do not poll `subagents` / `sessions_list` to wait. Do not invent catalog rows or over-limit copy to "just ship."
