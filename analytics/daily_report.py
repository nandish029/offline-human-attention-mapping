from database.queries import execute_read
from utils.time_utils import current_timestamp
from datetime import datetime, timedelta

def get_daily_stats(user_id):
    today_start = current_timestamp() - (current_timestamp() % 86400)
    rows = execute_read("SELECT focus_pct FROM sessions WHERE user_id=? AND start_time >= ?", (user_id, today_start))
    
    if not rows:
        return {"count": 0, "avg_focus": 0}
        
    avg_focus = sum(r["focus_pct"] for r in rows) / len(rows)
    return {"count": len(rows), "avg_focus": avg_focus}

def get_current_streak(user_id):
    """Calculates how many consecutive days the user has completed a session."""
    rows = execute_read("SELECT start_time FROM sessions WHERE user_id=?", (user_id,))
    if not rows:
        return 0
        
    # Convert timestamps to a list of unique dates
    active_dates = set()
    for r in rows:
        dt = datetime.fromtimestamp(r["start_time"]).date()
        active_dates.add(dt)
        
    today = datetime.now().date()
    yesterday = today - timedelta(days=1)
    
    # If they missed today AND yesterday, the streak is broken (0)
    if today not in active_dates and yesterday not in active_dates:
        return 0
        
    streak = 0
    # Start counting backwards from today (or yesterday if they haven't started today yet)
    check_date = today if today in active_dates else yesterday
    
    while check_date in active_dates:
        streak += 1
        check_date -= timedelta(days=1)
        
    return streak