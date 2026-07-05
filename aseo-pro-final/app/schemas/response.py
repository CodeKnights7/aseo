from pydantic import BaseModel
from typing import Optional, Dict

class ProjectResponse(BaseModel):
    project_id: str
    status: str

class ProjectStatus(BaseModel):
    project_id: str
    status: str
    scores: Optional[Dict[str, int]] = None
