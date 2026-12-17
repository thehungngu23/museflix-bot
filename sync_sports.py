import os
from datetime import datetime, timezone
from curl_cffi import requests
from supabase import create_client

supabase = create_client(
    os.environ["SUPABASE_URL"],
    os.environ["SUPABASE_SERVICE_ROLE_KEY"]
)

BASE = "https://api." + "sofascore" + ".com/api/v1"

def fetch_json(url):
    res = requests.get(url, impersonate="chrome", timeout=15)
    return res.json() if res.status_code == 200 else {}

def run():
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    data = fetch_json(f"{BASE}/sport/football/scheduled-events/{today}")
    events = data.get("events", [])[:15]

    rows = []
    for ev in events:
        mid = ev["id"]
        lineups = fetch_json(f"{BASE}/event/{mid}/lineups")
        odds = fetch_json(f"{BASE}/event/{mid}/odds/1/all")

        rows.append({
            "match_id": mid,
            "league_name": ev["tournament"]["name"],
            "home_team": ev["homeTeam"]["name"],
            "away_team": ev["awayTeam"]["name"],
            "match_time": datetime.fromtimestamp(ev["startTimestamp"], tz=timezone.utc).isoformat(),
            "status": ev["status"]["type"],
            "score": f"{ev.get('homeScore', {}).get('current', 0)} - {ev.get('awayScore', {}).get('current', 0)}",
            "lineups": lineups,
            "odds": odds,
            "updated_at": datetime.now(timezone.utc).isoformat()
        })

    if rows:
        supabase.table("football_matches").upsert(rows).execute()
        print(f"Xong! Đã đẩy {len(rows)} trận lên Supabase.")

if __name__ == "__main__":
    run()
