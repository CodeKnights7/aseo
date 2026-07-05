class BaseAgent:
    def __init__(self, llm, memory, kg):
        self.llm = llm
        self.memory = memory
        self.kg = kg

    async def act(self, context):
        raise NotImplementedError()

    async def fix(self, context, feedback):
        # Default no-op fix
        return context
