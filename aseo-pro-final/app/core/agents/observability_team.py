import json
from app.core.agent import BaseAgent

class ObservabilityTeam(BaseAgent):
    async def act(self, context):
        arch = context.get("architecture", {})
        devops = context.get("devops", {})
        prompt = f"""
        You are an Observability Engineer. Generate:
        - Prometheus metrics and alert rules
        - Grafana dashboard JSON
        - OpenTelemetry instrumentation
        - SLIs and SLOs based on the architecture

        Architecture: {arch}
        DevOps: {devops}

        Output as JSON with keys: "prometheus", "grafana", "opentelemetry", "slis_slos".
        """
        response = await self.llm.generate(prompt, task_type="architecture")
        try:
            obs = json.loads(response)
        except:
            obs = {"raw": response}
        context["observability"] = obs
        return context
