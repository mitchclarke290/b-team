# Pinterest — brief format

Last compiled: 2026-09-28

## Sources

- Official ad specs: https://help.pinterest.com/en/business/article/pinterest-product-specs
- Advertising guidelines (targeting + authenticity): https://policy.pinterest.com/en/advertising-guidelines
- Audience targeting (site visitors, customer lists, engagement, actalike): https://help.pinterest.com/en/business/article/audience-targeting
- Ads Repository (transparency UI; SPA, little extract): https://ads.pinterest.com/ads-repository/

## B-Team preferences (brief paste)

- **Copy surface:** `PAds | {objective or Standard} | {audience} [| topic]` under Ad Copy when Pinterest is on the Campaign Brief. Do **not** create a live tab named `Fixed Ad Copy`.
- **Title:** paste **≤40 characters** (Help: first ~40 often show in feed; official max 100). Title case for long/display titles if used as a headline analog.
- **Description:** optional in-brief; Help max **800**. Descriptions do **not** show in home/search feed or up-close on ads — they feed relevance. Prefer a short relevance paragraph in `copy.json` notes only if Mitchell wants it; default paste is title + creative.
- Standard image **2:3 / 1000×1500**; video ads often **6–15 seconds** (Help recommended). CTA is the platform button, not a third copy field.

## Official copy fields (Help)

| Field | Official | Notes |
| --- | --- | --- |
| Title | 100 characters | First ~40 may show in feed; CJK/Arabic first ~30 |
| Description | 800 characters | Algorithm relevance; not shown in home/search feed on ads |
| Idea ads on-page text | 250 | Idea ads only |
| Quiz questions / answers | 96 / 48 | Quiz ads only |
| Showcase feature titles | 50 | Truncates after 50 |

## Creative (official, abbreviated)

| Format | Key specs |
| --- | --- |
| Standard image | PNG/JPEG; desktop 20 MB / in-app 32 MB; recommend 2:3 (1000×1500); taller than 2:3 may crop |
| Standard video | MP4/MOV/M4V; H.264 or H.265; ≤2 GB; 4s–15 min; recommend 6–15s; 1:1 or vertical 2:3 / 4:5 / 9:16 |
| Max-width video | Paid-only; height must not exceed 1:1 |
| Carousel (non-Sales) | 2–5 images; 1:1 or 2:3; 20 MB each |
| Collections | 1 hero + secondary (min 3 rec, max 24); hero 1:1 or 2:3 |

White/near-white and black/near-black image Pins get an automatic faint overlay in feed (Help).

## Targeting clues (official guidelines — not catalog IDs)

- Do **not** target sensitive health/medical condition, personal hardship (including emotional hardship), or proxies for those. Age under 18 forbidden.
- Allowed mechanics: geo, interests/keywords that are **not** sensitive-health proxies, site visitors (tag), customer lists (hashed email/MAID with Ad Data Terms), engagement, actalike. Customer lists need ≥100 matches to serve.

## Gaps

- Ads Repository search UI did not return creatives via fetch (SPA / login). Re-open in-browser if Mitchell needs live Pin examples.
- Showcase/Quiz/Idea ads: extra safe-zone pixels in Help; B-Team does not fill Ad Previews — confirm in Ads Manager if those formats are used.
