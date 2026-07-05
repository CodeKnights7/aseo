import json
from app.core.agent import BaseAgent

class PlatformTeam(BaseAgent):
    async def act(self, context):
        arch = context.get("architecture", {})
        prompt = f"""
        You are a Platform Engineer. Generate:
        - Kubernetes Deployment, Service, Ingress YAML
        - Terraform for cloud infrastructure (AWS/Azure/GCP)
        - Helm chart structure

        Architecture: {arch}

        Output as JSON with keys: "k8s", "terraform", "helm".
        """
        response = await self.llm.generate(prompt, task_type="architecture")
        try:
            plat = json.loads(response)
        except:
            plat = {"raw": response}
        context["platform"] = plat
        return context
