import argparse
import json
import random
from pathlib import Path
from typing import List


def load_options(path: Path) -> List[str]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, list) or not all(isinstance(x, str) for x in data):
        raise ValueError("bingo_options.json must be a JSON array of strings.")
    # Strip whitespace + remove empty + remove duplicates (case-insensitive)
    cleaned = []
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


def make_board(options, rng):
    if len(options) < 24:
        raise ValueError(f"Need at least 24 options (FREE takes the 25th spot), found {len(options)}.")

    chosen = rng.sample(options, 24)  # unique, no repeats
    rng.shuffle(chosen)

    # Build 5x5 with center FREE
    board = []
    idx = 0
    for r in range(5):
        row = []
        for c in range(5):
            if r == 2 and c == 2:
                row.append("FREE")
            else:
                row.append(chosen[idx])
                idx += 1
        board.append(row)

    return board



import textwrap

def print_board(board):
    cell_w = 28  # width of each cell (adjust if you want)
    wrap = lambda s: textwrap.wrap(s, cell_w) or [""]

    # Wrap all cells first
    wrapped = [[wrap(cell) for cell in row] for row in board]

    # Horizontal divider
    horiz = "+" + "+".join(["-" * (cell_w + 2)] * 5) + "+"

    print(horiz)
    for row in wrapped:
        max_lines = max(len(cell) for cell in row)
        for i in range(max_lines):
            line = []
            for cell in row:
                text = cell[i] if i < len(cell) else ""
                line.append(text.ljust(cell_w))
            print("| " + " | ".join(line) + " |")
        print(horiz)



def main():
    parser = argparse.ArgumentParser(description="Generate a 5x5 bingo board from a JSON array of options.")
    parser.add_argument("json_file", help="Path to bingo_options.json")
    parser.add_argument("--seed", type=int, default=None, help="Optional seed for reproducible boards")
    parser.add_argument("--save", type=str, default=None, help="Optional path to save board as JSON")
    args = parser.parse_args()

    options = load_options(Path(args.json_file))
    rng = random.Random(args.seed)

    board = make_board(options, rng)

    # Print the board
    print_board(board)

    # Optional save
    if args.save:
        out = {"board": board}
        Path(args.save).write_text(json.dumps(out, indent=2), encoding="utf-8")
        print(f"\nSaved board to: {args.save}")


if __name__ == "__main__":
    main()
