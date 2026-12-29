"""Lightweight TF-IDF embeddings (no API keys, no downloads).

The Embedder interface is deliberately small so a sentence-transformer
model can replace TF-IDF without touching retrieval/generation code.
"""
import math, re
from collections import Counter

STOP = set("the a an and or of to in is are was were for on with as by at from this that it be".split())

def tokenize(text: str) -> list[str]:
    return [t for t in re.findall(r"[a-z0-9]+", text.lower()) if t not in STOP and len(t) > 1]

class TfidfEmbedder:
    def __init__(self):
        self.idf: dict[str, float] = {}
    def fit(self, texts: list[str]) -> "TfidfEmbedder":
        n = len(texts) or 1
        df = Counter()
        for t in texts:
            df.update(set(tokenize(t)))
        self.idf = {w: math.log((n + 1) / (c + 1)) + 1.0 for w, c in df.items()}
        return self
    def embed(self, text: str) -> dict[str, float]:
        counts = Counter(tokenize(text))
        vec = {w: (1 + math.log(c)) * self.idf.get(w, 1.0) for w, c in counts.items()}
        norm = math.sqrt(sum(v * v for v in vec.values())) or 1.0
        return {w: v / norm for w, v in vec.items()}

def cosine(a: dict[str, float], b: dict[str, float]) -> float:
    if len(a) > len(b):
        a, b = b, a
    return sum(v * b.get(w, 0.0) for w, v in a.items())
