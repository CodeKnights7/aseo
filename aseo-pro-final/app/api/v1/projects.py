from fastapi import APIRouter, Depends, BackgroundTasks
from app.schemas.request import ProjectCreate
from app.schemas.response import ProjectResponse, ProjectStatus
from app.dependencies import get_ceo
from app.core.agents.ceo import CEOAgent
import uuid
from app.tasks import run_ceo
from app.config import settings
from app.metrics import PROJECTS_CREATED

router = APIRouter()

@router.post("/", response_model=ProjectResponse)
async def create_project(
    payload: ProjectCreate,
    background_tasks: BackgroundTasks,
    ceo: CEOAgent = Depends(get_ceo),
):
    project_id = f"proj_{uuid.uuid4().hex[:8]}"
    # If Celery is available, dispatch durable task, else run in background
    try:
        PROJECTS_CREATED.inc()
        if settings and hasattr(settings, 'DOCKER_HOST'):
            run_ceo.delay(project_id, payload.description)
        else:
            background_tasks.add_task(ceo.run_project, project_id, payload.description)
    except Exception:
        background_tasks.add_task(ceo.run_project, project_id, payload.description)
    return ProjectResponse(project_id=project_id, status="started")

@router.get("/{project_id}/status", response_model=ProjectStatus)
async def get_project_status(project_id: str):
    # simplified: return running
    return ProjectStatus(project_id=project_id, status="running", scores={})
