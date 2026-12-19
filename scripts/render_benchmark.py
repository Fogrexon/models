#!/usr/bin/env python3
"""Render a minimalist technical-report benchmark table PNG via headless Chromium.

Usage:
    python3 scripts/render_benchmark.py \
        --input data/v0.1/benchmark_table.json \
        --output assets/benchmarks/v0.1-benchmark.png
"""

from __future__ import annotations

import argparse
import html
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

from PIL import Image, ImageChops


def find_chromium() -> str:
    for candidate in ("chromium", "chromium-browser", "google-chrome"):
        path = shutil.which(candidate)
        if path:
            return path
    raise RuntimeError(
        "Chromium executable not found. Install it inside the Pod (e.g. apt-get install chromium)."
    )


def format_score(value: Any, unit: str, decimals: int | None = None) -> str:
    if value is None:
        return "—"
    if isinstance(value, str):
        return html.escape(value)
    if isinstance(value, (int, float)):
        if decimals is not None:
            num_str = f"{value:.{decimals}f}"
        elif isinstance(value, int):
            num_str = f"{value}"
        elif unit == "%":
            num_str = f"{value:.1f}"
        else:
            num_str = f"{value:.4f}"
        if unit == "%":
            return f"{num_str}%"
        if unit:
            return f"{num_str} {html.escape(unit)}"
        return num_str
    return html.escape(str(value))


def format_delta(
    val: float, base: float, higher_is_better: bool, unit: str, decimals: int | None = None
) -> str:
    diff = val - base
    if abs(diff) < 1e-9:
        return "<span class='delta delta-neutral'>±0.0000</span>"
    improved = diff > 0 if higher_is_better else diff < 0
    cls = "delta-pos" if improved else "delta-neg"
    sign = "+" if diff > 0 else ""
    if decimals is not None:
        txt = f"{sign}{diff:.{decimals}f}"
    elif unit == "%":
        txt = f"{sign}{diff:.1f}pt"
    else:
        txt = f"{sign}{diff:.4f}"
    return f"<span class='delta {cls}'>({txt})</span>"


def build_html(spec: dict[str, Any], width: int) -> str:
    title = html.escape(str(spec.get("title", "Evaluation (N=1 raw weights)")))
    subtitle = html.escape(str(spec.get("subtitle", "")))
    columns: list[dict[str, Any]] = spec.get("columns", [])
    sections: list[dict[str, Any]] = spec.get("sections", [])
    footnotes: list[str] = spec.get("footnotes", [])
    show_delta = bool(spec.get("show_delta_vs_baseline", True))

    baseline_id = next((c["id"] for c in columns if c.get("is_baseline")), None)

    header_cells = ["<th class='col-metric'>Benchmark / Metric</th>"]
    for col in columns:
        is_hl = bool(col.get("highlight"))
        col_cls = "col-score col-highlight" if is_hl else "col-score"
        label = html.escape(str(col.get("label", col["id"])))
        sublabel = html.escape(str(col.get("sublabel", "")))
        sub_html = f"<div class='col-sub'>{sublabel}</div>" if sublabel else ""
        header_cells.append(
            f"<th class='{col_cls}'><div class='col-title'>{label}</div>{sub_html}</th>"
        )

    body_rows: list[str] = []
    total_cols = len(columns) + 1

    for sec in sections:
        sec_name = html.escape(str(sec.get("name", "")))
        if sec_name:
            body_rows.append(
                f"<tr class='section-row'><td colspan='{total_cols}'>{sec_name}</td></tr>"
            )
        for row in sec.get("rows", []):
            metric = html.escape(str(row.get("metric", "")))
            submetric = html.escape(str(row.get("submetric", "")))
            unit = str(row.get("unit", ""))
            decimals = row.get("decimals")
            higher_is_better = bool(row.get("higher_is_better", True))
            scores: dict[str, Any] = row.get("scores", {})

            sub_html = f" <span class='metric-sub'>— {submetric}</span>" if submetric else ""
            cells = [
                f"<td class='cell-metric'><span class='metric-name'>{metric}</span>{sub_html}</td>"
            ]

            base_val = scores.get(baseline_id) if baseline_id else None

            for col in columns:
                cid = col["id"]
                val = scores.get(cid)
                is_hl = bool(col.get("highlight"))
                classes = ["cell-score"]
                if is_hl:
                    classes.append("cell-highlight")

                score_html = format_score(val, unit, decimals=decimals)
                delta_html = ""
                if (
                    show_delta
                    and is_hl
                    and baseline_id
                    and cid != baseline_id
                    and isinstance(val, (int, float))
                    and isinstance(base_val, (int, float))
                ):
                    delta_html = format_delta(
                        float(val), float(base_val), higher_is_better, unit, decimals=decimals
                    )

                if is_hl:
                    cells.append(
                        f"<td class='{' '.join(classes)}'>"
                        f"<span class='score-val score-bold'>{score_html}</span>"
                        f"<span class='delta-slot'>{delta_html}</span>"
                        f"</td>"
                    )
                else:
                    cells.append(
                        f"<td class='{' '.join(classes)}'>"
                        f"<span class='score-val'>{score_html}</span>"
                        f"</td>"
                    )

            body_rows.append(f"<tr class='data-row'>{''.join(cells)}</tr>")

    notes_html = ""
    if footnotes:
        items = "".join(f"<p class='footnote'>{html.escape(str(n))}</p>" for n in footnotes)
        notes_html = f"<div class='footnotes'>{items}</div>"

    subtitle_html = f"<div class='subtitle'>{subtitle}</div>" if subtitle else ""

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<style>
  * {{
    box-sizing: border-box;
  }}
  html, body {{
    margin: 0;
    padding: 0;
    background: #ffffff;
    font-family: "Noto Sans CJK JP", "Noto Sans", sans-serif;
    color: #111827;
    -webkit-font-smoothing: antialiased;
  }}
  .sheet {{
    width: {width}px;
    padding: 28px 32px 24px;
    background: #ffffff;
  }}
  .header {{
    margin-bottom: 14px;
  }}
  h1 {{
    margin: 0;
    font-size: 16px;
    font-weight: 700;
    line-height: 1.35;
    color: #111827;
    letter-spacing: -0.01em;
  }}
  .subtitle {{
    margin-top: 3px;
    font-size: 12.5px;
    color: #4b5563;
    line-height: 1.45;
  }}
  table {{
    width: 100%;
    border-collapse: collapse;
    table-layout: fixed;
    border-top: 1.5px solid #1f2937;
    border-bottom: 1.5px solid #1f2937;
    font-variant-numeric: tabular-nums;
  }}
  thead th {{
    padding: 10px 14px;
    border-bottom: 1px solid #9ca3af;
    background: #f3f4f6;
    vertical-align: bottom;
    font-weight: 700;
  }}
  th.col-metric {{
    width: 48%;
    text-align: left;
    font-size: 12px;
    color: #1f2937;
  }}
  th.col-score {{
    width: 22%;
    text-align: right;
    color: #111827;
  }}
  th.col-highlight {{
    width: 30%;
    background: #e8f0ec;
    color: #215c4f;
    border-left: 1px solid #d1d5db;
  }}
  .col-title {{
    font-size: 12.5px;
    font-weight: 700;
    line-height: 1.3;
  }}
  .col-sub {{
    font-size: 11px;
    font-weight: 400;
    color: #4b5563;
    margin-top: 2px;
  }}
  th.col-highlight .col-sub {{
    color: #215c4f;
  }}
  tr.section-row td {{
    background: #f8faf9;
    padding: 7px 14px;
    font-size: 11.5px;
    font-weight: 700;
    color: #215c4f;
    border-top: 1px solid #d1d5db;
    border-bottom: 1px solid #e5e7eb;
    letter-spacing: 0.01em;
  }}
  tr.data-row td {{
    padding: 9px 14px;
    border-bottom: 1px solid #e5e7eb;
    vertical-align: middle;
    line-height: 1.4;
  }}
  tr.data-row:last-child td {{
    border-bottom: none;
  }}
  .cell-metric {{
    font-size: 12.5px;
    color: #111827;
  }}
  .metric-name {{
    font-weight: 500;
  }}
  .metric-sub {{
    font-size: 11.5px;
    color: #6b7280;
    font-weight: 400;
  }}
  td.cell-score {{
    text-align: right;
    font-size: 13px;
    color: #374151;
    white-space: nowrap;
  }}
  td.cell-highlight {{
    background: #f4f8f6;
    border-left: 1px solid #e5e7eb;
    color: #111827;
  }}
  .score-val {{
    display: inline-block;
    font-variant-numeric: tabular-nums;
  }}
  .score-bold {{
    font-weight: 700;
    color: #111827;
  }}
  .delta-slot {{
    display: inline-block;
    min-width: 78px;
    text-align: right;
    margin-left: 8px;
    font-variant-numeric: tabular-nums;
  }}
  .delta {{
    font-size: 11.5px;
    font-weight: 600;
  }}
  .delta-pos {{
    color: #215c4f;
  }}
  .delta-neg {{
    color: #4b5563;
  }}
  .delta-neutral {{
    color: #6b7280;
  }}
  .footnotes {{
    margin-top: 12px;
  }}
  .footnote {{
    margin: 0 0 4px;
    font-size: 11px;
    line-height: 1.5;
    color: #4b5563;
  }}
  .footnote:last-child {{
    margin-bottom: 0;
  }}
</style>
</head>
<body>
  <div class="sheet" id="capture-root">
    <div class="header">
      <h1>{title}</h1>
      {subtitle_html}
    </div>
    <table>
      <thead>
        <tr>{''.join(header_cells)}</tr>
      </thead>
      <tbody>
        {''.join(body_rows)}
      </tbody>
    </table>
    {notes_html}
  </div>
</body>
</html>
"""


def trim_canvas(png_path: Path, pad_px: int = 44) -> tuple[int, int]:
    """Auto-trim excess white margin around the rendered table with uniform padding."""
    with Image.open(png_path) as im:
        rgb = im.convert("RGB")
        bg_color = rgb.getpixel((rgb.width - 1, rgb.height - 1))
        bg = Image.new("RGB", rgb.size, bg_color)
        diff = ImageChops.difference(rgb, bg)
        bbox = diff.getbbox()
        if not bbox:
            raise RuntimeError("Rendered screenshot appears completely blank.")
        left, top, right, bottom = bbox
        crop_box = (
            max(0, left - pad_px),
            max(0, top - pad_px),
            min(rgb.width, right + pad_px),
            min(rgb.height, bottom + pad_px),
        )
        cropped = rgb.crop(crop_box)
        cropped.save(png_path, format="PNG", optimize=True)
        return cropped.size


def render(
    input_path: Path,
    output_path: Path,
    width: int = 860,
    scale: int = 2,
    keep_html: Path | None = None,
) -> tuple[int, int]:
    spec = json.loads(input_path.read_text(encoding="utf-8"))
    html_doc = build_html(spec, width=width)
    chromium = find_chromium()

    output_path.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="fogrexon-bench-") as tmpdir:
        tmp_html = Path(tmpdir) / "benchmark.html"
        tmp_html.write_text(html_doc, encoding="utf-8")
        if keep_html:
            keep_html.parent.mkdir(parents=True, exist_ok=True)
            keep_html.write_text(html_doc, encoding="utf-8")

        window_height = 2000
        cmd = [
            chromium,
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--disable-dev-shm-usage",
            "--hide-scrollbars",
            f"--force-device-scale-factor={scale}",
            f"--window-size={width},{window_height}",
            f"--screenshot={output_path.resolve()}",
            tmp_html.resolve().as_uri(),
        ]
        env = os.environ.copy()
        env.setdefault("LANG", "C.UTF-8")
        res = subprocess.run(cmd, capture_output=True, text=True, env=env, check=False)
        if res.returncode != 0 or not output_path.exists():
            raise RuntimeError(
                f"Chromium screenshot failed (exit {res.returncode}): {res.stderr.strip()}"
            )

    return trim_canvas(output_path, pad_px=24 * scale)


def main() -> int:
    parser = argparse.ArgumentParser(description="Render Fogrexon benchmark table PNG.")
    parser.add_argument("--input", "-i", type=Path, required=True, help="Input benchmark JSON spec")
    parser.add_argument("--output", "-o", type=Path, required=True, help="Output PNG path")
    parser.add_argument("--width", type=int, default=860, help="Logical viewport width (px)")
    parser.add_argument("--scale", type=int, default=2, help="Device scale factor (1 or 2)")
    parser.add_argument("--keep-html", type=Path, default=None, help="Optional path to save generated HTML")
    args = parser.parse_args()

    w, h = render(
        input_path=args.input,
        output_path=args.output,
        width=args.width,
        scale=args.scale,
        keep_html=args.keep_html,
    )
    print(f"Rendered {args.output} ({w}x{h}px)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
