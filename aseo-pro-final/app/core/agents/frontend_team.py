class FrontendTeam:
    def __init__(self, llm, memory, kg):
        self.llm = llm
        self.memory = memory
        self.kg = kg

    async def act(self, context):
        pages = "// minimal frontend placeholder"
        return {"pages": pages}

    async def fix(self, context, feedback):
        return context
