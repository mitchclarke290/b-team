# AdRoll / NextRoll — brief format

Last compiled: 2026-09-14

## Sources

- Mitchell one-sheeter: https://www.adroll.com/one-sheeters/ad-sizes — **404** on 2026-09-14.
- Native web guidelines: https://help.adroll.com/hc/en-us/articles/360026491092-Native-Web-Ads-Format-Guidelines (Cloudflare blocked `web_fetch`; content via search snippet)
- RollWorks twin article: https://help.rollworks.com/hc/en-us/articles/360037879392-Native-Web-Ads-Format-Guidelines
- Creative services size list: https://help.rollworks.com/hc/en-us/articles/360037782052-AdRoll-ABM-Creative-Services
- NextRoll CRUD API format IDs: https://apidocs.nextroll.com/crud-api/reference.html

## B-Team preferences

- AdRoll is display/ABM creative **sizes**, not RSA-style copy. Do not invent a Fixed Ad Copy table for AdRoll.
- If a flight uses AdRoll, list the **six static + three native** set below as the creative checklist. Copy on native units should stay short (headline-scale); do not dump Meta primary text into a 320×50.

## Recommended web set (Help)

Minimum of **9** sizes for web: **6 static + 3 native**.

### Static image (px)

- 300×250 (medium rectangle)
- 320×50 (mobile leaderboard)
- 728×90 (leaderboard)
- 160×600 (wide skyscraper)
- 300×600 (half page)
- 970×250 (billboard)

### Native static (px)

- 600×500
- 600×600
- 600×315

API also enumerates additional IAB sizes (468×60, 336×280, 120×600, 250×250, Meta/IG companions, etc.). Do not require those unless the client’s AdRoll account uses them.

## Gaps

- File-type / KB limits were not on the fetched Help snippets (third parties cite ~150 KB for some static GIFs). Confirm in AdRoll UI before promising file-size rules in a brief.
- Replace the dead one-sheeter URL if Mitchell has a current PDF.
