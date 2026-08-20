---
name: research-keywords
description: SERP- and Keyword Planner-backed keyword research for Search and PMax. Feeds build-search; does not write RSA copy or mutate Ads.
---

# Research keywords

Read `intake/<slug>.json` and `briefs/<slug>/research.json`. Write only `briefs/<slug>/keywords.json`.

Skip (write `"status": "skipped"` and stop) if the packet has neither `google_search` nor `google_pmax`.

## Time

Use up to **25 minutes**. Spend it on live SERPs and Planner, not on inventing a list from the offer sentence.

## Do

1. **Seeds.** From research (offer, ICP, audience packages, landing-page angles, geo labels) write 8–15 seed queries a real searcher would type. No brand-only seeds unless the client is a household name.
2. **Google SERPs.** For each important seed, search Google (web_search and/or browser). Record:
   - Organic titles / H1-style phrasing that repeats
   - People Also Ask / related questions
   - Related searches / “people also search for”
   - Ads that actually appear (advertiser + headline language), if visible
   - Which queries look commercial (`near me`, cost, install, book) vs informational (`how`, `what is`)
3. **Keyword selection.** Build per `research.audience_packages` theme (same `{audience} | {theme}` naming search will use). Prefer terms that showed up in SERPs or Planner, not synonyms you invented. Commercial intent first. Drop DIY, jobs, wholesale, and other off-ICP queries into negatives.
4. **Google Keyword Planner (if possible).** Read-only. Never create a Keyword Plan, campaign, or mutate an ad account.
   - If a Google Ads MCP tool can generate keyword ideas / historical metrics, use it with the seeds + client site URL.
   - Pass `customer_id` / MCC only if Mitchell or the packet provided them. Do **not** guess client account IDs. A test MCC is allowed only as a Planner lookup host, never as “this client’s account.”
   - Record monthly searches, competition, and CPC band when the API returns them.
   - If Planner is missing, unauthorized, or errors: set `keyword_planner.status` to `unavailable` with the reason, and finish from SERPs. Do not fake volumes.

## Do not

- Write RSA headlines, sitelinks, or callouts (`build-search` owns those).
- Pick catalog targeting IDs.
- Use Broad match on **positive** keywords (PHRASE or EXACT only).
- Invent search volume or CPC.
- Call Google Ads write APIs.

## Counts (when Search is on)

For **each** Search theme / ad group you recommend:

- At least **40** unique positive keywords (text ≤ 80 chars)
- Mix of `PHRASE` and `EXACT` only
- No duplicate text inside the group
- At least **30** negative stems for that group (`BROAD` OK on simple negatives)
- Plus **100** universal negatives (account-level)

PMax on the Brief: at least **50** search themes (no match type), ≤ 80 chars.

## Output shape

```json
{
  "status": "ok",
  "keyword_planner": {
    "status": "ok|unavailable",
    "reason": "",
    "customer_id_used": null
  },
  "seeds": [{ "query": "", "source": "research|site|cx" }],
  "serp_notes": [
    {
      "query": "",
      "source_url": "",
      "paa": [],
      "related": [],
      "ads_seen": [],
      "intent": "commercial|informational|mixed"
    }
  ],
  "ad_groups": [
    {
      "name": "Homeowners | Solar",
      "audience": "Homeowners",
      "theme": "Solar",
      "keywords": [{ "text": "", "match": "PHRASE", "source": "serp|planner|both", "avg_monthly_searches": null, "competition": null }],
      "negative_keywords": [{ "text": "", "match": "BROAD", "reason": "" }]
    }
  ],
  "pmax_search_themes": [],
  "universal": {
    "negative_keywords": [{ "text": "", "match": "BROAD", "reason": "" }]
  }
}
```
