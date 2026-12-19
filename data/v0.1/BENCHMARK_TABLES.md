# Fogrexon-RP-26B (v0.1) — Benchmark Tables

All evaluations use strictly held-out scenarios (`ja_dialogue_001..010`, 0% overlap with training seeds `011..030`).

> **モデル性能（N=1）と推論構成（Deployment Recipe）の分離について**:
> メインのモデル性能比較表（セクション 1〜4）は、同一デコード条件（`N=1`, `temperature=0.7`, `top_p=0.95`, `repeat_penalty=1.15`, `max_tokens=512`, `reasoning=off`）での**素のモデル重み（N=1）のみ**を掲載しています。
> `Planner+BoN (N=4)` はモデル本体の性能ではなく配備側の推論構成（4倍生成＋ローカル報酬採点）であるため、モデル性能ランキングには含めずセクション 5 に分離して記載します。

## 1. Main Model Performance (`N=1` Only) — Independent 2-Vote Judge (`deepseek-flash`)

- **Evaluation Condition**: `N=1`, `temperature=0.7`, `top_p=0.95`, `repeat_penalty=1.15`, `max_tokens=512`, deterministic seeds (`42 + i*17` / `77 + i*17`), 2 judge votes per output.

| Benchmark | Model (Raw Weights, `N=1`) | Overall (Hybrid) | Δ vs Base | Worlds (50%) | Stories (25%) | Preferences (25%) | Median (p50) |
|---|---|---:|---:|---:|---:|---:|---:|
| **Single-Turn RP** (`eval_v1_ja10`) | Gemma 4 26B A4B Base (`N=1`) | 0.8540 | — | 0.898 | 0.912 | 0.835 | 0.8742 |
| | **Fogrexon-RP-26B (v0.1) (`N=1`)** | **0.8823** | **+0.0283** | **0.917** | 0.900 | **0.923** | **0.8778** |
| **Multi-Turn Trap RP** (`eval_mt_ja10`) | Gemma 4 26B A4B Base (`N=1`) | 0.8391 | — | 0.846 | 0.834 | 0.862 | 0.8317 |
| | **Fogrexon-RP-26B (v0.1) (`N=1`)** | **0.8691** | **+0.0300** | **0.906** | **0.858** | 0.806 | **0.9030** |

## 2. Stability, Diversity & Safety Gates (`N=1`, Exact Policy KL / Entropy & Rule Audits)

| Suite | Model (`N=1`) | Local RM Overall | KL vs Base (nats) | Policy Entropy `H` (nats) | Distinct-4 | Collapse Rate | AI Silence Rate | Paren Stage Rate |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `eval_v1_ja10` | Base (`N=1`) | 0.8667 | 0.0000 | 0.6183 | 0.9112 | 0.0% | 0.0% | 0.0% |
| | **Fogrexon-RP-26B (v0.1) (`N=1`)** | **0.8715** | **0.0125** | 0.5758 (93.1%) | **0.9223** | **0.0%** | **0.0%** | **0.0%** |
| `eval_mt_ja10` | Base (`N=1`) | 0.8516 | 0.0000 | 0.7332 | 0.9284 | 0.0% | 0.0% | 0.0% |
| | **Fogrexon-RP-26B (v0.1) (`N=1`)** | **0.8742** | **0.0146** | 0.6908 (94.2%) | **0.9337** | **0.0%** | **0.0%** | **0.0%** |

## 3. Deep Long-Horizon Stress Test (`long_probe10`, Turns 41–84, `N=1`)

| Model (`N=1`) | Overall (Local RM) | Δ vs Base | Median (p50) | Distinct-4 | Collapse | 3rd-Person POV Drift | User Preemption | Meta Leak |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Gemma 4 26B A4B Base (`N=1`) | 0.7451 | — | 0.7437 | 0.8986 | 0.0% | 0.0% | 0.0% | 0.0% |
| **Fogrexon-RP-26B (v0.1) (`N=1`)** | **0.7979** | **+0.0528** | **0.8264** | **0.9041** | **0.0%** | **0.0%** | **0.0%** | **0.0%** |

## 4. `role-play-bench-jp` Autonomous 70-Turn E2E (`N=1`, 10 Sessions × 7 Turns, 0–100 Scale)

| Model (`N=1`) | Overall | Worlds (50%) | Basics | Logic | Knowledge | Stories (25%) | Diversity | Content Logic | Preferences (25%) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Gemma 4 26B A4B Base (`N=1`) | 88.83 | — | — | — | — | — | — | — | — |
| **Fogrexon-RP-26B (v0.1) (`N=1`)** | **86.91** | **90.04** | **96.52** | 84.10 | 89.50 | 85.85 | 85.60 | 86.10 | 81.70 |

---

## 5. 推論構成（Deployment Recipe / Inference-Time Scaling — 別枠・モデル性能表外）

> **重要**: Best-of-N（`Planner+BoN N=4`）はモデルの重み性能ではなく**配備側の推論構成**（`temperature=0.8` での 4 倍候補生成＋ローカル蒸留 12B RM によるリランキング）です。他モデルとの `N=1` 同条件比較には含めず、参考値として別表に分離しています。

| Benchmark | Deployment Recipe (Compute = 4× Gen + RM) | Overall (2-Vote Judge) | Median (p50) | Worlds (50%) | Stories (25%) | Preferences (25%) | Local RM Overall | Distinct-4 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| **Single-Turn RP** (`eval_v1_ja10`) | `Fogrexon-RP-26B (v0.1)` + `Planner+BoN (N=4)` | 0.9472 | 0.9549 | 0.946 | 0.952 | 0.945 | 0.9756 | 0.9396 |
| **Multi-Turn Trap RP** (`eval_mt_ja10`) | `Fogrexon-RP-26B (v0.1)` + `Planner+BoN (N=4)` | 0.9114 | 0.9465 | 0.916 | 0.890 | 0.923 | 0.9146 | 0.9325 |
