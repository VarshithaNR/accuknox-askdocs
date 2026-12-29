import json
from pathlib import Path
from .models import Chunk
from .embeddings import TfidfEmbedder, cosine

class VectorStore:
    """In-memory vector store persisted as JSON (swap for ChromaDB/FAISS later)."""
    def __init__(self, chunks=None, embedder=None):
        self.chunks: list[Chunk] = chunks or []
        self.embedder: TfidfEmbedder = embedder or TfidfEmbedder()

    @classmethod
    def build(cls, chunks: list[Chunk]) -> "VectorStore":
        emb = TfidfEmbedder().fit([c.text for c in chunks])
        for c in chunks:
            c.vector = emb.embed(c.text)
        return cls(chunks, emb)

    def search(self, query: str, top_k: int = 4, min_score: float = 0.08):
        qv = self.embedder.embed(query)
        scored = [(cosine(qv, c.vector), c) for c in self.chunks]
        scored = [(s, c) for s, c in scored if s >= min_score]
        scored.sort(key=lambda x: x[0], reverse=True)
        return scored[:top_k]

    def save(self, path: str | Path):
        Path(path).write_text(json.dumps(
            {"idf": self.embedder.idf, "chunks": [c.to_dict() for c in self.chunks]}))

    @classmethod
    def load(cls, path: str | Path) -> "VectorStore":
        data = json.loads(Path(path).read_text())
        emb = TfidfEmbedder(); emb.idf = data["idf"]
        return cls([Chunk.from_dict(c) for c in data["chunks"]], emb)
