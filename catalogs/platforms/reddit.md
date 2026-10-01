# Reddit Ads — brief format

Last compiled: 2026-09-14

## Sources

- Ad unit specifications (Mitchell): https://business.reddithelp.com/s/article/Reddit-Ad-Unit-Specifications
- Video: https://business.reddithelp.com/s/article/video-ad-specifications
- Free-form: https://business.reddithelp.com/s/article/free-form-ad-specifications
- `web_fetch` of Reddit Help often returns an empty “Loading” SPA. Limits below are from the official Help article text returned by search snippets of those same URLs (2026-09-14). Re-open the Help article in a browser if a flight actually builds Reddit.

## B-Team preferences (brief paste)

- Reddit is **not** a Fixed Ad Copy platform unless Mitchell adds it to the Campaign Brief **and** asks for Fixed. Default: recommendation only (`brief.json` `recommendations`), no campaign section.
- When we do write Reddit copy: **headline ≤100 characters** (Help max is 300; Help itself recommends ≤100, safer ≤80). Prefer ≤80 if truncation risk matters.
- Do not paste 40,000-character free-form body into the Campaign Brief tables.

## Official (Help)

| Field | Limit |
| --- | --- |
| Headline | 300 max; **recommend ≤100**; **safer ≤80** |
| Destination URL (video Help) | 268 |
| Display URL | 100; must match destination domain |
| Free-form body | 40,000; ~3–6 lines show in feed |
| Image/video caption (free-form) | 50 per asset |
| Image | JPG/PNG; card often 3 MB (1 MB on some placements) |
| Video | MP4/MOV, ≤30 fps, ≤1 GB, 2s–15 min; rec 5–30s |
| Carousel | 2–6 images |
| Free-form media | up to 20 images, 5 videos |

Recommended ratios (video/image Help): 1:1 1200×1200; 4:5 1200×1500; 4:3 1440×1080; 16:9 1920×1080; conversation thumbnails ~400×300.

CTA: picklist in Ads Manager.

## Gaps

- Full image-ad article not extracted (SPA). If Reddit is built, fetch Image Ad Specifications in-browser and append any placement-specific headline cuts (some compact placements cite 50-char headlines).
