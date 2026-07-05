import json
from app.core.agent import BaseAgent

class BackendTeam(BaseAgent):
    async def act(self, context):
        # Minimal stub: generate a simple FastAPI app
        code = '''from fastapi import FastAPI

app = FastAPI()

@app.get("/health")
async def health():
    return {"status": "ok"}
'''
        context["backend"] = {"code": code, "dockerfile": ""}
        return context["backend"]

    async def fix(self, context, feedback):
        # naive fix: append a comment
        backend = context.get("backend", {})
        backend_code = backend.get("code", "") + "\n# fix applied: " + feedback
        context["backend"]["code"] = backend_code
        return context
