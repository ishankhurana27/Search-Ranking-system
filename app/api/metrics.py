from fastapi import APIRouter
import sqlite3
from collections import Counter
from datetime import datetime, timedelta

router = APIRouter()

DB_PATH = "data/raw/clicks.db"

@router.get("/top_queries")
def top_queries(window: str = "5m"):
    """
    Returns top queries in the last <window> minutes.
    Example: window=5m
    """

    # Parse window (only minutes needed for assignment)
    minutes = int(window.replace("m", ""))
    cutoff_time = datetime.utcnow() - timedelta(minutes=minutes)

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute(
        """
        SELECT query FROM clicks
        WHERE timestamp >= ?
        """,
        (cutoff_time.isoformat(),)
    )

    queries = [row[0] for row in cur.fetchall()]
    conn.close()

    counts = Counter(queries)

    return {
        "window": window,
        "top_queries": counts.most_common(10)
    }
