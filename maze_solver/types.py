from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Iterable, Optional, Tuple

Pos = Tuple[int, int]  # (row, col)


@dataclass(frozen=True)
class SearchResult:
    algorithm: str
    heuristic: Optional[str]
    run_type: str
    start: Pos
    goal: Optional[Pos]
    path: list[Pos]
    path_length: Optional[int]
    explored_nodes: int
    elapsed_ms: float
    branching_factor: float


HeuristicFn = Callable[[Pos, Iterable[Pos]], float]

