import os
from datetime import datetime, timezone
from ScraperFC.sofascore import Sofascore
from supabase import create_client

supabase = create_client(
    os.environ["SUPABASE_URL"],
    os.environ["SUPABASE_SERVICE_ROLE_KEY"]
)

def run():
    ss = Sofascore()
    # Lấy lịch thi đấu Ngoại Hạng Anh mùa hiện tại (hoặc đổi sang 'Champions League', 'La Liga', 'V-League')
    matches_df = ss.scrape_matches(year="26/27", league="EPL")
    print(f"ScraperFC tìm thấy {len(matches_df)} trận!")

    rows = []
    # Lấy 15 trận gần nhất để đẩy thử lên Supabase
    for _, m in matches_df.tail(15).iterrows():
        mid = int(m["id"])
        try:
            lineups = ss.scrape_team_match_stats(mid).to_dict()
        except Exception:
            lineups = {}

        rows.append({
            "match_id": mid,
            "league_name": "Premier League",
            "home_team": str(m.get("homeTeam", "")),
            "away_team": str(m.get("awayTeam", "")),
            "match_time": datetime.now(timezone.utc).isoformat(),
            "status": str(m.get("status", "scheduled")),
            "score": f"{m.get('homeScore', 0)} - {m.get('awayScore', 0)}",
            "lineups": lineups,
            "odds": {},
            "updated_at": datetime.now(timezone.utc).isoformat()
        })

    if rows:
        supabase.table("football_matches").upsert(rows).execute()
        print(f"THÀNH CÔNG! Đã đẩy {len(rows)} trận lên Supabase.")

if __name__ == "__main__":
    run()
