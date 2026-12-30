import os, sqlite3

def connect():
    db = sqlite3.connect(os.getenv("DB_PATH", "civic.db"))
    db.row_factory = sqlite3.Row
    db.executescript("""
    CREATE TABLE IF NOT EXISTS complaints(
      id INTEGER PRIMARY KEY, district TEXT, place TEXT, text TEXT, department TEXT,
      status TEXT DEFAULT 'open', duplicate_of INTEGER, created TEXT DEFAULT CURRENT_TIMESTAMP);
    CREATE TABLE IF NOT EXISTS updates(
      complaint_id INTEGER, status TEXT, note TEXT, created TEXT DEFAULT CURRENT_TIMESTAMP);
    """)
    return db
