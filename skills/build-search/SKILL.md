---
name: build-search
description: Search ad-group keywords, PMax themes, universal/ad-group negatives, and paste-ready assets.
---

# Build search assets

Read packet + research.json. Write `briefs/<slug>/search.json`.

## Search ad groups

Name every ad group `{audience} | {theme}` using `research.audience_packages`. Live Doc tab: `Search — {theme}`.

For **each** Search ad group:

- **40** unique keywords
- Mix of `PHRASE` and `EXACT` only (no Broad positives)
- No duplicate keyword text inside the group (including across match types)
- ≤ 80 chars
- Own landing page

## PMax

For **each** PMax asset group: **50** search themes, ≤ 80 chars, no match type. Skip this section if PMax is not on the Campaign Brief.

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
