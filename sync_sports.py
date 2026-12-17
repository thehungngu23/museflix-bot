import os
from datetime import datetime, timezone
from curl_cffi import requests
from supabase import create_client

supabase = create_client(
    os.environ["SUPABASE_URL"],
    os.environ["SUPABASE_SERVICE_ROLE_KEY"]
)

BASE = "https://www." + "fotmob" + ".com/api"

def fetch_json(url):
    headers = {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Referer": "https://www." + "fotmob" + ".com/"
    }
    res = requests.get(url, headers=headers, impersonate="chrome", timeout=20)
    print(f"Fetch {url} -> Status: {res.status_code}")
    return res.json() if res.status_code == 200 else {}

def run():
    today = datetime.now(timezone.utc).strftime("%Y%m%d")
    data = fetch_json(f"{BASE}/matches?date={today}")
    leagues = data.get("leagues", [])
    print(f"Tìm thấy {len(leagues)} giải đấu hôm nay.")

    rows = []
    for lg in leagues:
        league_name = lg.get("name", "Unknown")
        for m in lg.get("matches", []):
            if len(rows) >= 15:  # Lấy trước 15 trận đầu để test cực nhanh
                break
            mid = m["id"]
            # Hút trọn bộ Đội hình + Kèo + Thông số của trận đấu
            details = fetch_json(f"{BASE}/matchDetails?matchId={mid}")
            content = details.get("content", {})

            rows.append({
                "match_id": mid,
                "league_name": league_name,
                "home_team": m.get("home", {}).get("name", ""),
                "away_team": m.get("away", {}).get("name", ""),
                "match_time": m.get("status", {}).get("utcTime", datetime.now(timezone.utc).isoformat()),
                "status": m.get("status", {}).get("reason", {}).get("short", "scheduled"),
                "score": m.get("status", {}).get("scoreStr", "0 - 0"),
                "lineups": content.get("lineup", {}),
                "odds": content.get("odds", {}),
                "updated_at": datetime.now(timezone.utc).isoformat()
            })

    if rows:
        supabase.table("football_matches").upsert(rows).execute()
        print(f"THÀNH CÔNG! Đã đẩy {len(rows)} trận từ FotMob lên Supabase.")
    else:
        print("Không lấy được trận nào, kiểm tra lại response.")

if __name__ == "__main__":
    run()

if __name__ == "__main__":
    run()
