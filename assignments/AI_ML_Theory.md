# AI / ML Theory Answers — Varshitha N R

> Draft for my review before submission. Ratings below are honest:
> **A** = can code independently, **B** = can code under supervision,
> **C** = little or no understanding yet.

## 1. Self-rating: LLM, Deep Learning, AI, ML

| Area | Rating | Why |
|---|---|---|
| Machine Learning (ML) | **B** | I have built ML projects with Python and scikit-learn, for example a Fake News Detection System using TF-IDF text features with Logistic Regression, Naive Bayes, Random Forest and an ANN classifier, evaluated on held-out data. I can prepare data, train and compare classical models, but I still want supervision for production ML design choices. |
| Artificial Intelligence (AI) | **B** | My AI exposure is mainly through ML projects (fake-news classification, sound-based bird species recognition) and using AI tools in development. I understand the overall idea — systems that perceive, learn from data and make predictions/decisions — but I have not built large AI systems independently. |
| Deep Learning (DL) | **C** | I know the basic concepts (neural networks, layers, training with backpropagation) from coursework and the ANN in my fake-news project, but I have not independently built or tuned deep learning models with frameworks like PyTorch or TensorFlow. |
| Large Language Models (LLM) | **C** | I understand LLMs at a high level — transformer models trained on large text corpora that generate text token by token — and I have studied how RAG chatbots are structured (see AskDocs in this repository), but I have not trained, fine-tuned or deployed an LLM myself yet. This is the area I most want to learn in this traineeship. |

## 2. Key architectural components of an LLM-based chatbot

A practical LLM chatbot (especially one that must answer from company
documents, not just general knowledge) has these components:

1. **User interface / API layer** — a chat UI, CLI or REST API that
   receives the user's question, keeps the conversation/session id, and
   streams the answer back. It also handles authentication so users only
   see documents they are allowed to see.
2. **Input safety / guardrails** — before anything else, check the
   question for prompt injection ("ignore previous instructions"),
   jailbreak attempts, requests for secrets (API keys, passwords) or
   harmful content, and refuse or sanitise those requests.
3. **Document ingestion pipeline (offline)** — load source documents
   (PDF, Markdown, web pages, tickets), clean the text, and split it
   into small overlapping **chunks** while keeping metadata such as file
   name, page and section. Chunk size matters: too large wastes context
   and mixes topics, too small loses meaning.
4. **Embedding model** — converts each chunk (and later each question)
   into a numeric vector that captures meaning, so similar text ends up
   close together in vector space. Sentence-transformer models are a
   common open-source choice.
5. **Vector database** — stores chunk vectors plus metadata and finds
   the nearest neighbours of a question vector quickly (semantic
   search). This is the retrieval half of **RAG**
   (Retrieval-Augmented Generation).
6. **Retriever / re-ranker** — takes the top-k chunks from the vector
   search, optionally combining keyword (BM25) + vector (hybrid) search
   and re-ranking, and applies metadata filters (for example, only the
   user's department documents).
7. **Prompt builder** — assembles the system prompt ("answer only from
   the context below, cite sources, say 'not found' if the context does
   not contain the answer"), the retrieved chunks, recent conversation
   history and the user question, within the model's context limit.
8. **LLM (generation)** — a hosted API model or a local open-source
   model (for example via Ollama) generates the answer conditioned on
   the retrieved context. Low temperature is used for factual answers.
9. **Output safety / grounding check** — scan the answer for leaked
   secrets or sensitive data and redact them; check that claims are
   supported by the retrieved chunks and that citations are present;
   if retrieval found nothing relevant, return a clear "not found in
   the documents" instead of letting the model hallucinate.
10. **Logging, feedback and evaluation** — log questions, retrieved
    chunks, answers and user feedback; maintain a test set of
    question/expected-answer pairs to measure retrieval quality,
    groundedness and refusal behaviour before every release.

High-level flow:

```
Documents -> ingestion -> chunking -> embeddings -> vector DB
                                                        |
User -> UI/API -> input guardrails -> embed question -> retrieval
      -> prompt (system + chunks + history + question) -> LLM
      -> output guardrails + citations -> answer to user
```

The key idea of RAG is that the LLM does not need to memorise company
data: knowledge lives in the documents/vector DB (easy to update and
cite), while the LLM only reads the relevant pieces and writes the
answer. My AskDocs project in this repository is a small, offline
version of exactly this architecture.

## 3. Vector databases — what they are and which one I would choose

A **vector database** stores high-dimensional numeric vectors
(embeddings) together with metadata, and is optimised for
**similarity search**: given a query vector, find the stored vectors
closest to it (by cosine similarity or Euclidean distance) among
millions of vectors, fast. It does this with approximate nearest
neighbour (ANN) indexes such as HNSW or IVF instead of comparing
against every vector. A normal SQL database is optimised for exact
matches on rows/columns ("WHERE email = ..."), which does not work for
"find text with similar meaning to this question" — that is the gap
vector databases fill. They are the storage/retrieval layer behind
semantic search, recommendation and RAG chatbots.

**Hypothetical problem:** an internal support chatbot for a company
with about 50,000 help-centre articles and past tickets (roughly
500,000 chunks after splitting), answering employee questions with
citations, running inside the company's cloud, with document-level
access control by department.

**My choice: ChromaDB** for the first version, because:

- It is open source and runs locally/embedded in Python with very
  little setup, so a trainee team can build and test the full RAG
  pipeline quickly without cloud accounts or API keys.
- It stores documents, embeddings and metadata together and supports
  metadata filtering (for example `department = "HR"`), which covers
  the access-control need in this problem.
- It persists to disk and has a simple API (`add`, `query`), and the
  same code pattern transfers to larger systems later.

Trade-offs I am aware of: for very large scale, high availability or
strict enterprise requirements, a managed option such as Pinecone or
pgvector (PostgreSQL extension, attractive if the company already runs
Postgres) would be better; FAISS is a fast library but is not a full
database (no metadata filtering, persistence or access control out of
the box). So: ChromaDB to build and validate, then re-evaluate
pgvector/managed services when scale or compliance demands it.

## Links requested in the problem statement

- **Most complex Python code I have written:** AskDocs (this
  repository) — <https://github.com/VarshithaNR/accuknox-askdocs> —
  a secure local RAG CLI chatbot with ingestion, chunking, embeddings,
  vector search, grounded answers with citations, safety guardrails
  and automated tests. Also my Fake News Detection ML project:
  <https://github.com/VarshithaNR/FakeNewsDetection>
- **Most complex database code I have written:** ShopSphere, an
  e-commerce platform with a relational database for products, users
  and orders — <https://github.com/VarshithaNR/ShopSphere> — plus the
  SQLite work in `Python_Assignment_1` and `Python_Assignment_3` in
  this repository, and PostgreSQL/SQL support work in my current role.
