"""Hybrid search: Chroma (meaning) + BM25 (exact words), merged with Reciprocal Rank Fusion."""
import re
import chromadb
from rank_bm25 import BM25Okapi
from .ingest import load_chunks

MAX_DISTANCE = 0.65  # cosine distance; above this (with no keyword support) we abstain
tokens = lambda s: re.findall(r"[a-z0-9]+", s.lower())

class Retriever:
    def __init__(self):
        chunks = load_chunks()
        self.by_id = {c["id"]: c for c in chunks}
        self.ids = list(self.by_id)
        self.bm25 = BM25Okapi([tokens(c["text"]) for c in chunks])
        # Chroma's default embedder is all-MiniLM-L6-v2 (ONNX, no PyTorch needed)
        self.col = chromadb.PersistentClient("vector_store").get_or_create_collection(
            "finbase", metadata={"hnsw:space": "cosine"})
        if self.col.count() != len(chunks):  # index once, not on every question
            for i in range(0, len(chunks), 500):
                b = chunks[i:i + 500]
                self.col.upsert(ids=[c["id"] for c in b], documents=[c["text"] for c in b],
                                metadatas=[c["meta"] for c in b])

    def search(self, query, k=5):
        query = re.sub(r"\bFD\b", "Fixed Deposit", query, flags=re.I)
        v = self.col.query(query_texts=[query], n_results=100)
        scores = self.bm25.get_scores(tokens(query))
        keyword = [self.ids[i] for i in scores.argsort()[::-1][:100]]
        fused = {}
        for ranking in (v["ids"][0], keyword):
            for rank, cid in enumerate(ranking):
                fused[cid] = fused.get(cid, 0) + 1 / (60 + rank)
        if v["distances"][0][0] > MAX_DISTANCE:
            return []
        ranked = [self.by_id[c] for c in sorted(fused, key=fused.get, reverse=True)]
        policy = [c for c in ranked if not re.match(r"Q\d+", c["meta"]["section"])]
        faq = [c for c in ranked if re.match(r"Q\d+", c["meta"]["section"])]
        unique = {}  # the PDFs repeat the same FAQ many times; keep the best copy of each
        for c in faq:
            unique.setdefault(re.sub(r"^Q\d+\s*:\s*|\s*\(.*", "", c["meta"]["section"]), c)
        return policy[:k] + list(unique.values())[:3]