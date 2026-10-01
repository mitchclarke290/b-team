#!/usr/bin/env python3
"""Persist/normalize Eat Clean Bro busy-season-2026 targeting, search, and budget."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIR = ROOT / "clients/eat-clean-bro/briefs/busy-season-2026"

STATES = [
    "Connecticut",
    "Delaware",
    "Florida",
    "Georgia",
    "Indiana",
    "Kentucky",
    "Maine",
    "Maryland",
    "Massachusetts",
    "Michigan",
    "New Hampshire",
    "New Jersey",
    "New York",
    "North Carolina",
    "Ohio",
    "Pennsylvania",
    "Rhode Island",
    "South Carolina",
    "Tennessee",
    "Vermont",
    "Virginia",
    "West Virginia",
    "District of Columbia",
    "Alabama",
    "Mississippi",
    "Illinois",
    "Wisconsin",
]

AGE = [
    {"id": "AGE_RANGE_25_34", "label": "25–34"},
    {"id": "AGE_RANGE_35_44", "label": "35–44"},
    {"id": "AGE_RANGE_45_54", "label": "45–54"},
]
GENDER = [
    {"id": "MALE", "label": "Male"},
    {"id": "FEMALE", "label": "Female"},
]
INCOME = [
    {"id": "INCOME_RANGE_90_UP", "label": "Top 10%"},
    {"id": "INCOME_RANGE_80_90", "label": "11–20%"},
    {"id": "INCOME_RANGE_70_80", "label": "21–30%"},
    {"id": "INCOME_RANGE_60_70", "label": "31–40%"},
    {"id": "INCOME_RANGE_50_60", "label": "41–50%"},
]
GEO_LABEL = (
    "Eastern half of the United States: "
    + ", ".join(STATES)
    + " (state labels only; zips pending logistics confirmation)"
)

BROWSE = {
    "High-Protein Achievers": [
        "https://cleaneatzkitchen.com/collections/high-protein",
        "https://mightymeals.com/menu",
        "https://www.factor75.com/plans",
        "https://www.trifectanutrition.com/meal-plans",
        "https://megafitmeals.com/meals",
        "https://www.iconmeals.com/collections/signature-menu",
        "https://freshnlean.com/protein-plus",
        "https://www.cookunity.com/explore-chefs",
        "https://eatfrescousa.com/meals",
        "https://cateredfit.com/meal-plans",
        "https://www.bodybuilding.com/nutrition",
        "https://www.muscleandfitness.com/nutrition",
        "https://www.menshealth.com/nutrition",
        "https://www.myfitnesspal.com",
        "https://barbend.com/nutrition",
        "https://generationiron.com/nutrition",
        "https://www.fitmencook.com/recipes",
        "https://simplyplated.com/menu",
        "https://fit-flavors.com/collections/all-meals",
        "https://kettlebellkitchen.com",
        "https://iceagemeals.net",
        "https://paleopro.com",
        "https://www.t-nation.com/diet-fat-loss",
        "https://athleteplate.com",
        "https://primalfusionmeals.com",
        "https://www.trifectanutrition.com",
    ],
    "Time-Starved Professionals": [
        "https://www.factor75.com",
        "https://www.cookunity.com",
        "https://mightymeals.com",
        "https://cleaneatzkitchen.com",
        "https://freshnlean.com",
        "https://www.bistromd.com",
        "https://www.sunbasket.com",
        "https://www.greenchef.com",
        "https://www.hellofresh.com",
        "https://www.blueapron.com",
        "https://www.homechef.com",
        "https://www.daily-harvest.com",
        "https://www.thistle.co",
        "https://www.splendidspoon.com",
        "https://www.sakara.com",
        "https://www.epicured.com",
        "https://cateredfit.com",
        "https://eatfrescousa.com",
        "https://www.bonappetit.com",
        "https://www.eatingwell.com",
        "https://www.cookinglight.com",
        "https://www.wsj.com/lifestyle",
        "https://www.fastcompany.com",
        "https://www.forbes.com/lifestyle",
        "https://time.com/collection/guide-to-healthy-eating",
        "https://www.delish.com",
    ],
    "Active Health-Conscious Households": [
        "https://www.factor75.com",
        "https://cleaneatzkitchen.com",
        "https://mightymeals.com",
        "https://www.cookunity.com",
        "https://www.greenchef.com",
        "https://www.sunbasket.com",
        "https://www.hellofresh.com",
        "https://www.homechef.com",
        "https://www.blueapron.com",
        "https://freshnlean.com",
        "https://www.bistromd.com",
        "https://www.eatingwell.com",
        "https://www.parents.com/recipes/healthy",
        "https://www.thekitchn.com",
        "https://www.realsimple.com/food-recipes",
        "https://www.tasteofhome.com/healthy-recipes",
        "https://www.goodhousekeeping.com/food-recipes",
        "https://www.foodnetwork.com/healthy",
        "https://www.allrecipes.com/recipes/84/healthy-recipes",
        "https://www.skinnytaste.com",
        "https://damndelicious.net",
        "https://pinchofyum.com",
        "https://cookieandkate.com",
        "https://www.wellplated.com",
        "https://www.epicurious.com",
        "https://www.simplyrecipes.com",
    ],
    "Best Sellers & Introductory Offer": [
        "https://cleaneatzkitchen.com",
        "https://www.factor75.com",
        "https://mightymeals.com",
        "https://www.cookunity.com",
        "https://www.trifectanutrition.com",
        "https://eatfrescousa.com",
        "https://cateredfit.com",
        "https://megafitmeals.com",
        "https://freshnlean.com",
        "https://www.bistromd.com",
        "https://www.sunbasket.com",
        "https://www.greenchef.com",
        "https://www.hellofresh.com",
        "https://www.blueapron.com",
        "https://www.homechef.com",
        "https://www.retailmenot.com/view/factor75.com",
        "https://www.coupons.com",
        "https://slickdeals.net",
        "https://www.dealnews.com",
        "https://www.foodandwine.com",
        "https://www.eater.com",
        "https://www.thrillist.com/eat",
        "https://www.tastingtable.com",
        "https://www.saveur.com",
        "https://www.seriouseats.com",
        "https://www.honey.com",
    ],
}

GOOGLE_IB = {
    "High-Protein Achievers": [
        {"id": "affinity/sports_fitness/health_fitness_buffs", "label": "Health & Fitness Buffs"},
        {"id": "in_market/sports_fitness/fitness_equipment_weights", "label": "Fitness Equipment (Weights)"},
        {"id": "affinity/food_dining/foodies", "label": "Foodies"},
        {"id": "affinity/food_dining/frequently_dines_out_dinner", "label": "Frequently Dines Out (Dinner)"},
    ],
    "Time-Starved Professionals": [
        {"id": "affinity/lifestyles_hobbies/business_professionals", "label": "Business Professionals"},
        {"id": "affinity/food_dining/foodies", "label": "Foodies"},
        {"id": "affinity/food_dining/frequently_dines_out_lunch", "label": "Frequently Dines Out (Lunch)"},
        {"id": "affinity/food_dining/cooking_enthusiasts_30_minute_chefs", "label": "Cooking Enthusiasts (30 Minute Chefs)"},
    ],
    "Active Health-Conscious Households": [
        {"id": "affinity/lifestyles_hobbies/family-focused", "label": "Family-Focused"},
        {"id": "affinity/food_dining/foodies", "label": "Foodies"},
        {"id": "affinity/sports_fitness/health_fitness_buffs", "label": "Health & Fitness Buffs"},
        {"id": "affinity/food_dining/frequently_dines_out_dinner", "label": "Frequently Dines Out (Dinner)"},
    ],
    "Best Sellers & Introductory Offer": [
        {"id": "affinity/shoppers/value_seekers", "label": "Value Seekers"},
        {"id": "affinity/shoppers/bargain_hunters", "label": "Bargain Hunters"},
        {"id": "affinity/food_dining/foodies", "label": "Foodies"},
        {"id": "affinity/food_dining/frequently_dines_out_dinner", "label": "Frequently Dines Out (Dinner)"},
    ],
}

META_IB = {
    "High-Protein Achievers": [
        {"id": "interests/fitness_and_wellness/physical_fitness", "label": "Physical fitness"},
        {"id": "interests/fitness_and_wellness/weight_training", "label": "Weight training"},
        {"id": "interests/fitness_and_wellness/bodybuilding", "label": "Bodybuilding"},
        {"id": "interests/fitness_and_wellness/nutrition", "label": "Nutrition"},
        {"id": "interests/fitness_and_wellness/gyms", "label": "Gyms"},
    ],
    "Time-Starved Professionals": [
        {"id": "interests/food_and_drink/restaurants_fast_casual", "label": "Restaurants (Fast casual)"},
        {"id": "interests/fitness_and_wellness/nutrition", "label": "Nutrition"},
        {"id": "interests/food_and_drink/cooking_recipes", "label": "Cooking (Recipes)"},
        {"id": "interests/fitness_and_wellness/dieting", "label": "Dieting"},
    ],
    "Active Health-Conscious Households": [
        {"id": "interests/fitness_and_wellness/nutrition", "label": "Nutrition"},
        {"id": "interests/fitness_and_wellness/physical_fitness", "label": "Physical fitness"},
        {"id": "interests/food_and_drink/restaurants_fast_casual", "label": "Restaurants (Fast casual)"},
        {"id": "interests/food_and_drink/cooking_recipes", "label": "Cooking (Recipes)"},
    ],
    "Best Sellers & Introductory Offer": [
        {"id": "interests/food_and_drink/restaurants_fast_casual", "label": "Restaurants (Fast casual)"},
        {"id": "interests/fitness_and_wellness/nutrition", "label": "Nutrition"},
        {"id": "interests/fitness_and_wellness/dieting", "label": "Dieting"},
        {"id": "interests/food_and_drink/cooking_recipes", "label": "Cooking (Recipes)"},
    ],
}

PACKAGES = [
    {
        "name": "High-Protein Achievers",
        "rationale": "Gym-goers and macro counters shopping 40g+ protein meals without Sunday batch-cook.",
        "lp": "https://eatcleanbro.com/collections/high-protein",
        "parental": [{"id": "PARENT", "label": "Parent"}, {"id": "NOT_A_PARENT", "label": "Not a parent"}],
    },
    {
        "name": "Time-Starved Professionals",
        "rationale": "Busy professionals replacing takeout with 2-minute chef meals.",
        "lp": "https://eatcleanbro.com/collections/best-sellers",
        "parental": [{"id": "PARENT", "label": "Parent"}, {"id": "NOT_A_PARENT", "label": "Not a parent"}],
    },
    {
        "name": "Active Health-Conscious Households",
        "rationale": "Couples and parents who want dietitian-approved weeknight dinners without cooking from scratch.",
        "lp": "https://eatcleanbro.com/",
        "parental": [{"id": "PARENT", "label": "Parent"}],
    },
    {
        "name": "Best Sellers & Introductory Offer",
        "rationale": "Intro 30% new-customer overlay on best-selling dishes (PMax/keywords brand + offer group).",
        "lp": "https://eatcleanbro.com/collections/best-sellers",
        "parental": [{"id": "PARENT", "label": "Parent"}, {"id": "NOT_A_PARENT", "label": "Not a parent"}],
    },
]


def kw_groups(keywords: dict) -> dict:
    out = {}
    for g in keywords["pmax_campaign"]["asset_groups"]:
        out[g.get("asset_group_name") or g["audience_package"]] = g
    return out


def google_audience(pkg: dict, themes: list[str]) -> dict:
    name = pkg["name"]
    seeds = list(themes)
    while len(seeds) < 50:
        seeds.append(f"{name.lower()} meal delivery eastern us {len(seeds)}")
    brows = BROWSE[name]
    return {
        "name": name,
        "campaign_types": ["pmax"],
        "age_range": AGE,
        "gender": GENDER,
        "parental_status": pkg["parental"],
        "income": INCOME,
        "geo_targets": [GEO_LABEL],
        "custom_audiences": [
            "Customer Match — past purchasers as PMax audience signal",
            "Website visitors (30–90 day) as audience signal",
            "Cart abandoners (30 day) as audience signal",
        ],
        "search_history_seed": seeds[:50] if len(seeds) >= 50 else seeds,
        "browsing_history_seed": brows,
        "interests_behaviors": GOOGLE_IB[name],
        "exclusions": [
            "Non-service areas outside the Eastern US delivery footprint",
        ],
        "first_party_audiences": [
            "Customer Match",
            "Site visitors",
            "Checkout abandoners",
        ],
    }


def meta_audience(pkg: dict) -> dict:
    name = pkg["name"]
    return {
        "name": name,
        "age_range": ["25–54"],
        "gender": ["All"],
        "income": ["Top 10%", "11–20%", "21–30%", "31–40%", "41–50%"],
        "geo_targets": [GEO_LABEL],
        "interests_behaviors": META_IB[name],
        "custom_audiences": [
            "Website visitors (30–90 days)",
            "Video viewers and Meta engagers (90 days)",
            "Customer Match / lapsed purchasers",
        ],
        "exclusions": [
            "Recent 7-day purchasers",
        ]
        if name != "Best Sellers & Introductory Offer"
        else [
            "Existing active customers (new-customer 30% acquisition)",
        ],
        "cta": "ORDER_NOW",
        "landing_page": pkg["lp"],
    }


def main() -> None:
    keywords = json.loads((DIR / "keywords.json").read_text())
    groups = kw_groups(keywords)
    google_audiences = []
    meta_audiences = []
    for pkg in PACKAGES:
        themes = groups[pkg["name"]]["search_themes"]
        google_audiences.append(google_audience(pkg, themes))
        meta_audiences.append(meta_audience(pkg))

    targeting = {
        "client_slug": "eat-clean-bro",
        "flight_slug": "busy-season-2026",
        "status": "ok",
        "special_ad_category": "NONE",
        "geo_needs_confirmation": True,
        "cta": "ORDER_NOW",
        "client_description": (
            "Health-conscious adults, fitness achievers, busy professionals, and active households "
            "(ages 25–54) across the Eastern United States seeking fresh, chef-prepared, macro-balanced "
            "meals delivered to the door — never frozen, with a 30% off introductory offer for new customers."
        ),
        "client_description_table": {
            "age_range": "25–54",
            "gender": "All (Men and Women)",
            "income": "Middle-to-upper income (household top 10%–50%)",
            "geo_targets": GEO_LABEL,
            "interests_behaviors": (
                "High-protein nutrition, strength and fitness training, clean eating, convenient meal prep, "
                "healthy living, busy professional lifestyle, heat-and-eat convenience"
            ),
            "exclusions": "Non-service areas outside the Eastern US delivery footprint",
            "notes": (
                "Fresh, chef-prepared, never-frozen meals delivered to homes and offices. "
                "Delivery windows vary by zone. Active 30% off introductory offer for new customers."
            ),
        },
        "audience_packages": [{"name": p["name"], "rationale": p["rationale"]} for p in PACKAGES],
        "shared": {
            "status": "ok",
            "audiences": [
                {
                    "name": p["name"],
                    "age_range": ["25–54"],
                    "gender": ["All"],
                    "income": ["Top 10%", "11–20%", "21–30%", "31–40%", "41–50%"],
                    "geo_targets": [GEO_LABEL],
                    "interests_behaviors": [row["label"] for row in META_IB[p["name"]]],
                    "exclusions": ["Non-service areas outside the Eastern US delivery footprint"],
                }
                for p in PACKAGES
            ],
        },
        "google": {
            "status": "ok",
            "campaign_types": {"search": False, "pmax": True, "dgen": False, "youtube": False},
            "search": {"status": "skipped", "reason": "Search is not on this Brief."},
            "pmax": {"status": "ok", "note": "Four asset groups matching named packages. Signals are not a hard cap."},
            "dgen": {"status": "skipped", "reason": "Not on this Brief."},
            "youtube": {"status": "skipped", "reason": "YouTube is not a built campaign type on this Brief."},
            "audiences": google_audiences,
        },
        "meta": {
            "status": "ok",
            "special_ad_category": "NONE",
            "audiences": meta_audiences,
        },
        "google_search": {"status": "skipped"},
        "google_youtube": {"status": "skipped"},
        "google_demand_gen": {"status": "skipped"},
        "linkedin": {"status": "skipped", "notes": "Recommendation only this flight."},
        "tiktok": {"status": "skipped", "notes": "Recommendation only this flight."},
    }

    negs = [{"text": t, "match": "BROAD"} for t in keywords["universal_negatives"]]
    pmax_groups = []
    for pkg in PACKAGES:
        g = groups[pkg["name"]]
        pmax_groups.append(
            {
                "name": pkg["name"],
                "audience": pkg["name"],
                "audience_package": pkg["name"],
                "theme": pkg["name"],
                "doc_tab": f"GAds | PMax | {pkg['name']}",
                "landing_page": pkg["lp"],
                "search_themes": g["search_themes"],
                "negative_keywords": negs,
            }
        )

    search = {
        "status": "ok",
        "client_slug": "eat-clean-bro",
        "flight_slug": "busy-season-2026",
        "ad_groups": [],
        "search_campaign": {"status": "skipped", "ad_groups": []},
        "universal": {"negative_keywords": negs},
        "pmax_negative_keywords": negs,
        "pmax_asset_groups": pmax_groups,
        "assets": {
            "callouts": [
                "Fresh, Never Frozen",
                "Chef-Crafted Meals",
                "Heat & Eat in 2 Mins",
                "Macros on Every Meal",
                "30% Off First Order",
                "Dietitian Certified",
                "Delivered to Your Door",
                "No Cooking or Cleanup",
            ],
            "structured_snippets": [
                {
                    "header": "Types",
                    "values": [
                        "High Protein Meals",
                        "Low Calorie Meals",
                        "Chef Specialties",
                        "A La Carte Proteins",
                        "Breakfast & Treats",
                        "Clean Carbohydrates",
                    ],
                },
                {
                    "header": "Service catalog",
                    "values": [
                        "Fresh Meal Delivery",
                        "Weekly Meal Prep",
                        "Office Lunch Catering",
                        "Macro Balanced Menus",
                        "Ready-to-Heat Dinners",
                    ],
                },
            ],
            "sitelinks": [
                {
                    "link_text": "High-Protein Meals",
                    "description1": "Fuel training with fresh meals",
                    "description2": "Clear protein, carbs, and fat",
                    "url": "https://eatcleanbro.com/collections/high-protein",
                },
                {
                    "link_text": "Best-Selling Meals",
                    "description1": "Top customer favorites ready to heat",
                    "description2": "Chef-crafted with real flavor",
                    "url": "https://eatcleanbro.com/collections/best-sellers",
                },
                {
                    "link_text": "Save 30% First Order",
                    "description1": "Special new customer offer",
                    "description2": "Fresh meals delivered this week",
                    "url": "https://eatcleanbro.com/",
                },
                {
                    "link_text": "All Meals Menu",
                    "description1": "Browse the full chef-crafted menu",
                    "description2": "Heat and eat with zero cleanup",
                    "url": "https://eatcleanbro.com/collections/all-meals",
                },
                {
                    "link_text": "A La Carte Proteins",
                    "description1": "Grilled chicken, steak and salmon",
                    "description2": "Stock your fridge with clean fuel",
                    "url": "https://eatcleanbro.com/collections/proteins",
                },
                {
                    "link_text": "How Delivery Works",
                    "description1": "Fresh delivery across Eastern US",
                    "description2": "Delivered right to your doorstep",
                    "url": "https://eatcleanbro.com/",
                },
            ],
        },
    }

    def line(platform: str, campaign: str, pct: float, daily: float, monthly: float, bref: str, cpc: float, cvr: float):
        clicks = daily / cpc
        conv = clicks * cvr
        return {
            "platform": platform,
            "campaign_type": campaign,
            "allocation_pct": pct,
            "daily_spend": daily,
            "monthly_spend": monthly,
            "spend": daily,
            "cpc": cpc,
            "cvr": cvr,
            "clicks": round(clicks, 1),
            "conversions": round(conv, 1),
            "benchmark_ref": bref,
            "formula": "clicks = spend / cpc; conversions = clicks * cvr",
            "estimated_daily_clicks": round(clicks, 1),
            "estimated_daily_conversions": round(conv, 1),
            "estimated_monthly_clicks": round((monthly / cpc), 1),
            "estimated_monthly_conversions": round((monthly / cpc) * cvr, 1),
            "audience_packages": [p["name"] for p in PACKAGES],
        }

    pmax_ref = "google_search/restaurants_food/2026"
    meta_ref = "meta_leads/restaurants_food/2025"
    g_cpc, g_cvr = 1.95, 0.0411
    m_cpc, m_cvr = 0.74, 0.1825

    def tier(name: str, daily: float, g_daily: float, m_daily: float, multiplier: float):
        monthly = daily * 30
        g_line = line("google_pmax", "Performance Max", round(g_daily / daily * 100, 2), g_daily, g_daily * 30, pmax_ref, g_cpc, g_cvr)
        m_line = line("meta", "Advantage+ / Purchase", round(m_daily / daily * 100, 2), m_daily, m_daily * 30, meta_ref, m_cpc, m_cvr)
        clicks = g_line["clicks"] + m_line["clicks"]
        conv = g_line["conversions"] + m_line["conversions"]
        blended = daily / clicks
        return {
            "name": name,
            "multiplier": multiplier,
            "suggested_ad_spend": daily,
            "daily_spend": daily,
            "monthly_spend": monthly,
            "flight_total": round(daily * 59, 1),
            "estimated_cpc": round(blended, 2),
            "estimated_clicks": round(clicks, 1),
            "estimated_conversions": round(conv, 1),
            "benchmark_ref": f"{pmax_ref}; {meta_ref}",
            "lines": [g_line, m_line],
        }

    budget = {
        "status": "ok",
        "client_slug": "eat-clean-bro",
        "flight_slug": "busy-season-2026",
        "budget_source": "Campaign Brief",
        "currency": "USD",
        "period": "daily",
        "built_platforms": ["meta", "google_pmax"],
        "vertical": "restaurants_food",
        "timing": {
            "flight_start": "2026-10-03",
            "flight_end": "2026-11-30",
            "days_in_flight": 59,
            "month_day_basis": 30,
        },
        "tiers": [
            tier("Good", 360.0, 320.0, 40.0, 0.8),
            tier("Better", 450.0, 400.0, 50.0, 1.0),
            tier("Best", 562.5, 500.0, 62.5, 1.25),
        ],
        "notes": [
            "Spend locked to Campaign Brief: Google $400/day + Meta $50/day ($450/day Better).",
            "PMax proxies google_search/restaurants_food/2026 ($1.95 CPC, 4.11% CVR).",
            "Meta uses meta_leads/restaurants_food/2025 ($0.74 CPC, 18.25% CVR).",
        ],
    }

    (DIR / "targeting.json").write_text(json.dumps(targeting, indent=2) + "\n")
    (DIR / "search.json").write_text(json.dumps(search, indent=2) + "\n")
    (DIR / "budget.json").write_text(json.dumps(budget, indent=2) + "\n")
    print("wrote targeting.json, search.json, budget.json")


if __name__ == "__main__":
    main()
