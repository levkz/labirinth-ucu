"""
visualization.py — Maze and path visualization module (Lev's branch).

Provides both terminal/Unicode rendering and graphical Matplotlib plots
for Jupyter Notebook & UI presentation.

NOTE: Current implementation is a mock scaffold for the project structure
and notebook preview.
"""

from typing import Any

import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch

type Grid = list[list[str]]
type Coord = tuple[int, int]
type PathResult = list[Coord] | int


def render_unicode(grid: Grid, path: PathResult | None = None) -> str:
    """
    Render the maze and optional shortest path using Unicode blocks.

    Args:
        grid: 2D maze matrix.
        path: Shortest path coordinates or -1 if no exit exists.

    Returns:
        printed formatted string representation of the maze.
    """
    symbol_map = {
        "#": "██",
        ".": "  ",
        "S": "ST",
        "E": "ED",
    }
    path_set = set(path) if isinstance(path, list) else set()

    lines: list[str] = []
    for r, row in enumerate(grid):
        rendered_row: list[str] = []
        for c, cell in enumerate(row):
            if (r, c) in path_set and cell not in ("S", "E"):
                rendered_row.append("··")
            else:
                rendered_row.append(symbol_map.get(cell, f"{cell} "))
        lines.append("".join(rendered_row))

    if path == -1:
        lines.append("\nResult: -1 (No path exists)")
    elif isinstance(path, list):
        lines.append(
            f"\nPath length: {len(path)} cells ({max(len(path) - 1, 0)} steps)"
        )

    return "\n".join(lines)


def plot_maze(
    grid: Grid,
    path: PathResult | None = None,
    title: str = "Maze Shortest Path (Mock Visualization)",
) -> None:
    """
    Display the maze and shortest path as a color-coded Matplotlib plot.

    TODO (Lev):
        - Add step-by-step BFS frontier animation / heatmap of visited cells.
        - Support high-resolution rendering for large mazes.
    """

    # Code values: 0 = empty, 1 = wall, 2 = path, 3 = start, 4 = end
    code_map = {".": 0, "#": 1, "S": 3, "E": 4}
    path_set = set(path) if isinstance(path, list) else set()

    matrix: list[list[int]] = []
    for r, row in enumerate(grid):
        matrix_row: list[int] = []
        for c, cell in enumerate(row):
            if (r, c) in path_set and cell not in ("S", "E"):
                matrix_row.append(2)
            else:
                matrix_row.append(code_map.get(cell, 0))
        matrix.append(matrix_row)

    cmap = ListedColormap(["#f8fafc", "#1e293b", "#38bdf8", "#22c55e", "#ef4444"])

    fig, ax = plt.subplots(
        figsize=(max(5, len(grid[0]) * 0.55), max(3.5, len(grid) * 0.55))
    )
    ax.imshow(matrix, cmap=cmap, vmin=0, vmax=4)

    # Draw grid lines
    ax.set_xticks([x - 0.5 for x in range(len(grid[0]) + 1)], minor=True)
    ax.set_yticks([y - 0.5 for y in range(len(grid) + 1)], minor=True)
    ax.grid(which="minor", color="#cbd5e1", linestyle="-", linewidth=0.8)
    ax.tick_params(
        which="both", bottom=False, left=False, labelbottom=False, labelleft=False
    )

    # Overlay path order indices for clarity
    if isinstance(path, list):
        for idx, (r, c) in enumerate(path):
            label = (
                "S" if grid[r][c] == "S" else ("E" if grid[r][c] == "E" else str(idx))
            )
            text_color = "white" if grid[r][c] in ("S", "E") else "#0f172a"
            ax.text(
                c,
                r,
                label,
                ha="center",
                va="center",
                color=text_color,
                fontsize=9,
                fontweight="bold",
            )
    else:
        for r, row in enumerate(grid):
            for c, cell in enumerate(row):
                if cell in ("S", "E"):
                    ax.text(
                        c,
                        r,
                        cell,
                        ha="center",
                        va="center",
                        color="white",
                        fontsize=10,
                        fontweight="bold",
                    )

    subtitle = (
        "No exit found (-1)"
        if path == -1
        else (
            f"Shortest path: {len(path) - 1} steps"
            if isinstance(path, list)
            else "Maze layout"
        )
    )
    ax.set_title(f"{title}\n{subtitle}", fontsize=12, fontweight="bold", pad=10)

    legend_items = [
        Patch(facecolor="#1e293b", label="Wall (#)"),
        Patch(facecolor="#f8fafc", edgecolor="#cbd5e1", label="Empty (.)"),
        Patch(facecolor="#22c55e", label="Start (S)"),
        Patch(facecolor="#ef4444", label="End (E)"),
        Patch(facecolor="#38bdf8", label="Shortest Path (*)"),
    ]
    ax.legend(
        handles=legend_items, loc="upper left", bbox_to_anchor=(1.02, 1.0), frameon=True
    )
    plt.tight_layout()
    plt.show()


def plot_benchmarks(results: list[dict[str, Any]]) -> None:
    """
    Visualize benchmark runtime results across maze sizes.
    """

    labels = [item["size"] for item in results]
    times = [item["time_ms"] for item in results]

    fig, ax = plt.subplots(figsize=(7, 3.8))
    bars = ax.bar(labels, times, color="#3b82f6", edgecolor="#1d4ed8")
    ax.set_title(
        "Shortest Path Search Runtime (Mock Benchmark)", fontsize=12, fontweight="bold"
    )
    ax.set_xlabel("Maze Dimensions (n x m)")
    ax.set_ylabel("Execution Time (ms)")
    ax.grid(axis="y", linestyle="--", alpha=0.5)

    for bar, t in zip(bars, times):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + max(times) * 0.02,
            f"{t:.2f} ms",
            ha="center",
            va="bottom",
            fontsize=9,
        )

    plt.tight_layout()
    plt.show()
