# TikTok — brief format

Last compiled: 2026-09-14

## Sources

- Mitchell: Fixed Ad Copy; **one line of ad copy up to 100 characters for the whole ad**.
- TikTok Ads Help hub (Mitchell): https://ads.tiktok.com/resources/help/category?id=5pc1e9Q09towekjAqXm8b1
- In-feed / Spark specs are JS-heavy; `web_fetch` of ads.tiktok.com help articles returned empty shells on 2026-09-14. Cross-check in Ads Manager before launch. Third-party summaries of Ads Manager behavior (in-feed caption hard-stop at 100) match Mitchell’s preference.

## B-Team preferences (brief paste)

These win for B-Team briefs even if Ads Manager allows more (Spark organic captions).

- **Copy surface:** `TAds | Video | {audience} [| topic]` under Ad Copy. One line, ≤100 characters, in **Ad Copy**; matching video in **Creative Image**. Adapt the Fixed Ad Copy guideline — do not create a `Fixed Ad Copy` tab.
- **Whole ad copy:** **one line**, **≤100 characters** including spaces. No second field (no separate headline / description / intro in the brief).
- No line breaks, hashtags-as-strategy, or URLs in the caption. CTA is the platform button plus the one line.
- Front-load hook + location/offer; feed UI often truncates visually before 100.
- Match reviewed creative (burned-in VO / end cards) when assets are provided.

## Official / commonly enforced (Ads Manager)

Treat as launch constraints; confirm in-platform if a flight uses Spark vs non-Spark.

| Field | Typical limit | Notes |
| --- | --- | --- |
| In-feed / TopView caption (non-Spark) | 100 characters | Hard cap in Ads Manager for standard in-feed |
| Spark Ads caption | Organic post (much longer) | Do **not** paste Spark-length captions into B-Team Fixed copy |
| Display name | ~20 Latin / ~10 CJK | Profile, not brief copy |
| CTA | Enum in Ads Manager | Shop Now, Learn More, etc. — no custom CTA text |
| Video | 9:16 preferred; 720×1280+; MP4/MOV; often 5–60s for in-feed | Leave UI safe zones (top/right/bottom) clear of logos |

## Brief / live Doc

- **Do not create a `Fixed Ad Copy` tab for TikTok.** Use the existing Ad Copy child tab: `TAds | Video | {audience}` (example: `TAds | Video | Families`).
- Table columns: **Creative Image:** | **Ad Copy:**
  - Creative column = **filename only**, hyperlinked (`[SIPS_Shorts_01_v4.mp4](url)`). No duration, ratio, or shot list in the cell.
  - Ad copy column = one line ≤100 characters — upbeat seller copy, not a narration of the video.
- Landing page stays in the tab’s Landing Page table.
- `copy.json` → `fixed.platform: "tiktok"`, `variants[].unit_heading` matching the live tab title, `ad_copy` only (leave `headline` / `description` empty).

## Gaps

- Official TikTok help pages did not extract via fetch (SPA). Re-pull Ads Manager “About in-feed ads” / creative specs if Mitchell needs pixel-perfect video safe zones in the Doc (B-Team does not fill Ad Previews).
