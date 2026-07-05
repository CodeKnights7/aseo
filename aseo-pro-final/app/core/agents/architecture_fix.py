# optional helper: simple fix implementation for architecture agent
from app.core.agent import BaseAgent

class ArchitectureFixer(BaseAgent):
    async def fix(self, context, feedback):
        arch = context.get('architecture', {})
        # naive fix: if microservices missing, add single monolith
        if 'microservices' not in arch:
            arch['microservices'] = {'app': 'monolith'}
        context['architecture'] = arch
        return context
