# Diagram — PostgreSQL + pgvector Entity-Relationship Diagram

```mermaid
erDiagram
    PROJECTS ||--o{ RUNS : has
    PROJECTS ||--o{ KNOWLEDGE_CHUNKS : indexes
    RUNS ||--o{ TASKS : contains
    RUNS ||--o{ ARTIFACTS : produces
    RUNS ||--o{ APPROVAL_GATES : pauses_at
    RUNS ||--o{ LLM_CALL_LOGS : records
    RUNS ||--o{ EVAL_RESULTS : measured_by

    PROJECTS {
        uuid id PK
        text name
        text slug UK
        text description
        text workspace_path
        text status
        timestamp created_at
    }

    RUNS {
        uuid id PK
        uuid project_id FK
        text thread_id
        text llm_mode
        text status
        text current_node
        int total_tokens
        timestamp started_at
        timestamp finished_at
    }

    TASKS {
        uuid id PK
        uuid run_id FK
        text title
        text skill_profile
        jsonb dependencies
        jsonb owned_files
        text status
        int retry_count
    }

    ARTIFACTS {
        uuid id PK
        uuid run_id FK
        text artifact_type
        jsonb payload
        int version
        timestamp created_at
    }

    APPROVAL_GATES {
        uuid id PK
        uuid run_id FK
        text gate_name
        jsonb review_card
        text decision
        text human_feedback
        timestamp resolved_at
    }

    LLM_CALL_LOGS {
        uuid id PK
        uuid run_id FK
        text agent_name
        text alias
        text provider
        text model_name
        int prompt_tokens
        int completion_tokens
        int latency_ms
        boolean fallback_used
        text status
        timestamp created_at
    }

    KNOWLEDGE_CHUNKS {
        uuid id PK
        uuid project_id FK
        text doc_type
        text source_path
        text content
        tsvector content_tsv
        vector embedding
        jsonb metadata
    }

    EVAL_RESULTS {
        uuid id PK
        uuid run_id FK
        text suite_name
        float deterministic_pass_rate
        float tool_accuracy
        float rag_faithfulness
        jsonb details
        timestamp created_at
    }
```
