class ProductManager:
    def __init__(self, llm, memory, kg):
        self.llm = llm
        self.memory = memory
        self.kg = kg

    async def act(self, context):
        context["requirements"] = {"goal": context.get("description", "")}
        return context
