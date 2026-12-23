"""Pulls daily campaign numbers from Meta and writes site/data.json. Read-only."""
import json, os, urllib.parse, urllib.request
from datetime import datetime, timedelta, timezone

API = "https://graph.facebook.com/v26.0"
ACCOUNT = os.environ.get("META_AD_ACCOUNT_ID", "1632176251778406")
# Version 1: the host lead form campaigns, matched on campaign name.
CAMPAIGN = os.environ.get("CAMPAIGN_FILTER", "LPN | Hiring | Leads")
FIELDS = "spend,impressions,reach,inline_link_clicks,actions"


def leads(actions):
    by_type = {a["action_type"]: int(float(a["value"])) for a in actions or []}
    for key in ("onsite_conversion.lead_grouped", "lead"):
        if key in by_type:
            return by_type[key]
    return 0


def tidy(r):
    out = {"spend": round(float(r.get("spend", 0)), 2), "impressions": int(r.get("impressions", 0)),
           "reach": int(r.get("reach", 0)), "clicks": int(r.get("inline_link_clicks", 0)),
           "leads": leads(r.get("actions"))}
    if "ad_name" in r:
        out["name"] = r["ad_name"]
    return out


def insights(token, level, **extra):
    params = {"level": level, "limit": 500, "fields": FIELDS + (",ad_name,ad_id" if level == "ad" else ""),
              "filtering": json.dumps([{"field": "campaign.name", "operator": "CONTAIN", "value": CAMPAIGN}]), **extra}
    url, rows = f"{API}/act_{ACCOUNT}/insights?{urllib.parse.urlencode(params)}", []
    while url:
        req = urllib.request.Request(url, headers={"Authorization": f"Bearer {token}"})
        with urllib.request.urlopen(req, timeout=60) as resp:
            page = json.load(resp)
        rows += page["data"]
        url = page.get("paging", {}).get("next")
    return rows


def build(token, today):
    """Reach is asked for once per period: adding up days would count people twice."""
    periods = {"all": {"date_preset": "maximum"}}
    for n in (7, 30):
        since = (today - timedelta(days=n - 1)).isoformat()
        periods[str(n)] = {"time_range": json.dumps({"since": since, "until": today.isoformat()})}
    ranges = {}
    for key, when in periods.items():
        total = insights(token, "account", **when)
        ranges[key] = {"total": tidy(total[0] if total else {}),
                       "ads": [tidy(r) for r in insights(token, "ad", **when)]}
    daily = [{"date": r["date_start"], **tidy(r)}
             for r in insights(token, "account", date_preset="maximum", time_increment=1)]
    return {"ranges": ranges, "daily": daily}


if __name__ == "__main__":
    now = datetime.now(timezone(timedelta(hours=5, minutes=30)))
    out = {"updated": now.isoformat(timespec="minutes"), "today": now.date().isoformat(),
           **build(os.environ["META_ACCESS_TOKEN"], now.date())}
    with open("site/data.json", "w") as f:
        json.dump(out, f)
    print("leads, all time:", out["ranges"]["all"]["total"]["leads"])
