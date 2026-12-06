"""
pathfinder.py — Shortest path search algorithm module (Olia's branch).

Finds the shortest path from 'S' to 'E' in an n x m maze matrix.
Output contract:
- List of coordinate tuples [(r, c), ...] representing the shortest path.
- -1 if there is no exit / no valid path exists.
"""

from collections import deque

from parser import find_endpoints

def find_shortest_path(
    grid: list[list[str]],
    start: tuple[int, int] | None = None,
    end: tuple[int, int] | None = None,
) -> list[tuple[int, int]] | int:
    """
    Find the shortest path from start to end in the maze using BFS.

    Args:
        grid: 2D maze matrix containing '#', '.', 'S', 'E'.
        start: Optional (row, col) start coordinate. Detected from 'S' if None.
        end: Optional (row, col) end coordinate. Detected from 'E' if None.

    Returns:
        List of (row, col) tuples for the shortest path, or -1 if unreachable.
    """
    if not grid or not grid[0]:
        return -1

    if start is None or end is None:
        found_start, found_end = find_endpoints(grid)
        start = start or found_start
        end = end or found_end

    if start is None or end is None:
        return -1

    rows, cols = len(grid), len(grid[0])
    for r, c in (start, end):
        if not (0 <= r < rows and 0 <= c < cols) or grid[r][c] == "#":
            return -1

    previous: list[list[tuple[int, int] | None]] = [[None] * cols for _ in range(rows)]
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

    path = [end]
    while path[-1] != start:
        r, c = path[-1]
        step = previous[r][c]
        assert step is not None  # every cell on the path has a predecessor
        path.append(step)

    path.reverse()
    return path
