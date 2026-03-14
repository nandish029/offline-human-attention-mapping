# No imports needed! Just the raw SQL schema.
SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE,
    password_hash TEXT
);

CREATE TABLE IF NOT EXISTS sessions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    mode TEXT,
    start_time INTEGER,
    end_time INTEGER,
    focus_pct REAL,
    volatile_pct REAL,
    idle_pct REAL,
    mouse_actions INTEGER,
    keyboard_actions INTEGER,
    window_switches INTEGER,
    state_history_json TEXT,
    app_usage_json TEXT,
    FOREIGN KEY(user_id) REFERENCES users(id)
);
"""