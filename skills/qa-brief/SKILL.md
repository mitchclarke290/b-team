---
name: qa-brief
description: Reject over-limit copy, off-catalog Meta/Google targeting, missing sections, and budget without math. Gate before ship.
---

# QA brief

Read all brief JSON artifacts plus `~/.openclaw/workspaces/clients/<client-slug>/briefs/<flight-slug>/BRIEF_MEMORY.md`, `~/.openclaw/workspaces/clients/<client-slug>/CLIENT_MEMORY.md`, and catalogs. Write `qa.json` in the active brief directory. Prefer running `scripts/validate_brief.py <target>` and merging any extra judgment (tone vs research, snippet header/value mismatch).

## Fail (must respawn the owning specialist)

- Any text over `catalogs/character-limits.json` **brief_paste_rules** (Meta primary 120–300 chars, complete energetic sentences, avoid choppy fragments; headlines/descriptions <35; Google headlines <31; long headlines 75–90 **title case** on DGen/PMax/YouTube; descriptions <91; TikTok Fixed `ad_copy` one line ≤100; LinkedIn headline ≤70 and intro ≤150). Also enforce `catalogs/platforms/` preferences for listed platforms.
- Missing `BRIEF_MEMORY.md`, or a brief-memory file without Read-Only Campaign Brief Cover-Tab Findings, Research & Strategy Findings, and Copy-Angle Findings sections.
- Count misses: exactly 7 Meta primaries / headlines / descriptions; exactly 20 Google headlines; exactly 6 Search descriptions; exactly 7 descriptions plus 7 long headlines when DGen/PMax/YouTube is on; ≥50 search-history seeds; ≥25 browsing URLs; 40 keywords per Search ad group; 50 PMax themes when PMax is on (**no questions**); **100 PMax campaign negatives** when PMax is on; 100 account-level (universal) negatives when Search or PMax is on; 30 negatives per Search ad group; when Search (or PMax) is on: ≥4 callouts, ≥4 sitelinks, ≥1 structured snippet (empty `GAds - Assets & Extensions` / `GAds - Universal Keywords` is a fail).
- Search/PMax on the packet but `keywords.json` missing or `status` not `ok`.
- Duplicate keyword text inside a Search ad group.
- Meta/Google targeting `id` not in the relevant catalog, unless that catalog is pending (then the field must be marked pending, not filled with invented IDs).
- Invented interests/placements/topics on non-catalog platforms (no source in research). Labels with a research source are allowed. A high-level demographics-only block with `nothing_else_found: true` is allowed.
- Structured snippet header not in `catalogs/google/assets.json`.
- Meta CTA not in `catalogs/meta/cta-enum.json`.
- Keyword match type outside BROAD/PHRASE/EXACT. Positive Search keywords: PHRASE or EXACT only.
- Budget numbers with no `benchmark_ref` while benchmarks are `ok`.
- Missing required template sections for requested platforms (`template/section-map.json` v1_fill).
- Browsing History Seed includes any URL on the client website domain.
- Invented search volume / CPC when Keyword Planner was unavailable.
- Audience / ad set / ad group missing a research package name.
- Empty `targeting.client_description`, missing `client_description_table`, or a Client Description table that contains platform-specific targeting (seeds, pixels, lookalikes, catalog/in-market/affinity language). Parent tab rows are Age Range, Gender, Income, Geo-Targets, Interests & Behaviors, Exclusions, Notes only. Overflow belongs in Notes. **Reject internal-process Notes** (cover/CX didn’t specify, treat as, do not buy until, catalog mapping) — Doc cells are client-facing.
- The same exclusion or geo line duplicated across Geo-Targets and Exclusions (e.g. excluded service area in both).
- Custom audiences written as if no pixel exists. Always assume a pixel; do not invent IDs.
- YouTube skipped when the packet lists `google_youtube`.
- Live Doc root tabs, when `campaign_brief_url` can be listed: `Launch Checklist` and `Live Ad Screenshots` are not the last two tabs, in that order. Nothing may sit after them. New tabs are inserted before that pair (`scripts/fill_campaign_brief_doc.py`); do not fix order by dragging those two tabs after the rest. If the Doc has neither tab, skip this check.
- A/B Schedule Week 0, Week 2, or Week 4 description that does not name the ad group or asset group, quote the control line and the variant line, state what stays fixed (landing page, keywords, budget), and say how to pick the winner. "Test X against Y" with no lines, hold, or readout is a copy fail.

## Pass with warnings

- Catalog pending → section flagged, rest of brief complete.
- Description fields unused on some Meta placements.
- `nothing_else_found` on a Brief-listed non-catalog surface.

## Output shape

```json
{
  "passed": false,
  "failures": [{ "specialist": "copy", "path": "copy.gads.short_headlines[3]", "reason": "32 > 30" }],
  "warnings": []
}
```
