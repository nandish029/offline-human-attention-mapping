from database.queries import execute_write

def generate_session_report(session, markov_model):
    total = len(session.state_history)
    if total == 0: return None
    
    st_count = session.state_history.count("STABLE")
    vol_count = session.state_history.count("VOLATILE")
    id_count = session.state_history.count("IDLE")
    
    pct_focus = (st_count / total) * 100
    pct_vol = (vol_count / total) * 100
    pct_idle = (id_count / total) * 100
    
    persistence = markov_model.get_probability("STABLE", "STABLE") * 100
    recovery = markov_model.get_probability("VOLATILE", "STABLE") * 100
    
    # Quality Score: Heavy weight on stable time and persistence
    quality = (pct_focus * 0.4) + (persistence * 0.4) + (recovery * 0.2)
    
    execute_write(
        "INSERT INTO sessions (user_id, mode, start_time, end_time, focus_pct, volatile_pct, idle_pct) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (session.user_id, session.mode, session.start_time, session.start_time + session.duration_target, pct_focus, pct_vol, pct_idle)
    )
    
    return {
        "focus": pct_focus, "volatile": pct_vol, "idle": pct_idle,
        "persistence": persistence, "recovery": recovery, "quality": quality
    }