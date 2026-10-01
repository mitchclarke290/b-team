# Meta (Facebook / Instagram) — brief format

Last compiled: 2026-09-14

## Sources

- Mitchell: https://www.facebook.com/business/help/980593475366490 and https://www.facebook.com/business/ads-guide/update — both returned HTTP 400 to `web_fetch` on 2026-09-14 (login/JS wall).
- Existing B-Team paste already sourced from https://www.facebook.com/business/help/223409425500940 (recommended visible lengths) plus `catalogs/character-limits.json`.
- CTA enum: `catalogs/meta/cta-enum.json` only.

## B-Team preferences (brief paste)

These are **stricter than Meta’s hard maxima**. Copy that only fits the 2,200-character primary-text ceiling is invalid for briefs.

Per named ad set (`MAds | Leads | {audience}` or shorter if unique):

- **7** primary texts, **120–300** characters, complete energetic sentences (avoid loose fragments).
- **7** headlines, **≤34** characters (`< 35`).
- **7** descriptions, **≤34** characters.
- CTA from `catalogs/meta/cta-enum.json` only.
- Angle-diverse variations, not synonym swaps.

## Official / Ads Guide (typical)

Confirm in Ads Manager / Ads Guide when a placement is unusual (Stories vs Feed vs Reels).

| Field | Ads Guide typical | B-Team enforce |
| --- | --- | --- |
| Primary text | ~125 recommended visible; hard max ~2,200 | 120–300 |
| Headline | ~40 recommended; ~27 safer on some feeds | ≤34 |
| Description | Often hidden on mobile Feed; ~25–27 visible | ≤34 |
| Image | 1.91:1 (1080×566+), 1:1, 4:5 | Creative notes only; no Ad Previews fill |
| Video / Reels | 9:16, 1:1, 16:9; Reels 9:16 | Match client assets when provided |

## Brief / live Doc

- Not Fixed Ad Copy. Child tabs under Ad Copy.
- Targeting: catalog IDs only (`catalogs/meta/`). No Search/Browsing History Seed on Meta.

## Gaps

- Re-fetch Ads Guide when Meta unblocks automated fetch; update this file if placement-specific limits diverge from paste rules.
