---
name: qa-brief
description: Reject over-limit copy, off-catalog Meta/Google targeting, missing sections, and budget without math. Gate before ship.
---

# QA brief

Read all `briefs/<slug>/*.json` plus catalogs. Write `briefs/<slug>/qa.json`. Prefer running `scripts/validate_brief.py <slug>` and merging any extra judgment (tone vs research, snippet header/value mismatch).

## Fail (must respawn the owning specialist)

- Any text over `catalogs/character-limits.json` **brief_paste_rules** (Meta primary 120–200; headlines/descriptions <35; Google headlines <31; long headlines 75–90 **title case** on DGen/PMax/YouTube; descriptions <91).
- Count misses: 20 Meta primaries / headlines / descriptions; 20 Google headlines + 20 descriptions; 20 long headlines when DGen/PMax/YouTube is on; ≥50 search-history seeds; ≥25 browsing URLs; 40 keywords per Search ad group; 50 PMax themes when PMax is on; 100 universal negatives; 30 negatives per Search ad group.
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
- YouTube skipped when the packet lists `google_youtube`.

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
