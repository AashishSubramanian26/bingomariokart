import argparse
import json
import random
import html
import textwrap
from pathlib import Path
from typing import List, Tuple


def load_options(path: Path) -> List[str]:
    """
    Expects a JSON array of strings, e.g.:
    ["Option 1", "Option 2", ...]
    Cleans whitespace, removes empties, and dedupes (case-insensitive).
    """
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, list) or not all(isinstance(x, str) for x in data):
        raise ValueError("Options file must be a JSON array of strings.")

    cleaned: List[str] = []
    seen = set()
    for s in data:
        t = s.strip()
        if not t:
            continue
        key = t.lower()
        if key in seen:
            continue
        seen.add(key)
        cleaned.append(t)

    return cleaned


def make_board(options: List[str], rng: random.Random, free_text: str = "FREE") -> List[List[str]]:
    """
    Builds a 5x5 board with the center square always set to free_text.
    Picks 24 unique options (no repeats within the board).
    """
    if len(options) < 24:
        raise ValueError(f"Need at least 24 options (center is '{free_text}'), found {len(options)}.")

    chosen = rng.sample(options, 24)  # unique
    rng.shuffle(chosen)               # random placement

    board: List[List[str]] = []
    idx = 0
    for r in range(5):
        row: List[str] = []
        for c in range(5):
            if r == 2 and c == 2:
                row.append(free_text)
            else:
                row.append(chosen[idx])
                idx += 1
        board.append(row)

    return board


def print_board_wrapped(board: List[List[str]], cell_w: int = 28) -> None:
    """
    Prints a "physical" ASCII board without truncating text (wraps instead).
    """
    wrap = lambda s: textwrap.wrap(s, cell_w) or [""]

    wrapped = [[wrap(cell) for cell in row] for row in board]
    horiz = "+" + "+".join(["-" * (cell_w + 2)] * 5) + "+"

    print(horiz)
    for row in wrapped:
        max_lines = max(len(cell_lines) for cell_lines in row)
        for i in range(max_lines):
            line_parts = []
            for cell_lines in row:
                text = cell_lines[i] if i < len(cell_lines) else ""
                line_parts.append(text.ljust(cell_w))
            print("| " + " | ".join(line_parts) + " |")
        print(horiz)


def board_to_html(board: List[List[str]], title: str, out_path: Path,
                  cell_width_px: int = 220, cell_height_px: int = 110, font_px: int = 18) -> None:
    """
    Writes an HTML file that looks like a clean spreadsheet-style bingo grid.
    """
    css = f"""
    body {{ font-family: Arial, Helvetica, sans-serif; margin: 24px; }}
    h1 {{ margin: 0 0 12px 0; font-size: 22px; }}
    table {{ border-collapse: collapse; }}
    td {{
      border: 1px solid #e0e0e0;
      width: {cell_width_px}px;
      height: {cell_height_px}px;
      padding: 12px;
      vertical-align: middle;
      text-align: left;
      font-size: {font_px}px;
      line-height: 1.25;
      white-space: normal;
      word-break: break-word;
    }}
    .free {{
      font-weight: 700;
      text-align: center;
    }}
    """

    rows_html = []
    for r in range(5):
        tds = []
        for c in range(5):
            cell = board[r][c]
            safe = html.escape(cell)
            klass = "free" if (r == 2 and c == 2) else ""
            tds.append(f'<td class="{klass}">{safe}</td>')
        rows_html.append("<tr>" + "".join(tds) + "</tr>")

    doc = f"""<!doctype html>
<html>
<head>
  <meta charset="utf-8" />
  <title>{html.escape(title)}</title>
  <style>{css}</style>
</head>
<body>
  <h1>{html.escape(title)}</h1>
  <table>
    {''.join(rows_html)}
  </table>
</body>
</html>
"""
    out_path.write_text(doc, encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate a 5x5 bingo board from a JSON array of options.")
    parser.add_argument("json_file", help="Path to options JSON (array of strings).")

    parser.add_argument("--seed", type=int, default=None,
                        help="Optional RNG seed (same seed = same board).")
    parser.add_argument("--title", type=str, default="Bingo",
                        help="Title used in HTML output.")

    # Center FREE
    parser.add_argument("--free-text", type=str, default="FREE",
                        help="Text to use for the center square.")

    # Terminal print settings
    parser.add_argument("--no-terminal", action="store_true",
                        help="Disable terminal board printing.")
    parser.add_argument("--cell-width", type=int, default=28,
                        help="Terminal cell width for wrapped printing.")

    # Save outputs
    parser.add_argument("--save-json", type=str, default=None,
                        help="Optional path to save the board as JSON.")
    parser.add_argument("--html", type=str, default=None,
                        help="Optional path to save the board as an HTML table.")

    # HTML sizing
    parser.add_argument("--html-cell-width", type=int, default=220,
                        help="HTML cell width in pixels.")
    parser.add_argument("--html-cell-height", type=int, default=110,
                        help="HTML cell height in pixels.")
    parser.add_argument("--html-font", type=int, default=18,
                        help="HTML font size in pixels.")

    args = parser.parse_args()

    options = load_options(Path(args.json_file))
    rng = random.Random(args.seed)

    board = make_board(options, rng, free_text=args.free_text)

    # Terminal output (wrapped, no truncation)
    if not args.no_terminal:
        print_board_wrapped(board, cell_w=args.cell_width)

    # Save JSON
    if args.save_json:
        out = {"title": args.title, "board": board}
        Path(args.save_json).write_text(json.dumps(out, indent=2), encoding="utf-8")
        print(f"\nSaved JSON board to: {args.save_json}")

    # Save HTML
    if args.html:
        board_to_html(
            board=board,
            title=args.title,
            out_path=Path(args.html),
            cell_width_px=args.html_cell_width,
            cell_height_px=args.html_cell_height,
            font_px=args.html_font,
        )
        print(f"\nSaved HTML board to: {args.html}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
