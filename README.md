# ai-engineering-notes

## Roadmap

```mermaid
flowchart LR
    ROOT["AI Engineering Path<br/>(Backend-to-AI)"]

    ROOT --> P1["Phase 1: LLM Contracts & Reliability (W1–2)"]
    ROOT --> P2["Phase 2: Production Hybrid RAG (W3–4)"]
    ROOT --> P3["Phase 3: Evaluation & Observability (W5–6)"]
    ROOT --> P4["Phase 4: Controlled Agentic Workflows (W7–8)"]
    ROOT --> P5["Phase 5: Applied ML & Production Ops (W9–10)"]

    P1 --> P1_1["1.1 Operational Mental Model"]
    P1_1 --> P1_1A["Tokens & Tokenization"]
    P1_1 --> P1_1B["Context Window & Lost-in-the-Middle"]
    P1_1 --> P1_1C["Sampling: temperature, top_p, max_tokens"]
    P1_1 --> P1_1D["Roles: system, user, assistant, tool"]

    P1 --> P1_2["1.2 Structured Outputs & Contracts"]
    P1_2 --> P1_2A["Constrained Decoding (JSON Schema)"]
    P1_2 --> P1_2B["Pydantic Field & Model Validators"]
    P1_2 --> P1_2C["Validation Retry Loops"]
    P1_2 --> P1_2D["Optional Fields & Scratchpad Reasoning"]

    P1 --> P1_3["1.3 Tool / Function Calling"]
    P1_3 --> P1_3A["Tool Call Loop & Parallel Calls"]
    P1_3 --> P1_3B["Schema Design: Enums & Error Strings"]

    P1 --> P1_4["1.4 Latency, Streaming & Throughput"]
    P1_4 --> P1_4A["TTFT, TPOT & E2E Latency"]
    P1_4 --> P1_4B["SSE Streaming & Partial JSON"]
    P1_4 --> P1_4C["Semaphores, Token Buckets & Backoff"]

    P1 --> P1_5["1.5 Unit Economics & Security"]
    P1_5 --> P1_5A["Input vs. Output Token Pricing"]
    P1_5 --> P1_5B["Prompt Caching (Static Prefixes)"]
    P1_5 --> P1_5C["Cascade Routing (Cheap → Frontier)"]
    P1_5 --> P1_5D["XML Delimiters & Allowlists"]

    P2 --> P2_1["2.1 Ingestion & Chunking"]
    P2_1 --> P2_1A["Structure / AST-Aware Chunking"]
    P2_1 --> P2_1B["Incremental SHA-256 Indexing"]
    P2_1 --> P2_1C["Metadata Extraction & Filtering"]

    P2 --> P2_2["2.2 Hybrid Retrieval & Reranking"]
    P2_2 --> P2_2A["Dense Vector Search (pgvector / sqlite-vec)"]
    P2_2 --> P2_2B["Sparse Lexical Search (BM25 / FTS5)"]
    P2_2 --> P2_2C["Reciprocal Rank Fusion (RRF)"]
    P2_2 --> P2_2D["Cross-Encoder Reranking"]

    P2 --> P2_3["2.3 Grounded Generation"]
    P2_3 --> P2_3A["Context Packing & Ordering"]
    P2_3 --> P2_3B["Inline Citations & chunk_id Checks"]
    P2_3 --> P2_3C["Abstention on Missing Context"]

    P3 --> P3_1["3.1 Golden Datasets & IR Metrics"]
    P3_1 --> P3_1A["Exact, Paraphrase & Negative Queries"]
    P3_1 --> P3_1B["Recall@K, MRR & NDCG"]

    P3 --> P3_2["3.2 Generation Evals & CI Gates"]
    P3_2 --> P3_2A["Deterministic Schema & Budget Checks"]
    P3_2 --> P3_2B["LLM-as-Judge (Faithfulness / Relevance)"]
    P3_2 --> P3_2C["Pytest Regression CI Gates"]

    P3 --> P3_3["3.3 Telemetry & Optimization"]
    P3_3 --> P3_3A["Tracing (OpenTelemetry / Langfuse)"]
    P3_3 --> P3_3B["Per-Stage Latency & Cost Tracking"]
    P3_3 --> P3_3C["Semantic Caching"]

    P4 --> P4_1["4.1 Explicit Control Loops"]
    P4_1 --> P4_1A["State Machines vs. Black-Box Loops"]
    P4_1 --> P4_1B["Max-Step Budgets & Loop Detection"]
    P4_1 --> P4_1C["Persistent State (SQLite / Postgres)"]

    P4 --> P4_2["4.2 Tool & Context Hygiene"]
    P4_2 --> P4_2A["Context Window Compaction"]
    P4_2 --> P4_2B["Graceful Tool Error Recovery"]

    P4 --> P4_3["4.3 Safety & Guardrails"]
    P4_3 --> P4_3A["Read-Only vs. Mutating Tool Split"]
    P4_3 --> P4_3B["Human-in-the-Loop Approval Gates"]
    P4_3 --> P4_3C["Indirect Prompt Injection Isolation"]

    P5 --> P5_1["5.1 Practical ML Internals"]
    P5_1 --> P5_1A["Attention Scaling, KV-Cache & Context Rot"]
    P5_1 --> P5_1B["Quantization (FP16 vs. INT8/INT4)"]
    P5_1 --> P5_1C["LoRA & Embedding Fine-Tuning"]

    P5 --> P5_2["5.2 Packaging & Resilience"]
    P5_2 --> P5_2A["Multi-Stage Docker Builds"]
    P5_2 --> P5_2B["Queue Backpressure & Failover"]

    P5 --> P5_3["5.3 Load Testing & Capacity"]
    P5_3 --> P5_3A["Probabilistic Load Testing (k6 / Locust)"]
    P5_3 --> P5_3B["Unit Cost Modeling per 1k Requests"]
```