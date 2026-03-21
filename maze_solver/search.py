from __future__ import annotations

import heapq
from collections import deque
from time import perf_counter
from typing import Callable, Optional

from .maze import Maze
from .types import HeuristicFn, Pos, SearchResult

ObserverFn = Callable[[str, Pos], None]


def _reconstruct_path(came_from: dict[Pos, Pos], start: Pos, goal: Pos) -> list[Pos]:
    cur = goal
    out = [cur]
    while cur != start:
        cur = came_from[cur]
        out.append(cur)
    out.reverse()
    return out


def _finalize(
    *,
    algorithm: str,
    heuristic: Optional[str],
    run_type: str,
    start: Pos,
    goal: Optional[Pos],
    path: list[Pos],
    explored_nodes: int,
    elapsed_ms: float,
    total_generated_neighbors: int,
) -> SearchResult:
    branching = (total_generated_neighbors / explored_nodes) if explored_nodes > 0 else 0.0
    path_length = (len(path) - 1) if path else None
    return SearchResult(
        algorithm=algorithm,
        heuristic=heuristic,
        run_type=run_type,
        start=start,
        goal=goal,
        path=path,
        path_length=path_length,
        explored_nodes=explored_nodes,
        elapsed_ms=elapsed_ms,
        branching_factor=branching,
    )


def bfs(
    maze: Maze,
    start: Pos,
    observer: Optional[ObserverFn] = None,
    run_type: str = "base",
) -> SearchResult:
    t0 = perf_counter()
    q: deque[Pos] = deque([start])
    came_from: dict[Pos, Pos] = {}
    visited: set[Pos] = {start}

    explored = 0
    gen_neighbors = 0

    goal: Optional[Pos] = None
    while q:
        cur = q.popleft()
        explored += 1
        if observer:
            observer("expand", cur)
        if cur in maze.goals:
            goal = cur
            break

        nbrs = maze.neighbors(cur)
        gen_neighbors += len(nbrs)
        for nxt in nbrs:
            if nxt in visited:
                continue
            visited.add(nxt)
            came_from[nxt] = cur
            q.append(nxt)
            if observer:
                observer("frontier", nxt)

    path: list[Pos] = []
    if goal is not None:
        path = _reconstruct_path(came_from, start, goal)
        if observer:
            for p in path:
                observer("path", p)
    elapsed_ms = (perf_counter() - t0) * 1000.0
    return _finalize(
        algorithm="BFS",
        heuristic=None,
        run_type=run_type,
        start=start,
        goal=goal,
        path=path,
        explored_nodes=explored,
        elapsed_ms=elapsed_ms,
        total_generated_neighbors=gen_neighbors,
    )


def dfs(
    maze: Maze,
    start: Pos,
    observer: Optional[ObserverFn] = None,
    run_type: str = "base",
) -> SearchResult:
    t0 = perf_counter()
    stack: list[Pos] = [start]
    came_from: dict[Pos, Pos] = {}
    visited: set[Pos] = {start}

    explored = 0
    gen_neighbors = 0
    goal: Optional[Pos] = None

    while stack:
        cur = stack.pop()
        explored += 1
        if observer:
            observer("expand", cur)
        if cur in maze.goals:
            goal = cur
            break

        nbrs = maze.neighbors(cur)
        gen_neighbors += len(nbrs)

        # Stack is LIFO: push in reverse so that pop order respects priority
        for nxt in reversed(nbrs):
            if nxt in visited:
                continue
            visited.add(nxt)
            came_from[nxt] = cur
            stack.append(nxt)
            if observer:
                observer("frontier", nxt)

    path: list[Pos] = []
    if goal is not None:
        path = _reconstruct_path(came_from, start, goal)
        if observer:
            for p in path:
                observer("path", p)
    elapsed_ms = (perf_counter() - t0) * 1000.0
    return _finalize(
        algorithm="DFS",
        heuristic=None,
        run_type=run_type,
        start=start,
        goal=goal,
        path=path,
        explored_nodes=explored,
        elapsed_ms=elapsed_ms,
        total_generated_neighbors=gen_neighbors,
    )


def greedy_best_first(
    maze: Maze,
    start: Pos,
    h: HeuristicFn,
    heuristic_name: str,
    observer: Optional[ObserverFn] = None,
    run_type: str = "base",
) -> SearchResult:
    t0 = perf_counter()
    counter = 0
    pq: list[tuple[float, int, Pos]] = []
    heapq.heappush(pq, (h(start, maze.goals), counter, start))
    counter += 1

    came_from: dict[Pos, Pos] = {}
    visited: set[Pos] = {start}

    explored = 0
    gen_neighbors = 0
    goal: Optional[Pos] = None

    while pq:
        _, _, cur = heapq.heappop(pq)
        explored += 1
        if observer:
            observer("expand", cur)
        if cur in maze.goals:
            goal = cur
            break

        nbrs = maze.neighbors(cur)
        gen_neighbors += len(nbrs)
        for nxt in nbrs:
            if nxt in visited:
                continue
            visited.add(nxt)
            came_from[nxt] = cur
            heapq.heappush(pq, (h(nxt, maze.goals), counter, nxt))
            counter += 1
            if observer:
                observer("frontier", nxt)

    path: list[Pos] = []
    if goal is not None:
        path = _reconstruct_path(came_from, start, goal)
        if observer:
            for p in path:
                observer("path", p)
    elapsed_ms = (perf_counter() - t0) * 1000.0
    return _finalize(
        algorithm="Greedy",
        heuristic=heuristic_name,
        run_type=run_type,
        start=start,
        goal=goal,
        path=path,
        explored_nodes=explored,
        elapsed_ms=elapsed_ms,
        total_generated_neighbors=gen_neighbors,
    )


def a_star(
    maze: Maze,
    start: Pos,
    h: HeuristicFn,
    heuristic_name: str,
    observer: Optional[ObserverFn] = None,
    run_type: str = "base",
) -> SearchResult:
    t0 = perf_counter()
    counter = 0
    pq: list[tuple[float, float, int, Pos]] = []  # (f, h, tie, pos)

    g_score: dict[Pos, float] = {start: 0.0}
    h0 = h(start, maze.goals)
    heapq.heappush(pq, (h0, h0, counter, start))
    counter += 1

    came_from: dict[Pos, Pos] = {}
    closed: set[Pos] = set()

    explored = 0
    gen_neighbors = 0
    goal: Optional[Pos] = None

    while pq:
        _, _, _, cur = heapq.heappop(pq)
        if cur in closed:
            continue
        closed.add(cur)
        explored += 1
        if observer:
            observer("expand", cur)

        if cur in maze.goals:
            goal = cur
            break

        nbrs = maze.neighbors(cur)
        gen_neighbors += len(nbrs)
        cur_g = g_score[cur]
        for nxt in nbrs:
            tentative_g = cur_g + 1.0
            if nxt in closed and tentative_g >= g_score.get(nxt, float("inf")):
                continue
            if tentative_g < g_score.get(nxt, float("inf")):
                came_from[nxt] = cur
                g_score[nxt] = tentative_g
                hn = h(nxt, maze.goals)
                fn = tentative_g + hn
                heapq.heappush(pq, (fn, hn, counter, nxt))
                counter += 1
                if observer:
                    observer("frontier", nxt)

    path: list[Pos] = []
    if goal is not None:
        path = _reconstruct_path(came_from, start, goal)
        if observer:
            for p in path:
                observer("path", p)
    elapsed_ms = (perf_counter() - t0) * 1000.0
    return _finalize(
        algorithm="A*",
        heuristic=heuristic_name,
        run_type=run_type,
        start=start,
        goal=goal,
        path=path,
        explored_nodes=explored,
        elapsed_ms=elapsed_ms,
        total_generated_neighbors=gen_neighbors,
    )

