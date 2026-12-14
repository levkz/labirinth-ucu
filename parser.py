"""
parser.py — Maze parsing and serialization module (Anna's branch).

Handles converting mazes between text / CSV formats and the internal
2D matrix data structure (`list[list[str]]`), as well as locating the
start ('S') and exit ('E') coordinates.

NOTE: Current implementation is a mock scaffold for project setup and
interim demonstration.
"""

import csv
from pathlib import Path

type Grid = list[list[str]]
type Coord = tuple[int, int]

WALL = "#"
EMPTY = "."
START = "S"
END = "E"


def find_endpoints(grid: Grid) -> tuple[Coord | None, Coord | None]:
    """Locate the start ('S') and end ('E') coordinates in the maze grid."""
    start: Coord | None = None
    end: Coord | None = None
    for r, row in enumerate(grid):
        for c, cell in enumerate(row):
            if cell == START:
                start = (r, c)
            elif cell == END:
                end = (r, c)
    return start, end


def parse_text(maze_text: str) -> tuple[Grid, Coord | None, Coord | None]:
    """
    [MOCK] Convert a multiline ASCII maze string into a 2D matrix.

    Args:
        maze_text: Multiline string using '#', '.', 'S', 'E'.

    Returns:
        Tuple of (grid, start_coord, end_coord).

    TODO (Anna):
        - Validate rectangular shape and enforce |n, m| < 10^4.
        - Raise explicit ValueError on invalid characters or missing/multiple S/E.
    """
    lines = [line.strip() for line in maze_text.strip().splitlines() if line.strip()]
    grid: Grid = [
        [cell.strip() for cell in line.split(",")] if "," in line else list(line)
        for line in lines
    ]
    start, end = find_endpoints(grid)
    return grid, start, end


def to_text(grid: Grid, path: list[Coord] | int | None = None) -> str:
    """
    [MOCK] Convert a 2D matrix (and optional shortest path) back into text.

    Args:
        grid: 2D maze matrix.
        path: Optional list of (row, col) coordinates or -1.

    Returns:
        Formatted multiline maze string.
    """
    rendered = [row[:] for row in grid]
    if isinstance(path, list):
        for r, c in path:
            if rendered[r][c] not in (START, END):
                rendered[r][c] = "*"
    return "\n".join("".join(row) for row in rendered)


def load_csv(filepath: str | Path) -> tuple[Grid, Coord | None, Coord | None]:
    """
    [MOCK] Load an n x m maze matrix from a .csv file.

    Args:
        filepath: Path to the CSV file.

    Returns:
        Tuple of (grid, start_coord, end_coord).

    TODO (Anna):
        - Support both comma-separated cells and dense string rows.
        - Add streaming/memory checks for large matrices up to 10^4 x 10^4.
    """
    grid: Grid = []
    with open(filepath, mode="r", encoding="utf-8", newline="") as f:
        reader = csv.reader(f)
        for row in reader:
            cleaned = [cell.strip() for cell in row if cell.strip() != ""]
            if cleaned:
                grid.append(cleaned)
    start, end = find_endpoints(grid)
    return grid, start, end


def save_csv(grid: Grid, filepath: str | Path) -> None:
    """
    [MOCK] Save a 2D maze matrix into a .csv file.

    Args:
        grid: 2D maze matrix.
        filepath: Output CSV file path.
    """
    with open(filepath, mode="w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerows(grid)
