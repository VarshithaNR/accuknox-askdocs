import re
from pathlib import Path
from .models import Document

SUPPORTED = {".md", ".txt", ".pdf"}

def _pdf_pages(path: Path) -> list[str]:
    try:
        from pypdf import PdfReader  # optional dependency
        return [(p.extract_text() or "") for p in PdfReader(str(path)).pages]
    except ImportError:
        pass
    # Fallback: extract literal strings from uncompressed PDF streams.
    raw = path.read_bytes().decode("latin-1", errors="ignore")
    strings = re.findall(r"\((?:\\.|[^()\\]){2,}\)\s*Tj", raw)
    text = " ".join(s[1:s.rfind(")")] for s in strings)
    return [text] if text.strip() else []

def load_file(path: Path) -> list[Document]:
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        return [Document(text=t, source=path.name, page=i+1)
                for i, t in enumerate(_pdf_pages(path)) if t.strip()]
    text = path.read_text(encoding="utf-8", errors="ignore")
    if suffix == ".md":
        docs, section, buf = [], None, []
        def flush():
            if buf and "".join(buf).strip():
                docs.append(Document(text="".join(buf).strip(), source=path.name, section=section))
        for line in text.splitlines(keepends=True):
            m = re.match(r"^#{1,6}\s+(.*)", line)
            if m:
                flush(); buf = []; section = m.group(1).strip()
            else:
                buf.append(line)
        flush()
        return docs or [Document(text=text, source=path.name)]
    return [Document(text=text, source=path.name)] if text.strip() else []

def load_directory(folder: str | Path) -> list[Document]:
    folder = Path(folder)
    if not folder.exists():
        raise FileNotFoundError(f"Knowledge base not found: {folder}")
    docs: list[Document] = []
    for path in sorted(folder.rglob("*")):
        if path.is_file() and path.suffix.lower() in SUPPORTED:
            docs.extend(load_file(path))
    return docs
