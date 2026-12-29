from .models import Document, Chunk

def chunk_documents(docs: list[Document], size: int = 600, overlap: int = 100) -> list[Chunk]:
    if overlap >= size:
        raise ValueError("overlap must be smaller than size")
    chunks, cid = [], 0
    for doc in docs:
        words = doc.text.split()
        if not words:
            continue
        step = max(1, size // 6)  # ~words per chunk window advance
        # character-window chunking on word boundaries
        text = " ".join(words)
        start = 0
        while start < len(text):
            end = min(len(text), start + size)
            if end < len(text):
                cut = text.rfind(" ", start, end)
                if cut > start:
                    end = cut
            piece = text[start:end].strip()
            if piece:
                chunks.append(Chunk(text=piece, source=doc.source, page=doc.page,
                                    section=doc.section, chunk_id=cid)); cid += 1
            if end >= len(text):
                break
            start = max(start + 1, end - overlap)
            nxt = text.find(" ", start)
            if nxt != -1:
                start = nxt + 1
    return chunks
