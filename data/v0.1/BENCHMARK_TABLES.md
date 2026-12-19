# Fogrexon-RP-26B-JA (v0.1) — Benchmark Tables

## MiniMax `role-play-bench` Protocol (100-Turn Self-Play, 20-Turn Chunks, NPC-Side 6-Axis, `N=1`, 0–100)

Status: **Evaluation in progress** (100-turn self-play re-run underway). Public benchmark reporting for this release includes only results evaluated under the MiniMax `role-play-bench` protocol; no custom single-turn or multi-turn trap suites are substituted here.

| Model (`N=1` Raw Weights) | Overall | Worlds | Basics | Logic | Knowledge | Stories | Diversity | Content Logic | Preferences (Interaction) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Gemma 4 26B A4B IT (Base) | Evaluation in progress | Pending | Pending | Pending | Pending | Pending | Pending | Pending | Pending |
| **Fogrexon-RP-26B-JA (v0.1)** | Evaluation in progress | Pending | Pending | Pending | Pending | Pending | Pending | Pending | Pending |

*Formula: `Worlds = mean(Basics, Logic, Knowledge)`, `Stories = mean(Diversity, Content Logic)`, `Preferences = Interaction`, `Overall = 0.5*Worlds + 0.25*Stories + 0.25*Preferences`.*

## Internal Development Check Logs (Not Benchmarks)

Development-time verification logs (single-turn/multi-turn trap checks, deep-turn probes, 7-turn/session E2E trials, local RM / 2-vote crosschecks, and training summaries) are preserved without deletion under [`raw/dev/`](./raw/dev/) solely for internal traceability and are **not** public benchmarks.
