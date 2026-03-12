import os
import hashlib
import chromadb
from datetime import datetime
from chromadb.utils import embedding_functions

# --- Constants ---
DB_DIR = os.path.join("data", "chromadb")
COLLECTION_ERRORS = "errors_and_fixes"
COLLECTION_SESSIONS = "session_history"
EMBEDDING_MODEL = "all-MiniLM-L6-v2"
THRESHOLD = 0.75

class MemoryEngine:
    def __init__(self):
        os.makedirs(DB_DIR, exist_ok=True)
        try:
            self.embed_fn = embedding_functions.SentenceTransformerEmbeddingFunction(model_name=EMBEDDING_MODEL)
            self.client = chromadb.PersistentClient(path=DB_DIR)
            self.errors_col = self._get_col(COLLECTION_ERRORS)
            self.sessions_col = self._get_col(COLLECTION_SESSIONS)
            self.ready = True
        except Exception as e:
            print(f"Memory Init Failed: {e}")
            self.ready = False

    def _get_col(self, name):
        try:
            return self.client.get_collection(name=name, embedding_function=self.embed_fn)
        except:
            return self.client.create_collection(name=name, embedding_function=self.embed_fn, metadata={"hnsw:space": "cosine"})

    def save_error_fix(self, error, fix, app="unknown"):
        if not self.ready: return
        doc_id = hashlib.sha256(error.encode()).hexdigest()[:32]
        try:
            if self.errors_col.get(ids=[doc_id])["ids"]: return
            self.errors_col.add(ids=[doc_id], documents=[f"ERR: {error}\nFIX: {fix}"], 
                               metadatas=[{"error": error[:500], "fix": fix[:1000], "app": app, "ts": datetime.now().isoformat()}])
        except Exception as e: print(f"Save Error Failed: {e}")

    def save_session(self, q, a, app="unknown"):
        if not self.ready: return
        doc_id = hashlib.sha256(f"{q}{datetime.now()}".encode()).hexdigest()[:32]
        try:
            self.sessions_col.add(ids=[doc_id], documents=[f"Q: {q}\nA: {a}"],
                                 metadatas=[{"q": q[:300], "a": a[:800], "app": app, "ts": datetime.now().isoformat()}])
        except Exception as e: print(f"Save Session Failed: {e}")

    def get_context(self, q, error=""):
        if not self.ready: return ""
        ctx = []
        if error:
            res = self.errors_col.query(query_texts=[error], n_results=2, include=["metadatas", "distances"])
            for m, d in zip(res["metadatas"][0], res["distances"][0]):
                if 1 - (d/2) >= THRESHOLD: ctx.append(f"Past Error: {m['error']}\nFix: {m['fix']}")
        
        res = self.sessions_col.query(query_texts=[q], n_results=2, include=["metadatas", "distances"])
        for m, d in zip(res["metadatas"][0], res["distances"][0]):
            if 1 - (d/2) >= THRESHOLD: ctx.append(f"Past Q: {m['q']}\nA: {m['a']}")
        
        return "\n\n".join(ctx) if ctx else ""

    def get_cached_fix(self, error):
        if not self.ready: return None
        res = self.errors_col.query(query_texts=[error], n_results=1, include=["metadatas", "distances"])
        if res["ids"][0] and 1 - (res["distances"][0][0]/2) >= 0.90:
            m = res["metadatas"][0][0]
            return f"I've seen this before.\n**Previous fix:**\n{m['fix']}"
        return None

    def get_stats(self):
        return {"ready": self.ready, "errors": self.errors_col.count() if self.ready else 0}
