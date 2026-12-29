# AskDocs — Project I Am Proud Of, and Why It Was Challenging

**Project link:** <https://github.com/VarshithaNR/accuknox-askdocs>

AskDocs is a secure, offline Python CLI chatbot that answers questions
from a local knowledge base (Markdown, text and PDF files) using
retrieval-augmented generation (RAG): it indexes documents into
chunks, embeds them, retrieves the most relevant chunks for a
question, and produces an answer grounded only in those chunks, with
source citations like `[company.md, § Leave Policy]`. If the documents
do not contain the answer, it clearly says "I could not find that in
the documents" instead of hallucinating. Input guardrails refuse
prompt-injection and secret-seeking requests, and output guardrails
redact leaked secrets such as API keys or passwords before printing.
It needs no API keys and runs with only the Python standard library,
with each stage (embeddings, vector store, generation) behind a small
interface so sentence-transformers, ChromaDB/FAISS or a local Ollama
LLM can replace the lightweight defaults later. An automated test
suite covers ingestion, retrieval, grounded answers, refusal and
redaction behaviour.

## Why it was hard (3 lines)

1. Grounding was the hardest part: the bot must answer only from
   retrieved chunks and admit "not found" otherwise, so retrieval
   quality, chunking and the similarity threshold all had to be tuned
   and tested together — a small change in one broke the others.
2. Safety had to work in both directions at once: blocking
   prompt-injection and secret-seeking questions on the way in, and
   redacting secrets that appear inside documents on the way out,
   without refusing normal questions.
3. Keeping it fully offline with no API keys meant building the
   embedding/vector-search layer myself (TF-IDF + cosine similarity)
   and designing clean interfaces so real semantic models can be
   plugged in later without rewriting the CLI or safety layers.
