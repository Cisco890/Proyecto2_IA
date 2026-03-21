from __future__ import annotations

import argparse
import csv
from pathlib import Path
from typing import Optional, Sequence

from maze_solver.io import read_maze_txt
from maze_solver.maze import Maze
from maze_solver.simulate import (
    pick_random_starts,
    run_all_algorithms,
    results_to_rows,
    table_base_case,
    table_best_by_metric,
    table_simulation_averages,
    write_results_json,
)


def _parse_start(start_str: str) -> tuple[int, int]:
    parts = start_str.split(",")
    if len(parts) != 2:
        raise argparse.ArgumentTypeError("Start must be formatted as 'row,col'")
    try:
        return int(parts[0].strip()), int(parts[1].strip())
    except ValueError as e:
        raise argparse.ArgumentTypeError("Start must be two integers: 'row,col'") from e


def _print_result(r, *, show_path: bool, overlay: bool, maze: Maze) -> None:
    print(
        f"- algorithm={r.algorithm}"
        f" heuristic={r.heuristic or '-'}"
        f" start={r.start}"
        f" goal={r.goal}"
        f" path_len={r.path_length}"
        f" explored={r.explored_nodes}"
        f" time_ms={r.elapsed_ms:.3f}"
        f" branching={r.branching_factor:.3f}"
    )
    if show_path:
        print(f"  path={r.path}")
    if overlay and r.path:
        print(maze.overlay_path_ascii(r.path))


def _write_csv(path: Path, rows: Sequence[dict]) -> None:
    if not rows:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def main() -> int:
    ap = argparse.ArgumentParser(description="Maze Solver: BFS/DFS/Greedy/A* with metrics.")
    ap.add_argument("--maze", required=True, help="Path to maze .txt file")
    ap.add_argument("--start", type=_parse_start, default=None, help="Override start as 'row,col'")
    ap.add_argument("--simulations", type=int, default=0, help="Number of random-start simulations")
    ap.add_argument("--seed", type=int, default=None, help="Random seed for simulations")
    ap.add_argument("--csv", default=None, help="Write all results to CSV path")
    ap.add_argument("--json", default=None, help="Write all results to JSON path")
    ap.add_argument(
        "--summary-dir",
        default=None,
        help="Directory to write report tables: base_case.csv, simulation_avg.csv, best_by_metric.csv",
    )
    ap.add_argument("--show-path", action="store_true", help="Print path as coordinate list")
    ap.add_argument("--overlay", action="store_true", help="Print ASCII overlay with path")
    args = ap.parse_args()

    data = read_maze_txt(args.maze)
    maze = Maze.from_grid(data.grid)

    if args.start is not None:
        start = args.start
        if not maze.in_bounds(start) or not maze.is_traversable(start):
            raise SystemExit(f"Invalid --start {start}: must be in bounds and traversable.")
    else:
        start = maze.starts[0]

    all_results = []

    print("## Base case")
    base_results = run_all_algorithms(maze, start, run_type="base")
    for r in base_results:
        _print_result(r, show_path=args.show_path, overlay=args.overlay, maze=maze)
    all_results.extend(base_results)

    if args.simulations > 0:
        print(f"\n## Simulations (k={args.simulations}, seed={args.seed})")
        starts = pick_random_starts(maze, k=args.simulations, seed=args.seed)
        for i, s in enumerate(starts, 1):
            print(f"\n### Simulation {i} start={s}")
            sim_results = run_all_algorithms(maze, s, run_type="random")
            for r in sim_results:
                _print_result(r, show_path=False, overlay=False, maze=maze)
            all_results.extend(sim_results)

    if args.csv:
        out_path = Path(args.csv)
        rows = results_to_rows(all_results)
        _write_csv(out_path, rows)
        print(f"\nWrote CSV: {out_path}")

    if args.json:
        out_path = Path(args.json)
        write_results_json(out_path, all_results)
        print(f"Wrote JSON: {out_path}")

    if args.summary_dir:
        summary_dir = Path(args.summary_dir)
        base_rows = table_base_case(all_results)
        avg_rows = table_simulation_averages(all_results)
        best_rows = table_best_by_metric(all_results)
        _write_csv(summary_dir / "base_case.csv", base_rows)
        _write_csv(summary_dir / "simulation_avg.csv", avg_rows)
        _write_csv(summary_dir / "best_by_metric.csv", best_rows)
        print(f"Wrote summary tables in: {summary_dir}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

