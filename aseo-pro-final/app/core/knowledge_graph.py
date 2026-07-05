import networkx as nx

class KnowledgeGraph:
    def __init__(self):
        self.g = nx.DiGraph()

    def add_project(self, project_id: str, context: dict):
        self.g.add_node(project_id, **{'description': context.get('description', '')})
