"""
pathfinder.py — Shortest path search algorithm module (Olia's branch).

Finds the shortest path from 'S' to 'E' in an n x m maze matrix.
Output contract:
- List of coordinate tuples [(r, c), ...] representing the shortest path.
- -1 if there is no exit / no valid path exists.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from typing import TypeAlias

from parser import find_endpoints

Grid: TypeAlias = list[list[str]]
Coord: TypeAlias = tuple[int, int]
PathResult: TypeAlias = list[Coord] | int


@dataclass(frozen=True)
class BFSStep:
    """Single BFS queue expansion recorded for algorithm visualization."""

    current: Coord
    discovered: tuple[Coord, ...]
    depth: int


@dataclass(frozen=True)
class SearchTrace:
    """Full BFS execution trace alongside the final shortest-path result."""

    start: Coord | None
    end: Coord | None
    steps: list[BFSStep]
    distances: dict[Coord, int]
    path: PathResult


def _resolve_valid_endpoints(
    grid: Grid,
    start: Coord | None = None,
    end: Coord | None = None,
) -> tuple[Coord, Coord] | None:
    """Validate grid dimensions and resolve passable start/end coordinates."""
    if not grid or not grid[0]:
        return None

    if start is None or end is None:
        found_start, found_end = find_endpoints(grid)
        start = start or found_start
        end = end or found_end

    if start is None or end is None:
        return None

    rows, cols = len(grid), len(grid[0])
    for r, c in (start, end):
        if not (0 <= r < rows and 0 <= c < cols) or grid[r][c] == "#":
            return None

    return start, end


def _reconstruct_path(
    previous: list[list[Coord | None]],
    start: Coord,
    end: Coord,
) -> list[Coord]:
    """Reconstruct shortest path from `start` to `end` using parent pointers."""
    path: list[Coord] = [end]
    while path[-1] != start:
        r, c = path[-1]
        step = previous[r][c]
        assert step is not None  # every cell on the path has a predecessor
        path.append(step)

    path.reverse()
    return path


def find_shortest_path(
    grid: Grid,
    start: Coord | None = None,
    end: Coord | None = None,
) -> PathResult:
    """
    Find the shortest path from start to end in the maze using BFS.

    Args:
        grid: 2D maze matrix containing '#', '.', 'S', 'E'.
        start: Optional (row, col) start coordinate. Detected from 'S' if None.
        end: Optional (row, col) end coordinate. Detected from 'E' if None.

    Returns:
        List of (row, col) tuples for the shortest path, or -1 if unreachable.
    """
    endpoints = _resolve_valid_endpoints(grid, start, end)
    if endpoints is None:
        return -1

    start, end = endpoints
    rows, cols = len(grid), len(grid[0])
    previous: list[list[Coord | None]] = [[None] * cols for _ in range(rows)]
    previous[start[0]][start[1]] = start
    queue = deque([start])

    while queue:
        current = queue.popleft()
        if current == end:
            break

        r, c = current
        for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
            if (
                0 <= nr < rows
                and 0 <= nc < cols
                and grid[nr][nc] != "#"
                and previous[nr][nc] is None
            ):
                previous[nr][nc] = current
                queue.append((nr, nc))

    if previous[end[0]][end[1]] is None:
        return -1

    return _reconstruct_path(previous, start, end)


def trace_shortest_path(
    grid: Grid,
    start: Coord | None = None,
    end: Coord | None = None,
) -> SearchTrace:
    """
    Run BFS and return a step-by-step trace alongside the shortest path.

    Args:
        grid: 2D maze matrix containing '#', '.', 'S', 'E'.
        start: Optional (row, col) start coordinate. Detected from 'S' if None.
        end: Optional (row, col) end coordinate. Detected from 'E' if None.

    Returns:
        SearchTrace containing recorded BFS expansions, distances, and path (-1 if unreachable).
    """
    endpoints = _resolve_valid_endpoints(grid, start, end)
    if endpoints is None:
        return SearchTrace(start=start, end=end, steps=[], distances={}, path=-1)

    start, end = endpoints
    rows, cols = len(grid), len(grid[0])
    previous: list[list[Coord | None]] = [[None] * cols for _ in range(rows)]
    previous[start[0]][start[1]] = start
    distances: dict[Coord, int] = {start: 0}
    queue = deque([start])
    steps: list[BFSStep] = []

    while queue:
        current = queue.popleft()
        current_depth = distances[current]

        if current == end:
            steps.append(BFSStep(current=current, discovered=(), depth=current_depth))
            break

        r, c = current
        discovered: list[Coord] = []
        for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
            if (
                0 <= nr < rows
                and 0 <= nc < cols
                and grid[nr][nc] != "#"
                and previous[nr][nc] is None
            ):
                neighbor = (nr, nc)
                previous[nr][nc] = current
                distances[neighbor] = current_depth + 1
                discovered.append(neighbor)
                queue.append(neighbor)

        steps.append(BFSStep(current=current, discovered=tuple(discovered), depth=current_depth))

    if previous[end[0]][end[1]] is None:
        return SearchTrace(start=start, end=end, steps=steps, distances=distances, path=-1)

    return SearchTrace(
        start=start,
        end=end,
        steps=steps,
        distances=distances,
        path=_reconstruct_path(previous, start, end),
    )
