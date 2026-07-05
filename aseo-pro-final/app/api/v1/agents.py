from fastapi import APIRouter
from app.core.memory import Memory
from app.db.database import get_db, set_approval, is_approved
from typing import Dict

router = APIRouter()
memory = Memory(db_path="aseo_memory.db")

@router.get('/metrics')
async def metrics() -> Dict:
    # basic metrics for dashboard
    cursor = memory.conn.execute("SELECT COUNT(*) FROM projects")
    total = cursor.fetchone()[0] if cursor else 0
    return {"total_projects": total}

@router.post('/{project_id}/approve')
async def approve(project_id: str):
    set_approval(project_id)
    return {"project_id": project_id, "approved": True}

@router.get('/{project_id}/approval')
async def approval_status(project_id: str):
    return {"project_id": project_id, "approved": is_approved(project_id)}
