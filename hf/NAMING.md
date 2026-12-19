# Fogrexon Hugging Face Repository & Artifact Naming Convention

All public **Fogrexon** models are published under the Hugging Face account **`Fogrex`** (`https://huggingface.co/Fogrex`) with the mandatory **`fogrexon-`** model name prefix.

> **Brand vs. Account**: The brand name is always **Fogrexon**. `Fogrex` is used exclusively as the Hugging Face account namespace (`Fogrex/fogrexon-*`) and never as a brand name in titles, copy, or images.

## 1. Repository Naming Rules

### Pattern

```text
Fogrex/fogrexon-<domain>-<size>
Fogrex/fogrexon-<domain>-<size>-gguf
```

| Segment | Description | Examples |
| --- | --- | --- |
| Account namespace | Always `Fogrex` (HF account) | `Fogrex` |
| Brand prefix | Always `fogrexon-` (lowercase) | `fogrexon-` |
| `<domain>` | Target capability / specialization | `rp` (Roleplay), `chat`, `code` |
| `<size>` | Parameter size (lowercase) | `26b`, `12b`, `31b` |
| Suffix (optional) | Format suffix when separated | `-gguf` |

### Examples for Initial Release (`v0.1`)

- Primary model repository:
  - `Fogrex/fogrexon-rp-26b-ja` (unified repo with GGUF / weights, model card, benchmark PNG, and `eval/` raw data; release versions tracked by Git tags `v0.1`, `v0.2`, … and versioned filenames)
- Optional GGUF-only repository (if separated from full weights):
  - `Fogrex/fogrexon-rp-26b-ja-gguf`

> **Policy**: Never include internal project codenames or experiment identifiers in repository names, filenames, tags, or commit messages.

## 2. File Layout Inside Each HF Repository

```text
Fogrex/fogrexon-rp-26b-ja/
├── README.md                                  # Bilingual (EN/JA) model card with YAML metadata
├── NOTICE                                     # Gemma Terms of Use & modification notice
├── SHA256SUMS.txt                             # Checksums for all distributed weights & eval data
├── fogrexon-rp-26b-ja-v0.1-<QUANT>.gguf          # Quantized GGUF file(s), lowercase hyphenated
├── assets/
│   └── benchmark.png                          # Identical PNG used on Fogrexon release page
└── eval/
    ├── benchmark_table.json                   # Structured benchmark table spec
    ├── benchmark_config.json                  # Exact evaluation config & judging settings
    ├── eval_raw.jsonl                         # Raw per-sample evaluation outputs
    └── training_config.json                   # Base model, SFT/RL hyperparameters, provenance
```

## 3. Weight File Naming

```text
fogrexon-<domain>-<size>-<version>-<QUANT>.gguf
```

Examples:
- `fogrexon-rp-26b-ja-v0.1-Q4_K_M.gguf`
- `fogrexon-rp-26b-ja-v0.1-Q8_0.gguf`

## 4. Brand & License Checklist Before Upload

1. Verify zero internal codename strings appear in `README.md`, filenames, `eval/`, `assets/benchmark.png`, or git history.
2. Verify all brand mentions use **Fogrexon** (never using the HF account name as a brand name).
3. Verify `NOTICE` and YAML `license: gemma` / `license_link: https://ai.google.dev/gemma/terms` are present.
4. Verify `assets/benchmark.png` matches `assets/benchmarks/<version>-benchmark.png` in `Fogrexon/models` byte-for-byte.
5. Confirm explicit release approval before running any Hugging Face upload or publishing release announcements.
