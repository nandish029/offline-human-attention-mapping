import sqlite3
from database.schema import SCHEMA

DB_PATH = "attention.db"

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Creates the database and tables if they don't exist."""
    conn = get_connection()
    cursor = conn.cursor()
    # Runs the raw SQL string from schema.py
    cursor.executescript(SCHEMA)
    conn.commit()
    conn.close()