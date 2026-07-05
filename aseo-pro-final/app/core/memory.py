import sqlite3
import json
import faiss
import numpy as np
from sentence_transformers import SentenceTransformer
from app.logger import logger

class Memory:
    def __init__(self, db_path="memory.db"):
        self.db_path = db_path
        self.embedder = SentenceTransformer('all-MiniLM-L6-v2')
        self.dim = self.embedder.get_sentence_embedding_dimension()
        self.index = faiss.IndexFlatL2(self.dim)
        self._init_db()
        self._load_vectors()

    def _init_db(self):
        self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS projects (
                id TEXT PRIMARY KEY,
                description TEXT,
                requirements TEXT,
                architecture TEXT,
                backend_code TEXT,
                frontend_code TEXT,
                data_pipeline TEXT,
                platform_manifest TEXT,
                qa_report TEXT,
                security_report TEXT,
                devops_manifest TEXT,
                observability_config TEXT,
                scores TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        self.conn.commit()

    def _load_vectors(self):
        # load existing vectors from disk if any
        try:
            import os
            ids_path = self.db_path + "_ids.json"
            vecs_path = self.db_path + "_vecs.npy"
            if os.path.exists(ids_path) and os.path.exists(vecs_path):
                import json
                ids = json.load(open(ids_path, 'r'))
                vecs = np.load(vecs_path)
                if vecs.shape[0] > 0:
                    self.index.add(vecs)
                    self._ids = ids
                else:
                    self._ids = []
            else:
                self._ids = []
        except Exception:
            self._ids = []

    def embed(self, text):
        return self.embedder.encode(text, convert_to_numpy=True).astype(np.float32)

    def store_project(self, project_id: str, context: dict):
        # store as before, but also index embedding of description
        desc = context.get("description", "")
        vec = self.embed(desc)
        self.index.add(np.array([vec]))
        # SQL insert...
        try:
            self.conn.execute(
                "INSERT OR REPLACE INTO projects (id, description, requirements, architecture, backend_code, frontend_code, data_pipeline, platform_manifest, qa_report, security_report, devops_manifest, observability_config, scores) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (
                    project_id,
                    context.get("description", ""),
                    json.dumps(context.get("requirements", {})),
                    json.dumps(context.get("architecture", {})),
                    context.get("backend", {}).get("code", ""),
                    context.get("frontend", {}).get("pages", ""),
                    json.dumps(context.get("data", {})),
                    json.dumps(context.get("platform", {})),
                    json.dumps(context.get("qa", {})),
                    json.dumps(context.get("security", {})),
                    json.dumps(context.get("devops", {})),
                    json.dumps(context.get("observability", {})),
                    json.dumps(context.get("scores", {})),
                ),
            )
            self.conn.commit()
            # persist vector and id mapping
            try:
                import os, json
                ids_path = self.db_path + "_ids.json"
                vecs_path = self.db_path + "_vecs.npy"
                # append vector
                if hasattr(self, '_ids'):
                    self._ids.append(project_id)
                else:
                    self._ids = [project_id]
                np.save(vecs_path, np.vstack([self.index.reconstruct(i) for i in range(self.index.ntotal)]))
                json.dump(self._ids, open(ids_path, 'w'))
            except Exception:
                logger.warning("Failed to persist vectors")
        except Exception as e:
            logger.error(f"Memory store failed: {e}")

    def retrieve_similar(self, query: str, k: int = 3):
        vec = self.embed(query)
        distances, indices = self.index.search(np.array([vec]), k)
        cursor = self.conn.execute("SELECT id, description FROM projects ORDER BY timestamp DESC LIMIT ?", (k,))
        return cursor.fetchall()
