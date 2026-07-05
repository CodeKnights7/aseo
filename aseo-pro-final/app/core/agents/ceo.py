import asyncio
from app.core.agents.product import ProductManager
from app.core.agents.architecture import ArchitectureAgent
from app.core.agents.eng_manager import EngineeringManager
from app.core.agents.backend_team import BackendTeam
from app.core.agents.frontend_team import FrontendTeam
from app.core.agents.data_team import DataTeam
from app.core.agents.platform_team import PlatformTeam
from app.core.agents.qa_team import QATeam
from app.core.agents.security_team import SecurityTeam
from app.core.agents.devops_team import DevOpsTeam
from app.core.agents.observability_team import ObservabilityTeam
from app.core.tech_lead import TechLead
from app.core.executor import CodeExecutor
from app.core.github_client import GitHubClient
from app.logger import logger

class CEOAgent:
    def __init__(self, llm_router, memory, kg):
        self.llm = llm_router
        self.memory = memory
        self.kg = kg
        self.product = ProductManager(llm_router, memory, kg)
        self.architecture = ArchitectureAgent(llm_router, memory, kg)
        self.eng_manager = EngineeringManager(llm_router, memory, kg)
        self.backend = BackendTeam(llm_router, memory, kg)
        self.frontend = FrontendTeam(llm_router, memory, kg)
        self.data = DataTeam(llm_router, memory, kg)
        self.platform = PlatformTeam(llm_router, memory, kg)
        self.qa = QATeam(llm_router, memory, kg)
        self.security = SecurityTeam(llm_router, memory, kg)
        self.devops = DevOpsTeam(llm_router, memory, kg)
        self.observability = ObservabilityTeam(llm_router, memory, kg)
        self.tech_lead = TechLead(llm_router, memory, kg)
        self.executor = CodeExecutor()
        self.github = GitHubClient()

    async def run_project(self, project_id: str, description: str):
        logger.info(f"CEO starting project {project_id}")
        context = {"project_id": project_id, "description": description}

        # 1. Product Manager
        context = await self.product.act(context)
        # 2. Architecture Agent (dedicated)
        context = await self.architecture.act(context)
        # validate architecture
        try:
            valid, msg = await self.architecture.validate(context)
            if not valid:
                logger.warning(f"Architecture validation failed: {msg}")
                # attach feedback and let architecture fix if available
                context = await self.architecture.fix(context, msg)
                context = await self.architecture.act(context)
        except Exception:
            pass
        # 3. Engineering Manager splits work
        context = await self.eng_manager.act(context)

        # 4. Parallel teams (Backend, Frontend, Data, Platform)
        team_tasks = [
            self.backend.act(context.copy()),
            self.frontend.act(context.copy()),
            self.data.act(context.copy()),
            self.platform.act(context.copy()),
        ]
        results = await asyncio.gather(*team_tasks, return_exceptions=True)
        team_names = ["backend", "frontend", "data", "platform"]
        for i, name in enumerate(team_names):
            if isinstance(results[i], Exception):
                logger.error(f"Team {name} failed: {results[i]}")
                context[name] = {"error": str(results[i])}
            else:
                context[name] = results[i]

        # 5. Parallel QA, Security, DevOps, Observability
        qa_task = self.qa.act(context.copy())
        sec_task = self.security.act(context.copy())
        devops_task = self.devops.act(context.copy())
        obs_task = self.observability.act(context.copy())
        qa_res, sec_res, devops_res, obs_res = await asyncio.gather(
            qa_task, sec_task, devops_task, obs_task
        )
        context["qa"] = qa_res
        context["security"] = sec_res
        context["devops"] = devops_res
        context["observability"] = obs_res

        # 6. Tech Lead scoring (with real tools)
        scores = await self.tech_lead.score(context)
        context["scores"] = scores

        # 7. Self-healing loop (up to 2 iterations)
        threshold = 70
        iteration = 0
        while any(s < threshold for s in scores.values()) and iteration < 2:
            logger.info(f"Healing iteration {iteration+1}")
            for area, score in scores.items():
                if score < threshold:
                    feedback = f"Your {area} scored {score}. Please improve."
                    if area == "architecture":
                        context = await self.architecture.fix(context, feedback)
                    elif area == "code_quality":
                        context = await self.backend.fix(context, feedback)
                        context = await self.frontend.fix(context, feedback)
            scores = await self.tech_lead.score(context)
            context["scores"] = scores
            iteration += 1

        # 8. Execute the code in Docker (real)
        exec_result = await self.executor.run_project(project_id, context)
        context["execution"] = exec_result
        if not exec_result.get("success"):
            logger.warning("Execution failed, attempting fix from logs")
            logs = exec_result.get("logs", "")
            fix_prompt = f"Tests failed with logs: {logs}. Fix the code."
            context = await self.backend.fix(context, fix_prompt)
            exec_result = await self.executor.run_project(project_id, context)
            context["execution"] = exec_result

        # 9. Push to GitHub (if token provided)
        repo_url = self.github.create_repo(f"aseo-{project_id}", description)
        if repo_url:
            files = {
                "backend/main.py": context.get("backend", {}).get("code", ""),
                "frontend/App.js": context.get("frontend", {}).get("pages", ""),
                "Dockerfile": context.get("backend", {}).get("dockerfile", ""),
            }
            pr_url = self.github.create_pr(f"aseo-{project_id}", "aseo-generated", files, "Add generated code")
            context["github_repo"] = repo_url
            context["github_pr"] = pr_url

        # 10. Store in memory and knowledge graph
        self.memory.store_project(project_id, context)
        self.kg.add_project(project_id, context)

        logger.info(f"Project {project_id} completed")
        return context
