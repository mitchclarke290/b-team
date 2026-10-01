# Google Local Services Ads (LSA) — brief format

Last compiled: 2026-09-14

## Sources (official)

- Overview: https://support.google.com/localservices/answer/7549347
- Getting started (US): https://support.google.com/localservices/answer/6224841
- How leads work / pay-per-valid-lead: https://support.google.com/localservices/answer/7195435
- Bidding: https://support.google.com/localservices/answer/10125017
- Lead types (API enum): https://developers.google.com/google-ads/api/reference/rpc/v24/LocalServicesLead

## What LSA is

Not a RSA/copy-tab platform. Ads are a **business profile** in Google Search (and Maps) showing name, tracking phone, location/service cities, reviews/rating, hours, Google Verified badge (select verticals), photos, and bio/callouts. Customers **call, message, or book**. Advertiser pays for **valid leads**, not clicks.

## Official (Help)

| Field / mechanic | Official |
| --- | --- |
| Creative | Profile, not headline/description paste counts |
| Bio / callouts | Highlights such as locally owned or free estimates (Help: answer/7660838) |
| Phone | Google tracking number forwarded to business |
| Lead types | Phone call, message, booking (US/Canada for message/booking) |
| Budget | Average weekly budget; monthly max ≈ weekly × weeks in month |
| Bidding | Maximize leads (Help recommends ~10 leads/week budget); tCPL; Max per lead (manual) |
| Ranking | Bid + responsiveness + reviews (not copy tests) |

## B-Team preferences

- LSA is **recommendation-only** unless Mitchell lists it on the Campaign Brief. Do not build an LSA campaign section or child copy tab.
- If later built: no RSA paste; document service categories, service area labels, hours, and call/message SLA. C-Team / Ads Janitor own live LSA inbox writes.

## Gaps

- Full bio/callout character maxima were not on the overview page; fetch https://support.google.com/localservices/answer/7660838 in-browser if a flight actually builds LSA.
- Category IDs (e.g. waterproofing) live in Google’s local services ID list, not invented here.
