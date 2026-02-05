import sqlite3
import os

os.makedirs("data/raw", exist_ok=True)

conn = sqlite3.connect("data/raw/clicks.db")
cur = conn.cursor()

cur.execute("""
CREATE TABLE IF NOT EXISTS clicks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id TEXT,
    query TEXT,
    item_id INTEGER,
    position INTEGER,
    clicked INTEGER,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
)
""")

conn.commit()
conn.close()

print("✅ clicks.db initialized")
