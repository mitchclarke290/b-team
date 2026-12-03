---
name: plan-budget
description: Fill the Budget Breakdown Good/Better/Best table from the Campaign Brief range using benchmarks/cpc-cvr.json. Show the math.
---

# Plan budget

Read packet `budget_range` + `research.json` + `~/.openclaw/workspaces/clients/<client-slug>/briefs/<flight-slug>/BRIEF_MEMORY.md` and `~/.openclaw/workspaces/clients/<client-slug>/CLIENT_MEMORY.md`. Write `budget.json` in the active brief directory as the Doc **Budget Breakdown** table.

## Law

- **Spend source:** Always the Campaign Brief number in packet `budget_range`. Do not substitute CX pitch, verbal estimates, or later upsell figures unless Mitchell explicitly overrides the Brief budget for this flight.
- **Additional range:** If packet `budget_range_expansion` (or BRIEF_MEMORY) names a second range Mitchell asked for, emit a second Good/Better/Best set as `ranges` (or `tiers` + `tiers_expansion`). Keep the Brief-range table as the primary Doc Budget Breakdown. Rebuild CPC/clicks/conversions from `keywords.json` Planner/SERP findings when present — do not reuse stale invented CPCs. Still cite `benchmarks/cpc-cvr.json` rows and show the formula in JSON only.
- Only use rows in `benchmarks/cpc-cvr.json`.
- If that file `status` is `pending`, set `"status": "pending"`, still emit Good/Better/Best rows with spend from the range and blank CPC/clicks/conversions, plus the benchmark rows you need.
- Tiers from a min–max range: **Good** = min, **Better** = midpoint, **Best** = max. If only one number is given, Good = 80%, Better = 100%, Best = 125% (note that assumption).
- Formula: `clicks = spend / cpc`, `conversions = clicks * cvr`.
- `estimated_cpc` is a blended CPC across requested platforms (show per-platform math in `lines` for QA).
- Every numeric CPC/CVR cites `benchmark_ref`.
- Do **not** print a Math section in `brief.md` or on the live Doc Budget Breakdown tab. The Doc table is Good/Better/Best only.

## Output shape

```json
{
  "status": "ok|pending",
  "currency": "USD",
  "period": "monthly",
  "tiers": [
    {
      "name": "Good",
      "suggested_ad_spend": 0,
      "estimated_cpc": 0,
      "estimated_clicks": 0,
      "estimated_conversions": 0,
      "benchmark_ref": "",
      "lines": []
    },
    { "name": "Better" },
    { "name": "Best" }
  ],
  "notes": []
}
```
