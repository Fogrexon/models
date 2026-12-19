#!/usr/bin/env python3
"""Render a 4-column benchmark table PNG following refs/DESIGN_SPEC.md (green variant of reference layout).

- Pure white canvas (#ffffff), no card chrome, no shadows, no gradients.
- 4 columns: Category gutter (rowspan, top-aligned) | Benchmark + right sub-label | Hero col | Baseline col.
- Hero column enclosed top-to-bottom in 2px solid #215c4f border; winning hero cells filled #b8dfd4 + bold.
- When Baseline wins a row, Hero cell stays white (#ffffff) and Baseline cell gets #e2e6eb + bold.
- Equal / neutral / non-comparable rows stay white (#ffffff) with regular text.
- Center-aligned model column headers and values; horizontal rules only (no vertical grid).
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
            status = row.get("status")  # optional: "hero_win" | "pass" | "neutral"
            scores: dict[str, Any] = row.get("scores", {})

            hero_val = scores.get(hero_id) if hero_id else None
            base_val = scores.get(base_id) if base_id else None

            winner_id: str | None = None
            if status in ("improved", "pass", "hero_win"):
                winner_id = hero_id
            elif status == "neutral" or not compare:
                winner_id = None
            elif isinstance(hero_val, (int, float)) and isinstance(base_val, (int, float)):
                diff = float(hero_val) - float(base_val)
                if abs(diff) > tol:
                    hero_wins = diff > 0 if higher_is_better else diff < 0
                    winner_id = hero_id if hero_wins else base_id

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

                cell_cls = ["cell-val"]
                if is_hl:
                    cell_cls.append("cell-hero")
                    if cid == winner_id:
                        cell_cls.append("hero-win")
                    else:
                        cell_cls.append("hero-plain")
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
    padding: 20px 20px 22px;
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
    padding: 7px 12px 8px;
    border-bottom: 1px solid #8c9196;
    vertical-align: middle;
    background: #ffffff;
    font-weight: 700;
  }}
  th.col-cat {{
    width: 15%;
    text-align: left;
  }}
  th.col-bench {{
    width: 37%;
    text-align: left;
    font-size: 15px;
    font-weight: 700;
    color: #111827;
    padding-left: 12px;
  }}
  th.col-model {{
    width: 24%;
    text-align: center;
  }}
  th.col-hero-head {{
    border-top: 2px solid #2b8a72;
    border-left: 2px solid #2b8a72;
    border-right: 2px solid #2b8a72;
    border-bottom: 1px solid #739188;
    background: #ffffff;
    color: #111827;
  }}
  th.col-base-head {{
    color: #111827;
    background: #ffffff;
  }}
  .col-title {{
    font-size: 15px;
    font-weight: 700;
    line-height: 1.25;
    white-space: nowrap;
  }}
  .col-sub {{
    font-size: 11px;
    font-weight: 400;
    color: #5f6368;
    margin-top: 2px;
    white-space: nowrap;
  }}

  /* Col 1: Left category gutter */
  td.cell-cat {{
    padding: 12px 12px 10px 6px;
    vertical-align: top;
    font-size: 13.5px;
    font-weight: 400;
    line-height: 1.38;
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
    padding: 11px 16px 11px 12px;
    border-bottom: 1px solid #c2c6ca;
    vertical-align: middle;
  }}
  tr.sub-row td.cell-bench {{
    padding-top: 7px;
    padding-bottom: 7px;
  }}
  .bench-flex {{
    display: flex;
    align-items: baseline;
    justify-content: space-between;
    gap: 12px;
  }}
  .metric-name {{
    font-size: 15.5px;
    font-weight: 700;
    color: #111827;
    line-height: 1.35;
    white-space: nowrap;
  }}
  tr.sub-row .metric-name {{
    font-size: 14px;
    font-weight: 400;
    color: #202124;
  }}
  .indent-pad-1 {{
    padding-left: 18px;
  }}
  .indent-pad-2 {{
    padding-left: 34px;
  }}
  .metric-sub {{
    font-size: 12.5px;
    font-weight: 400;
    color: #5f6368;
    text-align: right;
    white-space: nowrap;
    flex-shrink: 0;
  }}

  /* Col 3 & 4: Center-aligned model value cells */
  td.cell-val {{
    padding: 11px 14px;
    text-align: center;
    font-size: 16px;
    border-bottom: 1px solid #c2c6ca;
    vertical-align: middle;
    white-space: nowrap;
    font-variant-numeric: tabular-nums;
  }}
  tr.sub-row td.cell-val {{
    padding-top: 7px;
    padding-bottom: 7px;
    font-size: 15.5px;
  }}

  /* Hero column: continuous green frame, #a4e5d2 fill on wins, white on non-wins */
  td.cell-hero {{
    border-left: 2px solid #2b8a72;
    border-right: 2px solid #2b8a72;
  }}
  td.hero-win {{
    background: #a4e5d2;
    color: #111827;
    font-weight: 700;
    border-bottom: 1px solid #76aa9b;
  }}
  td.hero-plain {{
    background: #ffffff;
    color: #111827;
    font-weight: 400;
    border-bottom: 1px solid #c2c6ca;
  }}

  /* Baseline column: white default, #e2e6eb + bold when baseline wins (matching reference) */
  td.cell-base {{
    background: #ffffff;
    color: #111827;
    font-weight: 400;
  }}
  td.base-win {{
    background: #e2e6eb;
    color: #111827;
    font-weight: 700;
    border-bottom: 1px solid #b4b9bf;
  }}

  /* Category divider horizontal line (full width, clean single 1.5px rule) */
  td.cat-end-cell {{
    border-bottom: none !important;
  }}
  td.cat-top-border {{
    border-top: 1.5px solid #80868b !important;
  }}
  td.cell-hero.cat-top-border {{
    border-top: 1.5px solid #598579 !important;
  }}

  /* Bottom table rule */
  td.table-bottom-border {{
    border-bottom: 1.5px solid #252525 !important;
  }}
  td.hero-bottom-border {{
    border-bottom: 2px solid #2b8a72 !important;
  }}

  /* Footnotes (aligned with left edge, identical to reference) */
  .footnotes {{
    margin-top: 14px;
    padding-left: 6px;
  }}
  .footnote {{
    margin: 0 0 3px;
    font-size: 11.5px;
    line-height: 1.48;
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


def trim_canvas(png_path: Path, pad_px: int = 40) -> tuple[int, int]:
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

        window_height = 2800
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

    return trim_canvas(output_path, pad_px=20 * scale)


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
