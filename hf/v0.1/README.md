---
license: apache-2.0
base_model: google/gemma-4-26B-A4B-it
language:
  - ja
pipeline_tag: text-generation
library_name: peft
tags:
  - fogrexon
  - gemma
  - gemma4
  - roleplay
  - japanese
  - ja
  - grpo
  - reinforcement-learning
  - lora
  - gguf
model-index:
  - name: Fogrexon-RP-26B-JA (v0.1)
    results:
      - task:
          type: text-generation
          name: Japanese Roleplay Evaluation (N=1 Raw Weights)
        dataset:
          name: Fogrexon Held-Out RP Eval (eval_v1_ja10 / eval_mt_ja10 / long_probe10)
          type: fogrexon-rp-eval-v0.1
        metrics:
          - name: Single-Turn RP Hybrid Overall (N=1, Independent 2-Vote Judge)
            type: hybrid_score
            value: 0.8823
          - name: Multi-Turn Trap RP Hybrid Overall (N=1, Independent 2-Vote Judge)
            type: hybrid_score
            value: 0.8691
          - name: Deep Long-Horizon Probe Turns 41-84 (N=1, Local 12B RM)
            type: hybrid_score
            value: 0.7979
          - name: role-play-bench-jp 70-Turn Autonomous E2E (N=1)
            type: score_100
            value: 86.91
---

# Fogrexon-RP-26B-JA (v0.1)

**[日本語](#日本語) | [English](#english)** · [Release](https://fogrexon.github.io/models/releases/v0.1/) · [Config](https://fogrexon.github.io/models/models/fogrexon-rp-26b-ja/)

![Fogrexon-RP-26B-JA (v0.1) N=1 Benchmark](./assets/benchmark.png)

---

## 日本語

### 概要
**日本語ロールプレイ特化（Japanese-only role-play）**の LoRA アダプタ。`google/gemma-4-26B-A4B-it` を 1-epoch GRPO で調整（ゲート 15/15 PASS）。

### モデル詳細
- **ベース / 手法**: `google/gemma-4-26B-A4B-it`（26B/4B MoE）、LoRA (`r=16, α=32`, `q/k/v/o`)
- **ファイル**: GGUF `22.99 MB` (`3dc41ae6…`), PEFT `45.99 MB` (`b72df050…`), Jinja テンプレート（[`SHA256SUMS.txt`](./SHA256SUMS.txt)）

### 使い方
`temp=0.7`, `top_p=0.95`, `repeat_penalty=1.15`, `max_tokens=512`（16 GB VRAM）。SillyTavern 用プリセット・V2 キャラカード 3 枚も同梱（[`sillytavern/SETUP_GUIDE.md`](./sillytavern/SETUP_GUIDE.md)）。

```bash
llama-server -m gemma4-26b-a4b-it-qat-q4_0.gguf \
  --lora ./model/fogrexon-rp-26b-ja-v0.1-lora.gguf \
  --chat-template-file ./model/gemma4_chat_template.jinja \
  --jinja --reasoning off -ngl 99 -c 8192 -ctk q8_0 -ctv q8_0
```

```python
from peft import PeftModel
from transformers import AutoModelForCausalLM
base = AutoModelForCausalLM.from_pretrained("google/gemma-4-26B-A4B-it", torch_dtype="auto", device_map="auto")
model = PeftModel.from_pretrained(base, "Fogrex/fogrexon-rp-26b-ja", subfolder="model/peft_adapter")
```

### 評価

| ベンチマーク | Base (N=1) | **v0.1 (N=1)** | Δ | p50 |
| --- | ---: | ---: | ---: | ---: |
| 単ターン RP (`eval_v1_ja10`, 2票) | 0.8540 | **0.8823** | +0.0283 | 0.8778 |
| 多ターン罠 (`eval_mt_ja10`, 2票) | 0.8391 | **0.8691** | +0.0300 | 0.9030 |
| 深部 41–84T (`long_probe10`, 12B RM) | 0.7451 | **0.7979** | +0.0528 | 0.8264 |
| `role-play-bench-jp` 70T E2E | **88.83** | 86.91 | -1.92 | N/A |

| 70T E2E 内訳 (0–100) | Overall | Worlds | Basics | Logic | Knowledge | Stories | Diversity | Content Logic | Prefs |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Base (N=1) | **88.83** | **91.55** | 96.16 | **88.20** | **90.30** | **85.90** | 84.90 | **86.90** | **86.30** |
| **v0.1 (N=1)** | 86.91 | 90.04 | **96.52** | 84.10 | 89.50 | 85.85 | **85.60** | 86.10 | 81.70 |

*N=1 raw weights（ホールドアウト `001..010`、KL `0.0125/0.0146`、崩壊 `0.0%`、Distinct-4 `0.9223/0.9337`）。base evaluations: 10 sessions, role-play-bench-jp（`Overall=0.5*Worlds+0.25*Stories+0.25*Prefs`, `Worlds=mean(Basics,Logic,Knowledge)`, `Stories=mean(Diversity,Content Logic)`）。Planner+BoN は配備オプションでありモデル本体ではありません。*

| 推論構成（Deployment Recipe） | Overall (2票) | p50 | Distinct-4 |
| --- | ---: | ---: | ---: |
| `eval_v1_ja10` + `Planner+BoN (N=4)` | 0.9472 | 0.9549 | 0.9396 |
| `eval_mt_ja10` + `Planner+BoN (N=4)` | 0.9114 | 0.9465 | 0.9325 |

生データ 13 本: [`benchmarks/`](./benchmarks/)

### 学習レシピ
- NF4 dense + INT4-g64 MoE（RTX 5060 Ti 16 GB、10.30 GiB、外部 API 0）
- 自己対戦 100T×3（`011..030`）＋Script Doctor 53 件＋ローカル 12B RM＋3 段選好フィルタ
- 1-epoch 50:50 GRPO（28 steps, `lr=1.5e-5`, `kl_beta=0.06`）— [`training_config.yaml`](./configs/training_config.yaml) / [`REPRODUCE.md`](./REPRODUCE.md)

### 制限事項
- 別途ベースモデル `google/gemma-4-26B-A4B-it` が必要。
- 日本語ロールプレイ用途に特化。自律 70T E2E は `86.91`（Base `88.83`）。

### ライセンス
ベースモデル: `google/gemma-4-26B-A4B-it`（Apache-2.0）。本アダプタも [Apache-2.0](https://www.apache.org/licenses/LICENSE-2.0) で配布します。ベースモデルの著作権表示は [`NOTICE`](./NOTICE) に記載しています。

---

## English

### Overview
**Japanese-only role-play model** (LoRA adapter) trained on `google/gemma-4-26B-A4B-it` via 1-epoch GRPO (15/15 gates PASS).

### Model Details
- **Base / Method**: `google/gemma-4-26B-A4B-it` (26B/4B MoE), LoRA (`r=16, α=32`, `q/k/v/o`)
- **Files**: GGUF `22.99 MB` (`3dc41ae6…`), PEFT `45.99 MB` (`b72df050…`), Jinja template ([`SHA256SUMS.txt`](./SHA256SUMS.txt))

### Usage
`temp=0.7`, `top_p=0.95`, `repeat_penalty=1.15`, `max_tokens=512` (16 GB VRAM). SillyTavern presets & 3 V2 character cards are bundled ([`sillytavern/SETUP_GUIDE.md`](./sillytavern/SETUP_GUIDE.md)); see snippets above.

### Evaluation

| Benchmark | Base (N=1) | **v0.1 (N=1)** | Δ | p50 |
| --- | ---: | ---: | ---: | ---: |
| Single-Turn RP (`eval_v1_ja10`, 2-Vote) | 0.8540 | **0.8823** | +0.0283 | 0.8778 |
| Multi-Turn Trap (`eval_mt_ja10`, 2-Vote) | 0.8391 | **0.8691** | +0.0300 | 0.9030 |
| Deep Turns 41–84 (`long_probe10`, 12B RM) | 0.7451 | **0.7979** | +0.0528 | 0.8264 |
| `role-play-bench-jp` 70T E2E | **88.83** | 86.91 | -1.92 | N/A |

| 70T E2E Breakdown (0–100) | Overall | Worlds | Basics | Logic | Knowledge | Stories | Diversity | Content Logic | Prefs |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Base (N=1) | **88.83** | **91.55** | 96.16 | **88.20** | **90.30** | **85.90** | 84.90 | **86.90** | **86.30** |
| **v0.1 (N=1)** | 86.91 | 90.04 | **96.52** | 84.10 | 89.50 | 85.85 | **85.60** | 86.10 | 81.70 |

*N=1 raw weights (held-out `001..010`, KL `0.0125/0.0146`, collapse `0.0%`, Distinct-4 `0.9223/0.9337`); base evaluations: 10 sessions, role-play-bench-jp (`Overall=0.5*Worlds+0.25*Stories+0.25*Prefs`, `Worlds=mean(Basics,Logic,Knowledge)`, `Stories=mean(Diversity,Content Logic)`); Planner+BoN is a deployment option, not part of the model.*

| Deployment Recipe | Overall (2-Vote) | p50 | Distinct-4 |
| --- | ---: | ---: | ---: |
| `eval_v1_ja10` + `Planner+BoN (N=4)` | 0.9472 | 0.9549 | 0.9396 |
| `eval_mt_ja10` + `Planner+BoN (N=4)` | 0.9114 | 0.9465 | 0.9325 |

13 raw logs: [`benchmarks/`](./benchmarks/).

### Training Recipe
- NF4 dense + INT4-g64 MoE (RTX 5060 Ti 16 GB, 10.30 GiB, 0 paid API tokens)
- 3×100T local self-play (`011..030`) + 53 Script Doctor rewrites + local 12B RM + 3-stage filter
- 1-epoch 50:50 GRPO (28 steps, `lr=1.5e-5`, `kl_beta=0.06`) — [`training_config.yaml`](./configs/training_config.yaml) / [`REPRODUCE.md`](./REPRODUCE.md)

### Limitations
- Requires separate `google/gemma-4-26B-A4B-it` base weights.
- Tuned for Japanese role-play use. Autonomous 70T E2E scores `86.91` (Base `88.83`).

### License
Base model: `google/gemma-4-26B-A4B-it` (Apache-2.0). This adapter is also distributed under [Apache-2.0](https://www.apache.org/licenses/LICENSE-2.0). See [`NOTICE`](./NOTICE) for base model copyright attribution.
