# Diagram — Multi-Agent Execution Workflow

```mermaid
stateDiagram-v2
    [*] --> SpecArchitect: User submits software requirement
    SpecArchitect --> HITLSpecGate: Emits typed ProjectSpec
    HITLSpecGate --> SpecArchitect: Human requests changes (with feedback)
    HITLSpecGate --> TaskPlanner: Human approves spec

    TaskPlanner --> ValidateDAG: Emits TaskPlan (skills + owned_files)
    ValidateDAG --> TaskPlanner: Cycle or file-overlap detected
    ValidateDAG --> ExecutionPhase: Valid Task DAG

    state ExecutionPhase {
        [*] --> EngineerNode: Load SKILL.md + Tree-sitter Repo Map
        EngineerNode --> SandboxQA: Apply SEARCH/REPLACE edits + Git commit
        SandboxQA --> EngineerNode: Real ruff/pytest FAIL (qa_retries < 3)
        SandboxQA --> HITLEscalation: Real ruff/pytest FAIL (qa_retries >= 3)
        HITLEscalation --> EngineerNode: Human provides fix guidance
        SandboxQA --> [*]: Real ruff/pytest PASS (exit_code == 0)
    }

    ExecutionPhase --> CodeReviewer: All DAG tasks verified
    CodeReviewer --> ExecutionPhase: Major issues found (review_retries < 2)
    CodeReviewer --> HITLFinalGate: Emits Proof-Backed ReviewCard
    HITLFinalGate --> ExecutionPhase: Human requests changes
    HITLFinalGate --> DocsComplete: Human approves final merge
    DocsComplete --> [*]: Verified repo + README.md + AGENTS.md
```
