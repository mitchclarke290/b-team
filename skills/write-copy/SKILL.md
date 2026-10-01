---
name: write-copy
description: Write platform ad copy to B-Team paste rules. YouTube when listed; fixed copy only for LinkedIn/TikTok. Parent must spawn this specialist with model openai/gpt-6-sol.
---

# Write copy

Read packet + `research.json` + `BRIEF_MEMORY.md` (under `clients/<client-slug>/briefs/<flight-slug>/`), and `clients/<client-slug>/CLIENT_MEMORY.md`. Use the client and brief memories for inspiration, but prioritize current packet facts and do not turn unverified learnings into claims. Write only `clients/<client-slug>/briefs/<flight-slug>/copy.json`.

## Paste law

Brief copy blocks contain **only paste-ready ad text**. No character counts, explanations, or labels like `Ad set: Homeowners` or `Search — …` inside the copy lists.

**Ad copy is always a bullet list** (one bullet per variation). Group by type (primary texts / headlines / descriptions) under a **named unit heading** that matches the live Doc tab. The heading is navigation, not ad copy.

## Named units → live Doc tabs

Pattern (see `catalogs/platforms/tab-naming.md`): `{Platform abbr} | {Campaign type} | {Audience} | {Topic}`

Omit any segment that is not needed to tell tabs apart. Shorter is better. Reuse a tab that already exists on the live Doc.

Examples:

- Meta: `MAds | Leads | Homeowners`
- Google Search: `GAds | Search | Solar` (add audience or topic only if two Search tabs would otherwise collide)
- Google Demand Gen: `GAds | DGen | {audience}`
- Google PMax: `GAds | PMax | {audience}`
- YouTube: `GAds | YouTube | {audience}`
- TikTok: `TAds | Video | Families` (add `| Sauce` only for a second Families tab)
- LinkedIn: `LAds | Single Image | Ops`

Store that string as `unit_heading` / `live_doc_tab`. Do not put it inside the copy bullets.

Each unit has its **own landing page**.

## Platform format docs

Read `catalogs/platforms/<platform>.md` and `catalogs/character-limits.json` before drafting. Preferences in those docs override looser official maxima for brief paste.

## Fixed Ad Copy (guideline)

The template Fixed Ad Copy table is a **starting layout only** for TikTok/LinkedIn-style ads. Adapt columns to `catalogs/platforms/<slug>.md`. Never create a live tab named `Fixed Ad Copy`.

Produce TikTok/LinkedIn variants only if those platforms are on the packet. Otherwise `"status": "skipped"`.

**TikTok** (`catalogs/platforms/tiktok.md`): `TAds | Video | {audience}` tab. **Creative Image** = *creative filename only*, hyperlinked to the asset URL (`creative_name` + `creative_url`). No shot descriptions in that cell. **Ad Copy** = one line ≤100. Leave `headline` / `description` empty.

Do **not** narrate the video (no “friends walking in,” “baskets hit the table,” play-by-play). Match the spot’s *angle* (easy stop, sauce, table service, crew night) with upbeat, exciting seller language informed by `research.successful_ad_examples` and `industry_copy_angles`. Sell the feeling, offer, and CTA.

**LinkedIn** (`catalogs/platforms/linkedin.md`): `LAds | {type} | {audience}` tab. Headline ≤70, intro (`ad_copy`) ≤150. Start from Headline + Intro; change columns if the placement needs it.

## Meta (MAds)

When Meta is requested, per ad set:

- **7** primary texts, **120–300** characters, mixed lengths. Write complete, energetic, conversational sentences. Avoid loose choppy sentence fragments (e.g. do not write standalone fragments like 'Chef-prepared meals for parents and kids'). Rare, deliberate list-style emphasis only when highlighting product benefits at the end of a thought.
- **7** headlines, **< 35** characters
- **7** descriptions, **< 35** characters
- CTA from `catalogs/meta/cta-enum.json`

## Google Search

When Google Search is requested, per Search ad group:

- **20** headlines, **< 31** characters
- **6** descriptions, **< 91** characters
- **No long headlines**

## Google PMax / Demand Gen / YouTube

When PMax, Demand Gen, or YouTube is requested, per ad/asset group:

- **7** long headlines, **75–90** characters, **title case**
- **20** headlines and **7** descriptions, using the same limits as Search

Store Search separately so it never carries long headlines. Store YouTube in `youtube` (do not skip YouTube when it is on the packet).

Use `research.successful_ad_examples` for angle inspiration only — do not paste competitor copy.

## A/B schedule

Week 0 / Week 2 / Week 4: title + what changes.

## Landing pages

Use `research.landing_pages`. One primary URL **per ad set / ad group**.

## Tone

Match `research.tone`. No `claims_avoid`. No brand guide → match the website.

## Angle Diversity (Required)

Within every field/type for a named unit, make each line meaningfully distinct while still communicating the approved core proposition. Deliberately vary the dominant angle across practical benefits, product/service features, craftsmanship, proof, emotional outcome, use case, objection handling, urgency/CTA framing, visual result, maintenance convenience, and voice/word choice. Do not make superficial synonym swaps or repeat the same benefit stack in a different order.

Use `research.industry_copy_angles`, the client memory's copy-learning section, and the brief memory's Copy-Angle Findings to guide the mix. Claims still require a current approved source.
