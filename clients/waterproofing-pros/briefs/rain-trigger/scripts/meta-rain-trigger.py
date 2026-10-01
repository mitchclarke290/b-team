#!/usr/bin/env python3
"""Meta rain trigger for The Waterproofing Pros.

Pauses every other campaign in the ad account when towns within 30 miles of
5007 Industrial Road, Wall NJ have a >40% chance of rain in the next 24 hours.
Sets the rain campaign daily budget to the sum of the ACTIVE daily budgets it
pauses, and limits geotargeting to 5-mile circles on the wet towns. When the
forecast drops, pauses the rain campaign, restores its standby budget, and
re-enables only the campaigns this script paused.

This does not call the API unless RAIN_APPLY=1. A normal run prints the plan.

Required env:
  META_ACCESS_TOKEN   system user token with ads_management on the ad account
  RAIN_APPLY=1        actually pause, enable, and edit budgets/geo

Optional env:
  META_AD_ACCOUNT_ID  default act_660415213082390
  META_RAIN_CAMPAIGN_NAME  default "Rain | Website Leads"
  META_GRAPH_VERSION  default v23.0
"""

from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOWNS_PATH = ROOT / "towns.json"
STATE_PATH = Path(__file__).resolve().parent / "meta-rain-state.json"
RAIN_NAME = os.environ.get("META_RAIN_CAMPAIGN_NAME", "Rain | Website Leads")
AD_ACCOUNT = os.environ.get("META_AD_ACCOUNT_ID", "act_660415213082390")
GRAPH = os.environ.get("META_GRAPH_VERSION", "v23.0")
STANDBY_CENTS = 100
USER_AGENT = "waterproofing-pros-rain-trigger (mitchell@adaptingsocial.com)"


def log(message: str) -> None:
    print(message, flush=True)


def load_towns() -> dict:
    with TOWNS_PATH.open() as handle:
        return json.load(handle)


def bucket_key(lat: float, lon: float) -> tuple[float, float]:
    return (round(lat * 5) / 5, round(lon * 5) / 5)


def parse_valid_time(valid_time: str) -> tuple[datetime, datetime]:
    start_raw, duration = valid_time.split("/")
    start = datetime.fromisoformat(start_raw)
    hours = 0.0
    rest = duration[1:] if duration.startswith("P") else duration
    if rest.startswith("T"):
        rest = rest[1:]
        num = ""
        for char in rest:
            if char.isdigit():
                num += char
                continue
            if char == "H":
                hours += int(num or "0")
            elif char == "M":
                hours += int(num or "0") / 60
            num = ""
    elif rest.endswith("D"):
        hours += int(rest[:-1] or "0") * 24
    return start, start + timedelta(hours=hours)


def fetch_json(url: str, token: str | None = None, method: str = "GET", payload: dict | None = None) -> dict:
    headers = {"User-Agent": USER_AGENT, "Accept": "application/geo+json"}
    data = None
    if token:
        headers["Authorization"] = f"Bearer {token}"
    if payload is not None:
        data = urllib.parse.urlencode(payload).encode()
        headers["Content-Type"] = "application/x-www-form-urlencoded"
    request = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(request, timeout=45) as response:
            return json.loads(response.read().decode())
    except urllib.error.HTTPError as error:
        body = error.read().decode(errors="replace")
        raise RuntimeError(f"HTTP {error.code} {url} {body[:500]}") from error


def period_is_wet(values: list, hours: int, threshold: float) -> bool:
    now = datetime.now(timezone.utc)
    end = now + timedelta(hours=hours)
    for item in values or []:
        value = item.get("value")
        if value is None or value <= threshold:
            continue
        start, stop = parse_valid_time(item["validTime"])
        if start.tzinfo is None:
            start = start.replace(tzinfo=timezone.utc)
            stop = stop.replace(tzinfo=timezone.utc)
        if start < end and stop > now:
            return True
    return False


def wet_towns(spec: dict) -> list[dict]:
    hours = int(spec["forecast_hours"])
    threshold = float(spec["pop_threshold_pct"])
    groups: dict[tuple[float, float], list[dict]] = {}
    for town in spec["towns"]:
        groups.setdefault(bucket_key(town["lat"], town["lon"]), []).append(town)
    wet: list[dict] = []
    for towns in groups.values():
        lat = sum(town["lat"] for town in towns) / len(towns)
        lon = sum(town["lon"] for town in towns) / len(towns)
        points = fetch_json(f"https://api.weather.gov/points/{lat:.4f},{lon:.4f}")
        grid_url = points["properties"]["forecastGridData"]
        grid = fetch_json(grid_url)
        values = grid["properties"]["probabilityOfPrecipitation"]["values"]
        if period_is_wet(values, hours, threshold):
            wet.extend(towns)
    return wet


def graph(path: str, token: str, method: str = "GET", payload: dict | None = None) -> dict:
    return fetch_json(f"https://graph.facebook.com/{GRAPH}/{path}", token, method, payload)


def list_campaigns(token: str) -> list[dict]:
    fields = "id,name,status,effective_status,daily_budget,lifetime_budget"
    url = f"https://graph.facebook.com/{GRAPH}/{AD_ACCOUNT}/campaigns?fields={fields}&limit=200"
    rows: list[dict] = []
    while url:
        page = fetch_json(url, token)
        rows.extend(page.get("data", []))
        url = page.get("paging", {}).get("next")
    return [row for row in rows if row.get("effective_status") != "DELETED" and row.get("status") != "DELETED"]


def list_adsets(token: str, campaign_id: str) -> list[dict]:
    fields = "id,name,status,daily_budget,lifetime_budget,targeting"
    url = f"https://graph.facebook.com/{GRAPH}/{campaign_id}/adsets?fields={fields}&limit=50"
    page = fetch_json(url, token)
    return page.get("data", [])


def daily_cents(campaign: dict, token: str) -> int:
    if campaign.get("daily_budget"):
        return int(campaign["daily_budget"])
    if campaign.get("lifetime_budget"):
        log(f"Skip lifetime budget in the daily sum: {campaign['name']} ({campaign['id']})")
        return 0
    total = 0
    for adset in list_adsets(token, campaign["id"]):
        if adset.get("status") == "ACTIVE" and adset.get("daily_budget"):
            total += int(adset["daily_budget"])
    return total


def custom_locations(towns: list[dict], radius: float) -> list[dict]:
    return [
        {
            "latitude": town["lat"],
            "longitude": town["lon"],
            "radius": radius,
            "distance_unit": "mile",
        }
        for town in towns
    ]


def rain_targeting(original: dict, towns: list[dict], radius: float) -> dict:
    targeting = dict(original or {})
    targeting.pop("geo_locations", None)
    targeting["geo_locations"] = {
        "custom_locations": custom_locations(towns, radius),
        "location_types": ["home"],
    }
    targeting["targeting_automation"] = {"advantage_audience": 0}
    return targeting


def load_state() -> dict:
    if not STATE_PATH.exists():
        return {}
    with STATE_PATH.open() as handle:
        return json.load(handle)


def save_state(state: dict) -> None:
    STATE_PATH.write_text(json.dumps(state, indent=2) + "\n")


def apply_or_log(apply: bool, description: str, fn) -> None:
    log(("APPLY " if apply else "PLAN  ") + description)
    if apply:
        fn()


def main() -> int:
    spec = load_towns()
    token = os.environ.get("META_ACCESS_TOKEN", "").strip()
    apply = os.environ.get("RAIN_APPLY", "").strip() == "1"
    if not token:
        log("META_ACCESS_TOKEN is not set. No account changes were made.")
        log("Town file: %s (%d municipalities)." % (TOWNS_PATH, len(spec["towns"])))
        return 2
    if not AD_ACCOUNT.startswith("act_"):
        log("META_AD_ACCOUNT_ID must look like act_660415213082390.")
        return 2

    try:
        wet = wet_towns(spec)
    except Exception as error:
        log(f"Weather check failed. No account changes were made. {error}")
        return 1

    campaigns = list_campaigns(token)
    rain = [row for row in campaigns if row.get("name") == RAIN_NAME]
    if len(rain) != 1:
        log(f"Expected one campaign named {RAIN_NAME!r}, found {len(rain)}. No changes.")
        return 2
    rain_campaign = rain[0]
    state = load_state()
    mode = state.get("mode")
    radius = float(spec.get("town_radius_miles", 5))
    log(f"Wet towns: {len(wet)} of {len(spec['towns'])}. State: {mode or 'idle'}. Apply: {apply}.")

    if wet:
        adsets = list_adsets(token, rain_campaign["id"])
        if not adsets:
            log("Rain campaign has no ad set. No changes.")
            return 2
        if mode not in ("rain", "starting"):
            active_others = [
                row for row in campaigns
                if row["id"] != rain_campaign["id"] and row.get("status") == "ACTIVE"
            ]
            total = daily_cents(rain_campaign, token) if rain_campaign.get("status") == "ACTIVE" else 0
            for row in active_others:
                total += daily_cents(row, token)
            if total <= 0:
                log("Active daily budget sum is $0. No changes.")
                return 2
            original = {adset["id"]: adset.get("targeting") or {} for adset in adsets}
            state = {
                "mode": "starting",
                "paused_campaign_ids": [row["id"] for row in active_others],
                "adset_targeting": original,
                "rain_daily_budget_cents": int(rain_campaign.get("daily_budget") or STANDBY_CENTS),
                "assigned_daily_budget_cents": total,
            }
            if apply:
                save_state(state)
            apply_or_log(
                apply,
                f"set {RAIN_NAME} daily budget to ${total / 100:.2f}",
                lambda: graph(rain_campaign["id"], token, "POST", {"daily_budget": str(total)}),
            )
        saved_targeting = state.get("adset_targeting") or {
            adset["id"]: adset.get("targeting") or {} for adset in adsets
        }
        for adset in adsets:
            original = saved_targeting.get(adset["id"]) or adset.get("targeting") or {}
            body = {"targeting": json.dumps(rain_targeting(original, wet, radius))}
            apply_or_log(
                apply,
                f"geo {adset['name']} -> {len(wet)} town circles",
                lambda adset_id=adset["id"], body=body: graph(adset_id, token, "POST", body),
            )
        if mode != "rain":
            by_id = {row["id"]: row for row in campaigns}
            for campaign_id in state.get("paused_campaign_ids") or []:
                name = by_id.get(campaign_id, {}).get("name", campaign_id)
                apply_or_log(
                    apply,
                    f"pause {name} ({campaign_id})",
                    lambda campaign_id=campaign_id: graph(campaign_id, token, "POST", {"status": "PAUSED"}),
                )
        if rain_campaign.get("status") != "ACTIVE":
            apply_or_log(
                apply,
                f"enable {RAIN_NAME}",
                lambda: graph(rain_campaign["id"], token, "POST", {"status": "ACTIVE"}),
            )
        state["mode"] = "rain"
        state["adset_targeting"] = saved_targeting
        if apply:
            save_state(state)
        return 0

    if mode not in ("rain", "starting") and rain_campaign.get("status") != "ACTIVE":
        log("Forecast is under the threshold and rain mode is off. No changes.")
        return 0

    paused_ids = state.get("paused_campaign_ids") or []
    saved_targeting = state.get("adset_targeting") or {}
    standby = int(state.get("rain_daily_budget_cents") or STANDBY_CENTS)
    apply_or_log(
        apply,
        f"pause {RAIN_NAME} and set daily budget to ${standby / 100:.2f}",
        lambda: graph(
            rain_campaign["id"],
            token,
            "POST",
            {"status": "PAUSED", "daily_budget": str(standby)},
        ),
    )
    adsets = list_adsets(token, rain_campaign["id"])
    for adset in adsets:
        if adset["id"] not in saved_targeting:
            continue
        body = {"targeting": json.dumps(saved_targeting[adset["id"]])}
        apply_or_log(
            apply,
            f"restore geo on {adset['name']}",
            lambda adset_id=adset["id"], body=body: graph(adset_id, token, "POST", body),
        )
    by_id = {row["id"]: row for row in campaigns}
    for campaign_id in paused_ids:
        name = by_id.get(campaign_id, {}).get("name", campaign_id)
        apply_or_log(
            apply,
            f"enable {name}",
            lambda campaign_id=campaign_id: graph(campaign_id, token, "POST", {"status": "ACTIVE"}),
        )
    if apply and STATE_PATH.exists():
        STATE_PATH.unlink()
    log("Rain mode cleared.")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as error:
        log(f"Stopped before further changes. {error}")
        sys.exit(1)
