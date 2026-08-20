---
name: write-copy
description: Write platform ad copy to B-Team paste rules. YouTube when listed; fixed copy only for LinkedIn/TikTok.
---

# Write copy

Read packet + `briefs/<slug>/research.json`. Write `briefs/<slug>/copy.json`.

## Paste law

`briefs/<slug>/brief.md` copy blocks contain **only paste-ready ad text**. No character counts, explanations, or labels like `Ad set: Homeowners` or `Search — …` inside the copy lists.

**Ad copy is always a bullet list** (one bullet per variation). Group by type (primary texts / headlines / descriptions) under a **named unit heading** that matches the live Doc tab. The heading is navigation, not ad copy.

## Named units → live Doc tabs

One tab per unit (campaign type × ad set / ad group; split further if there are distinct messaging angles / ads that need their own landing page):

- Meta: `MAds — {audience}`
- Google Search: `Search — {theme}` (e.g. `Search — Solar`, `Search — Roof + Solar`)
- Google Demand Gen: `DGen — {audience}`
- Google PMax: `PMax — {audience}`
- YouTube: `YouTube — {audience}`

Each unit has its **own landing page**.

## Fixed Ad Copy

Produce **only** if the packet includes LinkedIn or TikTok. Otherwise `"status": "skipped"`.

## Meta (MAds)

When Meta is requested, per ad set:

- **20** primary texts, **120–200** characters, mixed lengths
- **20** headlines, **< 35** characters
- **20** descriptions, **< 35** characters
- CTA from `catalogs/meta/cta-enum.json`

## Google Search

When Google Search is requested, per Search ad group:

- **20** headlines, **< 31** characters
- **20** descriptions, **< 91** characters
- **No long headlines**

## Google PMax / Demand Gen / YouTube

When PMax, Demand Gen, or YouTube is requested, per ad/asset group:

- **20** long headlines, **75–90** characters, **title case**
- **20** headlines and **20** descriptions as Search above

Store Search separately so it never carries long headlines. Store YouTube in `youtube` (do not skip YouTube when it is on the packet).

Use `research.successful_ad_examples` for angle inspiration only — do not paste competitor copy.

## A/B schedule

Week 0 / Week 2 / Week 4: title + what changes.

## Landing pages

Use `research.landing_pages`. One primary URL **per ad set / ad group**.

## Tone

Match `research.tone`. No `claims_avoid`. No brand guide → match the website.
