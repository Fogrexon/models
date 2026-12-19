---
license: gemma
license_name: gemma
license_link: https://ai.google.dev/gemma/terms
base_model: {{BASE_MODEL_HF_ID}}
language:
  - ja
  - en
pipeline_tag: text-generation
library_name: {{LIBRARY_NAME}}
tags:
  - fogrexon
  - gemma
  - gemma4
  - roleplay
  - gguf
  - japanese
  - bilingual
model-index:
  - name: {{MODEL_NAME}}
    results:
      - task:
          type: text-generation
          name: Roleplay & Dialogue Evaluation
        dataset:
          name: Fogrexon Evaluation Suite ({{VERSION}})
          type: fogrexon-eval-{{VERSION}}
        metrics:
          - name: {{PRIMARY_METRIC_NAME}}
            type: {{PRIMARY_METRIC_TYPE}}
            value: {{PRIMARY_METRIC_VALUE}}
---

# {{MODEL_NAME}}

**[English](#english) | [日本語](#日本語)**

> **Release Portal & Raw Data**: [`https://fogrexon.github.io/fogrexon-releases/releases/{{VERSION}}/`](https://fogrexon.github.io/fogrexon-releases/releases/{{VERSION}}/)

---

## English

### Overview

**{{MODEL_NAME}}** is a bilingual (Japanese / English) roleplay-oriented open-weight model released by **Fogrexon**, post-trained from [`{{BASE_MODEL_HF_ID}}`](https://huggingface.co/{{BASE_MODEL_HF_ID}}).

- **Brand**: Fogrexon
- **Release Version**: `{{VERSION}}`
- **Base Model**: `{{BASE_MODEL_HF_ID}}`
- **Format / Quantizations**: {{ARTIFACTS_SUMMARY}}
- **License**: Gemma Terms of Use (`https://ai.google.dev/gemma/terms`)

### Benchmarks

![{{MODEL_NAME}} Benchmark Results](./assets/benchmark.png)

| Category | Benchmark / Metric | {{MODEL_NAME}} | Base Model | Notes |
| --- | --- | ---: | ---: | --- |
| {{BENCH_CATEGORY}} | {{BENCH_METRIC}} | **{{BENCH_SCORE}}** | {{BENCH_BASE_SCORE}} | {{BENCH_NOTES}} |

Full evaluation configuration and raw outputs are bundled in [`./eval/`](./eval/):
- [`eval/benchmark_config.json`](./eval/benchmark_config.json)
- [`eval/eval_raw.jsonl`](./eval/eval_raw.jsonl)
- [`eval/training_config.json`](./eval/training_config.json)

### Usage (llama.cpp)

```bash
llama-server \
  -m {{PRIMARY_GGUF_FILE}} \
  --ctx-size {{CTX_SIZE}} \
  --temp {{TEMP}} \
  --top-p {{TOP_P}} \
  --top-k {{TOP_K}} \
  --min-p {{MIN_P}} \
  --repeat-penalty {{REPEAT_PENALTY}} \
  --port 8080
```

Recommended sampling parameters:
- `temperature`: `{{TEMP}}`
- `top_p`: `{{TOP_P}}`
- `top_k`: `{{TOP_K}}`
- `min_p`: `{{MIN_P}}`
- `repeat_penalty`: `{{REPEAT_PENALTY}}`

### Training & RL Configuration

- **Base Model**: `{{BASE_MODEL_HF_ID}}`
- **Method**: {{TRAINING_METHOD}}
- **Adapter / Provenance**: {{PROVENANCE_NOTE}}
- **Key Hyperparameters**: See [`eval/training_config.json`](./eval/training_config.json) for full reproducible settings.

### Artifacts & Checksums

| File | Quantization | Size | SHA-256 |
| --- | --- | ---: | --- |
| `{{PRIMARY_GGUF_FILE}}` | {{PRIMARY_QUANT}} | {{PRIMARY_SIZE}} | `{{PRIMARY_SHA256}}` |

### License & Attribution

Gemma is provided under and subject to the [Gemma Terms of Use](https://ai.google.dev/gemma/terms).
This model is a modified derivative of `{{BASE_MODEL_HF_ID}}` created by Fogrexon. Use and redistribution are subject to the [Gemma Terms of Use](https://ai.google.dev/gemma/terms) and the [Gemma Prohibited Use Policy](https://ai.google.dev/gemma/prohibited_use_policy). See the bundled [`NOTICE`](./NOTICE) file.

---

## 日本語

### 概要

**{{MODEL_NAME}}** は、[`{{BASE_MODEL_HF_ID}}`](https://huggingface.co/{{BASE_MODEL_HF_ID}}) をベースに、日本語・英語のロールプレイ応答品質と一貫性を高めた **Fogrexon** のオープンウェイトモデルです。

- **ブランド**: Fogrexon
- **リリースバージョン**: `{{VERSION}}`
- **ベースモデル**: `{{BASE_MODEL_HF_ID}}`
- **配布形式**: {{ARTIFACTS_SUMMARY}}
- **ライセンス**: Gemma Terms of Use（[`https://ai.google.dev/gemma/terms`](https://ai.google.dev/gemma/terms)）

### ベンチマーク結果

上掲のベンチマーク表画像（`./assets/benchmark.png`）は、Fogrexon リリースページ掲載画像と同一のものです。
評価設定および全件の評価生データはリポジトリ内 [`./eval/`](./eval/) に同梱しています。

### 使い方（llama.cpp）

英語セクションの `llama-server` コマンド例および推奨サンプリングパラメータを参照してください。チャットテンプレートはベースモデル（Gemma 4）標準形式を使用します。

### 学習・RL 設定

- **ベースモデル**: `{{BASE_MODEL_HF_ID}}`
- **学習手法**: {{TRAINING_METHOD}}
- **詳細設定**: [`eval/training_config.json`](./eval/training_config.json) に全パラメータを記録しています。

### ライセンス・再配布条件

本モデルは Google の `{{BASE_MODEL_HF_ID}}` に対する派生物（Fogrexon による事後学習済みモデル）であり、[Gemma Terms of Use](https://ai.google.dev/gemma/terms) および [Gemma Prohibited Use Policy](https://ai.google.dev/gemma/prohibited_use_policy) に基づき提供されます。再配布時は同梱の [`NOTICE`](./NOTICE) および本規約に従ってください。
