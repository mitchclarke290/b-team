# Google Ads — brief format

Last compiled: 2026-09-14

## Sources (official)

Hub Mitchell listed: https://support.google.com/google-ads/answer/13676244

Child spec pages (fetched 2026-09-14):

- Search: https://support.google.com/google-ads/answer/17092074
- Performance Max: https://support.google.com/google-ads/answer/17091269
- Demand Gen: https://support.google.com/google-ads/answer/17091672
- Video: https://support.google.com/google-ads/answer/17091270
- Responsive display: https://support.google.com/google-ads/answer/17090561

CJK: double-width characters count as 2 on Google text assets.

## B-Team preferences (brief paste)

B-Team **counts** can exceed Google’s “recommended quantity” so the live Doc stays paste-complete. Never exceed **character** maxima.

| Surface | Headlines | Long headlines | Descriptions |
| --- | --- | --- | --- |
| Search RSA | **20**, ≤30 chars | **none** | **6**, ≤90 |
| PMax / DGen / YouTube | **20**, ≤30 | **7**, **75–90**, **title case** | **7**, ≤90 |

Also: sitelink text 25 / desc 35; callout 25; snippet values 25 and headers only from `catalogs/google/assets.json`. Search History Seed ≥50. Browsing History Seed ≥25 unique URLs, **never the client site**. PMax: 50 search themes when PMax is on; **100 campaign negative keywords** on each PMax tab. Search: 30 negatives per ad group plus 100 account-level (universal) negatives. Live Doc must fill `GAds - Universal Keywords` and `GAds - Assets & Extensions` whenever Search or PMax is on — never leave those tabs empty.

## Official character maxima (Help Center)

### Search — Responsive search ads

| Asset | Official max | Quantity (Help) |
| --- | --- | --- |
| Headlines | 30 | 1–15 (Help); B-Team paste 20 |
| Descriptions | 90 | 1–4 (Help); B-Team paste 6 |
| Final URL | 2,048 | 1 |

Search “Ad assets” table on the same page also lists 25-char headlines / 90-char descriptions for some asset types — **RSA headlines stay 30**.

Business name 25; logo 1:1 1200×1200 (min 128).

### Performance Max

| Asset | Official |
| --- | --- |
| Headlines | 30; include ≥1 with ≤15 chars; min 3 / max 15 (B-Team still pastes 20 ≤30) |
| Long headline | 90; try ≥30 (B-Team 75–90 title case) |
| Descriptions | 90; min 2 / max 5 (B-Team 7) |
| Business name | 25 |
| Display path | 15 each, max 2 |

Images: 1.91:1 1200×628; 1:1 1200×1200; 4:5 960×1200 optional; logos 1:1 and 4:1. JPG/PNG ≤5 MB.

Video optional: 16:9, 1:1, 9:16, ≥10s, up to 15. Upload custom video in all three orientations to avoid auto-gen.

### Demand Gen

| Asset | Official |
| --- | --- |
| Headlines | 40; **≥1 headline ≤30** so Display can serve |
| Descriptions | 90 |
| Business name | 25 |
| Images | 1.91:1 1200×628; 1:1 1200×1200; logo 1:1; vertical 4:5 960×1200 optional |
| Video | 10–60s; 16:9, 9:16 or 4:5, 1:1 |

B-Team still pastes 20 short headlines at **30** chars (fits the “at least one ≤30” rule for all of them) plus 7 long headlines 75–90.

### Video campaigns (YouTube)

In-feed-style text: headlines 40/line (2 lines); descriptions 35/line (2 lines).  
Video action: headline 30, long headline 90, description 90, CTA 10.  
Masthead: headline ≤40, description ≤60, CTA ≤15.  
Video action/reach: 16:9 / 9:16 / 1:1; often ≥10s; bumpers 6s.

B-Team YouTube copy tabs follow PMax/DGen paste counts (20 / 7 long / 7 desc) unless Mitchell specifies in-stream-only fields.

### Responsive display

Headlines 30 (1–5); long headline 90 (1); descriptions 90 (1–5); business name 25. Images 1.91:1 and 1:1 required.

## Brief / live Doc

- Build only campaign types on the Campaign Brief.
- Targeting IDs from `catalogs/google/` only.
- No live campaign/ad/budget writes. Keyword Planner research writes OK.
