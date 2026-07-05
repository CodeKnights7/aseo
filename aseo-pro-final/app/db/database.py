import sqlite3
from app.config import settings

_db = None

def get_db():
    global _db
    if not _db:
        _db = sqlite3.connect('aseo.db', check_same_thread=False)
        # ensure approvals table exists
        _db.execute("""
            CREATE TABLE IF NOT EXISTS approvals (
                project_id TEXT PRIMARY KEY,
                approved INTEGER DEFAULT 0,
                approver TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        _db.commit()
    return _db

def set_approval(project_id: str, approver: str = "human"):
    db = get_db()
    db.execute("INSERT OR REPLACE INTO approvals (project_id, approved, approver) VALUES (?, ?, ?)", (project_id, 1, approver))
    db.commit()

def is_approved(project_id: str) -> bool:
    db = get_db()
    cur = db.execute("SELECT approved FROM approvals WHERE project_id = ?", (project_id,))
    row = cur.fetchone()
    return bool(row and row[0] == 1)
