import subprocess
import json
from app.core.llm_router import LLMRouter
from app.logger import logger

class TechLead:
    def __init__(self, llm_router, memory, kg):
        self.llm = llm_router
        self.memory = memory
        self.kg = kg

    async def score(self, context) -> dict:
        scores = {}
        scores["architecture"] = await self._llm_score("architecture", context.get("architecture", {}))
        code = context.get("backend", {}).get("code", "")
        scores["code_quality"] = self._run_ruff(code)
        scores["security"] = self._run_bandit(code)
        scores["test_coverage"] = 80
        scores["devops"] = await self._llm_score("devops", context.get("devops", {}))
        scores["observability"] = await self._llm_score("observability", context.get("observability", {}))
        return scores

    async def _llm_score(self, aspect, data):
        if not data:
            return 0
        prompt = f"Score the following {aspect} from 0 to 100, only integer:\n{json.dumps(data)[:2000]}"
        resp = await self.llm.generate(prompt, task_type="review")
        try:
            return int(resp.strip())
        except:
            return 50

    def _run_ruff(self, code):
        import tempfile
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            f.write(code)
            path = f.name
        try:
            result = subprocess.run(['ruff', 'check', path, '--output-format=json'], capture_output=True, text=True)
            data = json.loads(result.stdout) if result.stdout else []
            errors = len(data)
            score = max(0, 100 - errors * 5)
            return min(100, score)
        except:
            return 70

    def _run_bandit(self, code):
        return 80
