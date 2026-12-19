# Fogrexon

Official release portal, benchmark records, and model configuration archive for **Fogrexon** open-weight models.

- **Release Portal (GitHub Pages)**: [`https://fogrexon.github.io/models/`](https://fogrexon.github.io/models/)
- **Hugging Face**: [`https://huggingface.co/Fogrex`](https://huggingface.co/Fogrex) (`Fogrex/fogrexon-*`)

## Repository Structure

```text
.
├── index.html                  # Portal top page (releases & models overview)
├── assets/
│   ├── style.css               # Shared site stylesheet
│   └── benchmarks/             # Rendered PNG benchmark tables (shared with HF cards)
├── releases/
│   ├── index.html              # Releases archive
│   ├── _template/              # Release page template
│   └── <version>/              # Per-release page (e.g. v0.1/)
├── models/
│   ├── index.html              # Model configuration catalog
│   ├── _template/              # Model config page & JSON template
│   └── <model>/                # Per-model specification & config (e.g. fogrexon-rp-26b-ja/)
├── data/
│   ├── README.md               # Benchmark schema & reproducibility guide
│   ├── samples/                # Sample benchmark spec for pipeline verification
│   └── <version>/              # Per-release benchmark configs, raw eval data & training configs
├── hf/
│   ├── NAMING.md               # Hugging Face repository & artifact naming rules
│   └── templates/              # Bilingual (EN/JA) model card & NOTICE templates
├── scripts/
│   └── render_benchmark.py     # HTML -> Chromium -> PNG benchmark card renderer
└── NOTICE                      # Gemma Terms of Use attribution & modification notice
```

## Benchmark Image Rendering

Benchmark table PNGs are generated deterministically from structured JSON specs in `data/` using headless Chromium so the exact same visual table is published on both the release portal and Hugging Face model cards:

```bash
python3 scripts/render_benchmark.py \
  --input data/samples/benchmark_sample.json \
  --output assets/benchmarks/sample-benchmark.png
```

## Release Policy

- Only candidates that satisfy pre-fixed evaluation criteria are assigned a release version (`v0.1`, `v0.2`, …).
- Every release bundles its benchmark configuration, raw evaluation outputs, and training/RL configuration under `data/<version>/`.
- Base model weights and derivative terms follow the upstream license (see `NOTICE` and each model card).
