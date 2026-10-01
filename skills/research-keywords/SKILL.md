---
name: research-keywords
description: SERP- and Keyword Planner-backed keyword research for Search and PMax. Feeds build-search; does not write RSA copy or mutate live delivery.
---

# Research keywords

Read packet (or `intake/<slug>.json`), `research.json`, and `BRIEF_MEMORY.md` (under `clients/<client-slug>/briefs/<flight-slug>/` or `briefs/<slug>/`). Consult `clients/<client-slug>/CLIENT_MEMORY.md` as well. Write only `keywords.json` in the active brief directory.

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
4. **Google Keyword Planner (if possible).** Research-tool writes are allowed (Keyword Plan create/update, ideas, forecasts, historical metrics). Never create or mutate anything that can *run live* or spend.
   - If a Google Ads MCP tool can generate keyword ideas / historical metrics, use it with the seeds + client site URL.
   - **Planner host:** Use Google Ads customer ID `3077854578` (`307-785-4578`) as the Keyword Planner / research-tool environment (`customer_id`). Login MCC `5671434588` (`567-143-4588`) as `login_customer_id` / `GOOGLE_ADS_LOGIN_CUSTOMER_ID`.
   - **Client account ID:** The parent asks Mitchell for a client CID *only on the initial brief request* if it is missing. Specialists do not re-ask mid-flight. If a client CID is on the packet, record it as `keyword_planner.client_customer_id` and use it for client-specific *reads*; otherwise keep `3077854578` as the Planner host. Do not guess a client CID. Do not treat the Planner host as “this client’s account.”
   - **No live delivery writes:** Planner/research mutate is OK. Never create or edit campaigns, ad groups, ads, assets, live budgets/bids, or apply negatives to a serving account. If a tool is ambiguous, treat it as live and skip it.
   - Do **not** invent or scrape some other client account ID.
   - Record monthly searches, competition, and CPC band when the API returns them.
   - If Planner is missing, unauthorized, or errors: set `keyword_planner.status` to `unavailable` with the reason, and finish from SERPs. Do not fake volumes.

## Do not

- Write RSA headlines, sitelinks, or callouts (`build-search` owns those).
- Pick catalog targeting IDs.
- Use Broad match on **positive** keywords (PHRASE or EXACT only).
- Invent search volume or CPC.
- Call Google Ads write APIs that change live delivery (campaigns, ads, budgets, bids, serving negatives). Planner/research-tool writes are allowed.

## Counts (when Search is on)

For **each** Search theme / ad group you recommend:

- At least **40** unique positive keywords (text ≤ 80 chars)
- Mix of `PHRASE` and `EXACT` only
- No duplicate text inside the group
- At least **30** negative stems for that group (`BROAD` OK on simple negatives)
- Plus **100** universal negatives (account-level; required on the live `GAds - Universal Keywords` tab — never leave that tab empty)

PMax on the Brief: at least **50** search themes (no match type), ≤ 80 chars. **Never questions** (no `?`, no who/what/when/where/why/how/is/are PAA-style interrogatives). Record People Also Ask in `serp_notes.paa` only. Also output **100** PMax/account negative keywords (`universal.negative_keywords` and `pmax_negative_keywords` — same list is fine when Search is off).

## Output shape

```json
{
  "status": "ok",
  "keyword_planner": {
    "status": "ok|unavailable",
    "reason": "",
    "customer_id_used": "3077854578",
    "client_customer_id": null,
    "asked_mitchell_for_client_id": false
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
