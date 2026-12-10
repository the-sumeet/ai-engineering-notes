# Sampling Controls

When an LLM finishes processing your input through its transformer layers, it does not output a word. It outputs a vector of raw, unnormalized scores called logits, one score for every single token ID in its vocabulary (e.g., 128,256 scores).

Sampling controls are the post-processing pipeline on the inference server that converts those raw logits into one chosen token ID at each generation step.

```
Raw Logits (e.g., 128,256 floats)
   │
   ▼  1. Divide by temperature
Scaled Logits
   │
   ▼  2. Softmax (convert to probabilities summing to 1.0)
Probability Distribution
   │
   ▼  3. top_p / top_k filtering (zero out low-probability tail)
Filtered Distribution
   │
   ▼  4. Weighted random draw -> 1 winning token ID
```

## Temperature

As we can see, before applying softmax, every raw logit is divided by temperature *T*.

- **T = 0.0 (Greedy Decoding):** 
  - Bypasses randomness and picks `argmax(logits)`, the single highest-scoring token.
  - Use when, JSON extraction, classification, routing, SQL/code generation, and tool calling.
- **0.1 <= T <= 0.3 (Low Variance):** 
  - Strongly favors the top token while allowing occasional near-ties to resolve naturally. 
  - Use for summarization, technical Q&A, and grounded RAG synthesis.
- **0.7 <= T <= 1.0 (High Variance):** 
  - Flattens the probability curve so 2nd, 3rd, and 4th candidates get sampled frequently. 
  - Use when brainstorming, copywriting, or generating diverse synthetic test cases.
- **T > 1.2 (Instability Zone):** 
  - Logits flatten so much that rare/nonsensical tokens win, quickly producing incoherent text.

One caveat (temperature=0.0 is nearly deterministic, not strictly bit-identical). 
- Even at temperature=0.0, hosted APIs can occasionally return slightly different outputs on identical requests. 
- Inference servers dynamically batch multiple users' requests together on GPUs, and floating-point addition is not associative `((a + b) + c != a + (b + c))`. 
- When two tokens have nearly identical logits (4.120001 vs. 4.120000), batch size variations can flip which token wins. 
- Some providers expose a seed parameter to reduce variance, though your backend should validate structure and semantics rather than relying on exact string equality.

## `top_p` (Nucleus Sampling) & `top_k`

While temperature reshapes the probability curve, `top_p` and `top_k` truncate the low-probability tail so bizarre outlier tokens cannot be picked by chance.
- **`top_p` (Nucleus Sampling, `0.0` to `1.0`):** 
  - Sorts tokens from highest probability to lowest, accumulates their probabilities until the sum reaches `p` (e.g., 0.9), and discards everything below that cutoff.
  - Why it adapts dynamically? When the model is confident ("The capital of France is" → " Paris" = 0.98), the nucleus contains only 1 token. When the model is uncertain ("My favorite food is" → many plausible foods), the nucleus widens automatically to include ~20 tokens.
- **`top_k` (Fixed Cutoff):** 
  - Keeps only the top *K* tokens (e.g., `top_k=40`) regardless of confidence. 
  - Commonly exposed in local engines (Ollama, vLLM, llama.cpp) and Gemini/Anthropic APIs, though generally omitted in OpenAI's API.
- **Production Rule:** Tune either `temperature` or `top_p`. Typically leave `top_p=1.0` (default) when setting `temperature`.

## `max_tokens`( and `max_completion_tokens`)

Because autoregressive generation loops one token at a time, an un bounded prompt or repetition bug could generate until the entire context window fills up—burning money and holding an HTTP worker open for tens of seconds.

- **Hard Output Ceiling:** 
  - `max_tokens` caps the generated tokens in a single response. 
  - Always set a realistic upper bound based on your expected schema size.
- **Reasoning Models Gotcha:** 
  - On reasoning models (OpenAI o-series / GPT-5 reasoning, Claude extended thinking, DeepSeek-R1, Gemini thinking models), `max_completion_tokens` (or total output token budget) generally covers both hidden thinking tokens and visible output tokens. 
  - If the model uses 1,800 tokens thinking and your cap is 2000, your JSON output gets cut off at 200 tokens.
- **Always Inspect `finish_reason`:** 
  - Every completion response includes a stop reason:
    - `stop` / `end_turn` → Model naturally emitted its end-of-sequence token. Safe to parse.
    - `tool_calls` → Model paused because it emitted a structured tool call for your backend to execute.
    - `length` / `max_tokens` → Truncated mid-stream. Any JSON output is likely incomplete and invalid. Treat `length` as an explicit error in your client wrapper rather than passing broken text to `json.loads()`.

