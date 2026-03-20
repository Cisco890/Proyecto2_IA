from __future__ import annotations

import argparse
import tkinter as tk
from tkinter import ttk
from typing import Optional

from maze_solver.heuristics import euclidean, manhattan
from maze_solver.io import read_maze_txt
from maze_solver.maze import Maze
from maze_solver.search import a_star, bfs, dfs, greedy_best_first
from maze_solver.types import Pos, SearchResult


class MazeApp:
    def __init__(self, root: tk.Tk, maze: Maze) -> None:
        self.root = root
        self.maze = maze
        self.start: Pos = maze.starts[0]
        self.last_result: Optional[SearchResult] = None
        self.animating = False

        self.cell = max(4, min(10, 720 // max(self.maze.rows, self.maze.cols)))
        self.canvas_w = self.maze.cols * self.cell
        self.canvas_h = self.maze.rows * self.cell

        self.algorithm_var = tk.StringVar(value="BFS")
        self.heuristic_var = tk.StringVar(value="manhattan")
        self.speed_var = tk.IntVar(value=4)
        self.start_var = tk.StringVar(value=f"{self.start[0]},{self.start[1]}")

        self.events: list[tuple[str, Pos]] = []
        self._build_ui()
        self._draw_base_grid()

    def _build_ui(self) -> None:
        self.root.title("Maze Solver GUI")
        self.root.geometry(f"{self.canvas_w + 380}x{max(self.canvas_h + 40, 760)}")

        main = ttk.Frame(self.root, padding=10)
        main.pack(fill="both", expand=True)

        left = ttk.Frame(main)
        left.pack(side="left", fill="both", expand=False)
        right = ttk.Frame(main)
        right.pack(side="left", fill="both", expand=True, padx=(12, 0))

        self.canvas = tk.Canvas(left, width=self.canvas_w, height=self.canvas_h, bg="white")
        self.canvas.pack()

        ttk.Label(right, text="Algoritmo").pack(anchor="w")
        algo = ttk.Combobox(
            right,
            textvariable=self.algorithm_var,
            values=["BFS", "DFS", "Greedy", "A*"],
            state="readonly",
            width=18,
        )
        algo.pack(anchor="w", pady=(2, 8))
        algo.bind("<<ComboboxSelected>>", lambda _e: self._refresh_heuristic_state())

        ttk.Label(right, text="Heuristica").pack(anchor="w")
        self.heur_combo = ttk.Combobox(
            right,
            textvariable=self.heuristic_var,
            values=["manhattan", "euclidean"],
            state="readonly",
            width=18,
        )
        self.heur_combo.pack(anchor="w", pady=(2, 8))

        ttk.Label(right, text="Inicio (row,col)").pack(anchor="w")
        ttk.Entry(right, textvariable=self.start_var, width=22).pack(anchor="w", pady=(2, 8))

        ttk.Label(right, text="Velocidad animacion").pack(anchor="w")
        ttk.Scale(right, from_=1, to=20, variable=self.speed_var, orient="horizontal").pack(
            anchor="w", fill="x", pady=(2, 8)
        )

        btns = ttk.Frame(right)
        btns.pack(anchor="w", pady=(2, 10))
        ttk.Button(btns, text="Ejecutar", command=self.run_selected).pack(side="left")
        ttk.Button(btns, text="Reset vista", command=self._draw_base_grid).pack(side="left", padx=(8, 0))

        self.info = tk.Text(right, width=42, height=26, state="disabled")
        self.info.pack(fill="both", expand=True)

        legend = (
            "Leyenda:\n"
            "- Negro: pared\n"
            "- Blanco: libre\n"
            "- Verde: inicio\n"
            "- Rojo: meta\n"
            "- Celeste: frontera\n"
            "- Azul: expandido\n"
            "- Amarillo: camino final\n"
        )
        self._set_info(legend)
        self._refresh_heuristic_state()

    def _set_info(self, text: str) -> None:
        self.info.configure(state="normal")
        self.info.delete("1.0", "end")
        self.info.insert("1.0", text)
        self.info.configure(state="disabled")

    def _refresh_heuristic_state(self) -> None:
        alg = self.algorithm_var.get()
        if alg in ("Greedy", "A*"):
            self.heur_combo.configure(state="readonly")
        else:
            self.heur_combo.configure(state="disabled")

    def _cell_color(self, pos: Pos) -> str:
        r, c = pos
        v = self.maze.grid[r][c]
        if v == 1:
            return "#222222"
        if v == 2:
            return "#1f7a1f"
        if v == 3:
            return "#b22222"
        return "#ffffff"

    def _paint_cell(self, pos: Pos, color: str) -> None:
        r, c = pos
        x0 = c * self.cell
        y0 = r * self.cell
        self.canvas.create_rectangle(x0, y0, x0 + self.cell, y0 + self.cell, fill=color, outline="")

    def _draw_base_grid(self) -> None:
        self.canvas.delete("all")
        for r in range(self.maze.rows):
            for c in range(self.maze.cols):
                self._paint_cell((r, c), self._cell_color((r, c)))
        self._paint_cell(self.start, "#00aa00")

    def _parse_start(self) -> Pos:
        raw = self.start_var.get().strip()
        parts = raw.split(",")
        if len(parts) != 2:
            raise ValueError("Inicio invalido. Usa formato row,col")
        pos = (int(parts[0].strip()), int(parts[1].strip()))
        if not self.maze.in_bounds(pos) or not self.maze.is_traversable(pos):
            raise ValueError("Inicio fuera de rango o no transitable.")
        return pos

    def _observer(self, event_type: str, pos: Pos) -> None:
        self.events.append((event_type, pos))

    def run_selected(self) -> None:
        if self.animating:
            return
        try:
            self.start = self._parse_start()
        except Exception as e:
            self._set_info(f"Error de inicio: {e}")
            return

        self._draw_base_grid()
        self.events = []
        alg = self.algorithm_var.get()
        heur_name = self.heuristic_var.get()
        heur_fn = manhattan if heur_name == "manhattan" else euclidean

        if alg == "BFS":
            result = bfs(self.maze, self.start, observer=self._observer)
        elif alg == "DFS":
            result = dfs(self.maze, self.start, observer=self._observer)
        elif alg == "Greedy":
            result = greedy_best_first(self.maze, self.start, heur_fn, heur_name, observer=self._observer)
        else:
            result = a_star(self.maze, self.start, heur_fn, heur_name, observer=self._observer)

        self.last_result = result
        self.animating = True
        self._animate_events(0)

    def _animate_events(self, idx: int) -> None:
        if idx >= len(self.events):
            self.animating = False
            self._show_metrics()
            return

        # Paint a chunk per frame for smoother rendering on large mazes.
        chunk = 60
        end = min(len(self.events), idx + chunk)
        for i in range(idx, end):
            event_type, pos = self.events[i]
            if event_type == "frontier":
                if self.maze.grid[pos[0]][pos[1]] not in (2, 3):
                    self._paint_cell(pos, "#7ec8e3")
            elif event_type == "expand":
                if self.maze.grid[pos[0]][pos[1]] not in (2, 3):
                    self._paint_cell(pos, "#3d6df2")
            elif event_type == "path":
                if self.maze.grid[pos[0]][pos[1]] not in (2, 3):
                    self._paint_cell(pos, "#f2c94c")

        delay_ms = max(1, 24 - int(self.speed_var.get()))
        self.root.after(delay_ms, lambda: self._animate_events(end))

    def _show_metrics(self) -> None:
        if self.last_result is None:
            return
        r = self.last_result
        text = (
            "Resultado:\n"
            f"- Algoritmo: {r.algorithm}\n"
            f"- Heuristica: {r.heuristic or '-'}\n"
            f"- Inicio: {r.start}\n"
            f"- Meta alcanzada: {r.goal}\n"
            f"- Longitud camino: {r.path_length}\n"
            f"- Nodos explorados: {r.explored_nodes}\n"
            f"- Tiempo (ms): {r.elapsed_ms:.3f}\n"
            f"- Branching factor: {r.branching_factor:.3f}\n"
            f"- Nodos en camino final: {len(r.path)}\n"
        )
        self._set_info(text)


def main() -> int:
    ap = argparse.ArgumentParser(description="Maze Solver GUI")
    ap.add_argument("--maze", required=True, help="Path to maze .txt file")
    args = ap.parse_args()

    data = read_maze_txt(args.maze)
    maze = Maze.from_grid(data.grid)

    root = tk.Tk()
    MazeApp(root, maze)
    root.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

