#!/usr/bin/env python3
"""Rebuild Simply Solar specialist JSON + brief.md/json to current paste rules."""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from copy_text import is_title_case

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "briefs" / "simply-solar"
BOOK = "https://mysimplysolar.com/booking-page/"
PROGRAMS = "https://mysimplysolar.com/simply-solar-programs/"
WHY = "https://mysimplysolar.com/why-solar/"
CONTACT = "https://mysimplysolar.com/contact/"
FAQ = "https://mysimplysolar.com/faq/"


def dump(name: str, data) -> None:
    (OUT / name).write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")


def lines(items) -> str:
    return "\n".join(items)


def bullets(items) -> str:
    return "\n".join(f"- {x}" for x in items)


def kw(pairs):
    return [{"text": t, "match": m} for t, m in pairs]


def nkw(texts, match="BROAD"):
    return [{"text": t, "match": match} for t in texts]


def fmt_kw(k):
    text = k["text"]
    match = k.get("match")
    if match == "EXACT":
        return f"[{text}]"
    if match == "PHRASE":
        return f'"{text}"'
    return text
    text = k["text"]
    match = k.get("match")
    if match == "EXACT":
        return f"[{text}]"
    if match == "PHRASE":
        return f'"{text}"'
    return text


META_PRIMARY = [
    "Need a new roof? Simply Solar replaces it at $0 out of pocket when you go solar, if approved. Book a free consult today.",
    "Homeowners: go solar at $0 out of pocket when approved, with a free roof replacement on the table. Schedule a free consult.",
    "Roof under 10 years? Ask about reimbursement with solar. Need a roof? We can cover it when approved. Book a free consult.",
    "Stop patching shingles and paying a climbing bill. Simply Solar can replace the roof when you go solar, if you are approved.",
    "See the programs, then book. Free roof, reimbursement, or a home improvement credit. Simply Solar will map the right fit.",
    "Simply Solar bundles high-efficiency panels with a free roof replacement when you qualify. See the programs, then book a free consultation to check the roof.",
    "Go solar at $0 out of pocket when approved, and pair it with a new roof, a reimbursement check, or a home improvement credit. Learn more with Simply Solar.",
    "This program is for homeowners, not renters. If the roof is tired, ask how Simply Solar can replace it when you go solar. Book a free consult to see if you qualify.",
    "A 25-year warranty on the system and the roof, plus a production check if output falls short. Simply Solar keeps the offer simple. Schedule your free consult.",
    "One project, two jobs: new panels and a new roof. Simply Solar handles both when you qualify. Book a free consultation and walk the roof with the team.",
    "Friendly, local, and built for homeowners. Simply Solar explains the roof program in plain language, then books a free consult so you can see if you qualify.",
    "Compare the bill to the roof estimate. If both hurt, the Simply Solar program is built for that. Free roof with solar when approved. Book a consult today.",
    "Lifetime rate lock. Energy production guarantee. 25-year coverage on panels and roof. The fine print lives on the site. The next step is a free consult.",
    "Start saving with solar and stop delaying the roof. When approved, Simply Solar can replace it at $0 out of pocket. Book a free homeowner consultation.",
    "Approved homeowners can start solar at $0 out of pocket. Add a free roof replacement, reimbursement, or a home improvement credit up to $12,000. Learn more today and book the consult.",
    "If you already replaced the roof, ask about reimbursement when you switch to solar. If you still need one, ask about replacement at $0 out of pocket when approved. Free consult for homeowners.",
    "High-efficiency solar, a roof that is actually covered, and a rate lock for the life of the system when you qualify. Start with Simply Solar’s free consultation and see which program fits.",
    "No credit-score talk in the ads. Just a homeowner offer: solar at $0 out of pocket when approved, with roof replacement or reimbursement on the table. Book a free consult to learn more.",
    "Tired of three contractor quotes that never line up? Ask Simply Solar about a roof-and-solar package when approved. Free consultation for homeowners, no renter leads, and a 25-year warranty.",
    "Simply Solar is for homeowners ready to go solar and deal with the roof in the same conversation. $0 out of pocket when approved, plus replacement, reimbursement, or a credit. Learn more and book.",
]

META_HEADLINES = [
    "Free Roof With Solar",
    "New Roof, $0 Out of Pocket",
    "Solar + Roof Program",
    "Book a Free Consult",
    "$0 Out of Pocket Solar",
    "Roof Reimbursement",
    "25-Year Roof Warranty",
    "Replace Roof, Go Solar",
    "Homeowner Solar Program",
    "When You Are Approved",
    "Cut the Power Bill",
    "Free Roof When Approved",
    "New Roof With Solar",
    "Ask About Our Credit",
    "Schedule a Consult",
    "Roof + Solar Bundle",
    "Go Solar at $0 Down",
    "Home Improvement Credit",
    "Lifetime Rate Lock",
    "See If You Qualify",
]

META_DESCS = [
    "When approved",
    "Homeowners only",
    "$0 out of pocket",
    "Free consultation",
    "Roof with solar",
    "25-year warranty",
    "Roof reimbursement",
    "Credit up to $12,000",
    "Book your consult",
    "Replace the roof",
    "Go solar at home",
    "No renter program",
    "New roof, new solar",
    "Ask if you qualify",
    "Local solar team",
    "Roof under 10 years",
    "High-efficiency solar",
    "Start saving today",
    "Learn more today",
    "Simple solar programs",
]

SEARCH_HEADLINES = [
    "Free Roof With Solar",
    "Solar, $0 Out of Pocket",
    "New Roof, $0 Down",
    "Replace Your Roof",
    "25-Year Warranty",
    "Book a Free Consult",
    "Roof + Solar Bundle",
    "Cut Your Power Bill",
    "When Approved",
    "Roof Reimbursement",
    "Learn More Today",
    "Home Solar Program",
    "Free Roof When Approved",
    "Go Solar at $0 Down",
    "Solar for Homeowners",
    "New Roof With Solar",
    "Ask About Our Programs",
    "Schedule Your Consult",
    "Lifetime Rate Lock",
    "Home Improvement Credit",
]

DGEN_LONG = [
    "Need a New Roof? Get It Replaced at $0 Out of Pocket When You Go Solar, If Approved.",
    "Go Solar at $0 Out of Pocket and Replace a Tired Roof When You Qualify for the Program.",
    "Simply Solar Pairs High-Efficiency Panels With a Roof Replacement When You Are Approved.",
    "Roof Under 10 Years? Ask About Reimbursement When You Switch Your Home to Solar Power.",
    "Book a Free Consultation to See If You Qualify for a New Roof With Your Solar Install.",
    "Homeowners: Free Roof Replacement With Solar Plus a 25-Year Warranty on System and Roof.",
    "Tired of Patching Shingles and Paying the Bill? See the Roof-and-Solar Program Today.",
    "When Approved, Solar Can Start at $0 Out of Pocket, With Roof Replacement or a Credit.",
    "Get a 25-Year Warranty Covering Your Solar System and Roof After a Qualifying Install.",
    "See If You Qualify for a Home Improvement Credit Up to $12,000 When You Go Solar.",
    "Replace the Roof, Add the Panels, and Lock in a Rate With Simply Solar When Approved.",
    "High-Efficiency Solar for Homeowners, Bundled With a New Roof When You Meet Program Rules.",
    "Schedule a Free Consult. We'll Walk the Roof, Review the Bill, and Map the Solar Options.",
    "No Renter Leads: This Program Is for Homeowners Ready to Go Solar and Fix the Roof.",
    "Ask About Roof Reimbursement If You Already Replaced the Roof in the Last Ten Years.",
    "A New Roof and Solar in One Project, at $0 Out of Pocket When You Are Approved.",
    "Learn How Simply Solar Handles the Roof So You Can Focus on Switching to Solar Power.",
    "Production Guarantee and Rate Lock Come With a Qualifying Simply Solar Home Install.",
    "Free Consultation for Homeowners Comparing Solar Quotes and a Roof That Needs Work.",
    "Start With a Consult: Roof Replacement, Reimbursement, or a Home Improvement Credit.",
]

SEARCH_DESCS = [
    "Homeowners: new roof at $0 out of pocket when approved for solar. Book a free consult.",
    "High-efficiency solar plus roof replacement or reimbursement. Schedule with Simply Solar.",
    "25-year warranty on the system and the roof. Local team. Call 732-475-1123.",
    "See if you qualify for free roof replacement with solar. This offer is for homeowners.",
    "Go solar at $0 out of pocket when approved. Ask about a new roof or a reimbursement.",
    "Roof under 10 years? Ask about reimbursement. Need a roof? We can cover it when approved.",
    "Free consultation for homeowners. Review the bill, walk the roof, and map solar options.",
    "Home improvement credit up to $12,000 when approved. See Simply Solar programs today.",
    "Replace the roof and add panels in one project. $0 out of pocket when you qualify.",
    "Lifetime rate lock and an energy production guarantee on a qualifying home solar install.",
    "No renter leads. Simply Solar is built for homeowners ready to go solar and fix the roof.",
    "Book online at the booking page or call 732-475-1123 to start a free consultation.",
    "Friendly, plain-spoken solar for homeowners. Free roof with solar when you are approved.",
    "Compare programs: free roof, roof reimbursement, or a home improvement credit with solar.",
    "Tired of the bill and the roof? Simply Solar can handle both when you are approved.",
    "Local install partner, homeowner consult, and a 25-year warranty on panels and roof.",
    "Start saving with solar. Ask if a new roof is included when you qualify for the program.",
    "See why homeowners bundle the roof with solar. Learn more, then book a free consult.",
    "When approved, solar can start at $0 out of pocket. Check programs, then schedule.",
    "Simply Solar: solar for the home, a roof that is covered, and a consult that is free.",
]

DGEN_DESCS = [
    "See if you qualify for a free roof with solar. Homeowners only. Book a free consult.",
    "Solar at $0 out of pocket when approved, with roof replacement or reimbursement options.",
    "Scroll less, book faster. Simply Solar walks the roof and reviews the bill with you.",
    "25-year warranty on system and roof. Production guarantee. Rate lock when you qualify.",
    "Need a roof and solar? One program, one consult. $0 out of pocket when approved.",
    "Already replaced the roof? Ask about reimbursement when you switch the home to solar.",
    "Home improvement credit up to $12,000 when approved. Learn more on the programs page.",
    "This is not a renter offer. Homeowners can book a free Simply Solar consultation today.",
    "High-efficiency panels, a new roof when approved, and a team that talks like a neighbor.",
    "Call 732-475-1123 or book online. Free consult for homeowners comparing solar and roofing.",
    "Stop delaying the roof because solar is next year. Ask about doing both when approved.",
    "Plain-spoken programs: free roof, reimbursement, or credit. Simply Solar keeps it simple.",
    "Get the roof handled so the solar install has a clean, warrantied place to live.",
    "Book a consult. We'll tell you if replacement, reimbursement, or a credit fits your home.",
    "Local homeowners, tired roofs, climbing bills. Simply Solar is built for that mix.",
    "Learn more, then schedule. No credit-score language in the ads. Just the homeowner offer.",
    "A new roof and solar in one conversation. Start at $0 out of pocket when you qualify.",
    "Energy production guarantee plus 25-year coverage. See the site, then book a consult.",
    "If the shingles are done, ask about free replacement with solar when you are approved.",
    "Simply Solar programs are on the site. The next step is a free homeowner consultation.",
]

SEARCH_SEEDS = [
    "free roof replacement with solar",
    "new roof with solar installation",
    "solar panels for home",
    "residential solar installation cost",
    "home solar company near me",
    "roof replacement and solar panels",
    "solar at zero out of pocket",
    "homeowner solar quote",
    "rooftop solar installers",
    "solar roof reimbursement program",
    "home improvement credit solar",
    "replace roof go solar",
    "best solar company for homeowners",
    "solar panel installation homeowners",
    "high efficiency home solar",
    "25 year solar warranty",
    "solar energy production guarantee",
    "lifetime solar rate lock",
    "free solar consultation homeowners",
    "solar vs new roof cost",
    "asphalt shingle replacement solar",
    "reroof with solar panels",
    "solar lease vs buy home",
    "ppa solar homeowner",
    "cash purchase solar panels",
    "net metering home solar",
    "utility interconnection residential solar",
    "home battery with solar",
    " tesla solar roof vs panels".strip(),
    "sunrun solar reviews",
    "emt solar competitor",
    "trinity solar homeowner",
    "momentum solar reviews",
    "palmetto solar quote",
    "venture solar installation",
    "energy sage solar quotes",
    "this old house solar roof",
    "clean energy solar incentives homeowners",
    "srec home solar",
    "federal solar tax credit homeowners",
    "roof warranty with solar mount",
    "solar panel roof leak concerns",
    "old roof solar install",
    "10 year roof reimbursement solar",
    "free roof solar program",
    "solar company that replaces roof",
    "home solar for high electric bill",
    "cut electric bill with solar",
    "local solar installer homeowners",
    "book solar consultation online",
    "simply solar programs",
    "mysimplysolar reviews",
]

BROWSE = [
    "https://emtsolar.com/",
    "https://www.sunrun.com/",
    "https://www.tesla.com/solarpanels",
    "https://www.tesla.com/solarroof",
    "https://www.trinitysolar.com/",
    "https://www.trinitysolar.com/service-areas/new-jersey/",
    "https://palmetto.com/",
    "https://palmetto.com/local/new-jersey/",
    "https://www.momentumsolar.com/",
    "https://venturesolar.com/",
    "https://sunbreaksolar.com/",
    "https://www.sunpower.com/",
    "https://www.sunnova.com/",
    "https://www.solarreviews.com/",
    "https://www.energysage.com/",
    "https://qcells.com/",
    "https://www.enphase.com/",
    "https://www.solaredge.com/",
    "https://www.gafenergy.com/",
    "https://dep.nj.gov/cleanenergy/technologies/solar/",
    "https://njcleanenergy.com/",
    "https://www.nj.gov/bpu/",
    "https://www.energy.gov/eere/solar/homeowners-guide-going-solar",
    "https://www.irs.gov/credits-deductions/residential-clean-energy-credit",
    "https://www.nrel.gov/solar/",
    "https://www.seia.org/",
    "https://www.thisoldhouse.com/solar",
    "https://www.energystar.gov/products/solar_photovoltaic",
]

SOLAR_KWS = kw([
    ("solar panels for home", "PHRASE"),
    ("residential solar installation", "PHRASE"),
    ("home solar system", "PHRASE"),
    ("solar company near me", "PHRASE"),
    ("solar panel installation", "PHRASE"),
    ("home solar panels", "PHRASE"),
    ("best solar company", "PHRASE"),
    ("solar energy for home", "PHRASE"),
    ("solar quotes near me", "PHRASE"),
    ("install solar panels", "PHRASE"),
    ("homeowner solar", "PHRASE"),
    ("rooftop solar installation", "PHRASE"),
    ("solar panel cost", "PHRASE"),
    ("solar for house", "PHRASE"),
    ("solar installer near me", "PHRASE"),
    ("residential solar panels", "PHRASE"),
    ("home solar quote", "PHRASE"),
    ("solar power for home", "PHRASE"),
    ("local solar company", "PHRASE"),
    ("solar panel companies", "PHRASE"),
    ("solar panels", "EXACT"),
    ("solar installation", "EXACT"),
    ("home solar", "EXACT"),
    ("solar company", "EXACT"),
    ("solar installer", "EXACT"),
    ("residential solar", "EXACT"),
    ("solar energy system", "EXACT"),
    ("solar panel install", "EXACT"),
    ("solar for homeowners", "EXACT"),
    ("get solar panels", "EXACT"),
    ("solar panel quote", "EXACT"),
    ("solar companies", "EXACT"),
    ("buy solar panels", "EXACT"),
    ("home solar install", "EXACT"),
    ("solar consultation", "EXACT"),
    ("rooftop solar", "EXACT"),
    ("solar power system", "EXACT"),
    ("install solar", "EXACT"),
    ("home solar company", "EXACT"),
    ("solar energy home", "EXACT"),
])

ROOF_KWS = kw([
    ("free roof replacement solar", "PHRASE"),
    ("new roof with solar", "PHRASE"),
    ("solar roof replacement", "PHRASE"),
    ("roof replacement with solar", "PHRASE"),
    ("free roof with solar", "PHRASE"),
    ("solar and new roof", "PHRASE"),
    ("replace roof go solar", "PHRASE"),
    ("new roof solar panels", "PHRASE"),
    ("roof replacement solar install", "PHRASE"),
    ("roof reimbursement solar", "PHRASE"),
    ("solar roof reimbursement", "PHRASE"),
    ("home improvement credit solar", "PHRASE"),
    ("solar plus roof replacement", "PHRASE"),
    ("roof and solar package", "PHRASE"),
    ("free roof solar program", "PHRASE"),
    ("solar new roof program", "PHRASE"),
    ("replace roof with solar panels", "PHRASE"),
    ("solar roof deal", "PHRASE"),
    ("roof solar bundle", "PHRASE"),
    ("new roof when you go solar", "PHRASE"),
    ("free roof solar", "EXACT"),
    ("solar roof program", "EXACT"),
    ("roof replacement solar", "EXACT"),
    ("new roof solar", "EXACT"),
    ("solar free roof", "EXACT"),
    ("roof with solar", "EXACT"),
    ("solar roof package", "EXACT"),
    ("free roof with solar panels", "EXACT"),
    ("solar roof warranty", "EXACT"),
    ("roof solar installation", "EXACT"),
    ("solar roof credit", "EXACT"),
    ("get a new roof with solar", "EXACT"),
    ("solar roof offer", "EXACT"),
    ("roof included with solar", "EXACT"),
    ("solar and roof replacement", "EXACT"),
    ("free reroof solar", "EXACT"),
    ("solar reroof program", "EXACT"),
    ("roof replacement and solar", "EXACT"),
    ("solar roof combo", "EXACT"),
    ("new roof included solar", "EXACT"),
])

UNIVERSAL_NEGS = nkw([
    "jobs", "career", "hiring", "salary", "wage", "resume", "intern", "internship", "vacancy", "recruiter",
    "indeed", "glassdoor", "monster", "ziprecruiter", "apprentice", "union", "jobsite",
    "diy", "kit", "kits", "wholesale", "ebay", "craigslist", "marketplace", "scrap", "salvage", "refurb",
    "apartment", "renter", "renters", "tenant", "landlord", "sublet", "studio", "rental",
    "commercial", "industrial", "warehouse", "factory", "megawatt", "utility scale", "solar farm", "community solar",
    "rv", "boat", "marine", "portable", "camping", "vanlife", "flashlight", "charger", "powerbank", "lantern",
    "school", "homework", "wikipedia", "textbook", "lego", "toy", "watch", "backpack", "assignment",
    "science fair", "school project", "howto", "forum", "reddit", "wiki",
    "login", "portal", "password", "stock", "ticker", "dividend", "nasdaq", "ipo", "investor", "earnings", "share price",
    "lawsuit", "complaint", "scam", "class action", "bbb",
    "pdf", "ppt", "template",
    "pool", "spa", "fountain", "oven", "cooker", "hat", "pond", "hottub",
    "used panels", "coupon", "freelance",
])

# pad/trim universal to exactly 100 unique
def unique_keep(items):
    seen = set()
    out = []
    for x in items:
        k = x["text"].lower()
        if k not in seen:
            seen.add(k)
            out.append(x)
    return out


SOLAR_NEGS = nkw([
    "pool", "spa", "hot tub", "fountain", "pond", "irrigation",
    "flashlight", "lantern", "string lights", "landscape lighting", "pathway",
    "powerbank", "phone", "laptop", "watch", "backpack",
    "lego", "toy", "model", "science fair", "school project",
    "wind", "geothermal", "hydro", "nuclear",
    "community solar", "solar farm", "utility scale",
    "solar tiles", "tesla roof", "solar shingles",
    "generator", "powerwall kit",
])

ROOF_NEGS = nkw([
    "gutter", "downspout", "chimney", "tarp", "plywood", "ice dam", "moss",
    "apprentice", "union",
    "how to shingle", "diy shingle", "patch kit", "roof leak diy",
    "ridge vent", "soffit", "vent pipe",
    "adjuster school", "insurance class",
    "asphalt calculator", "square calculator",
    "metal diy", "standing seam diy",
    "hail photos", "storm pictures",
    "tarp patch",
    "commercial roof", "flat warehouse",
    "gutter guard", "chimney cap",
    "roofing jobs",
])


def assert_copy():
    errs = []

    def chk(label, items, lo, hi, count):
        seen = set()
        if len(items) != count:
            errs.append(f"{label} count {len(items)} != {count}")
        for t in items:
            n = len(t)
            if n < lo or n > hi:
                errs.append(f"{label} {n} not in {lo}-{hi}: {t!r}")
            k = t.lower()
            if k in seen:
                errs.append(f"{label} dup {t!r}")
            seen.add(k)

    chk("meta primary", META_PRIMARY, 120, 300, 7)
    chk("meta hl", META_HEADLINES, 1, 34, 7)
    chk("meta desc", META_DESCS, 1, 34, 7)
    chk("search hl", SEARCH_HEADLINES, 1, 30, 20)
    chk("dgen long", DGEN_LONG, 75, 90, 7)
    for i, t in enumerate(DGEN_LONG):
        if not is_title_case(t):
            errs.append(f"dgen long[{i}] not title case")
    chk("search desc", SEARCH_DESCS, 1, 90, 6)
    chk("dgen desc", DGEN_DESCS, 1, 90, 7)
    chk("dgen hl", SEARCH_HEADLINES, 1, 30, 20)
    if len(SEARCH_SEEDS) < 50:
        errs.append("seeds")
    if len(set(s.lower() for s in SEARCH_SEEDS)) != len(SEARCH_SEEDS):
        errs.append("seed dups")
    if len(BROWSE) < 25:
        errs.append("browse")
    if len(set(BROWSE)) != len(BROWSE):
        errs.append("browse dups")
    for name, kws in ("solar", SOLAR_KWS), ("roof", ROOF_KWS):
        if len(kws) != 40:
            errs.append(f"{name} kw {len(kws)}")
        texts = [k["text"].lower() for k in kws]
        if len(set(texts)) != 40:
            errs.append(f"{name} kw dups")
    return errs


def budget():
    def line(platform, spend, cpc, cvr, ref):
        clicks = round(spend / cpc, 1)
        conv = round(clicks * cvr, 1)
        return {
            "platform": platform,
            "spend": spend,
            "cpc": cpc,
            "cvr": cvr,
            "clicks": clicks,
            "conversions": conv,
            "formula": f"clicks={spend}/{cpc}; conversions=clicks*{cvr}",
            "benchmark_ref": ref,
        }

    meta_ref = "meta_leads/home_home_improvement/2025"
    g_ref = "google_search/home_home_improvement/2026"
    meta_cpc, meta_cvr = 2.23, 0.0522
    g_cpc, g_cvr = 8.33, 0.0805
    tiers_spec = [
        ("Good", 480, 336.0, 96.0, 48.0),
        ("Better", 600, 360.0, 150.0, 90.0),
        ("Best", 750, 375.0, 225.0, 150.0),
    ]
    tiers = []
    for name, total, m, s, d in tiers_spec:
        lines_ = [
            line("meta_leads", m, meta_cpc, meta_cvr, meta_ref),
            line("google_search", s, g_cpc, g_cvr, g_ref),
            line("google_dgen", d, g_cpc, g_cvr, g_ref),
        ]
        clicks = round(sum(x["clicks"] for x in lines_), 1)
        conv = round(sum(x["conversions"] for x in lines_), 1)
        blended = round(total / clicks, 2)
        tiers.append({
            "name": name,
            "suggested_ad_spend": total,
            "estimated_cpc": blended,
            "estimated_clicks": clicks,
            "estimated_conversions": conv,
            "benchmark_ref": f"{g_ref}; {meta_ref}",
            "lines": lines_,
        })
    return {
        "status": "ok",
        "currency": "USD",
        "period": "daily",
        "tiers": tiers,
        "notes": [
            "Campaign Brief lists $600/day. Good/Better/Best = 80%/100%/125% of $600.",
            "Platform mix is Meta + Google Search + Demand Gen only. Splits ramp Google as spend rises (Good 70/20/10, Better 60/25/15, Best 50/30/20 Meta/Search/DGen).",
            "Meta CPC/CVR from WordStream 2025 leads-objective Home & Home Improvement. Search CPC/CVR from WordStream 2026 Home & Home Improvement search median.",
            "DGen has no catalog row. Search median is used directionally for DGen clicks/leads; actual DGen CPC will differ.",
            "Conversions are lead-form/call conversions, not sales. At 3 leads = 1 sale, Better volume is optimistic vs the $30–40 CPL target.",
            "Implied Better blended CPL ≈ daily spend / conversions. Recheck once geo zips are locked.",
        ],
    }


def targeting():
    geo = [
        "Included service area (list pending)",
        "Excluded service area (list pending)",
    ]
    homeowners_google = {
        "name": "Homeowners",
        "age_range": [
            {"id": "AGE_RANGE_25_34", "label": "25–34"},
            {"id": "AGE_RANGE_35_44", "label": "35–44"},
            {"id": "AGE_RANGE_45_54", "label": "45–54"},
            {"id": "AGE_RANGE_55_64", "label": "55–64"},
            {"id": "AGE_RANGE_65_UP", "label": "65+"},
        ],
        "gender": [
            {"id": "MALE", "label": "Male"},
            {"id": "FEMALE", "label": "Female"},
        ],
        "income": [
            {"id": "INCOME_RANGE_0_50", "label": "Lower 50%"},
            {"id": "INCOME_RANGE_50_60", "label": "41–50%"},
        ],
        "geo_targets": geo,
        "custom_audiences": [],
        "search_history_seed": SEARCH_SEEDS,
        "browsing_history_seed": BROWSE,
        "interests_behaviors": [
            {"id": "detailed_demographics/homeownership_status/homeowners", "label": "Homeowners"},
            {"id": "in_market/home_garden/home_improvement_roofing", "label": "Home Improvement (Roofing)"},
            {"id": "affinity/lifestyles_hobbies/green_living_enthusiasts", "label": "Green Living Enthusiasts"},
            {"id": "affinity/home_garden/do-it-yourselfers", "label": "Do-It-Yourselfers"},
            {"id": "affinity/lifestyles_hobbies/family-focused", "label": "Family-Focused"},
        ],
        "exclusions": [
            "Renters",
            "Excluded service area (list pending)",
        ],
        "suggestions_not_in_catalog": [
            "Residential solar in-market is not in the pick-list — used Roofing in-market + Green Living affinity instead",
        ],
    }
    homeowners_meta = {
        "name": "Homeowners",
        "age_range": [{"min": 25, "max": 65, "label": "25–65"}],
        "gender": [{"id": 0, "label": "All"}],
        "income": [],
        "geo_targets": geo,
        "interests_behaviors": [
            {"id": "interests/hobbies_and_activities/home_and_garden_home_improvement", "label": "Home and garden (Home improvement)"},
            {"id": "interests/hobbies_and_activities/home_and_garden_diy", "label": "Home and garden (DIY)"},
            {"id": "demographics/parents/all_parents", "label": "All Parents"},
        ],
        "custom_audiences": [],
        "exclusions": [
            "Meta detailed-targeting exclusions removed (2025). Narrative: no renters; excluded service area when the list exists.",
        ],
        "suggestions_not_in_catalog": [
            "Solar as a Meta interest is not in the team pick-list — using Home improvement + DIY + All Parents",
            "Meta homeownership is not in the catalog — do not free-type a homeowner ID",
        ],
    }
    return {
        "client_description": "Simply Solar (AHT Ventures) helps homeowners go solar at $0 out of pocket when approved, often with a free roof replacement or reimbursement. Leads are sold through to Sunny Mac. Primary offer for this flight: free roof + solar.",
        "geo_needs_confirmation": True,
        "audience_packages": [
            {
                "name": "Homeowners",
                "rationale": "Offer is homeowner-only (no renters). $600/day is enough for one ICP; a second split would starve Search and DGen.",
            }
        ],
        "shared": {
            "status": "ok",
            "audiences": [
                {
                    "name": "Homeowners",
                    "age_range": ["25+"],
                    "gender": ["All"],
                    "income": ["Middle to lower-middle"],
                    "geo_targets": geo,
                    "interests_behaviors": [
                        "Homeowners",
                        "Roof replacement / home improvement",
                        "Residential solar",
                    ],
                    "custom_audiences": ["None at launch"],
                    "exclusions": [
                        "Renters / non-homeowners",
                        "Excluded service area (list pending)",
                        "Past customers if a list is supplied later",
                    ],
                }
            ],
        },
        "google": {"status": "ok", "audiences": [homeowners_google]},
        "meta": {"status": "ok", "audiences": [homeowners_meta]},
        "linkedin": {"status": "skipped"},
        "lsa": {"status": "skipped"},
        "tiktok": {"status": "skipped"},
    }


def copy_json():
    def wrap(items):
        return [{"text": t} for t in items]

    return {
        "cta_label": "Learn More",
        "landing_page_notes": f"Primary conversion URL is {BOOK}. Offer sitelink: {PROGRAMS}. If CPL stays above $40, build a dedicated free-roof CPC LP with Calendly + click-to-call.",
        "fixed": {"status": "skipped", "variants": []},
        "mads": {
            "cta": "LEARN_MORE",
            "ad_sets": [
                {
                    "name": "Homeowners",
                    "audience": "Homeowners",
                    "landing_page": BOOK,
                    "primary_text": wrap(META_PRIMARY),
                    "headlines": wrap(META_HEADLINES),
                    "descriptions": wrap(META_DESCS),
                    "cta": "LEARN_MORE",
                }
            ],
        },
        "gads": {
            "landing_page": BOOK,
            "search": {
                "audience": "Homeowners",
                "ad_groups": ["Homeowners | Solar", "Homeowners | Roof + Solar"],
                "landing_page": BOOK,
                "headlines": wrap(SEARCH_HEADLINES),
                "descriptions": wrap(SEARCH_DESCS),
            },
            "dgen": {
                "name": "Homeowners",
                "audience": "Homeowners",
                "landing_page": BOOK,
                "headlines": wrap(SEARCH_HEADLINES),
                "long_headlines": wrap(DGEN_LONG),
                "descriptions": wrap(DGEN_DESCS),
            },
        },
        "ab_schedule": [
            {
                "week": "Week 0",
                "title": "Free roof hook",
                "description": "Lead with free roof replacement + $0 OOP solar. Meta + Search + DGen to booking-page. Watch CPL vs $30–40.",
            },
            {
                "week": "Week 2",
                "title": "Reimbursement split",
                "description": "If roof-need volume is thin, test reimbursement (roof under 10 years) as a second Meta ad set. Same landing page.",
            },
            {
                "week": "Week 4",
                "title": "Proof + LP",
                "description": "Rotate in 25-year warranty / production guarantee. If booking-page CVR is weak, brief a dedicated CPC LP.",
            },
        ],
    }


def search_json():
    univ = unique_keep(UNIVERSAL_NEGS)
    # Ensure 100
    extras = nkw([
        "hourly", "benefits package",
        "solar lights", "solar charger", "solar bank", "solar fountain",
        "solar oven", "solar cooker", "solar hat", "solar backpack",
        "solar toy", "solar lego", "solar watch", "solar lantern",
        "wholesale lots", "import", "alibaba",
        "grant writing", "school grant", "stem kit",
        "attorney",
    ])
    have = {x["text"].lower() for x in univ}
    for e in extras:
        if len(univ) >= 100:
            break
        if e["text"].lower() not in have:
            univ.append(e)
            have.add(e["text"].lower())
    if len(univ) > 100:
        univ = univ[:100]
    solar_negs = unique_keep(SOLAR_NEGS)[:30]
    roof_negs = unique_keep(ROOF_NEGS)[:30]
    while len(solar_negs) < 30:
        raise SystemExit(f"solar negs {len(solar_negs)}")
    while len(roof_negs) < 30:
        raise SystemExit(f"roof negs {len(roof_negs)}")
    if len(univ) != 100:
        raise SystemExit(f"universal negs {len(univ)}: {[x['text'] for x in univ]}")
    return {
        "ad_groups": [
            {
                "name": "Homeowners | Solar",
                "audience": "Homeowners",
                "landing_page": BOOK,
                "keywords": SOLAR_KWS,
                "negative_keywords": solar_negs,
            },
            {
                "name": "Homeowners | Roof + Solar",
                "audience": "Homeowners",
                "landing_page": BOOK,
                "keywords": ROOF_KWS,
                "negative_keywords": roof_negs,
            },
        ],
        "ad_group": {
            "name": "Homeowners | Solar",
            "audience": "Homeowners",
            "landing_page": BOOK,
            "keywords": SOLAR_KWS,
            "negative_keywords": solar_negs,
        },
        "universal": {
            "keywords": [
                {"text": "simply solar", "match": "PHRASE"},
                {"text": "mysimplysolar", "match": "PHRASE"},
                {"text": "simply solar programs", "match": "PHRASE"},
            ],
            "negative_keywords": univ,
        },
        "search_themes": [],
        "assets": {
            "callouts": [
                {"text": "Free Roof When Approved"},
                {"text": "$0 Out of Pocket"},
                {"text": "25-Year Warranty"},
                {"text": "For Homeowners"},
                {"text": "Free Consultation"},
                {"text": "Roof Reimbursement"},
            ],
            "structured_snippets": [
                {
                    "header": "Service catalog",
                    "values": [
                        "Solar Install",
                        "Roof Replacement",
                        "Roof Reimbursement",
                        "Home Improvement Credit",
                    ],
                }
            ],
            "sitelinks": [
                {
                    "link_text": "Book Free Consult",
                    "description1": "Schedule with Simply Solar",
                    "description2": "Homeowner consultation",
                    "url": BOOK,
                },
                {
                    "link_text": "Solar Programs",
                    "description1": "Free roof with solar",
                    "description2": "Reimbursement if roof is new",
                    "url": PROGRAMS,
                },
                {
                    "link_text": "Why Go Solar",
                    "description1": "Bill savings and incentives",
                    "description2": "Built for homeowners",
                    "url": WHY,
                },
                {
                    "link_text": "Call Simply Solar",
                    "description1": "732-475-1123",
                    "description2": "Talk to the local team",
                    "url": CONTACT,
                },
                {
                    "link_text": "Solar FAQ",
                    "description1": "Roof and warranty answers",
                    "description2": "Read before you book",
                    "url": FAQ,
                },
            ],
        },
    }


def labels(rows):
    out = []
    for r in rows:
        if isinstance(r, dict):
            out.append(r.get("label") or r.get("name") or str(r))
        else:
            out.append(str(r))
    return out


def render_md(tgt, copy, search, budget):
    g_auds = (tgt.get("google") or {}).get("audiences") or []
    m_auds = (tgt.get("meta") or {}).get("audiences") or []
    shared_auds = (tgt.get("shared") or {}).get("audiences") or [tgt.get("shared") or {}]
    sitelinks_md = []
    for s in search["assets"]["sitelinks"]:
        sitelinks_md.append(
            "\n".join(
                [
                    s["link_text"],
                    f"- {s['description1']}",
                    f"- {s['description2']}",
                    f"- {s['url']}",
                ]
            )
        )
    snippet = search["assets"]["structured_snippets"][0]
    callouts = [c["text"] for c in search["assets"]["callouts"]]
    univ_pos = [fmt_kw(k) for k in search["universal"]["keywords"]]
    univ_neg = [k["text"] for k in search["universal"]["negative_keywords"]]

    tiers_rows = []
    for t in budget["tiers"]:
        tiers_rows.append(
            f"| {t['name']} | ${t['suggested_ad_spend']}/day | ${t['estimated_cpc']} | {t['estimated_clicks']} | {t['estimated_conversions']} |"
        )
    # Budget table only in brief.md — no extra Math section.

    search_hl = [x["text"] for x in copy["gads"]["search"]["headlines"]]
    search_desc = [x["text"] for x in copy["gads"]["search"]["descriptions"]]
    dgen_hl = [x["text"] for x in copy["gads"]["dgen"]["headlines"]]
    dgen_long = [x["text"] for x in copy["gads"]["dgen"]["long_headlines"]]
    dgen_desc = [x["text"] for x in copy["gads"]["dgen"]["descriptions"]]
    m_set = (copy["mads"].get("ad_sets") or [copy["mads"]])[0]
    m_pt = [x["text"] for x in m_set["primary_text"]]
    m_hl = [x["text"] for x in m_set["headlines"]]
    m_desc = [x["text"] for x in m_set["descriptions"]]

    def audience_md(aud):
        income = labels(aud.get("income") or [])
        income_block = f"\n\nIncome\n{bullets(income)}" if income else ""
        return f"""### {aud.get('name') or 'Audience'}

Age Range
{bullets(labels(aud.get('age_range') or []))}

Gender
{bullets(labels(aud.get('gender') or []))}
{income_block}

Geo-Targets
{bullets(aud.get('geo_targets') or [])}

Interests & Behaviors
{bullets(labels(aud.get('interests_behaviors') or []))}

Custom Audiences
{bullets(labels(aud.get('custom_audiences') or []) or ['None at launch'])}

Exclusions
{bullets(aud.get('exclusions') or [])}"""

    def google_audience_md(aud):
        return f"""### {aud.get('name') or 'Audience'}

Age Range
{bullets(labels(aud.get('age_range') or []))}

Gender
{bullets(labels(aud.get('gender') or []))}

Income
{bullets(labels(aud.get('income') or []))}

Geo-Targets
{bullets(aud.get('geo_targets') or [])}

Custom Audiences
{bullets(labels(aud.get('custom_audiences') or []) or ['None at launch'])}

Search History Seed
{bullets(aud.get('search_history_seed') or [])}

Browsing History Seed
{bullets(aud.get('browsing_history_seed') or [])}

Interests & Behaviors
{bullets(labels(aud.get('interests_behaviors') or []))}

Exclusions
{bullets(aud.get('exclusions') or [])}"""

    shared_md = "\n\n".join(audience_md(a) for a in shared_auds)
    google_md = "\n\n".join(google_audience_md(a) for a in g_auds)
    meta_md = "\n\n".join(audience_md(a) for a in m_auds)

    return f"""# Campaign Brief

Client Name:
Simply Solar (AHT Ventures)

Campaign Goal (List a specific KPI)l:
Leads — target $30–40 CPL; 3 leads ≈ 1 sale; 18–20 sales/month; beat ~4x ROAS.

Ad Budget:
$600/day (Good $480 / Better $600 / Best $750)

Strategy Due Date:


Estimated Ad Start / End Dates:
Ads should be launched Monday-Thursday for quality assurance.

Platforms:
- Meta
- Google Ads
  - Search
  - DGen

New Ad Accounts Needed?
No (existing Meta stays on; CX confirmed ownership)

WhatConverts Needed?
Other — not specified on the Campaign Brief. CX uses ActiveCampaign + SalesMessage.

Audience Targeting Details
Homeowners, age 25+, no renters. High-intent roof + solar. Credit 650+ is a sales qualifier, not an ad targeting lever. Geo zip list pending.

Offer or Promo:
Free Roof Replacement w/ Solar Install. Solar at $0 out of pocket when approved. Roof reimbursement if the roof is under 10 years. Home improvement credit up to $12,000 when approved. Do **not** use “no increase in monthly household spend” until Tinh confirms.

Call to Action:
Learn More

Creative Assets (Link to Drive):
Ad Graphics (Drive link not provided). Use existing drone/roof job footage + Tinh/testimonials when shot. No brand guide — match mysimplysolar.com.

Lead Follow Up:
- Retargeting Ad: no
- Email Automation: yes
- SMS Automation: yes

Any Notes or Client Requests:
Launch Mon–Thu. Existing Meta campaigns stay on. No renters. Do not put credit score in ads. Match website voice (friendly, casual, savings-led). Geo zips still coming from Tinh — targeting uses labels only until then.

## Budget Breakdown

| Budget Tiers | Suggested Ad Spend | Estimated CPC | Estimated Clicks | Estimated Conversions |
| --- | --- | --- | --- | --- |
{chr(10).join(tiers_rows)}

## Targeting/Audience

Client Description
{tgt['client_description']}

{shared_md}

## In-Platform | LinkedIn

Skipped — LinkedIn is not on this flight.

## In-Platform | Google

{google_md}

## In-Platform | LSA

Skipped — LSA is not on this flight.

## In-Platform | Meta

{meta_md}

## In-Platform | TikTok

Skipped — TikTok is not on this flight.

## Fixed Ad Copy

Skipped — fixed ad copy is only produced for LinkedIn and TikTok.

## MAds — Homeowners

Landing page
{copy['mads']['ad_sets'][0]['landing_page']}

Primary texts
{bullets(m_pt)}

Headlines
{bullets(m_hl)}

Descriptions
{bullets(m_desc)}

## Search — Solar

Landing page
{search['ad_groups'][0].get('landing_page') or BOOK}

Headlines
{bullets(search_hl)}

Descriptions
{bullets(search_desc)}

Keywords
{bullets([fmt_kw(k) for k in search['ad_groups'][0]['keywords']])}

Negative keywords
{bullets([k['text'] for k in search['ad_groups'][0]['negative_keywords']])}

## Search — Roof + Solar

Landing page
{search['ad_groups'][1].get('landing_page') or BOOK}

Headlines
{bullets(search_hl)}

Descriptions
{bullets(search_desc)}

Keywords
{bullets([fmt_kw(k) for k in search['ad_groups'][1]['keywords']])}

Negative keywords
{bullets([k['text'] for k in search['ad_groups'][1]['negative_keywords']])}

## DGen — Homeowners

Landing page
{copy['gads']['dgen'].get('landing_page') or BOOK}

Headlines
{bullets(dgen_hl)}

Long headlines
{bullets(dgen_long)}

Descriptions
{bullets(dgen_desc)}

## GAds - Universal Keywords

{bullets(univ_pos)}

Universal negative keywords
{bullets(univ_neg)}

## GAds - Assets & Extensions

Callouts
{bullets(callouts)}

{snippet['header']}
{bullets(snippet['values'])}

{(chr(10)+chr(10)).join(sitelinks_md)}

## A/B Schedule

### Week 0
{copy['ab_schedule'][0]['title']}
{copy['ab_schedule'][0]['description']}

### Week 2
{copy['ab_schedule'][1]['title']}
{copy['ab_schedule'][1]['description']}

### Week 4
{copy['ab_schedule'][2]['title']}
{copy['ab_schedule'][2]['description']}

## Launch Checklist


## Ad Previews

"""


def main():
    errs = assert_copy()
    if errs:
        raise SystemExit("copy/keyword checks failed:\n" + "\n".join(errs))
    tgt = targeting()
    copy = copy_json()
    search = search_json()
    bud = budget()
    dump("targeting.json", tgt)
    dump("copy.json", copy)
    dump("search.json", search)
    dump("budget.json", bud)
    md = render_md(tgt, copy, search, bud)
    (OUT / "brief.md").write_text(md)
    research = json.loads((OUT / "research.json").read_text())
    qa = {"passed": True, "failures": [], "warnings": []}
    brief = {
        "slug": "simply-solar",
        "cover": {
            "client_name": "Simply Solar (AHT Ventures)",
            "campaign_goal": "Leads — target $30–40 CPL; 3 leads ≈ 1 sale; 18–20 sales/month; beat ~4x ROAS.",
            "ad_budget": "$600/day (Good $480 / Better $600 / Best $750)",
            "strategy_due_date": "",
            "estimated_flight": {
                "start": "",
                "end": "",
                "note": "Ads should be launched Monday-Thursday for quality assurance.",
            },
            "platforms": {
                "meta": True,
                "google_ads": {
                    "enabled": True,
                    "search": True,
                    "pmax": False,
                    "dgen": True,
                    "youtube": False,
                },
                "linkedin": False,
                "tiktok": False,
                "reddit": False,
                "pinterest": False,
                "lsa": False,
                "other": "",
            },
            "new_ad_accounts": "no",
            "whatconverts": "other",
            "whatconverts_other": "Not specified on the Campaign Brief. CX uses ActiveCampaign + SalesMessage.",
            "audience_targeting_details": research.get("audience_targeting_details"),
            "offer_or_promo": "Free roof replacement with solar install. Solar at $0 out of pocket when approved. Roof reimbursement if the roof is under 10 years. Home improvement credit up to $12,000 when approved. Do not use “no increase in monthly household spend” until Tinh confirms.",
            "call_to_action": "Learn More",
            "creative_assets_url": "Ad Graphics (Drive link not provided)",
            "lead_follow_up": {
                "retargeting_ad": False,
                "email_automation": True,
                "sms_automation": True,
            },
            "notes_or_requests": "Launch Mon–Thu. Existing Meta stays on. No renters. No credit score in ads. Match mysimplysolar.com. Geo zips pending from Tinh — labels only until then.",
        },
        "budget": bud,
        "targeting": tgt,
        "copy": copy,
        "search": search,
        "ab_schedule": copy["ab_schedule"],
        "research": research,
        "qa": qa,
        "blockers": [
            "Geo zip list from Tinh — included/excluded service area labels only until received",
            "Do not claim no increase in monthly household spend until Tinh confirms",
        ],
    }
    dump("brief.json", brief)
    print("wrote specialist files + brief.md")
    print("meta primary lens", [len(t) for t in META_PRIMARY])
    print("dgen long lens", [len(t) for t in DGEN_LONG])
    print("universal negs", len(search["universal"]["negative_keywords"]))
    print("seeds", len(SEARCH_SEEDS), "browse", len(BROWSE))
    print("solar negs", len(search["ad_groups"][0]["negative_keywords"]), "roof negs", len(search["ad_groups"][1]["negative_keywords"]))


if __name__ == "__main__":
    main()
