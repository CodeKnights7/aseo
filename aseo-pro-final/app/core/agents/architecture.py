import json
from app.core.agent import BaseAgent

class ArchitectureAgent(BaseAgent):
    async def act(self, context):
        reqs = context.get("requirements", {})
        prompt = f"""
        You are a System Architect. Based on these requirements, design:
        - Microservices breakdown with boundaries
        - Database schema (ERD) using SQLAlchemy models
        - OpenAPI specification (YAML/JSON)
        - Event-driven architecture (Kafka topics)
        - Caching strategy (Redis)
        - Overall system diagram (Mermaid)

        Requirements: {reqs}

        Output as JSON with keys: "microservices", "erd", "openapi", "events", "caching", "mermaid".
        """
        response = await self.llm.generate(prompt, task_type="architecture")
        try:
            arch = json.loads(response)
        except:
            arch = {"raw": response}
        context["architecture"] = arch
        return context

    async def validate(self, context):
        arch = context.get('architecture', {})
        # basic validation rules
        required = ["microservices", "erd", "openapi"]
        missing = [k for k in required if k not in arch]
        if missing:
            return False, f"Missing keys: {missing}"
        return True, "OK"
