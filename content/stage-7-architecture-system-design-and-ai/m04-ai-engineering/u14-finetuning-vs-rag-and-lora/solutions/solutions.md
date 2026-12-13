# Solutions

## `recommend_adaptation`

Separate *knowledge needs* (volatile facts or strict source citations -> RAG) from *behavioral needs*
(consistent domain formatting or style backed by at least 200 labeled examples -> LoRA). When both
apply, return `"hybrid"` so retrieval supplies fresh facts while the adapter enforces behavior.

## `estimate_lora_footprint`

Each adapted projection matrix replaces `hidden_dim * hidden_dim` trainable weights with two low-rank
factors `A (rank x hidden_dim)` and `B (hidden_dim x rank)`, totaling `rank * 2 * hidden_dim`
parameters per matrix. Validating `rank <= hidden_dim` and positive dimensions runs in O(1) time.

## `estimate_training_vram_gb`

Base model memory scales with `base_bits / 8` bytes per parameter (`0.5` bytes for 4-bit QLoRA), while
FP16 adapter weights (`2` bytes/param) and AdamW optimizer moments (`8` bytes/param) scale only with
trainable `adapter_params_m`. Summing weights, adapters, optimizer states, and activations runs in O(1) time.

## Next practice

- Add a quantization metadata overhead term (for example 4% extra bytes for 4-bit double-quantization scales)
- Include gradient accumulation and sequence length scaling in `activation_gb`
- Extend `recommend_adaptation` to flag when dataset size is too small for reliable LoRA generalization
