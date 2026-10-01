# LinkedIn — brief format

Last compiled: 2026-09-14

## Sources

- Video ads specs: https://business.linkedin.com/advertise/ads/sponsored-content/video-ads/specs (redirect from Mitchell’s video-ads guide URL)
- Single image specs: https://business.linkedin.com/advertise/ads/sponsored-content/single-image-ads-specs (from https://business.linkedin.com/marketing-solutions/success/ads-guide/single-image-ads)
- Help Center (full technical): https://www.linkedin.com/help/lms/answer/a424737

## B-Team preferences (brief paste)

- **Copy surface:** `LAds | {campaign type} | {audience} [| topic]` child tab under Ad Copy. Start from the Fixed Ad Copy guideline (Headline + Intro) and change columns if the format doc or placement needs it. Do **not** create a live tab named `Fixed Ad Copy`.
- **Headline:** stay at LinkedIn’s **70-character recommended** length (do not use the 200 max in briefs).
- **Introductory text (Text column):** stay at **150-character recommended** (do not use the 600 max in briefs).
- One variant = one row. Do not invent Message Ads / Conversation Ads copy unless the Campaign Brief lists them.

## Official copy fields

### Video ads

| Field | Recommended | Maximum |
| --- | --- | --- |
| Ad name | — | 255 |
| Headline | 70 | 200 |
| Introductory text | 150 | 600 |

CTAs (enum): Apply, Download, View Quote, Learn More, Sign Up, Subscribe, Register, Join, Attend, Request Demo.

### Single image ads

| Field | Limit |
| --- | --- |
| Ad name | 255 optional |
| Headline | 70 |
| Introductory text | 150 |
| Description (LAN only) | 70 — only if LinkedIn Audience Network |

## Creative (official)

### Video

- File: MP4; AAC or MPEG4 audio; ~30 fps
- Duration: 3 seconds–30 minutes
- Size: 75 KB–500 MB
- Ratios: 4:5, 9:16, 16:9, 1:1 (min width/height 360; max 1920)
- Thumbnail: JPG/PNG, 2 MB, match video ratio
- Destination URL ≤ 2000 characters, http(s)

### Single image

- jpg, png, or gif; 5 MB
- 1.91:1 (1200×628 rec) — desktop + mobile
- 1:1 (1200×1200 rec) — recommended across devices
- Vertical: 4:5 preferred for mobile CTR; 1:1.91 still supported but may letterbox

## Brief / live Doc

- Child tab `LAds | {type} | {audience}` (see tab-naming.md). Reuse the live title if one exists.
- `copy.json` → `fixed.platform: "linkedin"`, `variants[].unit_heading` = that tab
- `variants[].headline` + `variants[].ad_copy` (intro). Start from Headline + Intro; change columns if needed.
- QA: headline ≤70, intro ≤150 for B-Team paste.
