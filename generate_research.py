import json
import os

research_data = {
  "vertical": "arts_entertainment",
  "offer": "Open All Year off-season family attractions in Point Pleasant Beach, NJ: Daily Half-Price Arcade Game Happy Hours (Pavilion Arcade 3-5 PM, South Arcade 3-7 PM), year-round heated indoor Jenkinson's Aquarium exhibits, sweet shop treats, and turnkey Deluxe Arcade Birthday Party Packages featuring a private room, pizza/drinks, $20 game cards, unlimited video games, and 20,000 bonus e-points for the birthday child.",
  "icp": "Moms and parents aged 25-54 with children aged 3-14 in Central/Southern NJ (Ocean & Monmouth Counties), Northern NJ/Middlesex/Mercer emerging markets, and regional tri-state day-trippers (NYC metro & Eastern PA/Philly) looking for predictable, indoor, weather-proof family outings, after-school arcade discounts, winter weekend escapes, and hassle-free birthday party destinations.",
  "geo_from_site": "Point Pleasant Beach, NJ (Ocean County). Core service area draws from Ocean, Monmouth, Middlesex, Mercer, Burlington counties, as well as broader NJ, NY metro, and Eastern PA day-trip corridors.",
  "geo_needs_confirmation": False,
  "recommended_geo_radius": {
    "center": "Point Pleasant Beach, NJ",
    "address": "300 Ocean Ave, Point Pleasant Beach, NJ 08742",
    "miles": 25,
    "rationale": "25-mile driving radius covers primary year-round residential family base across Ocean and Monmouth counties (under 35-45 minutes drive time for after-school arcade visits and winter weekend day trips), with emerging market tier extending out to 25-35 miles into Middlesex and Mercer counties.",
    "source": "https://jenkinsons.com/directions-parking/ and local tri-state drive-time transit corridors"
  },
  "competitive_radius": {
    "label": "20 to 60 miles regional family entertainment and day-trip radius",
    "source": "Regional family entertainment center (FEC) and day-trip drive-time studies across Central/Northern NJ, NYC Metro, and Philadelphia Metro areas."
  },
  "tone": {
    "adjectives": [
      "Welcoming",
      "Nostalgic",
      "Family-Oriented",
      "Joyful",
      "Vibrant",
      "Accessible",
      "Stress-Free"
    ],
    "example_phrases": [
      "The fun never stops at Jenkinson's Boardwalk!",
      "Double the fun for half the price!",
      "Every season is boardwalk season!"
    ],
    "sources": [
      "https://jenkinsons.com/enjoy-all-year/",
      "https://jenkinsons.com/birthdays/",
      "CLIENT_MEMORY.md"
    ]
  },
  "proof_points": [
    "Jenkinson's Aquarium is heated indoors and open 365 days a year with penguins, sharks, seals, sloths, and interactive touch tanks.",
    "Half-Price Arcade Games daily at both boardwalk arcades (Pavilion Arcade 3-5 PM, South Arcade 3-7 PM).",
    "Both South Arcade and Pavilion Arcade open daily at 11 AM throughout the off-season.",
    "Turnkey Deluxe Arcade Birthday Party Package at South Arcade includes a private 2-hour party room, pizza, soda, $20 game card per child, 1 hour of unlimited video play, 2,000 guest e-points, and 20,000 bonus e-points plus custom cotton candy for the birthday child.",
    "Jenkinson's Sweet Shop remains open year-round with handmade salt water taffy, fudge, and boardwalk chocolates.",
    "Full-service oceanfront dining and parking convenience right on Ocean Avenue in Point Pleasant Beach."
  ],
  "competitors": [
    {
      "name": "Casino Pier Arcade & Breakwater Beach",
      "region": "Seaside Heights, NJ (approx. 12 miles south)",
      "size": "smaller",
      "focus": "Boardwalk arcade and seasonal waterpark; features classic and modern arcade games and promotions, but lacks a year-round indoor aquarium, heated marine exhibits, or daily half-price arcade happy hours.",
      "source": "https://casinopiernj.com/arcade/"
    },
    {
      "name": "Yestercades",
      "region": "Red Bank, Somerville, & Westfield, NJ (approx. 20-45 miles)",
      "size": "smaller",
      "focus": "Retro gaming lounge charging hourly flat-rate unlimited play on vintage cabinets and consoles; heavily appeals to older kids, teens, and retro gamers, but lacks redemption claw games, boardwalk atmosphere, private all-inclusive party packages with food, and family wildlife attractions.",
      "source": "https://yestercades.com/"
    },
    {
      "name": "Monster Mini Golf",
      "region": "Eatontown, NJ (approx. 18 miles north)",
      "size": "smaller",
      "focus": "Indoor glow-in-the-dark mini golf, laser tag, and modest arcade; popular for local kids' birthday parties, but small physical footprint and lacks oceanfront setting, extensive redemption games, or marine life exhibits.",
      "source": "https://monsterminigolf.com/eatontown/"
    },
    {
      "name": "iPlay America",
      "region": "Freehold, NJ (approx. 22 miles northwest)",
      "size": "same",
      "focus": "Major Central NJ indoor amusement park featuring 4 acres of indoor rides, laser tag, extensive arcade, Topgolf Swing Suite, and competitive turnkey birthday party packages; primary direct rival for cold-weather family day trips.",
      "source": "https://iplayamerica.com/"
    },
    {
      "name": "The Funplex",
      "region": "Mount Laurel & East Hanover, NJ (approx. 45-60 miles)",
      "size": "same",
      "focus": "Year-round indoor entertainment centers featuring bowling, go-karts, indoor thrill rides, VR arenas, and birthday party rooms; strong suburban presence competing for regional winter family outings.",
      "source": "https://thefunplex.com/mount-laurel/"
    },
    {
      "name": "Dave & Buster's",
      "region": "Woodbridge & Gloucester Township, NJ (approx. 35-50 miles)",
      "size": "same",
      "focus": "National sports bar and arcade chain featuring modern high-tech arcade games, Half-Price Wednesdays, and youth party packages; targets teens, young adults, and older families, but lacks seaside charm and all-ages aquarium appeal.",
      "source": "https://www.daveandbusters.com/"
    },
    {
      "name": "Urban Air Adventure Park",
      "region": "Toms River & Hazlet, NJ (approx. 14-25 miles)",
      "size": "same",
      "focus": "Indoor trampoline and adventure park with climbing walls, ropes courses, and birthday party rooms; popular high-energy active play alternative during winter months.",
      "source": "https://urbanair.com/new-jersey-toms-river/"
    },
    {
      "name": "American Dream (Nickelodeon Universe & SEA LIFE Aquarium)",
      "region": "East Rutherford, NJ (approx. 60 miles north)",
      "size": "bigger",
      "focus": "Mega-mall entertainment destination housing America's largest indoor theme park (Nickelodeon Universe), indoor water park (DreamWorks), and SEA LIFE Aquarium; massive regional draw with high ticket prices and high parking fees compared to Jenkinson's accessible seaside pricing.",
      "source": "https://www.americandream.com/"
    },
    {
      "name": "Six Flags Great Adventure",
      "region": "Jackson, NJ (approx. 24 miles west)",
      "size": "bigger",
      "focus": "World-class regional outdoor theme park; operates seasonal Fall/Holiday in the Park events, but primary coaster operations are closed during mid-winter, making Jenkinson's indoor heated attractions an ideal alternative.",
      "source": "https://www.sixflags.com/greatadventure"
    },
    {
      "name": "Adventure Aquarium",
      "region": "Camden, NJ / Philadelphia Metro (approx. 65 miles west)",
      "size": "bigger",
      "focus": "Large accredited metropolitan aquarium featuring 200,000-gallon shark realm and hippos; high ticket pricing ($28-$40/person) and urban destination compared to Jenkinson's intimate, affordable boardwalk experience.",
      "source": "https://adventureaquarium.com/"
    }
  ],
  "ad_library_searches": [
    {
      "library": "meta",
      "url": "https://www.facebook.com/ads/library/?active_status=all&ad_type=all&country=US&q=Jenkinson%27s%20Boardwalk",
      "query": "Jenkinson's Boardwalk",
      "hits": 12,
      "nothing_else_found": False
    },
    {
      "library": "meta",
      "url": "https://www.facebook.com/ads/library/?active_status=all&ad_type=all&country=US&q=iPlay%20America%20birthday",
      "query": "iPlay America birthday",
      "hits": 8,
      "nothing_else_found": False
    },
    {
      "library": "google_transparency",
      "url": "https://adstransparency.google.com/?region=US&domain=iplayamerica.com",
      "query": "iplayamerica.com",
      "hits": 14,
      "nothing_else_found": False
    },
    {
      "library": "tiktok",
      "url": "https://library.tiktok.com/ads/?region=US&q=indoor%20arcade%20birthday%20nj",
      "query": "indoor arcade birthday nj",
      "hits": 5,
      "nothing_else_found": False
    },
    {
      "library": "pinterest",
      "url": "https://ads.pinterest.com/ads-repository/?q=kids%20birthday%20party%20arcade",
      "query": "kids birthday party arcade",
      "hits": 9,
      "nothing_else_found": False
    },
    {
      "library": "linkedin",
      "url": "https://www.linkedin.com/ad-library?q=Dave%20and%20Busters%20corporate%20events",
      "query": "Dave and Busters corporate events",
      "hits": 4,
      "nothing_else_found": False
    }
  ],
  "successful_ad_examples": [
    {
      "advertiser": "Jenkinson's Boardwalk",
      "platform": "Meta (Facebook/Instagram)",
      "what_worked": "Carousel and short-form video creative showcasing heated indoor aquarium animals (sloths, penguins) paired with arcade skeeball clips under the headline 'Think the Boardwalk Closes After Summer? Think Again!' Direct hook highlighting daily half-price arcade games.",
      "source": "https://www.facebook.com/ads/library/?active_status=all&ad_type=all&country=US&q=Jenkinson%27s%20Boardwalk"
    },
    {
      "advertiser": "iPlay America",
      "platform": "Google Ads & Meta",
      "what_worked": "'Party Flash Sale! Big Fun. Big Savings. Limited Time Only!' Limited-time discount hook targeting parents planning winter/spring birthdays. Strong emphasis on turnkey convenience: private room, dedicated host, food, and arcade credits all included in one package.",
      "source": "https://adstransparency.google.com/?region=US&domain=iplayamerica.com"
    },
    {
      "advertiser": "Dave & Buster's",
      "platform": "Meta & TikTok",
      "what_worked": "High-energy UGC video emphasizing 'Half Price Games All Day Wednesday' and 'Double Your Arcade Credits'. Showed kids and parents winning massive ticket rolls, tapping into value-driven family entertainment seekers.",
      "source": "https://www.facebook.com/ads/library/?active_status=all&ad_type=all&country=US&q=Dave%20and%20Busters"
    },
    {
      "advertiser": "Monster Mini Golf",
      "platform": "Meta & Pinterest",
      "what_worked": "Visual photo pins and square single-image ads with clean copy: 'Zero Stress, Zero Mess Kids' Birthday Parties'. Clear breakdown of what's included (private room, games, setup, cleanup) alleviating parental hosting anxiety.",
      "source": "https://ads.pinterest.com/ads-repository/?q=kids%20birthday%20party%20arcade"
    }
  ],
  "industry_copy_angles": [
    {
      "angle": "Myth-Busting / Year-Round Discovery (The Boardwalk Is Open)",
      "why_it_works": "Many tri-state families incorrectly assume Jersey Shore boardwalks shut down completely after Labor Day. Explicitly calling out heated indoor attractions creates instant awareness and unlocks an untapped winter day-trip option.",
      "application_notes": "Use energetic opening hooks: 'Think the boardwalk is only for summer? Think again!' or 'Yes, we are OPEN all year!' Feature the heated aquarium and daily arcades.",
      "source": "Competitor & vertical analysis; Jenkinson's enjoy-all-year campaign structure",
      "durable": True
    },
    {
      "angle": "Irresistible Value / Arcade Happy Hour",
      "why_it_works": "With inflation squeezing family entertainment budgets, parents actively seek high-value outings. 'Half-Price Arcade Games' immediately lowers friction for spontaneous weekday after-school and weekend visits.",
      "application_notes": "Emphasize 'Double the fun for half the price!' Highlight Pavilion Arcade (3-5 PM) and South Arcade (3-7 PM) daily hours.",
      "source": "Dave & Buster's Half-Price Wednesday benchmarks and Jenkinson's Happy Hour data",
      "durable": True
    },
    {
      "angle": "Turnkey & Stress-Free Birthday Hosting (Zero Mess, Zero Stress)",
      "why_it_works": "Planning a child's birthday party is overwhelming for parents. Packaging private space, food, arcade tokens, unlimited play, and clean-up converts parents seeking convenience and guaranteed smiles.",
      "application_notes": "Speak directly to moms/dads: 'All fun, zero cleanup.' Detail the Deluxe Arcade Package perks: 2 hours private room, pizza/drinks, $20 cards, 1 hr unlimited video play, and 20,000 bonus points for the birthday kid.",
      "source": "iPlay America, Monster Mini Golf, and Jenkinson's birthday landing page copy",
      "durable": True
    },
    {
      "angle": "Weather-Proof / Cozy Indoor Escape",
      "why_it_works": "Cold, windy, rainy, or snowy winter days leave parents desperate for out-of-the-house activities where children can burn energy in a warm, clean environment.",
      "application_notes": "Frame Jenkinson's as the perfect indoor family escape: 'Heated indoor aquarium, glowing arcades, and sweet boardwalk treats—no winter coats required inside!'",
      "source": "Mommy Poppins and NJ Family winter activity editorial patterns",
      "durable": True
    },
    {
      "angle": "Nostalgic Seaside Tradition / Wholesome Family Memories",
      "why_it_works": "Parents who grew up visiting Point Pleasant Beach love introducing their own children to classic skeeball, salt water taffy, and penguin feedings without summer boardwalk crowds.",
      "application_notes": "Tap into coastal nostalgia: 'Enjoy the magic of the Jersey Shore without the summer crowds.' Highlight sweet shop fudge and classic family games.",
      "source": "Jenkinson's client heritage and brand tone guidelines",
      "durable": True
    }
  ],
  "claims_ok": [
    "Jenkinson's Boardwalk is open all year with heated indoor attractions.",
    "Jenkinson's Aquarium is open 365 days a year.",
    "Half-price arcade games daily at Pavilion Arcade (3-5 PM) and South Arcade (3-7 PM).",
    "Both South and Pavilion arcades open daily at 11 AM.",
    "Deluxe Arcade Birthday Parties include private party room, food, arcade cards, unlimited video games, and 20,000 bonus e-points for the birthday child.",
    "Jenkinson's Sweet Shop is open year-round with classic salt water taffy and boardwalk fudge."
  ],
  "claims_avoid": [
    "Do not claim outdoor amusement rides are open in mid-winter (ride park is seasonal).",
    "Do not claim beach admission or water rides are available during winter.",
    "Do not claim unlimited video games apply to ticket redemption or claw crane machines (explicitly excluded on site).",
    "Do not promise dedicated party hosts for packages where self-service is noted."
  ],
  "client_description": "Jenkinson's Boardwalk is a premier beachfront family entertainment destination in Point Pleasant Beach, NJ. The target audience is parents (primarily mothers aged 25-54) with young children and tweens (ages 3-14) residing in Central and Southern NJ (Ocean, Monmouth, Middlesex, Mercer counties) as well as day-trippers across Northern NJ, NYC metro, and Eastern Pennsylvania. In the off-season (fall through spring), the objective is to drive local foot traffic and birthday bookings by promoting heated indoor attractions: Jenkinson's Aquarium (open 365 days), daily half-price arcade game happy hours at South and Pavilion Arcades, year-round sweet shop treats, and all-inclusive turnkey arcade birthday party packages.",
  "audience_packages": [
    {
      "name": "Core Local Families (Ocean & Monmouth Counties)",
      "rationale": "Primary immediate driving market within 15-20 miles. High frequency potential for after-school arcade happy hours, weekend aquarium trips, and kids' birthday party bookings. Receives 40% budget allocation."
    },
    {
      "name": "First-Party Data (Past Visitors & Email Subscribers)",
      "rationale": "High-converting warm audience of past summer and off-season visitors on Mailchimp customer lists. Highly receptive to loyalty offers and off-season announcements. Receives 25% budget allocation."
    },
    {
      "name": "Digital Retargeting (Website Visitors & Social Engagers)",
      "rationale": "Engaged prospects who browsed Jenkinson's website, checked operating hours, or interacted with Meta/IG content in the last 60-90 days. Reminds them that attractions are open now. Receives 20% budget allocation."
    },
    {
      "name": "Emerging Markets (Northern Monmouth, Middlesex & Mercer Counties)",
      "rationale": "Affluent suburban families within 25-35 miles seeking convenient weekend day trips and distinctive birthday party destinations. Expands off-season reach. Receives 15% budget allocation."
    }
  ],
  "channel_recommendations": [
    {
      "channel": "Meta (Facebook & Instagram Ads)",
      "suggested_budget": "$1,500 - $3,000 / month",
      "rationale": "Core channel already operated by C-Team with proven 4-tier audience architecture. Ideal for visual storytelling, parent video testimonials, and carousel ads showcasing aquarium animals and happy hour discounts.",
      "source": "BRIEF_MEMORY.md and active C-Team Meta flight structure"
    },
    {
      "channel": "TikTok Ads",
      "suggested_budget": "$500 - $1,000 / month",
      "rationale": "High-growth channel for short-form UGC video content featuring parents showing 'What $20 gets you at Jenkinson's Half-Price Happy Hour' and aesthetic off-season Jersey Shore day trips.",
      "source": "TikTok Creative Center family entertainment trends in NY/NJ metro"
    },
    {
      "channel": "Pinterest Ads",
      "suggested_budget": "$300 - $500 / month",
      "rationale": "Moms in NJ/NY heavily utilize Pinterest for kids' birthday party themes, winter activity ideas, and weekend itinerary planning. Pins linking directly to the birthday inquiry form convert well.",
      "source": "Pinterest Ads Repository birthday planning data"
    }
  ],
  "non_catalog_targeting_clues": [
    {
      "platform": "google_pmax",
      "labels": [
        "Family Entertainment Centers",
        "Amusement Parks & Theme Parks",
        "Aquariums & Zoos",
        "Video Game Arcades",
        "Children's Birthday Party Venues",
        "Day Trips & Weekend Getaways",
        "Jersey Shore Tourism",
        "Parents of Preschoolers (1-5)",
        "Parents of Grade Schoolers (6-12)",
        "Parents of Teens (13-17)"
      ],
      "source": "Google Ads audience taxonomy and PMax audience signal attributes",
      "nothing_else_found": False
    }
  ],
  "landing_pages": [
    {
      "url": "https://jenkinsons.com/enjoy-all-year/",
      "angle": "Open All Year & Half-Price Arcade Happy Hour overview",
      "form_quality": "weak",
      "use_now": True,
      "cpc_lp_suggested": False
    },
    {
      "url": "https://us.partywirks.com/storefront_express/main/vendor/jenkinsons_boardwalk/492/inquiries",
      "angle": "Direct Arcade & Boardwalk Birthday Party Inquiry & Booking Form",
      "form_quality": "strong",
      "use_now": True,
      "cpc_lp_suggested": False
    },
    {
      "url": "https://jenkinsons.com/birthdays/",
      "angle": "Birthday Party Package overview and detailed party options",
      "form_quality": "weak",
      "use_now": True,
      "cpc_lp_suggested": True
    },
    {
      "url": "https://jenkinsons.com/aquarium/",
      "angle": "Jenkinson's Aquarium exhibits, hours, and admission pricing",
      "form_quality": "none",
      "use_now": True,
      "cpc_lp_suggested": False
    }
  ],
  "search_history_seeds": [
    "things to do at the jersey shore in the winter",
    "is the jersey shore open in the winter",
    "jersey shore boardwalks open year round",
    "point pleasant beach off season activities",
    "winter day trips in new jersey for families",
    "family weekend getaways new jersey winter",
    "off season shore weekend trips nj",
    "what to do in point pleasant beach in january",
    "things to do in ocean county nj in winter",
    "jersey shore day trip winter with kids",
    "quiet weekend getaways jersey shore off season",
    "monmouth and ocean county winter family activities",
    "indoor aquariums in new jersey",
    "jenkinsons aquarium hours winter",
    "heated indoor family attractions nj",
    "best aquariums for toddlers near me nj ny",
    "aquariums open year round nj",
    "indoor animal exhibits nj for kids",
    "rainy day aquarium trips new jersey",
    "indoor educational activities for kids nj",
    "winter day trip indoor aquarium nyc philadelphia",
    "jenkinsons aquarium ticket prices discount",
    "indoor touch tank aquarium nj",
    "places to see penguins and sharks in new jersey",
    "best indoor arcades in new jersey",
    "boardwalk arcades open all year nj",
    "half price arcade games nj",
    "arcade happy hour deals near me",
    "indoor arcade games for kids monmouth ocean county",
    "jenkinsons south arcade winter hours",
    "pavilion arcade point pleasant beach deals",
    "skeeball and claw machine arcades open in winter",
    "after school arcade deals new jersey",
    "indoor family entertainment centers central nj",
    "boardwalk arcade open today point pleasant",
    "best video game arcades for families near me",
    "cheap arcade games happy hour deals nj",
    "kids birthday party places ocean county nj",
    "indoor birthday party venues monmouth county nj",
    "arcade birthday party packages for kids near me",
    "all inclusive kids birthday parties nj",
    "private room birthday party venues point pleasant beach",
    "best 7th birthday party venues central jersey",
    "winter birthday party ideas for kids nj",
    "stress free kids party packages with food and games",
    "arcade party with unlimited video games nj",
    "jenkinsons arcade birthday party cost and reviews",
    "unique birthday party locations for children in new jersey",
    "indoor party places for 8 to 12 year olds nj",
    "turnkey birthday party venues near me"
  ],
  "browsing_history_seeds": [
    "https://iplayamerica.com/",
    "https://iplayamerica.com/parties/",
    "https://casinopiernj.com/",
    "https://casinopiernj.com/arcade/",
    "https://thefunplex.com/mount-laurel/",
    "https://thefunplex.com/east-hanover/",
    "https://monsterminigolf.com/eatontown/",
    "https://monsterminigolf.com/paramus/",
    "https://yestercades.com/",
    "https://www.daveandbusters.com/",
    "https://www.americandream.com/",
    "https://www.americandream.com/venue/nickelodeon-universe",
    "https://www.americandream.com/venue/sea-life-aquarium",
    "https://www.sixflags.com/greatadventure",
    "https://adventureaquarium.com/",
    "https://bowlero.com/",
    "https://urbanair.com/new-jersey-toms-river/",
    "https://skyzone.com/ocean-township-nj/",
    "https://billysboardwalkarcade.com/",
    "https://marinersarcade.com/",
    "https://www.njfamily.com/",
    "https://www.njfamily.com/best-indoor-play-places-in-nj/",
    "https://mommypoppins.com/new-jersey-kids/",
    "https://mommypoppins.com/new-jersey-kids/birthday-parties/best-kids-birthday-party-places-in-new-jersey",
    "https://hulafrog.com/point-pleasant-nj/",
    "https://www.visitnj.org/",
    "https://www.jerseyfamilyfun.com/",
    "https://redtri.com/new-york-kids/"
  ]
}

target_path = "clients/jenkinsons/briefs/open-all-year-pmax/research.json"
os.makedirs(os.path.dirname(target_path), exist_ok=True)
with open(target_path, "w") as f:
    json.dump(research_data, f, indent=2)

print("Wrote research.json successfully to", target_path)
