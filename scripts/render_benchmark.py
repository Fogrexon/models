#!/usr/bin/env python3
"""Render a Gemini-style benchmark table PNG from a JSON spec via headless Chromium.

Usage:
    python3 scripts/render_benchmark.py \
        --input data/samples/benchmark_sample.json \
        --output assets/benchmarks/sample-benchmark.png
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
        elif unit in ("/10", "/5", "pt", "pts") and abs(value) <= 10:
            num_str = f"{value:.2f}"
        elif abs(value) < 10 and value != int(value):
            num_str = f"{value:.2f}"
        else:
            num_str = f"{value:.1f}"
        if unit == "%":
            return f"{num_str}%"
        if unit:
            return f"{num_str}<span class='unit'>{html.escape(unit)}</span>"
        return num_str
    return html.escape(str(value))


def format_delta(
    val: float, base: float, higher_is_better: bool, unit: str, decimals: int | None = None
) -> str:
    diff = val - base
    if abs(diff) < 1e-9:
        return "<span class='delta delta-neutral'>±0.0</span>"
    improved = diff > 0 if higher_is_better else diff < 0
    cls = "delta-pos" if improved else "delta-neg"
    sign = "+" if diff > 0 else ""
    if decimals is not None:
        txt = f"{sign}{diff:.{decimals}f}"
    elif unit == "%":
        txt = f"{sign}{diff:.1f}"
    elif unit in ("/10", "/5") or (abs(val) <= 10 and abs(base) <= 10):
        txt = f"{sign}{diff:.2f}"
    else:
        txt = f"{sign}{diff:.1f}"
    if unit == "%":
        txt += "pt"
    return f"<span class='delta {cls}'>{txt}</span>"


def build_html(spec: dict[str, Any], width: int) -> str:
    badge = html.escape(str(spec.get("badge", "Fogrexon Benchmarks")))
    title = html.escape(str(spec.get("title", "Benchmark Results")))
    subtitle = html.escape(str(spec.get("subtitle", "")))
    columns: list[dict[str, Any]] = spec.get("columns", [])
    sections: list[dict[str, Any]] = spec.get("sections", [])
    footnotes: list[str] = spec.get("footnotes", [])
    callout: dict[str, Any] | None = spec.get("callout")
    footer_left = html.escape(str(spec.get("footer_left", "Fogrexon Benchmarks")))
    footer_right = html.escape(
        str(spec.get("footer_right", "fogrexon.github.io/models"))
    )
    show_delta = bool(spec.get("show_delta_vs_baseline", True))

    baseline_id = next((c["id"] for c in columns if c.get("is_baseline")), None)

    header_cells = ["<th class='col-metric'>Benchmark / Metric</th>"]
    for col in columns:
        col_cls = "col-score col-highlight" if col.get("highlight") else "col-score"
        label = html.escape(str(col.get("label", col["id"])))
        sublabel = html.escape(str(col.get("sublabel", "")))
        sub_html = f"<div class='col-sub'>{sublabel}</div>" if sublabel else ""
        pill_html = "<div class='col-pill'>Fogrexon</div>" if col.get("highlight") else ""
        header_cells.append(
            f"<th class='{col_cls}'>{pill_html}<div class='col-title'>{label}</div>{sub_html}</th>"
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

            numeric_vals = [
                scores[c["id"]]
                for c in columns
                if isinstance(scores.get(c["id"]), (int, float))
            ]
            best_val = None
            if numeric_vals:
                best_val = max(numeric_vals) if higher_is_better else min(numeric_vals)

            sub_html = f"<div class='metric-sub'>{submetric}</div>" if submetric else ""
            cells = [
                f"<td class='cell-metric'><div class='metric-name'>{metric}</div>{sub_html}</td>"
            ]

            base_val = scores.get(baseline_id) if baseline_id else None

            for col in columns:
                cid = col["id"]
                val = scores.get(cid)
                is_hl = bool(col.get("highlight"))
                is_best = (
                    best_val is not None
                    and isinstance(val, (int, float))
                    and abs(val - best_val) < 1e-9
                )
                classes = ["cell-score"]
                if is_hl:
                    classes.append("cell-highlight")
                if is_best:
                    classes.append("cell-best")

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

                cells.append(
                    f"<td class='{' '.join(classes)}'>"
                    f"<div class='score-wrap'><span class='score-val'>{score_html}</span>{delta_html}</div>"
                    f"</td>"
                )

            body_rows.append(f"<tr class='data-row'>{''.join(cells)}</tr>")

    callout_html = ""
    if callout:
        c_title = html.escape(str(callout.get("title", "Note")))
        c_lines = "".join(
            f"<p class='callout-line'>{html.escape(str(line))}</p>"
            for line in callout.get("lines", [])
        )
        callout_html = (
            f"<div class='callout'>"
            f"<div class='callout-title'>{c_title}</div>"
            f"{c_lines}"
            f"</div>"
        )

    notes_html = ""
    if footnotes:
        items = "".join(f"<li>{html.escape(str(n))}</li>" for n in footnotes)
        notes_html = f"<ul class='footnotes'>{items}</ul>"

    subtitle_html = f"<p class='subtitle'>{subtitle}</p>" if subtitle else ""

    return f"""<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<style>
  * {{
    box-sizing: border-box;
  }}
  html, body {{
    margin: 0;
    padding: 0;
    background: #f8fafc;
    font-family: "Noto Sans CJK JP", "Noto Sans", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    color: #0f172a;
    -webkit-font-smoothing: antialiased;
  }}
  .canvas {{
    width: {width}px;
    padding: 28px;
    background: #f8fafc;
  }}
  .card {{
    background: #ffffff;
    border: 1px solid #dbe4f0;
    border-radius: 18px;
    overflow: hidden;
    box-shadow: 0 10px 30px rgba(15, 23, 42, 0.06);
  }}
  .accent-bar {{
    height: 5px;
    background: linear-gradient(90deg, #1a73e8 0%, #4f46e5 55%, #0ea5e9 100%);
  }}
  .header {{
    padding: 24px 30px 18px;
    border-bottom: 1px solid #e2e8f0;
  }}
  .badge-row {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 10px;
  }}
  .badge {{
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 4px 11px;
    border-radius: 999px;
    background: #eef4ff;
    border: 1px solid #bfdbfe;
    color: #1a56db;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.04em;
    text-transform: uppercase;
  }}
  .brand-tag {{
    display: inline-flex;
    align-items: center;
    gap: 7px;
    font-size: 13px;
    font-weight: 700;
    color: #334155;
    letter-spacing: -0.01em;
  }}
  .brand-dot {{
    width: 18px;
    height: 18px;
    border-radius: 5px;
    background: linear-gradient(135deg, #1a73e8 0%, #4f46e5 100%);
    color: #ffffff;
    font-size: 11px;
    font-weight: 800;
    display: inline-flex;
    align-items: center;
    justify-content: center;
  }}
  h1 {{
    margin: 0;
    font-size: 24px;
    font-weight: 700;
    line-height: 1.3;
    letter-spacing: -0.02em;
    color: #0f172a;
  }}
  .subtitle {{
    margin: 6px 0 0;
    font-size: 13.5px;
    color: #475569;
    line-height: 1.5;
  }}
  table {{
    width: 100%;
    border-collapse: collapse;
    table-layout: fixed;
    font-variant-numeric: tabular-nums;
  }}
  thead th {{
    padding: 16px 18px;
    border-bottom: 1px solid #cbd5e1;
    background: #f8fafc;
    vertical-align: bottom;
  }}
  th.col-metric {{
    width: 38%;
    text-align: left;
    font-size: 12px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    color: #64748b;
  }}
  th.col-score {{
    text-align: right;
    color: #0f172a;
  }}
  th.col-highlight {{
    background: #eff6ff;
    border-left: 1px solid #dbeafe;
    border-right: 1px solid #dbeafe;
  }}
  .col-pill {{
    display: inline-block;
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 0.05em;
    text-transform: uppercase;
    color: #1d4ed8;
    background: #dbeafe;
    padding: 2px 7px;
    border-radius: 999px;
    margin-bottom: 5px;
  }}
  .col-title {{
    font-size: 14px;
    font-weight: 700;
    line-height: 1.3;
    color: #0f172a;
  }}
  th.col-highlight .col-title {{
    color: #1e40af;
  }}
  .col-sub {{
    font-size: 11.5px;
    font-weight: 500;
    color: #64748b;
    margin-top: 2px;
  }}
  tr.section-row td {{
    background: #f8fafc;
    padding: 9px 18px;
    font-size: 11.5px;
    font-weight: 700;
    letter-spacing: 0.04em;
    text-transform: uppercase;
    color: #475569;
    border-top: 1px solid #e2e8f0;
    border-bottom: 1px solid #e2e8f0;
  }}
  tr.data-row td {{
    padding: 13px 18px;
    border-bottom: 1px solid #eef2f7;
    vertical-align: middle;
  }}
  tr.data-row:last-child td {{
    border-bottom: 1px solid #e2e8f0;
  }}
  .metric-name {{
    font-size: 14px;
    font-weight: 600;
    color: #0f172a;
    line-height: 1.35;
  }}
  .metric-sub {{
    font-size: 11.5px;
    color: #64748b;
    margin-top: 2px;
  }}
  td.cell-score {{
    text-align: right;
    font-size: 15px;
    color: #334155;
  }}
  td.cell-highlight {{
    background: #f5f9ff;
    border-left: 1px solid #dbeafe;
    border-right: 1px solid #dbeafe;
    color: #0f172a;
  }}
  td.cell-best .score-val {{
    font-weight: 800;
    color: #0f172a;
  }}
  td.cell-highlight.cell-best .score-val {{
    color: #1d4ed8;
  }}
  .score-wrap {{
    display: inline-flex;
    flex-direction: column;
    align-items: flex-end;
    gap: 2px;
  }}
  .unit {{
    font-size: 11.5px;
    font-weight: 500;
    color: #64748b;
    margin-left: 2px;
  }}
  .delta {{
    display: inline-block;
    font-size: 10.5px;
    font-weight: 700;
    padding: 1px 6px;
    border-radius: 999px;
    line-height: 1.4;
  }}
  .delta-pos {{
    background: #dcfce7;
    color: #15803d;
  }}
  .delta-neg {{
    background: #fee2e2;
    color: #b91c1c;
  }}
  .delta-neutral {{
    background: #f1f5f9;
    color: #64748b;
  }}
  .footer {{
    padding: 16px 30px 20px;
    background: #ffffff;
  }}
  .callout {{
    margin: 0 0 14px;
    padding: 12px 16px;
    background: #f8fafc;
    border: 1px solid #e2e8f0;
    border-left: 3px solid #64748b;
    border-radius: 8px;
  }}
  .callout-title {{
    font-size: 11.5px;
    font-weight: 700;
    letter-spacing: 0.03em;
    text-transform: uppercase;
    color: #334155;
    margin-bottom: 4px;
  }}
  .callout-line {{
    margin: 2px 0 0;
    font-size: 12px;
    line-height: 1.5;
    color: #475569;
  }}
  .footnotes {{
    margin: 0 0 12px;
    padding-left: 16px;
    font-size: 11.5px;
    line-height: 1.55;
    color: #64748b;
  }}
  .footnotes li {{
    margin-bottom: 3px;
  }}
  .footer-meta {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding-top: 10px;
    border-top: 1px solid #f1f5f9;
    font-size: 11.5px;
    color: #64748b;
    font-weight: 500;
  }}
</style>
</head>
<body>
  <div class="canvas" id="capture-root">
    <div class="card">
      <div class="accent-bar"></div>
      <div class="header">
        <div class="badge-row">
          <span class="badge">{badge}</span>
          <span class="brand-tag"><span class="brand-dot">F</span>Fogrexon</span>
        </div>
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
      <div class="footer">
        {callout_html}
        {notes_html}
        <div class="footer-meta">
          <span>{footer_left}</span>
          <span>{footer_right}</span>
        </div>
      </div>
    </div>
  </div>
</body>
</html>
"""


def trim_canvas(png_path: Path, pad_px: int = 44) -> tuple[int, int]:
    """Auto-trim bottom/right excess background around the rendered card."""
    with Image.open(png_path) as im:
        rgb = im.convert("RGB")
        # Background color is sampled from bottom-right corner (#f8fafc)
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
    width: int = 1040,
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

        # Generous tall viewport; Pillow trims exact height cleanly.
        window_height = 2400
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
    parser = argparse.ArgumentParser(description="Render Fogrexon Gemini-style benchmark PNG.")
    parser.add_argument("--input", "-i", type=Path, required=True, help="Input benchmark JSON spec")
    parser.add_argument("--output", "-o", type=Path, required=True, help="Output PNG path")
    parser.add_argument("--width", type=int, default=1040, help="Logical viewport width (px)")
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
