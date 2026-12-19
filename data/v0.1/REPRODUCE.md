# Reproduction & Usage Guide — Fogrexon-RP-26B-JA (v0.1) (`Fogrex/fogrexon-rp-26b-ja`)

## 1. Quickstart Inference (`llama.cpp` GGUF LoRA — Recommended)

### Prerequisites
- Base GGUF: `google/gemma-4-26B-A4B-it` QAT Q4_0 (`gemma4-26b-a4b-it-qat-q4_0.gguf`, `14.44 GB`)
- Adapter: `model/fogrexon-rp-26b-ja-v0.1-lora.gguf` (`22.99 MB`)
- Chat template: `model/gemma4_chat_template.jinja`
- Hardware: Single 16 GB VRAM GPU (e.g., RTX 5060 Ti 16 GB; full offload `-ngl 99`)

### Launch OpenAI-Compatible Server
```bash
llama-server \
  -m /path/to/gemma4-26b-a4b-it-qat-q4_0.gguf \
  --lora ./model/fogrexon-rp-26b-ja-v0.1-lora.gguf \
  --chat-template-file ./model/gemma4_chat_template.jinja \
  --jinja --reasoning off \
  -ngl 99 -c 8192 -np 1 -ctk q8_0 -ctv q8_0 \
  --host 127.0.0.1 --port 8080
```

### Recommended Sampling Parameters
- `temperature: 0.7`
- `top_p: 0.95`
- `repeat_penalty: 1.15`
- `max_tokens: 512`
- Use the Japanese role-play system prompt template in `configs/training_config.yaml`.

---

## 2. PyTorch / PEFT Loading (Transformers)

```python
import torch
from peft import PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer

base_id = "google/gemma-4-26B-A4B-it"
tokenizer = AutoTokenizer.from_pretrained(base_id)
base_model = AutoModelForCausalLM.from_pretrained(
    base_id, torch_dtype=torch.bfloat16, device_map="auto"
)
model = PeftModel.from_pretrained(base_model, "./model/peft_adapter")
# Optional: merge_and_unload() if exporting standalone weights
```

---

## 3. Reproducing Training (Single 16 GB GPU, Zero Paid API)

All hyperparameters and pipeline details are pinned in `configs/training_config.yaml`:

1. **Base Model & Quantization**: Load `google/gemma-4-26B-A4B-it` with NF4 dense linear layers (`bitsandbytes`, `bfloat16` compute) + INT4-g64 MoE experts (14 layers on GPU, remaining pinned CPU offload) + PEFT LoRA (`r=16, lora_alpha=32, target_modules=[q_proj, k_proj, v_proj, o_proj]`). Peak VRAM: **10.30 GiB**.
2. **Data & Local RM Scoring**:
   - Strictly hold out `ja_dialogue_001..010` from `Fogrexon/role-play-bench-jp`.
   - Synthesize 3 × 100-turn situated reenactment sessions on train seeds (`011..030`) with M=20 Script Doctor rewrites and 4-axis diversity; extract 20 multi-turn prompts (6-turn window) + 20 single-turn prompts (`40 × G=4 = 160` on-policy rollouts).
   - Score deterministically (`t=0.0, seed=42, ctx_size=8192`) with the local distilled 12B RM + rule gate, then run the 3-stage causal preference pipeline (stratified length debiasing → `min_group_std=0.015` denoising → quality floor blocking broken-but-preferred candidates).
3. **1-Epoch Balanced 50:50 GRPO Update**:
   - Interleave 14 single-turn + 14 multi-turn groups (`28` steps total, `MAX_SEQ_LEN=2560`, `lr=1.5e-5`, `kl_beta=0.06`, `eps_clip=0.2`, `max_step_kl_guard=0.08`, `AdamW8bit`, `seed=42`).
   - Training runtime: **~22.2 minutes** (`1,331.6s`) on a single RTX 5060 Ti 16 GB.
4. **Export GGUF LoRA**: Convert `peft_adapter/` via `llama.cpp/convert_lora_to_gguf.py` against the base HF config.

---

## 4. Reproducing Benchmarks

1. Verify file integrity with `sha256sum -c SHA256SUMS.txt`.
2. Run held-out inference on `eval_v1_ja10` (`seed = 42 + i*17`), `eval_mt_ja10` (`seed = 77 + i*17`), and `long_probe10` (`seed = 500 + i*17`) in a **separate fresh process** after training (full 16 GB VRAM).
3. Score with `Fogrexon/role-play-bench-jp` / local 12B RM (`ctx_size=8192, t=0.0`) and/or independent 2-vote Judge (DeepSeek V4.1 Flash 1214), then compute exact policy entropy `H` and KL divergence against the disabled-adapter base model.
4. Compare against `benchmarks/BENCHMARK_TABLES.md` and `benchmarks/raw/`.
