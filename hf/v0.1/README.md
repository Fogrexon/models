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
---

# Fogrexon-RP-26B-JA (v0.1)

**[日本語](#日本語) | [English](#english)** · [Release](https://fogrexon.github.io/models/releases/v0.1/) · [Config](https://fogrexon.github.io/models/models/fogrexon-rp-26b-ja/)

![Fogrexon-RP-26B-JA (v0.1) MiniMax role-play-bench Evaluation Status](./assets/benchmark.png)

---

## 日本語

### 概要
**日本語ロールプレイ特化（Japanese-only role-play）**の LoRA アダプタ。`google/gemma-4-26B-A4B-it` を 1-epoch GRPO で調整。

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

MiniMax `role-play-bench` プロトコル（100ターン自己対戦・20ターン区切りの NPC 側 6 軸採点・N=1 生重み）で評価中です。結果が揃い次第、以下の表と画像を差し替えます。

| Model (N=1) | Overall | Worlds | Basics | Logic | Knowledge | Stories | Diversity | Content Logic | Preferences (Interaction) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Base (`google/gemma-4-26B-A4B-it`) | 評価中 | 評価中 | 評価中 | 評価中 | 評価中 | 評価中 | 評価中 | 評価中 | 評価中 |
| **Fogrexon-RP-26B-JA (v0.1)** | 評価中 | 評価中 | 評価中 | 評価中 | 評価中 | 評価中 | 評価中 | 評価中 | 評価中 |

評価設定: [`benchmarks/benchmark_config.yaml`](./benchmarks/benchmark_config.yaml)。開発時の内部チェックログ（ベンチマークではない）は [`benchmarks/raw/dev/`](./benchmarks/raw/dev/) に別途保管しています。

### 学習レシピ
- NF4 dense + INT4-g64 MoE（RTX 5060 Ti 16 GB、10.30 GiB、外部 API 0）
- 自己対戦 100T×3（`011..030`）＋Script Doctor 53 件＋ローカル 12B RM＋3 段選好フィルタ
- 1-epoch 50:50 GRPO（28 steps, `lr=1.5e-5`, `kl_beta=0.06`）— [`training_config.yaml`](./configs/training_config.yaml) / [`REPRODUCE.md`](./REPRODUCE.md)

### 制限事項
- 別途ベースモデル `google/gemma-4-26B-A4B-it` が必要。
- 日本語ロールプレイ用途に特化。MiniMax `role-play-bench` プロトコル（100ターン自己対戦）による公式ベンチマークは評価中。

### ライセンス
ベースモデル: `google/gemma-4-26B-A4B-it`（Apache-2.0）。本アダプタも [Apache-2.0](https://www.apache.org/licenses/LICENSE-2.0) で配布します。ベースモデルの著作権表示は [`NOTICE`](./NOTICE) に記載しています。

---

## English

### Overview
**Japanese-only role-play model** (LoRA adapter) trained on `google/gemma-4-26B-A4B-it` via 1-epoch GRPO.

### Model Details
- **Base / Method**: `google/gemma-4-26B-A4B-it` (26B/4B MoE), LoRA (`r=16, α=32`, `q/k/v/o`)
- **Files**: GGUF `22.99 MB` (`3dc41ae6…`), PEFT `45.99 MB` (`b72df050…`), Jinja template ([`SHA256SUMS.txt`](./SHA256SUMS.txt))

### Usage
`temp=0.7`, `top_p=0.95`, `repeat_penalty=1.15`, `max_tokens=512` (16 GB VRAM). SillyTavern presets & 3 V2 character cards are bundled ([`sillytavern/SETUP_GUIDE.md`](./sillytavern/SETUP_GUIDE.md)); see snippets above.

### Evaluation

Evaluation under the MiniMax `role-play-bench` protocol (100-turn self-play, 20-turn chunks, NPC-side 6-axis scoring, N=1 raw weights) is currently in progress. This table and chart will be populated once the full 100-turn results are finalized.

| Model (N=1) | Overall | Worlds | Basics | Logic | Knowledge | Stories | Diversity | Content Logic | Preferences (Interaction) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Base (`google/gemma-4-26B-A4B-it`) | In progress | In progress | In progress | In progress | In progress | In progress | In progress | In progress | In progress |
| **Fogrexon-RP-26B-JA (v0.1)** | In progress | In progress | In progress | In progress | In progress | In progress | In progress | In progress | In progress |

Config: [`benchmarks/benchmark_config.yaml`](./benchmarks/benchmark_config.yaml). Internal development check logs (not public benchmarks) are archived separately under [`benchmarks/raw/dev/`](./benchmarks/raw/dev/).

### Training Recipe
- NF4 dense + INT4-g64 MoE (RTX 5060 Ti 16 GB, 10.30 GiB, 0 paid API tokens)
- 3×100T local self-play (`011..030`) + 53 Script Doctor rewrites + local 12B RM + 3-stage filter
- 1-epoch 50:50 GRPO (28 steps, `lr=1.5e-5`, `kl_beta=0.06`) — [`training_config.yaml`](./configs/training_config.yaml) / [`REPRODUCE.md`](./REPRODUCE.md)

### Limitations
- Requires separate `google/gemma-4-26B-A4B-it` base weights.
- Tuned for Japanese role-play use. 100-turn self-play benchmark evaluation under the MiniMax `role-play-bench` protocol is currently in progress.

### License
Base model: `google/gemma-4-26B-A4B-it` (Apache-2.0). This adapter is also distributed under [Apache-2.0](https://www.apache.org/licenses/LICENSE-2.0). See [`NOTICE`](./NOTICE) for base model copyright attribution.
