from app.db.database import get_db
from app.core.memory import Memory

if __name__ == '__main__':
    print('Initializing main DB (aseo.db) and memory DB (aseo_memory.db)')
    db = get_db()
    # Trigger approvals table creation
    cur = db.execute("SELECT name FROM sqlite_master WHERE type='table'")
    print('Main DB tables:', [r[0] for r in cur.fetchall()])

    mem = Memory(db_path='aseo_memory.db')
    print('Memory DB initialized at aseo_memory.db')
