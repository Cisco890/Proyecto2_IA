from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Iterator

from .types import Pos


MOVE_DELTAS: list[tuple[int, int]] = [
    (-1, 0),  # Up
    (0, 1),  # Right
    (1, 0),  # Down
    (0, -1),  # Left
]


@dataclass(frozen=True)
class Maze:
    grid: list[list[int]]
    rows: int
    cols: int
    starts: list[Pos]
    goals: list[Pos]

    @staticmethod
    def from_grid(grid: list[list[int]]) -> "Maze":
        rows = len(grid)
        cols = len(grid[0]) if rows else 0

        starts: list[Pos] = []
        goals: list[Pos] = []
        for r in range(rows):
            for c in range(cols):
                if grid[r][c] == 2:
                    starts.append((r, c))
                elif grid[r][c] == 3:
                    goals.append((r, c))

        if not starts:
            raise ValueError("Maze has no start cells (value 2).")
        if not goals:
            raise ValueError("Maze has no goal cells (value 3).")

        return Maze(grid=grid, rows=rows, cols=cols, starts=starts, goals=goals)

    def in_bounds(self, pos: Pos) -> bool:
        r, c = pos
        return 0 <= r < self.rows and 0 <= c < self.cols

    def is_wall(self, pos: Pos) -> bool:
        r, c = pos
        return self.grid[r][c] == 1

    def is_traversable(self, pos: Pos) -> bool:
        r, c = pos
        return self.grid[r][c] in (0, 2, 3)

    def neighbors(self, pos: Pos) -> list[Pos]:
        r, c = pos
        out: list[Pos] = []
        for dr, dc in MOVE_DELTAS:
            nr, nc = r + dr, c + dc
            nxt = (nr, nc)
            if 0 <= nr < self.rows and 0 <= nc < self.cols and self.is_traversable(nxt):
                out.append(nxt)
        return out

    def all_traversable_positions(self) -> Iterator[Pos]:
        for r in range(self.rows):
            for c in range(self.cols):
                if self.grid[r][c] in (0, 2, 3):
                    yield (r, c)

    def overlay_path_ascii(self, path: Iterable[Pos]) -> str:
        path_set = set(path)
        lines: list[str] = []
        for r in range(self.rows):
            row_chars: list[str] = []
            for c in range(self.cols):
                v = self.grid[r][c]
                pos = (r, c)
                if v == 1:
                    ch = "#"
                elif v == 2:
                    ch = "S"
                elif v == 3:
                    ch = "G"
                else:
                    ch = "."

                if pos in path_set and v not in (2, 3):
                    ch = "*"
                row_chars.append(ch)
            lines.append("".join(row_chars))
        return "\n".join(lines)

