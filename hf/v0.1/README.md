---
license: gemma
license_name: gemma
license_link: https://ai.google.dev/gemma/terms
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
  - grpo
  - reinforcement-learning
  - lora
  - gguf
model-index:
  - name: Fogrexon-RP-26B (v0.1)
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

# Fogrexon-RP-26B (v0.1)

**[日本語](#日本語) | [English](#english)**

> **Release Portal & Raw Evaluation Data**: [`https://fogrexon.github.io/models/releases/v0.1/`](https://fogrexon.github.io/models/releases/v0.1/)
> **Model Config**: [`https://fogrexon.github.io/models/models/fogrexon-rp-26b/`](https://fogrexon.github.io/models/models/fogrexon-rp-26b/)

![Fogrexon-RP-26B (v0.1) N=1 Model Performance Benchmark](./assets/benchmark.png)

---

## 日本語

### 概要

**Fogrexon-RP-26B (v0.1)** は、[`google/gemma-4-26B-A4B-it`](https://huggingface.co/google/gemma-4-26B-A4B-it) をベースに、日本語の文学的ロールプレイ（情景・所作・心情描写と自然な会話の両立、世界観・設定整合性、長距離文脈での一貫性）に向けて 1-epoch オンライン強化学習（Decoupled On-Policy GRPO）で調整した **Fogrexon** の LoRA アダプタ（GGUF LoRA + PEFT Safetensors）です。

- **ブランド / リリース**: Fogrexon (`v0.1` · 2026-12-19)
- **ベースモデル**: `google/gemma-4-26B-A4B-it`（MoE 26B 総パラメータ / 4B アクティブ）
- **配布形式**: `llama.cpp` 用 GGUF LoRA（22.99 MB）＋ PEFT Safetensors（45.99 MB）＋ チャットテンプレート（`gemma4_chat_template.jinja`）
- **事前固定評価ゲート**: **15/15 PASS**（v1.2 audit）
- **外部生成 API コスト 0 の閉ループ学習**: ローカル自己対戦（100ターン×3セッション＋20ターンごとの Script Doctor 書き直し）およびローカル蒸留 12B 報酬モデル＋3段因果選好フィルタリングを用い、単一 16 GB GPU（RTX 5060 Ti、ピーク VRAM 10.30 GiB）で学習しています。
- **ライセンス**: [Gemma Terms of Use](https://ai.google.dev/gemma/terms)

### モデル性能ベンチマーク（N=1 素の重み比較のみ）

すべての評価は学習シード（`011..030`）と完全に分離されたホールドアウト（`ja_dialogue_001..010`）において、ベースモデルと同条件（`N=1`, `temperature=0.7`, `top_p=0.95`, `repeat_penalty=1.15`, `max_tokens=512`, `reasoning=off`）で計測しています。上掲のベンチマーク表画像（`./assets/benchmark.png`）は Fogrexon リリースページ掲載画像と同一のものです。

なお、**Best-of-N（`Planner+BoN N=4`）はモデル本体の性能ではなく配備側の推論構成**（4倍生成＋ローカル報酬採点）であるため、下のメイン性能表には含めず「推論構成（Deployment Recipe）」セクションに分離して記載しています。

| ベンチマーク | モデル（素の重み `N=1`） | Overall | Δ vs Base | 中央値 (p50) | Worlds (50%) | Stories (25%) | Preferences (25%) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **単ターン RP** (`eval_v1_ja10`, 独立2票審査) | Gemma 4 26B A4B Base (`N=1`) | 0.8540 | — | 0.8742 | 0.898 | 0.912 | 0.835 |
| | **Fogrexon-RP-26B (v0.1) (`N=1`)** | **0.8823** | **+0.0283** | **0.8778** | **0.917** | 0.900 | **0.923** |
| **多ターン罠対話** (`eval_mt_ja10`, 独立2票審査) | Gemma 4 26B A4B Base (`N=1`) | 0.8391 | — | 0.8317 | 0.846 | 0.834 | 0.862 |
| | **Fogrexon-RP-26B (v0.1) (`N=1`)** | **0.8691** | **+0.0300** | **0.9030** | **0.906** | **0.858** | 0.806 |
| **深部 41〜84 ターン** (`long_probe10`, ローカル12B RM) | Gemma 4 26B A4B Base (`N=1`) | 0.7451 | — | 0.7437 | — | — | — |
| | **Fogrexon-RP-26B (v0.1) (`N=1`)** | **0.7979** | **+0.0528** | **0.8264** | — | — | — |
| **`role-play-bench-jp` 自律70ターン E2E** (0–100) | Gemma 4 26B A4B Base (`N=1`) | 88.83 | — | — | — | — | — |
| | **Fogrexon-RP-26B (v0.1) (`N=1`)** | **86.91** | -1.92 | — | 90.04 | 85.85 | 81.70 |

- **最適化安定性・安全性ゲート (`N=1`)**: KL `0.0125 / 0.0146 nats`（上限 `0.15`）、エントロピー維持率 `93.1% / 94.2%`、`Distinct-4` は単ターン・多ターン双方で向上（`0.9112 → 0.9223`, `0.9284 → 0.9337`）、崩壊率・三人称逸脱・ユーザー代弁・メタ漏れ **全 `0.0%`**。
- **既知のトレードオフ**: `role-play-bench-jp` 自律 70 ターン E2E 総合スコアは `86.91`（Base `88.83`）であり、`N=1` 単体では多ターン時の対話フック（`interaction`）がやや控えめになる場合があります。

### 推論構成（Deployment Recipe — モデル性能表とは別枠）

BoN（`Planner+BoN N=4`）はモデルではなく配備側の推論構成（`temperature=0.8` での 4 倍候補生成＋ローカル蒸留 12B 報酬モデルによるリランキング）です。推論計算量を増やせる環境での参考値として別表に示します。

| ベンチマーク | 推論構成（4×生成＋ローカルRM採点） | Overall (独立2票) | 中央値 (p50) | Worlds | Stories | Preferences | Distinct-4 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **単ターン RP** (`eval_v1_ja10`) | `Fogrexon-RP-26B (v0.1)` + `Planner+BoN (N=4)` | 0.9472 | 0.9549 | 0.946 | 0.952 | 0.945 | 0.9396 |
| **多ターン罠対話** (`eval_mt_ja10`) | `Fogrexon-RP-26B (v0.1)` + `Planner+BoN (N=4)` | 0.9114 | 0.9465 | 0.916 | 0.890 | 0.923 | 0.9325 |

詳細な表・評価設定 YAML・全 13 件の評価生データ JSONL/JSON・学習設定 YAML・再現手順はすべて本リポジトリに同梱しています：
- [`benchmarks/BENCHMARK_TABLES.md`](./benchmarks/BENCHMARK_TABLES.md)
- [`benchmarks/benchmark_config.yaml`](./benchmarks/benchmark_config.yaml)
- [`benchmarks/benchmark_summary.json`](./benchmarks/benchmark_summary.json)
- [`benchmarks/raw/`](./benchmarks/raw/)
- [`configs/training_config.yaml`](./configs/training_config.yaml)
- [`REPRODUCE.md`](./REPRODUCE.md)

### 使い方（llama.cpp GGUF LoRA — 推奨）

別途ベースモデル `google/gemma-4-26B-A4B-it`（公式 QAT Q4_0 GGUF など）を用意して起動します。単一 16 GB VRAM GPU でフルオフロード（`-ngl 99`）動作します。

```bash
llama-server \
  -m /path/to/gemma4-26b-a4b-it-qat-q4_0.gguf \
  --lora ./model/fogrexon-rp-26b-v0.1-lora.gguf \
  --chat-template-file ./model/gemma4_chat_template.jinja \
  --jinja --reasoning off \
  -ngl 99 -c 8192 -np 1 -ctk q8_0 -ctv q8_0 \
  --host 127.0.0.1 --port 8080
```

推奨サンプリングパラメータ (`N=1`):
- `temperature`: `0.7`（推論構成 `Planner+BoN N=4` 利用時は `0.8`）
- `top_p`: `0.95`
- `repeat_penalty`: `1.15`
- `max_tokens`: `512`

### PyTorch / PEFT での利用

```python
import torch
from peft import PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer

base_id = "google/gemma-4-26B-A4B-it"
tokenizer = AutoTokenizer.from_pretrained(base_id)
base_model = AutoModelForCausalLM.from_pretrained(
    base_id, torch_dtype=torch.bfloat16, device_map="auto"
)
model = PeftModel.from_pretrained(
    base_model, "Fogrex/fogrexon-rp-26b", subfolder="model/peft_adapter"
)
```

### 学習・RL 設定の要約

- **ベースモデル**: `google/gemma-4-26B-A4B-it`（NF4 dense linear + INT4-g64 MoE experts）
- **LoRA 設定**: `r=16`, `lora_alpha=32`, `lora_dropout=0.0`, `target_modules=[q_proj, k_proj, v_proj, o_proj]`
- **RL アルゴリズム**: 1-epoch Decoupled On-Policy GRPO（`lr=1.5e-5`, `kl_beta=0.06`, `eps_clip=0.2`, `max_step_kl_guard=0.08`, `max_seq_len=2560`, `AdamW8bit`, `seed=42`, 50:50 単ターン14＋多ターン14 = 28ステップ, 1,331.6秒）
- **全ハイパーパラメータ・プロンプトテンプレート**: [`configs/training_config.yaml`](./configs/training_config.yaml) および [`REPRODUCE.md`](./REPRODUCE.md) を参照してください。

### 制限事項・安全性

- **LoRA アダプタ配布**: 実行には別途ベースモデル `google/gemma-4-26B-A4B-it` が必要です。
- **対象領域**: 日本語ロールプレイに特化しており、英語・多言語や汎用コーディング/数学性能の向上は対象外です。
- **安全性**: 未成年に関わる不適切コンテンツ・違法行為・有害情報の生成を目的とした利用は禁止されます。フィクション創作であっても利用者の責任において適切に運用してください。

### ライセンス・再配布条件

本モデルは Google の `google/gemma-4-26B-A4B-it` に対する派生物（Fogrexon による事後学習済み LoRA アダプタ）であり、[Gemma Terms of Use](https://ai.google.dev/gemma/terms) および [Gemma Prohibited Use Policy](https://ai.google.dev/gemma/prohibited_use_policy) に基づき提供されます。利用・再配布にあたっては同梱の [`NOTICE`](./NOTICE) および Gemma 利用規約の条件に従ってください。

---

## English

### Overview

**Fogrexon-RP-26B (v0.1)** is a Japanese literary role-play LoRA adapter (`r=16, alpha=32`) built by **Fogrexon** on top of [`google/gemma-4-26B-A4B-it`](https://huggingface.co/google/gemma-4-26B-A4B-it) via 1-epoch Decoupled On-Policy GRPO. It is distributed in both **llama.cpp GGUF LoRA** (`22.99 MB`) and **PEFT Safetensors** (`45.99 MB`) formats alongside the chat template, complete YAML training/evaluation configs, reproduction guide, and raw JSONL evaluation logs.

- **Brand / Release**: Fogrexon (`v0.1` · 2026-12-19)
- **Base Model**: `google/gemma-4-26B-A4B-it` (MoE 26B total / 4B active)
- **Pre-Committed Evaluation Gates**: **15/15 PASS** (v1.2 audit)
- **Zero-Paid-API Closed-Loop Training**: Synthesized via local multi-turn self-play (`3 × 100` turns with M=20 Script Doctor rewrites) and scored with a local distilled 12B reward model + 3-stage causal preference filtering on a single 16 GB GPU (RTX 5060 Ti, peak VRAM `10.30 GiB`).
- **License**: [Gemma Terms of Use](https://ai.google.dev/gemma/terms)

### Model Performance Benchmarks (`N=1` Raw Weights Only)

All main model comparisons below evaluate raw `N=1` outputs under identical decoding conditions (`temperature=0.7`, `top_p=0.95`, `repeat_penalty=1.15`, `max_tokens=512`, `reasoning=off`) on strictly held-out scenarios (`ja_dialogue_001..010`, 0% overlap with training seeds `011..030`).

Note: **Best-of-N (`Planner+BoN N=4`) is a deployment-side inference recipe rather than raw model weight capability**, and is therefore excluded from the main model comparison table and reported separately under *Deployment Recipe* below.

| Benchmark | Model (Raw Weights, `N=1`) | Overall | Δ vs Base | Median (p50) | Worlds (50%) | Stories (25%) | Preferences (25%) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **Single-Turn RP** (`eval_v1_ja10`, 2-Vote Judge) | Gemma 4 26B A4B Base (`N=1`) | 0.8540 | — | 0.8742 | 0.898 | 0.912 | 0.835 |
| | **Fogrexon-RP-26B (v0.1) (`N=1`)** | **0.8823** | **+0.0283** | **0.8778** | **0.917** | 0.900 | **0.923** |
| **Multi-Turn Trap RP** (`eval_mt_ja10`, 2-Vote Judge) | Gemma 4 26B A4B Base (`N=1`) | 0.8391 | — | 0.8317 | 0.846 | 0.834 | 0.862 |
| | **Fogrexon-RP-26B (v0.1) (`N=1`)** | **0.8691** | **+0.0300** | **0.9030** | **0.906** | **0.858** | 0.806 |
| **Deep Long-Horizon** (`long_probe10`, Turns 41–84, Local RM) | Gemma 4 26B A4B Base (`N=1`) | 0.7451 | — | 0.7437 | — | — | — |
| | **Fogrexon-RP-26B (v0.1) (`N=1`)** | **0.7979** | **+0.0528** | **0.8264** | — | — | — |
| **`role-play-bench-jp` 70-Turn E2E** (0–100, Autonomous) | Gemma 4 26B A4B Base (`N=1`) | 88.83 | — | — | — | — | — |
| | **Fogrexon-RP-26B (v0.1) (`N=1`)** | **86.91** | -1.92 | — | 90.04 | 85.85 | 81.70 |

- **Stability & Diversity (`N=1`)**: Policy KL `0.0125 / 0.0146 nats` (gate `≤ 0.15`), entropy retention `93.1% / 94.2%`, `Distinct-4` improved on both held-out sets (`0.9112 → 0.9223`, `0.9284 → 0.9337`), and `0.0%` collapse / 3rd-person POV drift / user preemption / meta leak.
- **Honest Trade-off**: On autonomous 70-turn `role-play-bench-jp` E2E, `v0.1 (N=1)` scores `86.91` vs `88.83` for Base.

### Deployment Recipe (Inference-Time Scaling — Separate from Model Ranking)

Best-of-N (`Planner+BoN N=4`) is a deployment-side inference recipe (`4×` candidate generation at `temp=0.8` + local distilled 12B RM reranking), not raw weight performance. Results are shown separately for deployment reference:

| Benchmark | Deployment Recipe (4× Gen + Local RM) | Overall (2-Vote Judge) | Median (p50) | Worlds | Stories | Preferences | Distinct-4 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **Single-Turn RP** (`eval_v1_ja10`) | `Fogrexon-RP-26B (v0.1)` + `Planner+BoN (N=4)` | 0.9472 | 0.9549 | 0.946 | 0.952 | 0.945 | 0.9396 |
| **Multi-Turn Trap RP** (`eval_mt_ja10`) | `Fogrexon-RP-26B (v0.1)` + `Planner+BoN (N=4)` | 0.9114 | 0.9465 | 0.916 | 0.890 | 0.923 | 0.9325 |

### Artifacts & Checksums

| File | Format | Size | SHA-256 |
| --- | --- | ---: | --- |
| `model/fogrexon-rp-26b-v0.1-lora.gguf` | `llama.cpp` GGUF LoRA | 22.99 MB | `3dc41ae623ab13fef0b5cb8162f2ff7e0ea6a2a302e2b75de04ddd91b7b9fd9c` |
| `model/peft_adapter/adapter_model.safetensors` | PEFT LoRA Safetensors | 45.99 MB | `b72df05074a699bec1004c7ae83b194e504805ba9ea33efd052335275d3b2941` |
| `model/peft_adapter/adapter_config.json` | PEFT Config | 1.2 KB | `7c90013d907bae1cf83978df799d810ab95d0e91c1aae7df27bbdbd8dba7a4b7` |
| `model/gemma4_chat_template.jinja` | Jinja Chat Template | 19 KB | `83f45ed885b41b6d379d78eaa36d28983ff994381f6fbd71c19c022f3329185f` |

Full checksums for every bundled file are listed in [`SHA256SUMS.txt`](./SHA256SUMS.txt).

### Usage & Reproduction

See the `llama-server` and `transformers + peft` snippets in the Japanese section above, and refer to [`REPRODUCE.md`](./REPRODUCE.md), [`configs/training_config.yaml`](./configs/training_config.yaml), and [`benchmarks/benchmark_config.yaml`](./benchmarks/benchmark_config.yaml) for end-to-end training and evaluation reproduction.

### Limitations & Safety

- **Adapter Only**: Requires the separate base weights `google/gemma-4-26B-A4B-it` (official QAT Q4_0 GGUF or Hugging Face checkpoint).
- **Language Scope**: Tuned specifically for Japanese literary role-play; not intended to improve English/multilingual chat, coding, or math benchmarks.
- **Safety**: Do not use to generate harmful, illegal, or non-consensual content, or any inappropriate content involving minors. Users are responsible for safe deployment.

### License & Attribution

Gemma is provided under and subject to the [Gemma Terms of Use](https://ai.google.dev/gemma/terms).
This model is a modified derivative of `google/gemma-4-26B-A4B-it` created by **Fogrexon**. By downloading, using, or redistributing these weights, you agree to comply with the [Gemma Terms of Use](https://ai.google.dev/gemma/terms) and the [Gemma Prohibited Use Policy](https://ai.google.dev/gemma/prohibited_use_policy), and to retain the bundled [`NOTICE`](./NOTICE) file.
