import re
from .embeddings import tokenize
from .safety import check_input, redact_output, REFUSAL

NOT_FOUND = "I could not find that in the documents."

def _sentences(text: str) -> list[str]:
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if len(s.strip()) > 15]

def answer(question: str, store, top_k: int = 4) -> str:
    """Grounded extractive generation: only sentences from retrieved chunks.

    An Ollama/Hugging Face LLM can replace sentence selection here; the
    contract stays: use retrieved chunks only, cite sources, refuse unknown.
    """
    refusal = check_input(question)
    if refusal:
        return refusal
    hits = store.search(question, top_k=top_k)
    if not hits:
        return NOT_FOUND
    qwords = set(tokenize(question))
    picked = []
    for score, chunk in hits:
        best = sorted(_sentences(chunk.text),
                      key=lambda s: len(qwords & set(tokenize(s))), reverse=True)
        for s in best[:2]:
            if qwords & set(tokenize(s)):
                picked.append(f"{s} {chunk.citation()}")
        if len(picked) >= 4:
            break
    if not picked:
        return NOT_FOUND
    return redact_output("\n".join(dict.fromkeys(picked[:4])))
