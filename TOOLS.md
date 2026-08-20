# TOOLS.md — The Briefs Team (B-Team) local notes

## Workspace map

- `catalogs/` — platform enums + Google/Meta targeting pick-lists (filled)
- `benchmarks/cpc-cvr.json` — CPC/CVR table used by the planner (filled)
- `template/section-map.json` — Google Doc heading → output-schema field (mapped)
- `template/output-schema.json` — canonical brief JSON
- `intake/` — normalized client packets
- `briefs/` — per-client output (`briefs/<slug>/`)
- `skills/` — specialist instructions (subagents load `AGENTS.md` + `TOOLS.md` + skills)

## Spawn conventions

Parent session only. Leaf specialists never call `sessions_spawn`.

Use `sessions_spawn` with `context: "isolated"` and a stable `taskName`:

| taskName | Skill | Writes |
| --- | --- | --- |
| `research` | `research-client` | `briefs/<slug>/research.json` |
| `keywords` | `research-keywords` | `briefs/<slug>/keywords.json` |
| `targeting` | `select-targeting` | `briefs/<slug>/targeting.json` |
| `copy` | `write-copy` | `briefs/<slug>/copy.json` |
| `search` | `build-search` | `briefs/<slug>/search.json` |
| `budget` | `plan-budget` | `briefs/<slug>/budget.json` |
| `qa` | `qa-brief` | `briefs/<slug>/qa.json` |

Pipeline skill for the parent: `orchestrate-brief`. After spawning required children, announce each activation in `#the-b-team`, then call `sessions_yield`. Do not poll.

## Catalogs are law (Meta / Google)

If a Meta or Google catalog file has `"status": "pending"`, that catalog subsection cannot be filled with invented IDs. Stop and ask Mitchell (or honor a prior "pass"). Other Brief-listed platforms (and Google surfaces with no catalog) use researched labels or a high-level demographics profile plus a flag.

## Google Doc fill

See **`SETUP.md` → Google Docs OAuth** for the full checklist.

Quick status:

1. `gog` installed (`brew install gogcli`) — done if `gog --version` works.
2. Docs + Drive APIs enabled on **`ad-ops-maintenance-agents`**.
3. Desktop OAuth client JSON → `gog auth credentials …` → `gog auth add {email} --services docs,drive`.
4. Verify: `./scripts/verify_gog_docs_auth.sh`
5. Fill plan (no write): `python3 scripts/fill_campaign_brief_doc.py <slug>`
6. Write live Doc **only after Mitchell confirms**: `python3 scripts/fill_campaign_brief_doc.py <slug> --confirm`
   Cell map: `template/doc-fill-map.json`. Creates one child tab under Ad Copy per campaign/ad group, and deletes tabs and platform sections this flight does not use (`--keep-unused` to keep them). Never fills Launch Checklist or Ad Previews.

## Sister workspace

- Ads Janitor: `~/.openclaw/workspaces/ads-janitor`. Do not run its mutation scripts from here.
- The Campaign Team (C-Team): `~/.openclaw/workspaces/c-team`. Slack `#the-c-team` (`C0BQCBUG65P`). After Mitchell confirms a brief, C-Team launches in-platform. B-Team does not call Ads write APIs.
