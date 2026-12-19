#!/usr/bin/env python3
"""Render a 4-column hierarchical benchmark table PNG with semantic improvement/regression coloring.

Color encoding (Hero column vs Baseline):
  - Improved: light green fill (#e8f0ec) + dark green text (#1f5c4a) + bold
  - Worse:    light red fill   (#fbeceb) + dark red text   (#a33a32)
  - Equal / no baseline comparison: white fill (#ffffff)
Best value in each comparable row is bold (including Baseline when Baseline wins).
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
        return "N/A"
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


def build_html(spec: dict[str, Any], width: int) -> str:
    columns: list[dict[str, Any]] = spec.get("columns", [])
    sections: list[dict[str, Any]] = spec.get("sections", [])
    footnotes: list[str] = spec.get("footnotes", [])

    hero_id = next((c["id"] for c in columns if c.get("highlight")), None)
    base_id = next((c["id"] for c in columns if c.get("is_baseline")), None)

    header_cells = [
        "<th class='col-cat'></th>",
        "<th class='col-bench'>Benchmark</th>",
    ]
    for col in columns:
        is_hl = bool(col.get("highlight"))
        cls = "col-model col-hero-head" if is_hl else "col-model col-base-head"
        label = html.escape(str(col.get("label", col["id"])))
        sublabel = html.escape(str(col.get("sublabel", "")))
        sub_html = f"<div class='col-sub'>{sublabel}</div>" if sublabel else ""
        header_cells.append(f"<th class='{cls}'><div class='col-title'>{label}</div>{sub_html}</th>")

    body_rows: list[str] = []
    num_sections = len(sections)

    for s_idx, sec in enumerate(sections):
        cat_label = html.escape(str(sec.get("category", sec.get("name", "")))).replace("\n", "<br>")
        rows = sec.get("rows", [])
        n_rows = len(rows)
        is_last_sec = s_idx == num_sections - 1

        for r_idx, row in enumerate(rows):
            is_first_in_sec = r_idx == 0
            is_last_in_sec = r_idx == n_rows - 1
            is_final_row = is_last_sec and is_last_in_sec
            indent = int(row.get("indent", 0))

            row_classes = ["data-row"]
            if is_first_in_sec and s_idx > 0:
                row_classes.append("cat-start")
            if indent >= 1:
                row_classes.append(f"sub-row indent-{indent}")
            else:
                row_classes.append("main-row")
            if is_final_row:
                row_classes.append("final-row")

            cells: list[str] = []
            if is_first_in_sec:
                cat_cls = "cell-cat cat-start" if s_idx > 0 else "cell-cat"
                if is_last_sec:
                    cat_cls += " final-cat"
                cells.append(f"<td class='{cat_cls}' rowspan='{n_rows}'>{cat_label}</td>")

            metric = html.escape(str(row.get("metric", "")))
            submetric = html.escape(str(row.get("submetric", "")))
            unit = str(row.get("unit", ""))
            decimals = row.get("decimals")
            higher_is_better = bool(row.get("higher_is_better", True))
            compare = bool(row.get("compare", True))
            tol = float(row.get("tolerance", 1e-9))
            status = row.get("status")  # optional explicit: "improved" | "worse" | "neutral" | "pass"
            scores: dict[str, Any] = row.get("scores", {})

            # Determine semantic state (improved / worse / neutral) and row winner
            hero_val = scores.get(hero_id) if hero_id else None
            base_val = scores.get(base_id) if base_id else None

            hero_state = "neutral"
            best_col_id: str | None = None

            if status in ("improved", "pass"):
                hero_state = "improved"
                best_col_id = hero_id
            elif status == "worse":
                hero_state = "worse"
            elif status == "neutral" or not compare:
                hero_state = "neutral"
            elif isinstance(hero_val, (int, float)) and isinstance(base_val, (int, float)):
                diff = float(hero_val) - float(base_val)
                if abs(diff) <= tol:
                    hero_state = "neutral"
                else:
                    improved = diff > 0 if higher_is_better else diff < 0
                    if improved:
                        hero_state = "improved"
                        best_col_id = hero_id
                    else:
                        hero_state = "worse"
                        best_col_id = base_id

            sub_html = f"<span class='metric-sub'>{submetric}</span>" if submetric else ""
            bench_cls = "cell-bench"
            if is_first_in_sec and s_idx > 0:
                bench_cls += " cat-top-border"
            if is_final_row:
                bench_cls += " table-bottom-border"

            cells.append(
                f"<td class='{bench_cls}'>"
                f"<div class='bench-flex'>"
                f"<span class='metric-name indent-pad-{indent}'>{metric}</span>"
                f"{sub_html}"
                f"</div>"
                f"</td>"
            )

            for col in columns:
                cid = col["id"]
                is_hl = bool(col.get("highlight"))
                val = scores.get(cid)
                score_txt = format_score(val, unit, decimals=decimals)

                cell_cls = ["cell-val"]
                if is_hl:
                    cell_cls.append("cell-hero")
                    if hero_state == "improved":
                        cell_cls.append("hero-improved")
                    elif hero_state == "worse":
                        cell_cls.append("hero-worse")
                    else:
                        cell_cls.append("hero-neutral")
                else:
                    cell_cls.append("cell-base")

                if cid == best_col_id:
                    cell_cls.append("val-best")

                if is_first_in_sec and s_idx > 0:
                    cell_cls.append("cat-top-border")
                if is_final_row:
                    cell_cls.append("hero-bottom-border" if is_hl else "table-bottom-border")

                cells.append(f"<td class='{' '.join(cell_cls)}'>{score_txt}</td>")

            body_rows.append(f"<tr class='{' '.join(row_classes)}'>{''.join(cells)}</tr>")

    legend_html = (
        "<div class='legend'>"
        "<span class='legend-title'>Legend:</span>"
        "<span class='legend-item'><span class='swatch swatch-good'></span>Improved vs Base</span>"
        "<span class='legend-item'><span class='swatch swatch-bad'></span>Lower vs Base</span>"
        "<span class='legend-item'><span class='swatch swatch-neutral'></span>Equal / No baseline</span>"
        "<span class='legend-item'><strong>Bold</strong> = Best in row</span>"
        "</div>"
    )

    notes_html = ""
    if footnotes:
        items = "".join(f"<p class='footnote'>{html.escape(str(n))}</p>" for n in footnotes)
        notes_html = f"<div class='footnotes'>{items}</div>"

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
    padding: 28px 34px 26px;
    background: #ffffff;
  }}
  table {{
    width: 100%;
    border-collapse: separate;
    border-spacing: 0;
    table-layout: fixed;
    font-variant-numeric: tabular-nums;
  }}
  thead th {{
    padding: 13px 16px 12px;
    border-bottom: 1.5px solid #9ca3af;
    vertical-align: bottom;
    background: #ffffff;
    font-weight: 700;
  }}
  th.col-cat {{
    width: 16%;
    text-align: left;
  }}
  th.col-bench {{
    width: 44%;
    text-align: left;
    font-size: 14px;
    font-weight: 600;
    color: #111827;
    padding-left: 14px;
  }}
  th.col-model {{
    width: 20%;
    text-align: right;
    padding-left: 14px;
    padding-right: 18px;
  }}
  th.col-hero-head {{
    border-top: 2px solid #215c4f;
    border-left: 2px solid #215c4f;
    border-right: 2px solid #215c4f;
    border-bottom: 1.5px solid #215c4f;
    background: #ffffff;
    color: #111827;
  }}
  th.col-base-head {{
    color: #111827;
    background: #ffffff;
  }}
  .col-title {{
    font-size: 13.5px;
    font-weight: 700;
    line-height: 1.3;
    white-space: nowrap;
  }}
  .col-sub {{
    font-size: 11px;
    font-weight: 400;
    color: #5f6368;
    margin-top: 2px;
    white-space: nowrap;
  }}

  /* Left category gutter */
  td.cell-cat {{
    padding: 11px 12px 10px 4px;
    vertical-align: top;
    font-size: 12.5px;
    font-weight: 400;
    line-height: 1.38;
    color: #5f6368;
    border-bottom: none;
  }}
  td.cell-cat.cat-start {{
    border-top: 1.5px solid #9ca3af;
  }}
  td.cell-cat.final-cat {{
    border-bottom: 1.5px solid #6b7280;
  }}

  /* Benchmark + right sub-label column */
  td.cell-bench {{
    padding: 9px 18px 9px 14px;
    border-bottom: 1px solid #e5e7eb;
    vertical-align: middle;
  }}
  tr.sub-row td.cell-bench {{
    padding-top: 6px;
    padding-bottom: 6px;
  }}
  .bench-flex {{
    display: flex;
    align-items: baseline;
    justify-content: space-between;
    gap: 12px;
  }}
  .metric-name {{
    font-size: 14px;
    font-weight: 600;
    color: #111827;
    line-height: 1.35;
    white-space: nowrap;
  }}
  tr.sub-row .metric-name {{
    font-size: 12.5px;
    font-weight: 400;
    color: #374151;
  }}
  .indent-pad-1 {{
    padding-left: 16px;
  }}
  .indent-pad-2 {{
    padding-left: 30px;
  }}
  .metric-sub {{
    font-size: 11.5px;
    font-weight: 400;
    color: #6b7280;
    text-align: right;
    white-space: nowrap;
    flex-shrink: 0;
  }}

  /* Value cells */
  td.cell-val {{
    padding: 9px 18px 9px 14px;
    text-align: right;
    font-size: 14px;
    border-bottom: 1px solid #e5e7eb;
    vertical-align: middle;
    white-space: nowrap;
    font-variant-numeric: tabular-nums;
  }}
  tr.sub-row td.cell-val {{
    padding-top: 6px;
    padding-bottom: 6px;
    font-size: 12.5px;
  }}

  /* Hero column frame + semantic fills */
  td.cell-hero {{
    border-left: 2px solid #215c4f;
    border-right: 2px solid #215c4f;
    font-weight: 400;
  }}
  td.hero-improved {{
    background: #e8f0ec;
    color: #1f5c4a;
    border-bottom: 1px solid #cfe0d8;
    font-weight: 700;
  }}
  td.hero-worse {{
    background: #fbeceb;
    color: #a33a32;
    border-bottom: 1px solid #edd4d2;
    font-weight: 500;
  }}
  td.hero-neutral {{
    background: #ffffff;
    color: #374151;
    border-bottom: 1px solid #e5e7eb;
    font-weight: 400;
  }}

  /* Baseline column on the right */
  td.cell-base {{
    background: #ffffff;
    font-weight: 400;
    color: #374151;
  }}
  td.val-best {{
    font-weight: 700;
  }}
  td.cell-base.val-best {{
    color: #111827;
  }}

  /* Category horizontal divider */
  td.cat-top-border {{
    border-top: 1.5px solid #9ca3af !important;
  }}
  td.cell-hero.cat-top-border {{
    border-top: 1.5px solid #215c4f !important;
  }}

  /* Final bottom borders */
  td.table-bottom-border {{
    border-bottom: 1.5px solid #6b7280 !important;
  }}
  td.hero-bottom-border {{
    border-bottom: 2px solid #215c4f !important;
  }}

  /* Compact color legend */
  .legend {{
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 18px;
    margin-top: 14px;
    padding-left: 4px;
    font-size: 11.5px;
    color: #374151;
  }}
  .legend-title {{
    font-weight: 600;
    color: #111827;
  }}
  .legend-item {{
    display: inline-flex;
    align-items: center;
    gap: 6px;
  }}
  .swatch {{
    display: inline-block;
    width: 11px;
    height: 11px;
    border-radius: 2px;
  }}
  .swatch-good {{
    background: #e8f0ec;
    border: 1px solid #1f5c4a;
  }}
  .swatch-bad {{
    background: #fbeceb;
    border: 1px solid #a33a32;
  }}
  .swatch-neutral {{
    background: #ffffff;
    border: 1px solid #9ca3af;
  }}

  /* Footnotes */
  .footnotes {{
    margin-top: 10px;
    padding-left: 4px;
  }}
  .footnote {{
    margin: 0 0 4px;
    font-size: 11.5px;
    line-height: 1.5;
    color: #5f6368;
  }}
  .footnote:last-child {{
    margin-bottom: 0;
  }}
</style>
</head>
<body>
  <div class="sheet" id="capture-root">
    <table>
      <thead>
        <tr>{''.join(header_cells)}</tr>
      </thead>
      <tbody>
        {''.join(body_rows)}
      </tbody>
    </table>
    {legend_html}
    {notes_html}
  </div>
</body>
</html>
"""


def trim_canvas(png_path: Path, pad_px: int = 48) -> tuple[int, int]:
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
    width: int = 1200,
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

        window_height = 2600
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
    parser = argparse.ArgumentParser(description="Render Fogrexon 4-column benchmark table PNG.")
    parser.add_argument("--input", "-i", type=Path, required=True, help="Input benchmark JSON spec")
    parser.add_argument("--output", "-o", type=Path, required=True, help="Output PNG path")
    parser.add_argument("--width", type=int, default=1200, help="Logical viewport width (px)")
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
