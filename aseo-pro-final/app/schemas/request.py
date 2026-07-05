from pydantic import BaseModel

class ProjectCreate(BaseModel):
    description: str
