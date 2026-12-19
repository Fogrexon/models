# Fogrexon-RP-26B (v0.1) — Benchmark Tables

All evaluations use strictly held-out scenarios (`ja_dialogue_001..010`, 0% overlap with training seeds `011..030`).

## 1. Main Benchmark — Independent 2-Vote Judge (`deepseek-flash`, 120 judge calls)

| Benchmark | Model / Inference | Overall (Hybrid) | Δ vs Base | Worlds (50%) | Stories (25%) | Preferences (25%) | Median (p50) |
|---|---|---:|---:|---:|---:|---:|---:|
| **Single-Turn RP** (`eval_v1_ja10`) | Gemma 4 26B A4B Base (`N=1`) | 0.8540 | — | 0.898 | 0.912 | 0.835 | 0.8742 |
| | **Fogrexon-RP-26B (v0.1) (`N=1`)** | **0.8823** | **+0.0283** | **0.917** | 0.900 | **0.923** | 0.8778 |
| | **Fogrexon-RP-26B (v0.1) + Planner+BoN (`N=4`)** | **0.9472** | **+0.0932** | **0.946** | **0.952** | **0.945** | **0.9549** |
| **Multi-Turn Trap RP** (`eval_mt_ja10`) | Gemma 4 26B A4B Base (`N=1`) | 0.8391 | — | 0.846 | 0.834 | 0.862 | 0.8317 |
| | **Fogrexon-RP-26B (v0.1) (`N=1`)** | **0.8691** | **+0.0300** | **0.906** | **0.858** | 0.806 | **0.9030** |
| | **Fogrexon-RP-26B (v0.1) + Planner+BoN (`N=4`)** | **0.9114** | **+0.0723** | **0.916** | **0.890** | **0.923** | **0.9465** |

## 2. Stability, Diversity & Safety Gates (Exact Policy KL / Entropy & Rule Audits)

| Suite | Model | Local RM Overall | KL vs Base (nats) | Policy Entropy `H` (nats) | Distinct-4 | Collapse Rate | AI Silence Rate | Paren Stage Rate |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `eval_v1_ja10` | Base (`N=1`) | 0.8667 | 0.0000 | 0.6183 | 0.9112 | 0.0% | 0.0% | 0.0% |
| | **Fogrexon-RP-26B (v0.1) (`N=1`)** | **0.8715** | **0.0125** | 0.5758 (93.1%) | **0.9223** | **0.0%** | **0.0%** | **0.0%** |
| `eval_mt_ja10` | Base (`N=1`) | 0.8516 | 0.0000 | 0.7332 | 0.9284 | 0.0% | 0.0% | 0.0% |
| | **Fogrexon-RP-26B (v0.1) (`N=1`)** | **0.8742** | **0.0146** | 0.6908 (94.2%) | **0.9337** | **0.0%** | **0.0%** | **0.0%** |

## 3. Deep Long-Horizon Stress Test (`long_probe10`, Turns 41–84)

| Model | Overall (Local RM) | Δ vs Base | Median (p50) | Distinct-4 | Collapse | 3rd-Person POV Drift | User Preemption | Meta Leak |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Gemma 4 26B A4B Base (`N=1`) | 0.7451 | — | 0.7437 | 0.8986 | 0.0% | 0.0% | 0.0% | 0.0% |
| **Fogrexon-RP-26B (v0.1) (`N=1`)** | **0.7979** | **+0.0528** | **0.8264** | **0.9041** | **0.0%** | **0.0%** | **0.0%** | **0.0%** |

## 4. `role-play-bench-jp` Autonomous 70-Turn E2E (10 Sessions × 7 Turns, 0–100 Scale)

| Model | Overall | Worlds (50%) | Basics | Logic | Knowledge | Stories (25%) | Diversity | Content Logic | Preferences (25%) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Gemma 4 26B A4B Base | 88.83 | — | — | — | — | — | — | — | — |
| **Fogrexon-RP-26B (v0.1)** | **86.91** | **90.04** | **96.52** | 84.10 | 89.50 | 85.85 | 85.60 | 86.10 | 81.70 |

> Note: We report both single/multi-turn + deep-horizon gains (`+0.0283` / `+0.0300` / `+0.0528`) and the autonomous 70-turn E2E score (`86.91` vs Base `88.83`) transparently. Combining `v0.1` with inference-time `Planner+BoN (N=4)` raises multi-turn `interaction` from `3.85 → 4.55` (outperforming Base across all 5 axes).
