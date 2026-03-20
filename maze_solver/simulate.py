from __future__ import annotations

import random
from dataclasses import asdict
from typing import Iterable, Optional

from .heuristics import euclidean, manhattan
from .maze import Maze
from .search import a_star, bfs, dfs, greedy_best_first
from .types import Pos, SearchResult


def _parse_start(start_str: str) -> Pos:
    parts = start_str.split(",")
    if len(parts) != 2:
        raise ValueError("Start must be formatted as 'row,col'")
    return int(parts[0].strip()), int(parts[1].strip())


def run_all_algorithms(maze: Maze, start: Pos) -> list[SearchResult]:
    return [
        bfs(maze, start),
        dfs(maze, start),
        greedy_best_first(maze, start, manhattan, "manhattan"),
        greedy_best_first(maze, start, euclidean, "euclidean"),
        a_star(maze, start, manhattan, "manhattan"),
        a_star(maze, start, euclidean, "euclidean"),
    ]


def pick_random_starts(
    maze: Maze,
    *,
    k: int,
    seed: Optional[int] = None,
    include_start_cells: bool = True,
    include_goal_cells: bool = False,
) -> list[Pos]:
    rng = random.Random(seed)
    candidates: list[Pos] = []
    for r in range(maze.rows):
        for c in range(maze.cols):
            v = maze.grid[r][c]
            if v == 1:
                continue
            if v == 3 and not include_goal_cells:
                continue
            if v == 2 and not include_start_cells:
                continue
            candidates.append((r, c))

    if not candidates:
        raise ValueError("No valid traversable cells available for random starts.")

    if k <= len(candidates):
        return rng.sample(candidates, k)
    return [rng.choice(candidates) for _ in range(k)]


def results_to_rows(results: Iterable[SearchResult]) -> list[dict]:
    rows: list[dict] = []
    for r in results:
        d = asdict(r)
        d["start"] = f"{r.start[0]},{r.start[1]}"
        d["goal"] = f"{r.goal[0]},{r.goal[1]}" if r.goal is not None else ""
        d["path"] = "->".join(f"({p[0]},{p[1]})" for p in r.path)
        rows.append(d)
    return rows

