from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class MazeData:
    grid: list[list[int]]
    rows: int
    cols: int


def _parse_line_to_cells(line: str) -> list[int]:
    s = line.strip()
    if not s:
        return []

    # Supports: "0101..." OR "0 1 0 1 ..."
    if " " in s or "\t" in s:
        parts = s.split()
        return [int(p) for p in parts]
    return [int(ch) for ch in s]


def read_maze_txt(path: str | Path) -> MazeData:
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"Maze file not found: {p}")

    lines = p.read_text(encoding="utf-8").splitlines()
    rows: list[list[int]] = []
    for raw in lines:
        cells = _parse_line_to_cells(raw)
        if not cells:
            continue
        rows.append(cells)

    if not rows:
        raise ValueError("Maze file is empty or contains no parseable rows.")

    cols = len(rows[0])
    if any(len(r) != cols for r in rows):
        raise ValueError("Maze must be rectangular (all rows same length).")

    valid = {0, 1, 2, 3}
    for r in rows:
        for v in r:
            if v not in valid:
                raise ValueError(f"Invalid cell value {v}. Allowed: {sorted(valid)}")

    return MazeData(grid=rows, rows=len(rows), cols=cols)

