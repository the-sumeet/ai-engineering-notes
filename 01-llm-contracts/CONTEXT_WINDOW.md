# Token and Tokenization

Think of the context window as the model's working RAM for a single forward pass, not a database. 

Unlike a traditional program that can query arbitrary disk blocks in *O(1)* time, a transformer processes everything in its context window simultaneously through self-attention:
- **Total Budget Equation:** Every token you send in plus every token the model generates shares one single pool:
  - **Context limit >= Input tokens + output tokens**
- **Stateless Between Calls:** 
  - Every HTTP request to an LLM API starts with an empty context window. 
  - Multi-turn conversations only "remember" earlier messages because your backend resends the entire conversation history on every single turn, meaning token count (and cost/latency) grows linearly with every turn.


## Why "Lost in the Middle" Happens

- When researchers (Liu et al., Lost in the Middle) placed a target fact at different positions inside a long prompt (start, 25%, 50%, 75%, end), accuracy formed a sharp U-shaped curve rather than a flat line:

```commandline
Accuracy
  ▲
  │  *                                       *
  │    *                                   *
  │      *                               *
  │        *                           *
  │          *   *   *   *   *   *   *
  └────────────────────────────────────────────► Token Position
    Start             Middle                End
  (System /         (Buried Docs)        (Latest User
  Top Rules)                               Query)
 
```

Three mechanisms drive this behavior:
1. **Attention Sink & Boundary Bias:** 
   - During training, models learn to anchor attention heavily on the very first tokens (system instructions / framing) and the most recent tokens right before the generation cursor. 
   - Tokens in the interior receive lower relative attention weights.
2. **Softmax Attention Dilution:** 
   - For every output token, the model computes attention scores across all preceding tokens and normalizes them via softmax so they sum to 1.0. 
   - When you pad a prompt with 50,000 tokens of marginally relevant logs or boilerplate, those noisy tokens siphon away probability mass from the 200 tokens that contain the actual answer.

## Concrete Failure Modes When Context Grows Too Large

Even before hitting the hard token limit, stuffing the context window degrades system reliability in predictable ways:

- **Multi-Hop Reasoning Collapse:** 
  - Finding one explicit keyword in 100k tokens ("Needle in a Haystack") is easy.
  - Connecting three clues scattered across pages 12, 48, and 91 degrades much earlier (often around 32k–64k tokens depending on model family).
- **Context Distraction:** 
  - If you pass 25 retrieved chunks or 30 tool definitions when only 2 are relevant, the model frequently latches onto plausible-sounding distractors.
- **Context Clash:** When older messages or stale documents contradict newer ones in the same window, models often hedge, average the two answers, or pick the wrong version.
- **Context Poisoning:** In multi-turn sessions, if the model hallucinates a wrong assumption in Turn 2 and you keep Turn 2 in the message array, Turn 3 treats that hallucination as established ground truth and builds on it.
- **Latency & Cost Explosion:** 
  - Input prefill compute scales quadratically _O(N^2)_ with sequence length, directly spiking Time-to-First-Token (TTFT). 
  - Several providers also tier pricing, charging significantly higher per-token rates once prompts cross long-context thresholds (commonly >128k or >200k tokens).

## Practical Backend Patterns

### The "Sandwich" Prompt Architecture

- **Top (system):** Static instructions, role, and JSON schema rules (kept identical across calls so providers can reuse KV-cache).
- **Middle (user):** Retrieved context or raw data inside explicit tags (`<context>...</context>`).
- **Bottom (end of user):** The specific question plus a brief reminder of critical constraints right next to the generation boundary.

### U-Shaped Reordering of Retrieved Results:

- Do not pass retrieved chunks in plain descending order (`[1, 2, 3, 4, 5]`), which puts `#5` right at the high-attention end and `#2–#3` in the dead zone.
- Place your highest-scoring chunk at the start and second-highest at the end (`[1, 3, 5, 4, 2]`), burying the lowest-scoring chunks in the center.

### Aggressive Filtering Before Prompting:

- Strip HTML tags, navigation boilerplate, and irrelevant JSON fields deterministically before sending text to the LLM. 
- Every noise token you remove raises attention sharpness on signal tokens and cuts TTFT.

### Rolling Compaction for Multi-Turn State:

- Instead of appending infinite chat history forever, keep the last `K` turns verbatim and compress older turns into a structured state block (`verified_facts`, `user_constraints`, `pending_tasks`).
