#!/usr/bin/env python3
"""Validate a brief slug against catalogs and character limits. Exit 1 on failures."""

from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

sys.path.insert(0, str(Path(__file__).resolve().parent))
from copy_text import is_title_case

ROOT = Path(__file__).resolve().parents[1]


def load(p: Path):
    return json.loads(p.read_text())


def chars(s: str) -> int:
    if not s:
        return 0
    # Evaluate effective default text for dynamic tags per Google Ads rules
    # 1. Location insertion: {LOCATION(City):Default Text} -> Default Text
    cleaned = re.sub(r"\{LOCATION\([^)]+\):([^}]+)\}", r"", s)
    # 2. Dynamic Keyword Insertion: {KEYWORD:Default Text} -> Default Text
    cleaned = re.sub(r"\{[Kk][Ee][Yy][Ww][Oo][Rr][Dd]:([^}]+)\}", r"", cleaned)
    # 3. Ad Customizers: {CUSTOMIZER.Attr:Default Text} -> Default Text
    cleaned = re.sub(r"\{CUSTOMIZER\.[^:]+:([^}]+)\}", r"", cleaned)
    # 4. Countdown: {=COUNTDOWN(...)} -> standard placeholder length ~12 chars
    cleaned = re.sub(r"\{=COUNTDOWN\([^)]+\)\}", "5 days", cleaned)
    return len(cleaned)


def text_of(item) -> str:
    if isinstance(item, str):
        return item
    if isinstance(item, dict):
        return item.get("text") or item.get("url") or ""
    return str(item or "")


def check_texts(failures, items, *, path, max_chars=None, min_chars=None, count=None, exact_count=False, unique=False):
    items = items or []
    if count is not None:
        if exact_count and len(items) != count:
            failures.append(f"{path} has {len(items)} items, need exactly {count}")
        elif not exact_count and len(items) < count:
            failures.append(f"{path} has {len(items)} items, need ≥{count}")
    seen = set()
    for i, t in enumerate(items):
        s = text_of(t)
        n = chars(s) if not (isinstance(t, dict) and "chars" in t and isinstance(t["chars"], int)) else t.get("chars", chars(s))
        if isinstance(t, dict) and isinstance(t.get("chars"), int):
            n = t["chars"]
            if n != chars(s):
                failures.append(f"{path}[{i}] chars field {n} != len({chars(s)})")
                n = chars(s)
        if max_chars is not None and n > max_chars:
            failures.append(f"{path}[{i}] {n} > {max_chars}: {s!r}")
        if min_chars is not None and n < min_chars:
            failures.append(f"{path}[{i}] {n} < {min_chars}: {s!r}")
        if unique:
            key = s.strip().lower()
            if key in seen:
                failures.append(f"{path}[{i}] duplicate {s!r}")
            seen.add(key)


def gads_pools(copy: dict) -> dict:
    gads = copy.get("gads") or {}
    pools = {}

    def live(block):
        if not block or block.get("status") == "skipped":
            return None
        return block

    search = live(gads.get("search"))
    dgen = live(gads.get("dgen"))
    pmax = live(gads.get("pmax"))
    if search or dgen or pmax:
        if search:
            groups = [g for g in (search.get("ad_groups") or []) if isinstance(g, dict)]
            if groups and any(g.get("headlines") or g.get("short_headlines") for g in groups):
                for i, ag in enumerate(groups):
                    pools[f"search.ad_groups[{i}]"] = ag
            else:
                pools["search"] = search
        if dgen:
            pools["dgen"] = dgen
        if pmax:
            groups = pmax.get("asset_groups") or []
            if groups:
                for i, ag in enumerate(groups):
                    pools[f"pmax.asset_groups[{i}]"] = ag
            else:
                pools["pmax"] = pmax
        if copy.get("youtube") and copy["youtube"].get("status") != "skipped":
            pools["youtube"] = copy["youtube"]
        return pools
    if copy.get("youtube") and copy["youtube"].get("status") != "skipped":
        pools["youtube"] = copy["youtube"]
    if gads.get("short_headlines") or gads.get("descriptions"):
        pools["legacy"] = {
            "headlines": gads.get("short_headlines"),
            "long_headlines": gads.get("long_headlines"),
            "descriptions": gads.get("descriptions"),
        }
    return pools


def client_hosts(intake: dict) -> set[str]:
    hosts = set()
    for u in intake.get("website_urls") or []:
        host = urlparse(u).netloc.lower().removeprefix("www.")
        if host:
            hosts.add(host)
    return hosts


def url_is_client(url: str, hosts: set[str]) -> bool:
    host = urlparse(url).netloc.lower().removeprefix("www.")
    return any(host == h or host.endswith("." + h) for h in hosts)


def platform_audiences(block: dict) -> list:
    if not block:
        return []
    if block.get("status") == "skipped":
        return []
    if block.get("audiences"):
        return block["audiences"]
    if block.get("status") == "ok" or block.get("interests_behaviors") or block.get("search_history_seed"):
        return [block]
    return []


def mads_units(mads: dict) -> list:
    if mads.get("ad_sets"):
        return mads["ad_sets"]
    return [mads] if mads.get("primary_text") else []


def resolve_brief_paths(target: str) -> tuple[Path, Path, str]:
    """Resolve brief directory, intake packet path, and identifier from a slug or path.
    
    Supports:
      - 'clients/eat-clean-bro/briefs/back-to-school-2026' (or relative path)
      - 'eat-clean-bro/back-to-school-2026'
      - legacy slug 'eat-clean-bro' (finds matching clients/* folder or fallback briefs/<slug>)
    """
    p = Path(target)
    if p.is_dir() and (p / "brief.json").exists() or (p / "copy.json").exists():
        brief_dir = p.resolve()
        packet_p = brief_dir / "packet.json"
        if not packet_p.exists():
            # Check legacy intake location
            client_slug = brief_dir.parent.parent.name if brief_dir.parent.name == "briefs" else brief_dir.name
            legacy_intake = ROOT / "intake" / f"{client_slug}.json"
            packet_p = legacy_intake if legacy_intake.exists() else packet_p
        return brief_dir, packet_p, brief_dir.name

    # Check under clients/<client>/briefs/<flight>
    parts = Path(target).parts
    if len(parts) >= 2:
        candidate = ROOT / "clients" / parts[0] / "briefs" / parts[1]
        if candidate.is_dir():
            packet_p = candidate / "packet.json"
            if not packet_p.exists():
                legacy_intake = ROOT / "intake" / f"{parts[0]}.json"
                packet_p = legacy_intake if legacy_intake.exists() else packet_p
            return candidate, packet_p, candidate.name

    # Check direct match in clients/
    client_matches = list((ROOT / "clients").glob(f"{target}/briefs/*"))
    if client_matches:
        # Sort to pick newest or first
        candidate = sorted(client_matches)[0]
        packet_p = candidate / "packet.json"
        if not packet_p.exists():
            legacy_intake = ROOT / "intake" / f"{target}.json"
            packet_p = legacy_intake if legacy_intake.exists() else packet_p
        return candidate, packet_p, target

    # Fallback to legacy briefs/<slug>
    legacy_dir = ROOT / "briefs" / target
    legacy_intake = ROOT / "intake" / f"{target}.json"
    return legacy_dir, legacy_intake, target


def main(target: str) -> int:
    limits = load(ROOT / "catalogs/character-limits.json")
    rules = limits["brief_paste_rules"]
    g_assets = load(ROOT / "catalogs/google/assets.json")
    g_cat = load(ROOT / "catalogs/google/targeting-catalog.json")
    m_cat = load(ROOT / "catalogs/meta/targeting-catalog.json")
    ctas = set(load(ROOT / "catalogs/meta/cta-enum.json")["all"])
    headers = set(g_assets["structured_snippet_headers"])
    match_types = {"BROAD", "PHRASE", "EXACT"}
    positive_match = {"PHRASE", "EXACT"}

    brief_dir, intake_p, slug = resolve_brief_paths(target)
    if not intake_p.exists():
        intake_p = ROOT / "intake" / f"{slug}.json"
    platforms = []
    if intake_p.exists():
        platforms = load(intake_p).get("platforms") or []
    failures: list[str] = []
    warnings: list[str] = []

    brief_memory_p = brief_dir / "BRIEF_MEMORY.md"
    if not brief_memory_p.exists():
        failures.append("BRIEF_MEMORY.md missing (required before research and specialist work)")
    else:
        brief_memory = brief_memory_p.read_text()
        for heading in (
            "## Read-Only Campaign Brief Cover-Tab Findings",
            "## Research & Strategy Findings",
            "## Copy-Angle Findings",
        ):
            if heading not in brief_memory:
                failures.append(f"BRIEF_MEMORY.md missing required section: {heading}")

    copy_p = brief_dir / "copy.json"
    if copy_p.exists():
        copy = load(copy_p)
        want_fixed = any(p in platforms for p in ("linkedin", "tiktok"))
        fixed = copy.get("fixed") or {}
        variants = fixed.get("variants") or []
        if want_fixed:
            if not variants:
                failures.append("copy.fixed.variants required for LinkedIn/TikTok")
            plat = (fixed.get("platform") or "").lower()
            for i, variant in enumerate(variants):
                prefix = f"copy.fixed.variants[{i}]"
                vplat = (variant.get("platform") or plat).lower()
                text = variant.get("ad_copy") or variant.get("text") or ""
                if vplat == "tiktok" or (not vplat and "tiktok" in platforms and "linkedin" not in platforms):
                    ttk = rules.get("tiktok_ad_copy") or limits.get("tiktok", {}).get("ad_copy") or {}
                    max_chars = ttk.get("max_chars", 100)
                    if "\n" in text:
                        failures.append(f"{prefix}.ad_copy must be one line")
                    if len(text) > max_chars:
                        failures.append(f"{prefix}.ad_copy {len(text)} > {max_chars}")
                    if (variant.get("headline") or "").strip() or (variant.get("description") or "").strip():
                        failures.append(f"{prefix} TikTok Fixed copy is ad_copy only — leave headline/description empty")
                if vplat == "linkedin" or (not vplat and "linkedin" in platforms):
                    hl = variant.get("headline") or ""
                    intro_max = (rules.get("linkedin_intro") or {}).get("max_chars", 150)
                    hl_max = (rules.get("linkedin_headline") or {}).get("max_chars", 70)
                    if len(hl) > hl_max:
                        failures.append(f"{prefix}.headline {len(hl)} > {hl_max}")
                    if len(text) > intro_max:
                        failures.append(f"{prefix}.ad_copy {len(text)} > {intro_max}")
        elif variants and fixed.get("status") not in ("skipped", None):
            if fixed.get("status") != "skipped":
                failures.append("copy.fixed should be skipped unless LinkedIn or TikTok is requested")

        mads = copy.get("mads") or {}
        for ui, unit in enumerate(mads_units(mads)):
            prefix = f"copy.mads.ad_sets[{ui}]" if mads.get("ad_sets") else "copy.mads"
            if not unit.get("name") and mads.get("ad_sets"):
                failures.append(f"{prefix} missing name")
            check_texts(
                failures,
                unit.get("primary_text"),
                path=f"{prefix}.primary_text",
                min_chars=rules["meta_primary_text"]["min_chars"],
                max_chars=rules["meta_primary_text"]["max_chars"],
                count=rules["meta_primary_text"]["count"],
                exact_count=True,
                unique=True,
            )
            check_texts(
                failures,
                unit.get("headlines"),
                path=f"{prefix}.headlines",
                max_chars=rules["meta_headlines"]["max_chars"],
                count=rules["meta_headlines"]["count"],
                exact_count=True,
                unique=True,
            )
            check_texts(
                failures,
                unit.get("descriptions"),
                path=f"{prefix}.descriptions",
                max_chars=rules["meta_descriptions"]["max_chars"],
                count=rules["meta_descriptions"]["count"],
                exact_count=True,
                unique=True,
            )
            cta = unit.get("cta") or mads.get("cta")
            if cta and cta not in ctas:
                failures.append(f"{prefix}.cta {cta!r} not in cta-enum")

        pools = gads_pools(copy)
        for name, pool in pools.items():
            headlines = pool.get("headlines") or pool.get("short_headlines")
            check_texts(
                failures,
                headlines,
                path=f"copy.gads.{name}.headlines",
                max_chars=rules["google_headlines"]["max_chars"],
                count=rules["google_headlines"]["count"],
                exact_count=True,
                unique=True,
            )
            is_search = name == "search" or name.startswith("search.")
            description_count = (
                rules["google_descriptions"]["search_count"]
                if is_search
                else rules["google_descriptions"]["non_search_count"]
            )
            check_texts(
                failures,
                pool.get("descriptions"),
                path=f"copy.gads.{name}.descriptions",
                max_chars=rules["google_descriptions"]["max_chars"],
                count=description_count,
                exact_count=True,
                unique=True,
            )
            longs = pool.get("long_headlines") or []
            is_pmax = name == "pmax" or name.startswith("pmax.")
            is_search = name == "search" or name.startswith("search.")
            if is_search:
                if longs:
                    failures.append(f"copy.gads.{name} must not include long headlines")
            elif name in ("dgen", "pmax", "youtube") or is_pmax or (name == "legacy" and longs):
                if name in ("dgen", "pmax", "youtube") or is_pmax or longs:
                    check_texts(
                        failures,
                        longs,
                        path=f"copy.gads.{name}.long_headlines",
                        min_chars=rules["google_long_headlines"]["min_chars"],
                        max_chars=rules["google_long_headlines"]["max_chars"],
                        count=rules["google_long_headlines"]["count"],
                        exact_count=True,
                        unique=True,
                    )
                    for i, item in enumerate(longs):
                        text = text_of(item)
                        if text and not is_title_case(text):
                            failures.append(
                                f"copy.gads.{name}.long_headlines[{i}] must be title case: {text!r}"
                            )

    needs_kw = "google_search" in platforms or "google_pmax" in platforms
    kw_p = brief_dir / "keywords.json"
    if needs_kw:
        if not kw_p.exists():
            failures.append("keywords.json missing (Search/PMax on packet)")
        else:
            kdata = load(kw_p)
            if kdata.get("status") not in ("ok", "skipped"):
                failures.append(f"keywords.json status {kdata.get('status')!r} must be ok or skipped")
            if kdata.get("status") == "ok":
                planner = (kdata.get("keyword_planner") or {}).get("status")
                if planner not in ("ok", "unavailable"):
                    warnings.append("keywords.keyword_planner.status should be ok or unavailable")
                serp = kdata.get("serp_notes") or []
                if len(serp) < 3:
                    warnings.append(f"keywords.serp_notes has {len(serp)}, expected several live SERP reviews")

    search_p = brief_dir / "search.json"
    if search_p.exists():
        search = load(search_p)
        assets = search.get("assets") or search
        needs_gads_extensions = "google_search" in platforms or "google_pmax" in platforms
        if needs_gads_extensions:
            callouts = assets.get("callouts") or []
            sitelinks = assets.get("sitelinks") or []
            snippets = assets.get("structured_snippets") or []
            if len(callouts) < rules.get("google_callouts_min", 4):
                failures.append(
                    f"search.assets.callouts has {len(callouts)}, need ≥{rules.get('google_callouts_min', 4)} (GAds Assets & Extensions)"
                )
            if len(sitelinks) < rules.get("google_sitelinks_min", 4):
                failures.append(
                    f"search.assets.sitelinks has {len(sitelinks)}, need ≥{rules.get('google_sitelinks_min', 4)} (GAds Assets & Extensions)"
                )
            if len(snippets) < rules.get("google_structured_snippets_min", 1):
                failures.append(
                    f"search.assets.structured_snippets has {len(snippets)}, need ≥{rules.get('google_structured_snippets_min', 1)} (GAds Assets & Extensions)"
                )
        sl_lim = limits["google"]["sitelink"]
        for i, s in enumerate(assets.get("sitelinks") or []):
            if chars(s.get("link_text", "")) > sl_lim["link_text"]["max_chars"]:
                failures.append(f"search.assets.sitelinks[{i}].link_text over limit")
            d1, d2 = s.get("description1") or "", s.get("description2") or ""
            if bool(d1) != bool(d2):
                failures.append(f"search.assets.sitelinks[{i}] must have both description lines or neither")
            if chars(d1) > sl_lim["description1"]["max_chars"] or chars(d2) > sl_lim["description2"]["max_chars"]:
                failures.append(f"search.assets.sitelinks[{i}] description over limit")
            if not s.get("url"):
                failures.append(f"search.assets.sitelinks[{i}] missing url")
        co_lim = limits["google"]["callout"]["text"]["max_chars"]
        for i, c in enumerate(assets.get("callouts") or []):
            text = c if isinstance(c, str) else c.get("text", "")
            if chars(text) > co_lim:
                failures.append(f"search.assets.callouts[{i}] {chars(text)} > {co_lim}")
        vlim = limits["google"]["structured_snippet"]["value"]["max_chars"]
        for i, sn in enumerate(assets.get("structured_snippets") or []):
            if sn.get("header") not in headers:
                failures.append(f"search.assets.structured_snippets[{i}].header {sn.get('header')!r} not in enum")
            vals = sn.get("values") or []
            if len(vals) < 3:
                failures.append(f"search.assets.structured_snippets[{i}] needs ≥3 values")
            for j, v in enumerate(vals):
                if chars(v) > vlim:
                    failures.append(f"search.assets.structured_snippets[{i}].values[{j}] over limit")

        ad_groups = search.get("ad_groups")
        if not ad_groups and search.get("ad_group"):
            ad_groups = [search["ad_group"]]
        if not ad_groups and search.get("campaigns"):
            for c in search.get("campaigns") or []:
                if c.get("ad_groups"):
                    ad_groups = c.get("ad_groups")
                    break
        if "google_search" in platforms and not ad_groups:
            failures.append("search.ad_groups is empty, need at least 1 ad group for google_search")
        kw_lim = limits["google"]["keyword"]["max_chars"]
        for gi, group in enumerate(ad_groups or []):
            kws = group.get("keywords") or []
            if not group.get("name"):
                failures.append(f"search.ad_groups[{gi}] missing name")
            if not group.get("audience"):
                failures.append(f"search.ad_groups[{gi}] missing audience")
            if "google_search" in platforms or kws:
                if len(kws) < rules["search_ad_group_keywords"]:
                    failures.append(
                        f"search.ad_groups[{gi}].keywords has {len(kws)}, need {rules['search_ad_group_keywords']}"
                    )
            seen = set()
            for i, kw in enumerate(kws):
                text = kw.get("text", "")
                if chars(text) > kw_lim:
                    failures.append(f"search.ad_groups[{gi}].keywords[{i}] over {kw_lim}")
                if kw.get("match") not in positive_match:
                    failures.append(f"search.ad_groups[{gi}].keywords[{i}].match must be PHRASE or EXACT")
                key = text.strip().lower()
                if key in seen:
                    failures.append(f"search.ad_groups[{gi}].keywords duplicate {text!r}")
                seen.add(key)
            negs = group.get("negative_keywords") or []
            if kws and len(negs) < rules["ad_group_negative_keywords"]:
                failures.append(
                    f"search.ad_groups[{gi}].negative_keywords has {len(negs)}, need {rules['ad_group_negative_keywords']}"
                )
            for i, kw in enumerate(negs):
                if kw.get("match") not in match_types:
                    failures.append(f"search.ad_groups[{gi}].negative_keywords[{i}].match invalid")

        univ = (search.get("universal") or {}).get("negative_keywords") or []
        if "google_search" in platforms or "google_pmax" in platforms or univ:
            if len(univ) < rules["universal_negative_keywords"]:
                failures.append(f"search.universal.negative_keywords has {len(univ)}, need {rules['universal_negative_keywords']}")
        for i, kw in enumerate(univ):
            if kw.get("match") not in match_types:
                failures.append(f"search.universal.negative_keywords[{i}].match invalid")

        themes = search.get("search_themes") or []
        pmax_groups = search.get("pmax_asset_groups") or []
        if "google_pmax" in platforms:
            if pmax_groups:
                for i, ag in enumerate(pmax_groups):
                    t = ag.get("search_themes") or []
                    if len(t) < rules["pmax_search_themes"]:
                        failures.append(f"search.pmax_asset_groups[{i}].search_themes has {len(t)}, need {rules['pmax_search_themes']}")
            elif len(themes) < rules["pmax_search_themes"]:
                failures.append(f"search.search_themes has {len(themes)}, need {rules['pmax_search_themes']}")
            need_pmax_neg = rules.get("pmax_campaign_negative_keywords", 100)
            shared_pmax_neg = search.get("pmax_negative_keywords") or []
            if pmax_groups:
                for i, ag in enumerate(pmax_groups):
                    n = ag.get("negative_keywords") or shared_pmax_neg
                    if len(n) < need_pmax_neg:
                        failures.append(
                            f"search.pmax_asset_groups[{i}].negative_keywords has {len(n)}, need {need_pmax_neg} (PMax campaign negatives)"
                        )
            else:
                n = shared_pmax_neg or univ
                if len(n) < need_pmax_neg:
                    failures.append(
                        f"search.pmax_negative_keywords has {len(n)}, need {need_pmax_neg} (PMax campaign negatives)"
                    )
        theme_lim = limits["google"]["search_theme"]["max_chars"]
        question_start = (
            "who ", "what ", "when ", "where ", "why ", "how ", "is ", "are ",
            "do ", "does ", "did ", "can ", "could ", "should ", "will ", "would ", "which ",
        )

        def theme_is_question(raw) -> bool:
            s = text_of(raw).strip()
            if "?" in s:
                return True
            low = s.lower()
            return any(low.startswith(p) for p in question_start)

        def check_theme_list(items, path: str) -> None:
            for i, t in enumerate(items or []):
                s = text_of(t)
                if chars(s) > theme_lim:
                    failures.append(f"{path}[{i}] over {theme_lim}")
                if theme_is_question(t):
                    failures.append(f"{path}[{i}] is a question (search themes must be phrases)")

        check_theme_list(themes, "search.search_themes")
        for i, ag in enumerate(pmax_groups):
            check_theme_list(ag.get("search_themes") or [], f"search.pmax_asset_groups[{i}].search_themes")

    tgt_p = brief_dir / "targeting.json"
    if tgt_p.exists():
        tgt = load(tgt_p)
        desc = (tgt.get("client_description") or "").strip()
        table = tgt.get("client_description_table") or {}
        if not desc:
            failures.append(
                "targeting.client_description is empty — keep the cover/CX who-to-reach paragraph as the source for the Client Description table"
            )
        required_rows = (
            "age_range",
            "gender",
            "income",
            "geo_targets",
            "interests_behaviors",
            "exclusions",
            "notes",
        )
        if not isinstance(table, dict) or not table:
            failures.append(
                "targeting.client_description_table is required — Targeting/Audience parent tab is that table only"
            )
        else:
            missing = [k for k in required_rows if k not in table]
            if missing:
                failures.append(
                    "targeting.client_description_table missing rows: " + ", ".join(missing)
                )
        if desc:
            banned = (
                "search history seed",
                "browsing history seed",
                "in-market",
                "affinity",
                "detailed demographic",
                "lookalike",
                "tiktok pixel",
                "meta pixel",
                "custom segment",
                "catalog id",
            )
            low = desc.lower()
            for phrase in banned:
                if phrase in low:
                    failures.append(
                        "targeting.client_description must be plain-language who-to-reach from cover/CX/notes, "
                        f"not platform targeting ({phrase!r})"
                    )
                    break
        g = tgt.get("google") or {}
        if g_cat.get("status") == "pending":
            if g.get("status") not in ("pending", "skipped") and any(a.get("interests_behaviors") for a in platform_audiences(g)):
                warnings.append("google audience catalog pending but targeting.google interests are filled")
        else:
            allowed = {row.get("id") for row in g_cat.get("in_market", []) + g_cat.get("affinity", []) + g_cat.get("detailed_demographics", [])}
            for ai, aud in enumerate(platform_audiences(g)):
                if not aud.get("name"):
                    failures.append(f"targeting.google.audiences[{ai}] missing name")
                for row in aud.get("interests_behaviors") or []:
                    if isinstance(row, dict) and row.get("id") not in allowed:
                        failures.append(f"google audience {aud.get('name')!r} interests_behaviors id {row.get('id')!r} not in catalog")
                seeds = aud.get("search_history_seed") or []
                brows = aud.get("browsing_history_seed") or []
                if g.get("status") == "ok":
                    if len(seeds) < rules["search_history_seed_min"]:
                        failures.append(f"targeting.google audience {aud.get('name')!r} search_history_seed has {len(seeds)}, need ≥{rules['search_history_seed_min']}")
                    if len({s.strip().lower() for s in seeds}) != len(seeds):
                        failures.append(f"targeting.google audience {aud.get('name')!r} search_history_seed has duplicates")
                    if len(brows) < rules["browsing_history_seed_min"]:
                        failures.append(f"targeting.google audience {aud.get('name')!r} browsing_history_seed has {len(brows)}, need ≥{rules['browsing_history_seed_min']}")
                    if len({s.strip().lower() for s in brows}) != len(brows):
                        failures.append(f"targeting.google audience {aud.get('name')!r} browsing_history_seed has duplicates")
                    hosts = client_hosts(load(intake_p) if intake_p.exists() else {})
                    for url in brows:
                        if url_is_client(url, hosts):
                            failures.append(f"browsing history seed includes client site {url}")
        m = tgt.get("meta") or {}
        if m_cat.get("status") == "pending":
            if m.get("status") not in ("pending", "skipped") and any(a.get("interests_behaviors") for a in platform_audiences(m)):
                warnings.append("meta targeting catalog pending but targeting.meta interests are filled")
        else:
            allowed = {row.get("id") for row in m_cat.get("interests", []) + m_cat.get("behaviors", []) + m_cat.get("demographics", [])}
            for ai, aud in enumerate(platform_audiences(m)):
                if not aud.get("name"):
                    failures.append(f"targeting.meta.audiences[{ai}] missing name")
                for row in aud.get("interests_behaviors") or []:
                    if isinstance(row, dict) and row.get("id") not in allowed:
                        failures.append(f"meta audience {aud.get('name')!r} interests_behaviors id {row.get('id')!r} not in catalog")

    if intake_p.exists():
        doc_url = load(intake_p).get("campaign_brief_url") or ""
        doc_match = re.search(r"/document/d/([a-zA-Z0-9_-]+)", doc_url)
        if doc_match:
            try:
                from fill_campaign_brief_doc import load_tab_records, root_tab_order_problems

                problems = root_tab_order_problems(load_tab_records(doc_match.group(1), os.environ.get("GOG_ACCOUNT", "")))
                failures.extend(problems)
            except Exception as exc:
                warnings.append(f"could not check Launch Checklist / Live Ad Screenshots tab order: {exc}")

    budget_p = brief_dir / "budget.json"
    if budget_p.exists():
        budget = load(budget_p)
        if budget.get("status") == "ok":
            for ti, tier in enumerate(budget.get("tiers") or []):
                for li, line in enumerate(tier.get("lines") or []):
                    if line.get("cpc") and not line.get("benchmark_ref"):
                        failures.append(f"budget.tiers[{ti}].lines[{li}] missing benchmark_ref")

    qa = {"passed": not failures, "failures": failures, "warnings": warnings}
    brief_dir.mkdir(parents=True, exist_ok=True)
    (brief_dir / "qa.json").write_text(json.dumps(qa, indent=2) + "\n")
    print(json.dumps(qa, indent=2))
    return 1 if failures else 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("usage: validate_brief.py <slug>", file=sys.stderr)
        sys.exit(2)
    sys.exit(main(sys.argv[1]))
