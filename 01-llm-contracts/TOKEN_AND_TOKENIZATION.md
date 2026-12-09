# Token and Tokenization

- LLMSs do no read strings or characters. They process **tokens.**
- In English prose, **1 token is typically ~4 characters or ~0.75 words.**
  - Because of that, numbers might get split unpredictably. `1000` might be 1 token, while `10482` might split into 104 and 82. This is one of the reason LLMs struggle with multi-digit arithmetic without tools.
- A model's context window (e.gx., `128k` or `200k` tokens) covers both `input_tokens + output_tokens`. If your prompt takes `125k` tokens on a `128k` model, the model has at most `3k` tokens left to reply before truncating.

## Tokenizers

- A tokenizer is a deterministic preprocessing and postprocessing layer sitting between raw `UTF-8` strings and an LLM's neural network. 
- Because neural networks only operate on fixed-size tensors of numbers, not variable-length strings, the **tokenizer converts text into a sequence of integer IDs (`encode`) and converts generated integer IDs back into human-readable text (`decode`).**

- Modern LLMs generally use `Byte-Pair Encoding` (BPE) or byte-level BPE (like tiktoken / SentencePiece):

### Why note character or words as tokens?

Tokenizer design balances two competing constraints
1. Sequence length (which drives quadratic attention compute and latency) and 
2. vocabulary size (which drives embedding table memory and output softmax cost).

- **Character-level tokenization (vocab ~256 bytes):** 
  - Tiny vocabulary, handles any spelling, but word `engineering` becomes 11 tokens. 
  - Context windows fill up immediately and models struggle to learn high-level semantics across long character chains.
- **Word-level tokenization (vocab 500k+):** 
  - Compact sequences, but explodes on plurals, conjugations (`run`, `running`, `ran`), typos, compound identifiers (`getUserById`), and unseen words (forcing `<UNK>` unknown-token failures).
- **Subword tokenization (The standard):** 
  - Keeps frequent words intact as single tokens (`function`, ` return`), while splitting rare words, numbers, and code identifiers into reusable pieces (`token`, `ization`).

### How model tokenizers work under the hood?

Most modern LLMs use **[Byte-Level Byte-Pair Encoding](https://huggingface.co/learn/llm-course/en/chapter6/5)** (`BPE`) (used in `OpenAI`'s `tiktoken`, `Llama 3`, `Qwen`) or **Unigram / SentencePiece** (used in `Gemma`, `Mistral`, `T5`).

### Inference Encoding (At Runtime)

When we send a string to an LLM API:

- Normalize Unicode (optional, depending on tokenizer—e.g., NFC normalization) and apply pre-tokenization regex rules.
- Convert each chunk into UTF-8 bytes.
- Iteratively apply the learned merge rules in priority order until no valid pairs remain.
- Map each resulting subword piece to its integer ID ([9906, 1917]), which indexes directly into the model's embedding matrix (`vocab_size × hidden_dim`).

## Spacial Control Tokens

Alongside normal text tokens, every tokenizer reserves special tokens that act as structural framing for the model:

- **Sequence boundaries:** `<|begin_of_text|>`, `<|end_of_text|>` (tells the inference engine when generation is complete, triggering `finish_reason="stop"`).
- **Chat / Role markers:** `<|start_header_id|>system<|end_header_id|>`, `<|im_start|>user`, `<|im_end|>`. When you pass a messages list to a chat API, a chat template renders those dicts into one flat string wrapped in these special tokens before encoding.
- **Tool & Reasoning markers:** Dedicated tokens for `<tool_call>`, `</tool_call>`, or `<think>` blocks.

## Number Splitting & Architectural Quirks

### Digit grouping varies by tokenizer:

- `cl100k_base` (GPT-4) groups numbers into 1-to-3-digit chunks (`12345` → `123` + `45`).
- Llama 3 and Gemma split every digit individually (`1`, `2`, `3`, `4`, `5`), which generally improves arithmetic accuracy because positional digit alignment is consistent.

### Tokenizers are frozen

- Once a model is pretrained, its tokenizer cannot be changed without retraining the embedding and output projection layers. 
- Every bug or quirk in the tokenizer is permanently baked into the model.

## Minimal BPE Implementation

[See code here](/Users/sumeet/Projects/ai-engineering-notes/01-llm-contracts/projects/tokenizer)

1. Let's say our text corpus is `"banana bandana banana"`. Which in real works would be terabytes of internet text, books, and source code (discarded after tokenizer training).
2. The unique chars we shall have are `[' ', 'a', 'b', 'd', 'n']`
3. From that, we can have our vocabulary with IDs assigned to them `{0: ' ', 1: 'a', 2: 'b', 3: 'd', 4: 'n'}`
4. Iteration 1
   - Corpus is `[2, 1, 4, 1, 4, 1, 0, 2, 1, 4, 3, 1, 4, 1, 0, 2, 1, 4, 1, 4, 1]` = `[b, a, n, a, n, a, '', , b, a, n, d, n, a, '', b, a, n, a, n, a]`
   - We will have counts of frequency `{(0, 2): 2, (1, 0): 2, (1, 4): 6, (2, 1): 3, (3, 1): 1, (4, 1): 5, (4, 3): 1}`
   - `most_frequent_pair = (1, 4)` which is `(a, n)`
   - Our new `vocabulary` will be `{0: ' ', 1: 'a', 2: 'b', 3: 'd', 4: 'n', 5: 'an'}`
   - Let's apply merge rule `(a, n) -> an`
5. Iteration 2
   - After merge, new corpus will be `[2, 5, 5, 1, 0, 2, 5, 3, 5, 1, 0, 2, 5, 5, 1]` = `[b, an, an, a, '', , b, an, d, n, a, '', b, an, an, a]`
   - Counts of frequency `{(0, 2): 2, (1, 0): 2, (2, 5): 3, (3, 5): 1, (5, 1): 3, (5, 3): 1, (5, 5): 2}`
   - `most_frequent_pair = (2, 5)` which is `(b, an)`
   - Let's apply merge rule `(b, an) -> ban`
   - Our new `vocabulary` will be `{0: ' ', 1: 'a', 2: 'b', 3: 'd', 4: 'n', 5: 'an', 6: 'ban'}`
6. Iteration 3
   - After merge, new corpus will be `[6, 5, 1, 0, 6, 3, 5, 1, 0, 6, 5, 1]` = `[ban, an, a, '', , ban, d, n, a, '', ban, an, a]`
   - Counts of frequency `{(0, 6): 2, (1, 0): 2, (3, 5): 1, (5, 1): 3, (6, 3): 1, (6, 5): 2}`
   - `most_frequent_pair = (5, 1)` which is `(an, a)`
   - Let's apply merge rule `(an, a) -> ban`
   - Our new `vocabulary` will be `{0: ' ', 1: 'a', 2: 'b', 3: 'd', 4: 'n', 5: 'an', 6: 'ban', 7: 'ana'}`
7. Iteration 4
   - After merge, new corpus will be `[6, 7, 0, 6, 3, 7, 0, 6, 7]` = `[ban, ana, '', , ban, d, n, a, '', ban, ana]`
   - Counts of frequency `{(0, 6): 2, (3, 7): 1, (6, 3): 1, (6, 7): 2, (7, 0): 2}`
   - `most_frequent_pair = (6, 7)` which is `(ban, ana)`
   - Let's apply merge rule `(ban, ana) -> banana`
   - Our new `vocabulary` will be `{0: ' ', 1: 'a', 2: 'b', 3: 'd', 4: 'n', 5: 'an', 6: 'ban', 7: 'ana', 8: 'banana'}`


After merge, new corpus will be `[8, 0, 6, 3, 7, 0, 8]` = `[banana, '', ban, d, n, a, '', banana]` 
