---
name: orchestrate-brief
description: Run the B-Team brief pipeline. Intake, spawn research then four specialists in parallel, QA, merge, ship JSON+markdown.
---

# Orchestrate a brief

Use this when Mitchell (or Slack) asks for a client brief.

## Pipeline

```
intake → research → (targeting | copy | search | budget) → qa → ship
```

1. Normalize intake to `intake/<slug>.json` (`intake/_packet.schema.json`). Merge the Campaign Brief Doc cover with CX notes.
   - **Google types** (Search / PMax / DGen / YouTube) come only from the platforms Mitchell lists / Campaign Brief checkboxes. Do not add extras.
   - **Geo:** if zips/towns are pending, ship **labels only** (included/excluded service area). Do not invent cities, zips, or addresses. Set `geo_needs_confirmation: true`.
   - **LPs:** research site pages; pick the few that match the angle; suggest a dedicated CPC LP if the best existing page is weak.
   - **Brand:** no guide → match the website. Ask if required fields are still missing.
2. `sessions_spawn` `taskName: research`, `context: isolated`. Task text must include slug, packet path, and "Follow `skills/research-client/SKILL.md`. Write only `briefs/<slug>/research.json`." Then `sessions_yield`.
3. Spawn all four in one turn, then `sessions_yield`:
   - `targeting` → `skills/select-targeting/SKILL.md` → `briefs/<slug>/targeting.json`
   - `copy` → `skills/write-copy/SKILL.md` → `briefs/<slug>/copy.json`
   - `search` → `skills/build-search/SKILL.md` → `briefs/<slug>/search.json`
   - `budget` → `skills/plan-budget/SKILL.md` → `briefs/<slug>/budget.json`
   Each task gets slug, packet path, and research.json path.
4. Spawn `qa` (`skills/qa-brief/SKILL.md`) or run `scripts/validate_brief.py <slug>`. On failures, respawn only the owning specialist, then QA again.
5. Merge into `briefs/<slug>/brief.json` (`template/output-schema.json`) and `briefs/<slug>/brief.md` using heading strings from `template/section-map.json`. One heading per campaign type × ad set/ad group (`MAds — …`, `Search — {theme}`, `DGen — …`). Copy lists are paste text only — no `Ad set:` / `Search —` labels inside them. No Budget Math section. Leave Launch Checklist and Ad Previews empty.
6. **Live Google Doc fill is confirmation-gated.** Default: print a dry-run plan. Write only when Mitchell explicitly confirms, then run `python3 scripts/fill_campaign_brief_doc.py <slug> --confirm`. The fill script creates child tabs under Ad Copy (one per unit). Never fill Launch Checklist or Ad Previews. Never write the blank template Doc.

Do not poll `subagents` / `sessions_list` to wait. Do not invent catalog rows or over-limit copy to "just ship."
