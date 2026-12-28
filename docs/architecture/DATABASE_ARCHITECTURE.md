# Database Architecture — AI-AGENT-SYSTEM

> Parent Document: [AI_AGENT_SYSTEM_MASTER_DOCUMENTATION.md](../AI_AGENT_SYSTEM_MASTER_DOCUMENTATION.md)
> Diagram: [DATABASE_ERD.md](../diagrams/DATABASE_ERD.md)

## 1. Storage Strategy (Minimal Operational Footprint)

Running on a 16 GB RAM Windows laptop means avoiding unnecessary database sprawl. We use **one primary ACID database** and **one lightweight ephemeral broker**:

1. **PostgreSQL 16 + `pgvector` extension** (Docker container):
   - Application metadata (`projects`, `runs`, `tasks`, `artifacts`, `approval_gates`).
   - Operational telemetry (`llm_call_logs`, `eval_results`).
   - LangGraph durable checkpoints (`checkpoints`, `checkpoint_writes` managed by `AsyncPostgresSaver`).
   - Hybrid RAG vectors & full-text search (`knowledge_chunks` with HNSW vector index + GIN `tsvector` index).
2. **Redis 7** (Docker container, introduced Phase 3):
   - ARQ async background task queue.
   - Real-time Pub/Sub channel fanning out run events to FastAPI SSE streams.

---

## 2. Persistence Discipline (What We Do NOT Store)

- **Do NOT store raw multi-agent chat logs** in relational tables. They bloat storage and encourage anti-pattern context stuffing.
- **DO store**: Structured versioned `artifacts` (`spec`, `task_plan`, `diff`, `test_report`, `review_card`), concise `llm_call_logs` (provider, model, tokens, latency, status), and LangGraph checkpoint snapshots (prunable after run archival).

---

## 3. Core Tables & Indexing Strategy

| Table | Purpose | Key Indexes |
| :--- | :--- | :--- |
| `projects` | Project metadata, repo workspace path, status | PK `id`, unique `slug` |
| `runs` | Individual factory executions tied to LangGraph `thread_id` | PK `id`, FK `project_id`, index `(project_id, started_at DESC)` |
| `tasks` | Planned DAG tasks, skill profile, `owned_files`, retry count | PK `id`, FK `run_id`, index `(run_id, status)` |
| `artifacts` | Versioned typed JSONB outputs (`ProjectSpec`, `ReviewCard`, etc.) | PK `id`, FK `run_id`, index `(run_id, artifact_type, version)` |
| `approval_gates` | HITL pause checkpoints, review card payload, human decision | PK `id`, FK `run_id`, index `(run_id, decision)` |
| `llm_call_logs` | Per-call provider, model, token counts, latency, fallback flag | PK `id`, FK `run_id`, index `(provider, created_at)` |
| `knowledge_chunks` | Hybrid RAG chunks (`vector(384)` + `tsvector` + metadata) | HNSW on `embedding`, GIN on `content_tsv`, B-tree on `(project_id, doc_type)` |
| `eval_results` | Benchmark & Ragas/DeepEval scores per run/provider | PK `id`, FK `run_id`, index `(suite_name, created_at)` |

Schema migrations are managed strictly via **Alembic** + **SQLAlchemy 2.0 (async)**.
