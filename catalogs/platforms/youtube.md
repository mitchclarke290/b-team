# YouTube Ads (Video & Bumper Ads) — brief format

Last compiled: 2026-12-03

## Sources (official)

- Video ad asset specifications: https://support.google.com/google-ads/answer/17091270
- About video ad formats (Bumper ads): https://support.google.com/google-ads/answer/2375464
- About Video reach campaigns: https://support.google.com/google-ads/answer/10581234
- Google Ads brief format (parent): `catalogs/platforms/google.md`

## B-Team preferences (brief paste)

- Follow `catalogs/platforms/google.md` for standard Google Video/YouTube copy tables when full responsive video assets are used: **20** headlines (≤30 chars), **7** long headlines (75–90 chars, title case), **7** descriptions (≤90 chars), CTA (≤10 chars).
- For **6-second YouTube Bumper Ads** (Video Reach Campaigns — Efficient Reach / Target Frequency):
  - Map each bumper creative by **filename** and **Drive/YouTube link** alongside its aspect ratios (16:9, 9:16, 1:1).
  - Include **Headline** (≤30 chars / ≤90 chars depending on Video Reach vs Video Action placement), **Description** (≤90 chars), **CTA** (≤10 chars, e.g., `Book Now`, `Learn More`), and **Final URL**.
  - **Remarketing note:** Bumper ad views increment public YouTube view counts, but do **not** count toward TrueView views; remarketing lists **cannot** be built directly off bumper ad views. Pair with site-visitor remarketing (Google/GA4 pixel) or skippable in-stream/action campaigns if video-viewer retargeting is needed.

## Official specifications (Google Ads Help Center)

### Bumper Ads (Non-Skippable)

| Spec | Official Requirement |
| --- | --- |
| **Duration** | **5–6 seconds** (maximum 6 seconds), non-skippable |
| **Hosting** | Must be hosted on YouTube (Public or Unlisted) |
| **Bidding** | **Target CPM** (pay per 1,000 impressions) |
| **Campaign Type / Subtype** | Video → Video Reach Campaigns (*Efficient reach* or *Target frequency* or *Non-skippable reach*) |
| **Placements** | Pre-roll, mid-roll, post-roll on YouTube & Google Video Partners (plus Shorts when 9:16 is supplied) |

### Video Asset Specifications

| Aspect Ratio | Resolution | Format & Size |
| --- | --- | --- |
| **Horizontal (16:9)** | 1920 × 1080 px | .MP4, .MOV, .MPG (MPEG-2/4), WebM, etc.; < 256 GB |
| **Vertical (9:16)** | 1080 × 1920 px | Recommended for Shorts & mobile vertical inventory |
| **Square (1:1)** | 1080 × 1080 px | Supported across in-feed / partner placements |

*Note:* Google Ads enables "Video enhancements" (auto-vertical 9:16) by default unless opted out; uploading native 16:9, 9:16, and 1:1 files prevents awkward auto-cropping.

### Companion & Text Asset Specifications

| Asset | Video Reach Campaign Limit | Video Action / PMax / DGen Limit |
| --- | --- | --- |
| **Headline** | ≤ 90 characters (recommended ≤ 30 for multi-surface) | ≤ 30 characters |
| **Long headline** | — | ≤ 90 characters |
| **Description** | ≤ 90 characters | ≤ 90 characters |
| **Call to Action (CTA)** | ≤ 10 characters | ≤ 10 characters |
| **Companion banner (desktop)** | 300 × 60 px (JPG/PNG/GIF, ≤ 150 KB) or auto-generated from channel | — |
| **Final URL** | ≤ 2,048 characters | ≤ 2,048 characters |

## Gaps

- YouTube topics, placements, and video keywords do not have a local static ID catalog in `catalogs/google/`; targeting specialist uses researched labels from `research.json` (`non_catalog_targeting_clues`) alongside `catalogs/google/` demographics, affinity, and in-market segments.
