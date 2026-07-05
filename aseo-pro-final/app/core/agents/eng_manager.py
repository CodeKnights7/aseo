class EngineeringManager:
    def __init__(self, llm, memory, kg):
        self.llm = llm
        self.memory = memory
        self.kg = kg

    async def act(self, context):
        # split into tasks (stub)
        context["tasks"] = ["backend", "frontend", "data", "platform"]
        return context
