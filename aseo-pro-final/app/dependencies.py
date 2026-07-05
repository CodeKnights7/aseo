from app.core.agents.ceo import CEOAgent
from app.core.llm_router import LLMRouter
from app.core.memory import Memory
from app.core.knowledge_graph import KnowledgeGraph
from app.config import settings

llm = LLMRouter()
memory = Memory(db_path="aseo_memory.db")
kg = KnowledgeGraph()
ceo = CEOAgent(llm, memory, kg)

def get_ceo():
    return ceo
