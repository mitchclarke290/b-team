---
name: build-search
description: Paste-ready RSA, Google assets/extensions, and keyword lists copied from keywords.json.
---

# Build search assets

Read packet + research.json + `keywords.json` (keywords required when Search or PMax is on) + `~/.openclaw/workspaces/clients/<client-slug>/briefs/<flight-slug>/BRIEF_MEMORY.md` and `~/.openclaw/workspaces/clients/<client-slug>/CLIENT_MEMORY.md`. Write `search.json` in the active brief directory.

## Keywords come from the keywords specialist

Do **not** invent a parallel keyword list. Copy positives, per-group negatives, universal negatives, and PMax themes from `keywords.json`. You may drop a term that breaks match-type / char-limit / duplicate rules, and you may fill a shortfall only from `serp_notes` in that file. If `keywords.json` is missing or `status` is not `ok`, fail rather than free-typing 40 keywords.

## Search ad groups

Name every ad group `{audience} | {theme}` using `research.audience_packages` (same names as `keywords.json`). Live Doc tab: `GAds | Search | {theme}` (add audience or a topic segment only if two Search tabs would collide). Reuse `live_doc_tab` if the Brief already has a Search child tab.

For **each** Search ad group:

- **40** unique keywords (from keywords.json)
- Mix of `PHRASE` and `EXACT` only (no Broad positives)
- No duplicate keyword text inside the group (including across match types)
- ≤ 80 chars
- Own landing page

## PMax

For **each** PMax asset group: **50** search themes from `keywords.json`, ≤ 80 chars, no match type, **no questions**. Drop any theme with `?` or interrogative phrasing; fill the shortfall only from non-question `serp_notes.related` or keyword texts in that file. **PMax campaign negative keywords:** paste the same **100** campaign/account negatives onto every PMax tab (from `keywords.json` universal negatives when Search is off, or `pmax_negative_keywords` when present). Skip this section if PMax is not on the Campaign Brief.

## Negatives

- **100** universal negative keywords (account-level) whenever Search or PMax is on. These are required on the live `GAds - Universal Keywords` tab — never ship that tab empty.
- **30** negatives **per Search ad group**
- Prefer `BROAD` on simple stems so one negative covers variants
- Surgical: do not block desired queries (e.g. do not negative `free` if the offer is free roof)
- Match types only `BROAD` | `PHRASE` | `EXACT`
- YouTube-only (no Search, no PMax): skip account-level keyword negatives (not applicable to that campaign type)

## Assets (paste shape in brief.md)

Required whenever Google Ads Search is on (and whenever PMax is on). Live tab `GAds - Assets & Extensions` must be filled — never an empty Type/Details shell.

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
