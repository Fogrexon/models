#!/usr/bin/env python3
"""Render a benchmark table PNG matching refs/gemini-bench-reference.png in Fogrexon green.

Confirmed specification (#W1017 / #W1018 / #W1019):
- Logical width: 1200 px, rendered at 2x (2400 px wide); horizontal margins 16 px (table x=16..1184).
- Row pitch: 49.3 px @1200 (~98.6 px @2400) uniformly across all data rows.
- Numeric typography: Noto Sans 21 px -> ~15.0 px digit cap-height @1200 (~30 px @2400).
- Cell highlighting (strictly at most 1 colored cell per row):
  * Hero is sole best in row -> hero cell filled #8adbc8 (CIE L*=81.96 == ref #9ED1FF L*=81.89); others #ffffff.
  * An opponent is sole best in row -> hero cell stays #ffffff; only that winning opponent cell filled #e2e6eb.
  * Tie or non-numeric placeholder (Evaluation in progress / Pending) -> all cells stay #ffffff.
- Typography weight:
  * Numeric hero cells: bold (700) on ALL numeric rows (win, loss, and tie).
  * Non-numeric placeholder cells (Evaluation in progress / Pending): regular (400).
  * Opponent cells: regular (400) on ALL rows (including #e2e6eb cells — never bold).
- Horizontal rules only (zero vertical gridlines, zero white gaps at category boundaries):
  * Inside green hero cells: 1px solid #3c7366 (intra-category), 1.5px solid #2e5d52 (category divider).
  * Outside / white cells: 1px solid #8c9196 (header bottom), 1px solid #c2c6ca (intra-category),
    1.5px solid #80868b (category divider), 1.5px solid #252525 (table bottom).
  * Hero outer frame: thin 1.5px solid #2b8a72.
"""

from __future__ import annotations

import argparse
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

from PIL import Image, ImageChops

_DIGIT_RE = re.compile(r"\d")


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


def determine_row_winner(
    columns: list[dict[str, Any]],
    scores: dict[str, Any],
    compare: bool,
    higher_is_better: bool,
    tol: float,
) -> str | None:
    """Return the sole winning column id in a row, or None on ties / non-comparable rows."""
    if not compare:
        return None
    numeric_pairs: list[tuple[str, float]] = []
    for col in columns:
        cid = col["id"]
        val = scores.get(cid)
        if isinstance(val, (int, float)):
            numeric_pairs.append((cid, float(val)))
    if len(numeric_pairs) < 2:
        return None
    vals = [v for _, v in numeric_pairs]
    best = max(vals) if higher_is_better else min(vals)
    winners = [cid for cid, v in numeric_pairs if abs(v - best) <= tol]
    if len(winners) == 1:
        return winners[0]
    return None


def build_html(spec: dict[str, Any], width: int) -> str:
    columns: list[dict[str, Any]] = spec.get("columns", [])
    sections: list[dict[str, Any]] = spec.get("sections", [])
    footnotes: list[str] = spec.get("footnotes", [])

    n_models = max(1, len(columns))
    if n_models == 2:
        cat_w, bench_w, model_w = 15.0, 45.0, 20.0
    elif n_models == 3:
        cat_w, bench_w, model_w = 13.0, 33.0, 18.0
    else:
        model_w = round(54.0 / n_models, 2)
        cat_w = 13.0
        bench_w = round(100.0 - cat_w - model_w * n_models, 2)

    header_cells = [
        "<th class='col-cat'></th>",
        "<th class='col-bench'>Benchmark</th>",
    ]
    for col in columns:
        is_hl = bool(col.get("highlight"))
        cls = "col-model col-hero-head" if is_hl else "col-model col-base-head"
        label = html.escape(str(col.get("label", col["id"])))
        header_cells.append(f"<th class='{cls}'><div class='col-title'>{label}</div></th>")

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
            scores: dict[str, Any] = row.get("scores", {})

            winner_id = determine_row_winner(columns, scores, compare, higher_is_better, tol)

            sub_html = f"<span class='metric-sub'>{submetric}</span>" if submetric else ""
            bench_cls = "cell-bench"
            if is_first_in_sec and s_idx > 0:
                bench_cls += " cat-top-border"
            if is_last_in_sec and not is_final_row:
                bench_cls += " cat-end-cell"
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
                is_numeric = isinstance(val, (int, float)) or bool(_DIGIT_RE.search(str(val or "")))

                cell_cls = ["cell-val"]
                if not is_numeric:
                    cell_cls.append("val-text")

                if is_hl:
                    cell_cls.append("cell-hero")
                    if cid == winner_id:
                        cell_cls.append("hero-win")
                    else:
                        cell_cls.append("hero-plain")
                    if is_numeric:
                        cell_cls.append("hero-bold")
                    else:
                        cell_cls.append("hero-regular")
                else:
                    cell_cls.append("cell-base")
                    if cid == winner_id:
                        cell_cls.append("base-win")

                if is_first_in_sec and s_idx > 0:
                    cell_cls.append("cat-top-border")
                if is_last_in_sec and not is_final_row:
                    cell_cls.append("cat-end-cell")
                if is_final_row:
                    cell_cls.append("hero-bottom-border" if is_hl else "table-bottom-border")

                cells.append(f"<td class='{' '.join(cell_cls)}'>{score_txt}</td>")

            body_rows.append(f"<tr class='{' '.join(row_classes)}'>{''.join(cells)}</tr>")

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
    font-family: "Noto Sans", "Noto Sans CJK JP", sans-serif;
    color: #111827;
    -webkit-font-smoothing: antialiased;
  }}
  .sheet {{
    width: {width}px;
    padding: 18px 16px 20px;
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
    height: 36px;
    padding: 0 10px;
    border-bottom: 1px solid #8c9196;
    vertical-align: middle;
    background: #ffffff;
    font-weight: 700;
  }}
  th.col-cat {{
    width: {cat_w}%;
    text-align: left;
  }}
  th.col-bench {{
    width: {bench_w}%;
    text-align: left;
    font-size: 16px;
    font-weight: 700;
    color: #111827;
    padding-left: 12px;
  }}
  th.col-model {{
    width: {model_w}%;
    text-align: center;
  }}
  th.col-hero-head {{
    border-top: 1.5px solid #2b8a72;
    border-left: 1.5px solid #2b8a72;
    border-right: 1.5px solid #2b8a72;
    border-bottom: 1px solid #3c7366;
    background: #ffffff;
    color: #111827;
  }}
  th.col-base-head {{
    color: #111827;
    background: #ffffff;
  }}
  .col-title {{
    font-size: 15.5px;
    font-weight: 700;
    line-height: 1.2;
    white-space: nowrap;
  }}

  /* Uniform 49.3px row pitch matching reference */
  tr.data-row {{
    height: 49.3px;
  }}

  /* Col 1: Left category gutter */
  td.cell-cat {{
    padding: 13px 10px 10px 4px;
    vertical-align: top;
    font-size: 14px;
    font-weight: 400;
    line-height: 1.35;
    color: #5f6368;
    border-bottom: none;
  }}
  td.cell-cat.cat-start {{
    border-top: 1.5px solid #80868b;
  }}
  td.cell-cat.final-cat {{
    border-bottom: 1.5px solid #252525;
  }}

  /* Col 2: Benchmark + right-aligned sub-label */
  td.cell-bench {{
    height: 49.3px;
    padding: 0 16px 0 12px;
    border-bottom: 1px solid #c2c6ca;
    vertical-align: middle;
  }}
  .bench-flex {{
    display: flex;
    align-items: baseline;
    justify-content: space-between;
    gap: 12px;
  }}
  .metric-name {{
    font-size: 16px;
    font-weight: 700;
    color: #111827;
    line-height: 1.2;
    white-space: nowrap;
  }}
  tr.sub-row .metric-name {{
    font-size: 15px;
    font-weight: 400;
    color: #202124;
  }}
  .indent-pad-1 {{
    padding-left: 20px;
  }}
  .indent-pad-2 {{
    padding-left: 38px;
  }}
  .metric-sub {{
    font-size: 13.5px;
    font-weight: 400;
    color: #5f6368;
    text-align: right;
    white-space: nowrap;
    flex-shrink: 0;
  }}

  /* Model value cells (21px -> ~15px digit cap-height @1200) */
  td.cell-val {{
    height: 49.3px;
    padding: 0 10px;
    text-align: center;
    font-size: 21px;
    line-height: 1.1;
    border-bottom: 1px solid #c2c6ca;
    vertical-align: middle;
    white-space: nowrap;
    font-variant-numeric: tabular-nums;
  }}
  td.cell-val.val-text {{
    font-size: 15.5px;
  }}

  /* Hero column: #8adbc8 only when hero is sole best in row; #ffffff on loss/tie/placeholder */
  td.cell-hero {{
    border-left: 1.5px solid #2b8a72;
    border-right: 1.5px solid #2b8a72;
    color: #111827;
  }}
  td.hero-win {{
    background: #8adbc8;
    border-bottom: 1px solid #3c7366;
  }}
  td.hero-plain {{
    background: #ffffff;
    border-bottom: 1px solid #c2c6ca;
  }}
  td.hero-bold {{
    font-weight: 700;
  }}
  td.hero-regular {{
    font-weight: 400;
  }}

  /* Opponent columns: white default, #e2e6eb (NOT bold) only when sole best in row */
  td.cell-base {{
    background: #ffffff;
    color: #111827;
    font-weight: 400;
  }}
  td.base-win {{
    background: #e2e6eb;
    color: #111827;
    font-weight: 400;
    border-bottom: 1px solid #b4b9bf;
  }}

  /* Category divider horizontal line (full width, ZERO white gaps) */
  td.cat-end-cell {{
    border-bottom: none !important;
  }}
  td.cat-top-border {{
    border-top: 1.5px solid #80868b !important;
  }}
  td.hero-win.cat-top-border {{
    border-top: 1.5px solid #2e5d52 !important;
  }}

  /* Bottom table rule */
  td.table-bottom-border {{
    border-bottom: 1.5px solid #252525 !important;
  }}
  td.hero-bottom-border {{
    border-bottom: 1.5px solid #2b8a72 !important;
  }}

  /* Footnotes */
  .footnotes {{
    margin-top: 14px;
    padding-left: 4px;
  }}
  .footnote {{
    margin: 0 0 4px;
    font-size: 12px;
    line-height: 1.45;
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
    {notes_html}
  </div>
</body>
</html>
"""


def trim_canvas_vertical(png_path: Path, target_width_px: int, pad_y_px: int = 36) -> tuple[int, int]:
    """Keep exact logical width (e.g. 2400 px) and trim excess vertical bottom whitespace."""
    with Image.open(png_path) as im:
        rgb = im.convert("RGB")
        bg_color = rgb.getpixel((rgb.width - 1, rgb.height - 1))
        bg = Image.new("RGB", rgb.size, bg_color)
        diff = ImageChops.difference(rgb, bg)
        bbox = diff.getbbox()
        if not bbox:
            raise RuntimeError("Rendered screenshot appears completely blank.")
        _, top, _, bottom = bbox
        crop_box = (
            0,
            max(0, top - pad_y_px),
            min(rgb.width, target_width_px),
            min(rgb.height, bottom + pad_y_px),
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
    n_rows = sum(len(s.get("rows", [])) for s in spec.get("sections", []))
    html_doc = build_html(spec, width=width)
    chromium = find_chromium()

    output_path.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="fogrexon-bench-") as tmpdir:
        tmp_html = Path(tmpdir) / "benchmark.html"
        tmp_html.write_text(html_doc, encoding="utf-8")
        if keep_html:
            keep_html.parent.mkdir(parents=True, exist_ok=True)
            keep_html.write_text(html_doc, encoding="utf-8")

        window_height = max(1200, int(n_rows * 55 + 320))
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

    return trim_canvas_vertical(output_path, target_width_px=width * scale, pad_y_px=18 * scale)


def main() -> int:
    parser = argparse.ArgumentParser(description="Render Fogrexon benchmark table PNG.")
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
