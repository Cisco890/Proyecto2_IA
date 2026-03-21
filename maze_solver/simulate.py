from __future__ import annotations

import random
from collections import defaultdict
from dataclasses import asdict
import json
from pathlib import Path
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


def run_all_algorithms(maze: Maze, start: Pos, run_type: str = "base") -> list[SearchResult]:
    return [
        bfs(maze, start, run_type=run_type),
        dfs(maze, start, run_type=run_type),
        greedy_best_first(maze, start, manhattan, "manhattan", run_type=run_type),
        greedy_best_first(maze, start, euclidean, "euclidean", run_type=run_type),
        a_star(maze, start, manhattan, "manhattan", run_type=run_type),
        a_star(maze, start, euclidean, "euclidean", run_type=run_type),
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


def write_results_json(path: str | Path, results: Iterable[SearchResult]) -> None:
    out_path = Path(path)
    rows = results_to_rows(results)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8") as f:
        json.dump(rows, f, indent=2, ensure_ascii=False)


def table_base_case(results: Iterable[SearchResult]) -> list[dict]:
    rows: list[dict] = []
    for r in results:
        if r.run_type != "base":
            continue
        rows.append(
            {
                "algorithm": r.algorithm,
                "heuristic": r.heuristic or "",
                "length": float(r.path_length) if r.path_length is not None else float("inf"),
                "nodes": r.explored_nodes,
                "time_ms": round(r.elapsed_ms, 6),
                "branching": round(r.branching_factor, 6),
            }
        )
    return rows


def table_simulation_averages(results: Iterable[SearchResult]) -> list[dict]:
    groups: dict[tuple[str, str], list[SearchResult]] = defaultdict(list)
    for r in results:
        if r.run_type == "random":
            groups[(r.algorithm, r.heuristic or "")].append(r)

    rows: list[dict] = []
    for (algorithm, heuristic), rs in sorted(groups.items()):
        count = len(rs)
        if count == 0:
            continue
        path_lengths = [float(r.path_length) for r in rs if r.path_length is not None]
        rows.append(
            {
                "algorithm": algorithm,
                "heuristic": heuristic,
                "avg_length": round(sum(path_lengths) / len(path_lengths), 6) if path_lengths else "",
                "avg_nodes": round(sum(r.explored_nodes for r in rs) / count, 6),
                "avg_time_ms": round(sum(r.elapsed_ms for r in rs) / count, 6),
                "avg_branching": round(sum(r.branching_factor for r in rs) / count, 6),
            }
        )
    return rows


def table_best_by_metric(results: Iterable[SearchResult]) -> list[dict]:
    rows = table_simulation_averages(results)
    if not rows:
        rows = table_base_case(results)
        if not rows:
            return []

    metrics = (
        ["time_ms", "nodes", "length"]
        if "time_ms" in rows[0]
        else ["avg_time_ms", "avg_nodes", "avg_length"]
    )
    labels = {
        "time_ms": "menor_tiempo",
        "nodes": "menor_nodos",
        "length": "menor_longitud",
        "avg_time_ms": "menor_tiempo",
        "avg_nodes": "menor_nodos",
        "avg_length": "menor_longitud",
    }

    out: list[dict] = []
    for m in metrics:
        candidates = rows
        if m in ("length", "avg_length"):
            candidates = [r for r in rows if r[m] != "" and r[m] != float("inf")]
        if not candidates:
            out.append({"metric": labels[m], "algorithm": "", "heuristic": "", "value": "N/A"})
            continue
        best = min(candidates, key=lambda r: r[m])
        out.append({"metric": labels[m], "algorithm": best["algorithm"], "heuristic": best["heuristic"], "value": best[m]})
    return out

