---
name: build-search
description: Paste-ready RSA, Google assets/extensions, and keyword lists copied from keywords.json.
---

# Build search assets

Read packet + research.json + `briefs/<slug>/keywords.json` (required when Search or PMax is on). Write `briefs/<slug>/search.json`.

## Keywords come from the keywords specialist

Do **not** invent a parallel keyword list. Copy positives, per-group negatives, universal negatives, and PMax themes from `keywords.json`. You may drop a term that breaks match-type / char-limit / duplicate rules, and you may fill a shortfall only from `serp_notes` in that file. If `keywords.json` is missing or `status` is not `ok`, fail rather than free-typing 40 keywords.

## Search ad groups

Name every ad group `{audience} | {theme}` using `research.audience_packages` (same names as `keywords.json`). Live Doc tab: `Search — {theme}`.

For **each** Search ad group:

- **40** unique keywords (from keywords.json)
- Mix of `PHRASE` and `EXACT` only (no Broad positives)
- No duplicate keyword text inside the group (including across match types)
- ≤ 80 chars
- Own landing page

## PMax

For **each** PMax asset group: **50** search themes from `keywords.json`, ≤ 80 chars, no match type. Skip this section if PMax is not on the Campaign Brief.

## Negatives

- **100** universal negative keywords (account-level)
- **30** negatives **per Search ad group**
- Prefer `BROAD` on simple stems so one negative covers variants
- Surgical: do not block desired queries (e.g. do not negative `free` if the offer is free roof)
- Match types only `BROAD` | `PHRASE` | `EXACT`

## Assets (paste shape in brief.md)

Callouts: ≥4, ≤ 25 chars. brief.md = one paste line per callout, no counts.

Sitelinks: ≥4. In brief.md **and** the live Doc the **sitelink title is a heading, not a bullet** (plain text, no markdown bold — bold becomes a bullet in gog). Then a bullet list of:

- Description 1 (≤ 35)
- Description 2 (≤ 35)
- URL

No "Description 1:" labels.

Structured snippets: header must be in `catalogs/google/assets.json`. In brief.md do **not** add a "Structured snippets" label. Like a sitelink title, the **header is a plain heading, not a bullet and not bold** — print the snippet as it should read, with values as bullets under it:

```
Service catalog
- Solar Install
- Roof Replacement
```

## JSON

Keep structured fields for QA. `ad_groups` is an array (one object per Search ad group).
