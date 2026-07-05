from fastapi import FastAPI
from app.api.v1 import projects
from app.logger import logger
from app import telemetry
from app.api.v1 import agents

app = FastAPI(title="ASEO-Pro")
app.include_router(projects.router, prefix="/api/v1/projects")
app.include_router(agents.router, prefix="/api/v1/agents")

@app.on_event("startup")
async def startup():
    logger.info("ASEO-Pro starting up")

@app.get("/")
async def root():
    return {"message": "ASEO-Pro running"}
