# Hands-on · compare RAG vs LoRA and QLoRA memory in your terminal

This is optional. Run the snippet below with `python3` to inspect LoRA parameter reduction and
the VRAM difference between full finetuning and 4-bit QLoRA on a 7B-class model.

```sh
python3 - <<'PY'
base_params = 7_000_000_000
num_layers = 32
hidden_dim = 4096
matrices_per_layer = 4  # q, k, v, o projections

for rank in (4, 8, 16, 64):
    adapter_params = num_layers * matrices_per_layer * rank * (hidden_dim + hidden_dim)
    pct = 100.0 * adapter_params / base_params
    qlora_weights_gb = (base_params * 0.5) / 1e9
    qlora_opt_gb = (adapter_params * 8) / 1e9
    full_opt_gb = (base_params * 8) / 1e9
    print(
        f"r={rank:2d} | adapter={adapter_params / 1e6:5.2f}M ({pct:.3f}%) "
        f"| QLoRA weights+opt={qlora_weights_gb + qlora_opt_gb:.2f} GB "
        f"| Full opt alone={full_opt_gb:.1f} GB"
    )
PY
```

Expect `r=8` to use around `8.39M` trainable parameters (`0.120%` of 7B) and under `3.6 GB` for
4-bit weights plus AdamW optimizer states, compared to `56.0 GB` for full-parameter optimizer states alone.

- [ ] Run the script and note how rank scales adapter parameters linearly.
- [ ] Change `matrices_per_layer` from `4` to `7` (adding MLP projections) and inspect the new percentage.
- [ ] Increase `base_params` to `70_000_000_000` and see why QLoRA enables single-node tuning.
