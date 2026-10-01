# Platform format docs

Internal B-Team reference for **brief-ready** copy, creative sizes, and field limits.

Official platform specs are the floor. **B-Team preferences** in each file override the brief paste (they can be stricter). Mitchell may edit preference sections at any time.

## How to use

- Copy, QA, and live-Doc fill read `catalogs/character-limits.json` for numeric paste rules and these files for format / field layout.
- Child copy tabs: [tab-naming.md](tab-naming.md) (`TAds | Video | Families`, `GAds | Search | Solar`, …). Shortest unique name wins.
- The template **Fixed Ad Copy** table is a guideline only. Adapt columns per this folder; do not create a live tab named Fixed Ad Copy.
- Build campaign sections only for platforms on the Campaign Brief. These docs still apply when a platform is *recommended* (research) or later added to a flight.

## Files

| Slug | File | Brief copy surface |
| --- | --- | --- |
| _(all)_ | [tab-naming.md](tab-naming.md) | Child tab titles |
| `tiktok` | [tiktok.md](tiktok.md) | `TAds \| …` — one line ≤100 in Ad Copy; creative in Creative Image |
| `linkedin` | [linkedin.md](linkedin.md) | `LAds \| …` — headline + intro (adapt from Fixed Ad Copy guideline) |
| `meta` | [meta.md](meta.md) | `MAds \| …` |
| `google` | [google.md](google.md) | `GAds \| Search/PMax/DGen/YouTube \| …` |
| `reddit` | [reddit.md](reddit.md) | `RAds \| …` if listed; else recommendation only |
| `pinterest` | [pinterest.md](pinterest.md) | `PAds \| …` — title ≤40 feed-safe (official 100); 2:3 Pins |
| `adroll` | [adroll.md](adroll.md) | Display sizes when AdRoll/NextRoll is in play |

## Missing platform

If research recommends or the Brief lists a platform with **no file here**:

1. Find **official** ad-spec documentation (Ads Manager help, business help, Ads API).
2. Create `catalogs/platforms/<slug>.md` in this folder (same sections: sources, copy fields, creative, B-Team preferences, gaps).
3. Add paste-rule numbers to `catalogs/character-limits.json` when they affect brief copy.
4. Cite the official URLs. Do not invent limits.

Research writes the new file during the research window; the parent may finish it if research only recorded sources.
