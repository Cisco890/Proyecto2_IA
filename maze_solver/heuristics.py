from __future__ import annotations

import math
from typing import Iterable

from .types import Pos


def manhattan(p: Pos, goals: Iterable[Pos]) -> float:
    pr, pc = p
    best = math.inf
    for gr, gc in goals:
        d = abs(pr - gr) + abs(pc - gc)
        if d < best:
            best = d
    return float(best)


def euclidean(p: Pos, goals: Iterable[Pos]) -> float:
    pr, pc = p
    best = math.inf
    for gr, gc in goals:
        d = math.hypot(pr - gr, pc - gc)
        if d < best:
            best = d
    return float(best)

