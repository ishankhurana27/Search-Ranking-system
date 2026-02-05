from fastapi import APIRouter
import sqlite3

router = APIRouter()

DB_PATH = "data/raw/clicks.db"

@router.post("/feedback/click")
def log_click(data: dict):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute(
        """
        INSERT INTO clicks (user_id, query, item_id, position, clicked)
        VALUES (?, ?, ?, ?, 1)
        """,
        (
            data["user_id"],
            data["query"],
            data["item_id"],
            data["position"]
        )
    )

    conn.commit()
    conn.close()

    return {"status": "ok"}
