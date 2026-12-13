"""
generator.py — Maze generation module (Denys's branch).

Generates n x m mazes represented as 2D character matrices using:
'#' (wall), '.' (walkable cell), 'S' (start), 'E' (exit).

NOTE: Current implementation is a mock scaffold returning deterministic
sample mazes for testing and demonstration.
"""

type Grid = list[list[str]]


def generate_maze(
    rows: int = 7,
    cols: int = 11,
    seed: int | None = None,
    solvable: bool = True,
) -> Grid:
    """
    [MOCK] Generate an n x m maze matrix.

    Args:
        rows: Desired number of rows (n).
        cols: Desired number of columns (m).
        seed: Optional random seed for reproducibility.
        solvable: If False, returns a mock maze with no valid path to 'E'.

    Returns:
        2D list of characters representing the generated maze.

    TODO (Denys):
        - Implement real maze generation (e.g. Randomized DFS / Prim's / Kruskal's).
        - Support arbitrary dimensions up to |n, m| < 10^4.
        - Guarantee connectivity when solvable=True and optional loops/difficulty.
    """
    _ = (rows, cols, seed)  # Reserved for full implementation

    if not solvable:
        raw = [
            "########",
            "#S..#..#",
            "#.#.##.#",
            "#...#E.#",
            "########",
        ]
        return [list(row) for row in raw]

    # Mock generated 7x11 maze
    raw = [
        "###########",
        "#S..#.....#",
        "#.#.#.###.#",
        "#.#...#...#",
        "#.#####.#.#",
        "#.......#E#",
        "###########",
    ]
    return [list(row) for row in raw]
