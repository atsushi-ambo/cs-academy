# Finetuning vs RAG and LoRA

## Why this matters

Teams often reach for finetuning when their real problem is stale knowledge—or keep stuffing 50 examples into a prompt when they actually need consistent domain formatting or compact latency. **RAG** injects fresh, cited facts at query time, while **LoRA finetuning** teaches a model compact behavioral patterns, schemas, or domain tone without retraining billions of base weights.

## Choosing between prompting, RAG, and LoRA

```text
Need volatile facts / citations?
  ├── Yes ──> Need custom behavior or strict style?
  │             ├── Yes ──> Hybrid (RAG + LoRA)
  │             └── No  ──> RAG
  └── No  ──> Need reliable style/DSL & have >= 200 examples?
                ├── Yes ──> LoRA
                └── No  ──> Prompt engineering
```

- **RAG** wins for fast-changing policies, per-tenant access control, and verifiable citations.
- **LoRA** wins for structured domain dialects, classification calibration, and cutting prompt-token overhead.
- **Hybrid (RAG + LoRA)** retrieves live context and relies on the adapter to format or reason in house style.

## How LoRA and QLoRA save memory

Instead of updating a dense weight matrix `W` of size `d_out x d_in`, **LoRA** freezes `W` and learns two thin matrices `A (r x d_in)` and `B (d_out x r)` with rank `r << min(d_in, d_out)`:

```text
W_effective = W_frozen + (alpha / r) * (B @ A)
```

In **QLoRA**, the frozen base weights are stored in 4-bit precision (`0.5` bytes/param plus small quantization scale overhead), while only the tiny LoRA adapters hold FP16/BF16 weights and AdamW optimizer states.

## Example

```python
in_dim, out_dim, rank = 4096, 4096, 8
full_params = in_dim * out_dim
lora_params = rank * (in_dim + out_dim)
print("Full:", full_params, "LoRA:", lora_params, "Ratio:", round(lora_params / full_params, 5))
```

A single `4096 x 4096` projection drops from `16,777,216` trainable parameters to `65,536`—less than `0.4%`.

## Common mistakes

- Finetuning a model on volatile product prices or daily support tickets instead of indexing them in RAG.
- Ignoring optimizer memory: full AdamW requires ~8 bytes per *trainable* parameter for momentum and variance states.
- Training too many epochs without a general held-out eval set, triggering **catastrophic forgetting**.

## At work

Always build and evaluate a RAG + prompting baseline first. Move to LoRA only after your eval suite proves that retrieval is already finding the right context and the remaining failures are formatting, tone, or domain reasoning gaps—and keep a general capability regression check alongside your task eval.

## Summary

Use RAG for fresh, citable knowledge; use LoRA for consistent behavior and low prompt overhead; and use QLoRA low-rank decomposition to train adapters inside commodity GPU memory without forgetting general skills.

### Model answer

RAG is best when answers depend on frequently changing facts, per-user permissions, or explicit citations, because updating an index is cheaper and safer than retraining weights. LoRA is best when you have curated examples and need consistent formatting, domain style, or compact prompts without stuffing many few-shot examples. Freezing the base model with LoRA shrinks trainable parameters to `r * (d_in + d_out)` per matrix, which eliminates multi-gigabyte optimizer states for the base weights.
