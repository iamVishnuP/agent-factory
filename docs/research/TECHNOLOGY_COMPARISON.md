# Technology Comparison Matrices

> Parent Document: [AI_AGENT_SYSTEM_MASTER_DOCUMENTATION.md](../AI_AGENT_SYSTEM_MASTER_DOCUMENTATION.md)

## 1. Agent Orchestration Frameworks

| Framework | Philosophy | Persistence & HITL | $0 Multi-Provider | Maintenance (2026) | Verdict |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **LangGraph** | Explicit stateful directed/cyclic graph | Best-in-class (`PostgresSaver`, `interrupt()`) | Excellent | Very Active (MIT) | **Selected (Orchestrator)** |
| **PydanticAI** | Type-safe Python + Pydantic validation + MCP | Lightweight history + Pydantic Graph | Excellent | Very Active (MIT) | **Selected (Agent Nodes)** |
| **CrewAI** | Role-based teams & Flows | Basic memory | Good | Active (MIT) | Rejected (autonomous drift) |
| **Microsoft Agent Framework** | Unified successor to AutoGen + Semantic Kernel | Enterprise session state | Good | Active 1.0 GA (MIT) | Rejected (heavier enterprise focus; *AutoGen archived*) |
| **OpenAI Agents SDK** | Minimalist Agents/Handoffs/Guardrails | Basic sessions | Biased to OpenAI | Active (MIT) | Rejected (less suited for $0 multi-provider) |
| **smolagents** | Code-as-actions (~1,000 LoC) | Minimal in-memory | Excellent | Active (Apache 2.0) | Great reference for CodeAct; no durable graph |

---

## 2. Vector Databases & Hybrid Search

| Database | Native BM25 / Lexical | Extra Infra | Best For | Verdict |
| :--- | :--- | :--- | :--- | :--- |
| **PostgreSQL + `pgvector`** | Via Postgres `tsvector` + SQL RRF | **None** (shared with app DB) | <5M rows, ACID transactions + checkpoints + vectors | **Selected** |
| **Qdrant** | Native sparse/BM25 + RRF | Standalone Rust service | High-QPS dedicated vector production clusters | Future scale option |
| **Chroma** | No native BM25 | Embedded / local | Quick prototypes | Rejected (weak hybrid search) |
| **LanceDB** | Tantivy/BM25 wrappers | Serverless / Arrow files | Multimodal / local lakehouses | Not needed alongside Postgres |

---

## 3. Evaluation & Observability Tools

| Tool | Category | License | Self-Hosted Footprint | Verdict |
| :--- | :--- | :--- | :--- | :--- |
| **Arize Phoenix** | Observability (OTel/OpenInference) | Elastic License 2.0 | **1 lightweight Docker container** | **Selected (MVP)** |
| **Langfuse** | Observability + Prompt Mgmt | MIT (Core) | ClickHouse + Postgres + Redis | **Modular Future Migration** |
| **DeepEval** | Agent & LLM Pytest Evals | Apache 2.0 | Python library | **Selected (Phase 6)** |
| **Ragas** | RAG Retrieval & Faithfulness Evals | Apache 2.0 | Python library | **Selected (Phase 6)** |
| **Promptfoo** | CLI/YAML Prompt & Red-Teaming | MIT | Node CLI | Optional security testing |

---

## 4. Frontend Motion, 3D & Graph Libraries

| Category | Selected | Alternatives Evaluated | Rationale |
| :--- | :--- | :--- | :--- |
| **UI Primitives** | **shadcn/ui + Radix UI + Tailwind v4** | Aceternity Pro, Magic UI Pro | MIT, WCAG 2.1 AA accessibility, full code ownership |
| **Animation** | **Motion (`motion/react`)** + CSS | GSAP (free via Webflow), React Spring, AutoAnimate | Declarative React state transitions fit live dashboards |
| **Selective 3D** | **React Three Fiber + Three.js + Drei** | Spline | Manual `dpr` clamping & `InstancedMesh` keep Intel integrated GPU smooth |
| **Workflow Graph** | **`@xyflow/react` + ELK.js** | Dagre (unmaintained), Cytoscape.js, D3-force | Rich interactive React agent cards + nested subflow layout |
