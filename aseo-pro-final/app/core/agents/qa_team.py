class QATeam:
    def __init__(self, llm, memory, kg):
        self.llm = llm
        self.memory = memory
        self.kg = kg

    async def act(self, context):
        return {"tests": "generated"}
