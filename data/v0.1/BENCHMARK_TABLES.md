# Fogrexon-RP-26B-JA (v0.1) — Benchmark Tables

Held-out evaluation (`ja_dialogue_001..010`, 0% overlap with train seeds `011..030`). MiniMax `role-play-bench` is 100-turn self-play only (102 actual turns, 20-turn chunks, NPC-side scoring); `long_probe10` (Turns 41–84) is an upstream-protocol subset, `role-play-bench-jp` 70T E2E (10 sessions × 7 turns) is our Japanese port, and `eval_v1_ja10` / `eval_mt_ja10` are supplementary evaluations introduced for this release.

## 1. Supplementary (ours) — Single-Turn & Multi-Turn Trap (`N=1` Raw Weights)

| Category / Benchmark | Model (`N=1`) | Overall | Δ vs Base | Worlds | Stories | Preferences | p50 |
|---|---|---:|---:|---:|---:|---:|---:|
| **Supplementary (ours) — Single-Turn** (`eval_v1_ja10`, 2-Vote Judge) | Gemma 4 26B A4B Base | 0.8540 | N/A | 0.898 | **0.912** | 0.835 | 0.8742 |
| | **Fogrexon-RP-26B-JA (v0.1)** | **0.8823** | **+0.0283** | **0.917** | 0.900 | **0.923** | **0.8778** |
| **Supplementary (ours) — Multi-Turn Trap** (`eval_mt_ja10`, 2-Vote Judge) | Gemma 4 26B A4B Base | 0.8391 | N/A | 0.846 | 0.834 | **0.862** | 0.8317 |
| | **Fogrexon-RP-26B-JA (v0.1)** | **0.8691** | **+0.0300** | **0.906** | **0.858** | 0.806 | **0.9030** |

*N=1 raw weights (`temp=0.7, top_p=0.95, repeat_penalty=1.15, max_tokens=512, reasoning=off`); Planner+BoN is a deployment option, not part of the model.*

## 2. Stability & Safety Gates — Supplementary (ours) (`N=1`)

| Suite | Model (`N=1`) | Local RM | KL (nats) | Entropy `H` | Distinct-4 | Collapse / Silence / Paren |
|---|---|---:|---:|---:|---:|---:|
| `eval_v1_ja10` | Base | 0.8667 | 0.0000 | 0.6183 | 0.9112 | 0.0% / 0.0% / 0.0% |
| | **v0.1** | **0.8715** | **0.0125** | 0.5758 (93.1%) | **0.9223** | **0.0% / 0.0% / 0.0%** |
| `eval_mt_ja10` | Base | 0.8516 | 0.0000 | 0.7332 | 0.9284 | 0.0% / 0.0% / 0.0% |
| | **v0.1** | **0.8742** | **0.0146** | 0.6908 (94.2%) | **0.9337** | **0.0% / 0.0% / 0.0%** |

## 3. Upstream-protocol subset — Long-Horizon (`long_probe10`, Turns 41–84, `N=1`)

| Model (`N=1`) | Overall (12B RM) | Δ vs Base | p50 | Worlds | Stories | Preferences | Distinct-4 | Collapse / POV Drift / Preempt / Meta |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Base | 0.7451 | N/A | 0.7437 | 0.7913 | 0.7971 | 0.6528 | 0.8986 | 0.0% / 0.0% / 0.0% / 0.0% |
| **v0.1** | **0.7979** | **+0.0528** | **0.8264** | **0.8171** | **0.8039** | **0.7536** | **0.9041** | **0.0% / 0.0% / 0.0% / 0.0%** |

## 4. JP Port (ours) — `role-play-bench-jp` 70-Turn E2E (`N=1`, 0–100)

| Model (`N=1`) | Overall | Worlds | Basics | Logic | Knowledge | Stories | Diversity | Content Logic | Preferences |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Base | **88.83** | **91.55** | 96.16 | **88.20** | **90.30** | **85.90** | 84.90 | **86.90** | **86.30** |
| **v0.1** | 86.91 | 90.04 | **96.52** | 84.10 | 89.50 | 85.85 | **85.60** | 86.10 | 81.70 |

*base evaluations: 10 sessions × 7 turns, role-play-bench-jp (`Worlds=mean(Basics,Logic,Knowledge)`, `Stories=mean(Diversity,Content Logic)`, `Preferences=Interaction`, `Overall=0.5*Worlds+0.25*Stories+0.25*Preferences`).*

## 5. Deployment Recipe — Supplementary (ours) (`Planner+BoN N=4`, 4× Gen + Local 12B RM)

| Benchmark | Recipe | Overall (2-Vote) | p50 | Worlds | Stories | Preferences | Local RM | Distinct-4 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `eval_v1_ja10` | `v0.1` + `Planner+BoN (N=4)` | 0.9472 | 0.9549 | 0.946 | 0.952 | 0.945 | 0.9756 | 0.9396 |
| `eval_mt_ja10` | `v0.1` + `Planner+BoN (N=4)` | 0.9114 | 0.9465 | 0.916 | 0.890 | 0.923 | 0.9146 | 0.9325 |
