# Copy tab naming

Last updated: 2026-09-14

Child tabs under **Ad Copy** use pipe names. Shorter is better — omit any segment that is not needed to tell tabs apart.

```
{Platform abbr} | {Campaign type} | {Audience} | {Topic}
```

Topic is only when one audience needs more than one tab (different ads, LPs, or angles).

## Platform abbreviations

| Abbr | Platform |
| --- | --- |
| MAds | Meta |
| GAds | Google Ads |
| TAds | TikTok |
| LAds | LinkedIn |
| RAds | Reddit |

## Campaign type (short)

Search, PMax, DGen, YouTube, Video, Leads, RT, Single Image, Message — match the Brief. Skip this segment when the platform has only one campaign type on the flight and the abbr is enough.

## Examples

- `TAds | Video | Families` — one TikTok video ad set
- `TAds | Video | Families | Sauce` — same audience, extra tab for a second angle/LP
- `MAds | Leads | Homeowners`
- `GAds | Search | Solar` (or `GAds | Search | Homeowners | Solar` if two audiences share Search)
- `GAds | PMax | Homeowners`
- `LAds | Single Image | Ops`

If a live Brief already has a child tab (`TAds | Video | Families`, or an older `Search — Solar`), **reuse that title**. Do not create a parallel tab.

## Fixed Ad Copy table

The template **Fixed Ad Copy** table is a **loose guideline** for TikTok, LinkedIn, and similar formats — not a required live tab and not a fixed column set.

Adapt the table to `catalogs/platforms/<slug>.md` and the ads on that tab (TikTok: Creative Image + Ad Copy; LinkedIn: Headline + Intro). Delete an unused `Fixed Ad Copy` tab rather than filling it.

**Creative Image column:** paste the **creative filename only**, as a hyperlink to the asset URL. Do not put shot lists, duration, or ratio in that cell.
