import argparse, sys
from pathlib import Path
from .ingestion import load_directory
from .chunking import chunk_documents
from .vector_store import VectorStore
from .generation import answer

DEFAULT_INDEX = ".askdocs_index.json"

def build_index(kb: str, index_path: str) -> VectorStore:
    docs = load_directory(kb)
    if not docs:
        raise SystemExit(f"No .md/.txt/.pdf documents found in {kb}")
    store = VectorStore.build(chunk_documents(docs))
    store.save(index_path)
    print(f"Indexed {len(docs)} document sections -> {len(store.chunks)} chunks ({index_path})")
    return store

def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="askdocs", description="Secure local RAG chatbot (CLI)")
    sub = p.add_subparsers(dest="cmd", required=True)
    pi = sub.add_parser("index", help="Index a knowledge-base folder")
    pi.add_argument("kb"); pi.add_argument("--index", default=DEFAULT_INDEX)
    pa = sub.add_parser("ask", help="Ask one question")
    pa.add_argument("question"); pa.add_argument("--index", default=DEFAULT_INDEX)
    pa.add_argument("--kb", help="Index this folder first, then ask")
    pc = sub.add_parser("chat", help="Interactive chat")
    pc.add_argument("--index", default=DEFAULT_INDEX); pc.add_argument("--kb")
    args = p.parse_args(argv)

    if args.cmd == "index":
        build_index(args.kb, args.index); return 0
    if getattr(args, "kb", None):
        store = build_index(args.kb, args.index)
    elif Path(args.index).exists():
        store = VectorStore.load(args.index)
    else:
        print("No index found. Run: askdocs index sample_kb", file=sys.stderr); return 2
    if args.cmd == "ask":
        print(answer(args.question, store)); return 0
    print("AskDocs chat. Type 'exit' to quit.")
    while True:
        try:
            q = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if q.lower() in {"exit", "quit"}:
            break
        print("AskDocs:", answer(q, store), "\n")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
