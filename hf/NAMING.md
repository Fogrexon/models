# Fogrex Hugging Face Repository & Artifact Naming Convention

All public models under the Fogrex brand are published under the Hugging Face namespace **`Fogrex`** (`https://huggingface.co/Fogrex`).

## 1. Repository Naming Rules

### Pattern

```text
Fogrex/Fogrex-<Size>-<Domain>-<Version>
Fogrex/Fogrex-<Size>-<Domain>-<Version>-GGUF
```

| Segment | Description | Examples |
| --- | --- | --- |
| Namespace | Always `Fogrex` | `Fogrex` |
| Brand prefix | Always `Fogrex` | `Fogrex` |
| `<Size>` | Parameter size (+ active params for MoE) | `26B-A4B`, `12B`, `31B` |
| `<Domain>` | Target capability / specialization | `RP` (Roleplay), `Chat`, `Code` |
| `<Version>` | Semantic release version assigned after passing pre-fixed eval criteria | `v0.1`, `v0.2` |
| Suffix (optional) | Packaging format when distributed as quantized weights | `-GGUF` |

### Examples for Initial Release (`v0.1`)

- Primary / GGUF release repository:
  - `Fogrex/Fogrex-26B-A4B-RP-v0.1-GGUF` (when distributing GGUF quantizations)
  - `Fogrex/Fogrex-26B-A4B-RP-v0.1` (for full merged weights or LoRA + GGUF unified repo)

> **Policy**: If a release ships GGUF as its sole weight format, publish under `Fogrex/Fogrex-<Size>-<Domain>-<Version>-GGUF` (or `Fogrex/Fogrex-<Size>-<Domain>-<Version>` if merged/LoRA weights are also bundled). Never include internal codenames or experiment identifiers in repository names, filenames, tags, or commit messages.

## 2. File Layout Inside Each HF Repository

```text
Fogrex/Fogrex-26B-A4B-RP-v0.1-GGUF/
├── README.md                                  # Bilingual (EN/JA) model card with YAML metadata
├── NOTICE                                     # Gemma Terms of Use & modification notice
├── SHA256SUMS.txt                             # Checksums for all distributed weights & eval data
├── fogrex-26b-a4b-rp-v0.1-<QUANT>.gguf        # Quantized GGUF file(s), lowercase hyphenated
├── assets/
│   └── benchmark.png                          # Identical PNG used on Fogrexon/fogrex release page
└── eval/
    ├── benchmark_table.json                   # Structured benchmark table spec
    ├── benchmark_config.json                  # Exact evaluation config & judging settings
    ├── eval_raw.jsonl                         # Raw per-sample evaluation outputs
    └── training_config.json                   # Base model, SFT/RL hyperparameters, provenance
```

## 3. Weight File Naming

```text
fogrex-<size>-<domain>-<version>-<QUANT>.gguf
```

Examples:
- `fogrex-26b-a4b-rp-v0.1-Q4_K_M.gguf`
- `fogrex-26b-a4b-rp-v0.1-Q8_0.gguf`

## 4. Brand & License Checklist Before Upload

1. Verify zero internal project/codename strings appear in `README.md`, filenames, `eval/`, `assets/benchmark.png`, or git history.
2. Verify `NOTICE` and YAML `license: gemma` / `license_link: https://ai.google.dev/gemma/terms` are present.
3. Verify `assets/benchmark.png` matches `Fogrexon/fogrex/assets/benchmarks/<version>-benchmark.png` byte-for-byte.
4. Confirm explicit release approval before running any upload or making repositories public.
