# RAG & Knowledge Engineering Architecture — AI-AGENT-SYSTEM

> Parent Document: [AI_AGENT_SYSTEM_MASTER_DOCUMENTATION.md](../AI_AGENT_SYSTEM_MASTER_DOCUMENTATION.md)

## 1. Pragmatic Philosophy: Hybrid Code Intelligence

We deliberately avoid naive "chunk all source code into ChromaDB" RAG because vector similarity loses AST structure, imports, and call graphs. Instead, we pair two complementary retrieval mechanisms:

1. **Live Code Structure → Tree-sitter + PageRank Repo Map** *(Phase 2)*: Extracts class/function signatures and cross-file references into a NetworkX graph, ranks relevance via Personalized PageRank seeded on active task files, and binary-searches to fit a strict **2,000-token budget**.
2. **Engineering Knowledge → Hybrid RAG (`pgvector` + `tsvector` + RRF)** *(Phase 5)*: Indexes natural-language documents where semantic + keyword retrieval genuinely shines:
   - Project requirements & Architecture Decision Records (ADRs).
   - Team coding standards & security checklists.
   - Curated framework documentation (FastAPI, SQLAlchemy 2.0, Next.js).
   - Episodic error memory (past sandbox build failures + verified fixes).

---

## 2. End-to-End Hybrid RAG Pipeline

```mermaid
flowchart LR
    Docs["Docs / ADRs / Standards / Error Lessons"] --> Parse["Structure-Aware Markdown Chunker (H1-H3, 500 tok, 15% overlap)"]
    Parse --> Embed["Local fastembed (BAAI/bge-small-en-v1.5, 384-dim, CPU ONNX)"]
    Embed --> Store[("PostgreSQL 16: knowledge_chunks (vector HNSW + tsvector GIN)")]

    Query["Agent Query + Metadata Filters (project_id, doc_type)"] --> QEmbed["Embed Query (Local CPU)"]
    QEmbed --> Dense["Dense Top-20 (pgvector cosine <=>)"]
    Query --> Sparse["Lexical Top-20 (tsvector ts_rank_cd)"]

    Dense --> RRF["SQL Reciprocal Rank Fusion (RRF, k=60)"]
    Sparse --> RRF
    RRF --> Rerank["Optional Local Reranker (flashrank CPU)"]
    Rerank --> Context["Token-Budgeted Context Block (Top-5 + Citations)"]
```

---

## 3. Implementation Details

- **Zero API Cost Embeddings**: `fastembed` runs quantized ONNX `BAAI/bge-small-en-v1.5` (~130 MB) directly on the Intel i5 CPU in milliseconds—consuming zero Gemini/Groq quota.
- **Metadata Pre-Filtering**: Every SQL query filters `WHERE project_id = :pid AND doc_type = ANY(:types)` before vector/lexical scoring to prevent cross-project data leakage.
- **Reciprocal Rank Fusion (RRF)**: Combines dense semantic rank and lexical keyword rank in a single SQL CTE:
  $$\text{RRF}(d) = \frac{1}{60 + \text{rank}_{\text{dense}}(d)} + \frac{1}{60 + \text{rank}_{\text{lexical}}(d)}$$
- **Retrieval Evaluation**: Measured in Phase 6 using **Ragas** (*Context Precision*, *Context Recall*, *Faithfulness*) on a golden 30-query dataset to verify whether reranking improves precision enough to justify its latency.
