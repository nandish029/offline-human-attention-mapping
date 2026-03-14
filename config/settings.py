import os

DB_DIR = os.path.join(os.path.expanduser("~"), ".attention_app")
DB_PATH = os.path.join(DB_DIR, "attention_data.db")
INTERVAL_SECONDS = 30 # Analyzes behavior every 30s
STATES = ["STABLE", "VOLATILE", "IDLE"]