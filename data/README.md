# Fogrexon Benchmark Data & Configurations

Every Fogrexon release (`v0.1`, `v0.2`, …) stores its full evaluation metadata, raw outputs, and training/RL configuration under `data/<version>/`:

```text
data/
├── README.md
├── samples/
│   └── benchmark_sample.json     # Sample schema & renderer test fixture
└── <version>/
    ├── benchmark_table.json      # Structured table input for scripts/render_benchmark.py
    ├── benchmark_config.json     # Exact eval suite, prompts/judge/seed/decoding parameters
    ├── eval_raw.jsonl            # Per-item raw evaluation outputs & scores
    └── training_config.json      # Base model, SFT/RL hyperparameters, LoRA provenance
```

## Table JSON Schema (`benchmark_table.json`)

Used by `scripts/render_benchmark.py` to generate deterministic Gemini-style PNG benchmark tables:

- `title`: Main chart title
- `subtitle`: Short summary line (e.g., task scope, quant, evaluation date)
- `badge`: Small pill label at top-left (e.g., `Fogrexon v0.1`, `Pipeline Sample`)
- `columns`: Array of model columns (`id`, `label`, `sublabel`, `highlight`: bool, `is_baseline`: bool)
- `sections`: Array of grouped benchmark sections (`name`, `rows`)
  - Each row: `metric`, `submetric` (optional), `unit` (e.g. `%`, `/10`, `pts`), `decimals` (optional), `higher_is_better` (default `true`), `scores` (map of `column.id -> number | string | null`)
- `footnotes`: Array of short explanatory notes rendered in the card footer
- `footer_left` / `footer_right`: Attribution and raw-data link label

## Reproducibility

1. All numbers displayed in PNG tables and model cards MUST be derived directly from `eval_raw.jsonl` and `benchmark_config.json` in the same version folder.
2. Samples under `data/samples/` contain illustrative placeholder values solely for verifying the rendering pipeline and are clearly marked as `[Sample]`.
