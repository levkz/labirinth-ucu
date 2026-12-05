"""
visualization.py — Maze and path visualization module (Lev's branch).

Provides both terminal/Unicode rendering and graphical Matplotlib plots
for Jupyter Notebook & UI presentation.

NOTE: Current implementation is a mock scaffold for the project structure
and notebook preview.
"""

from __future__ import annotations

import time
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any, TypeAlias

from rich.align import Align
from rich.console import Console, Group
from rich.live import Live
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

Grid: TypeAlias = list[list[str]]
Coord: TypeAlias = tuple[int, int]
PathResult: TypeAlias = list[Coord] | int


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
    import matplotlib.pyplot as plt
    from matplotlib.colors import ListedColormap
    from matplotlib.patches import Patch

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
    import matplotlib.pyplot as plt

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


@dataclass(frozen=True)
class MazeItem:
    """Container pairing a maze grid with its display title and solved path."""

    title: str
    grid: Grid
    path: PathResult


def render_rich_maze(
    grid: Grid,
    path: PathResult | None = None,
    revealed_steps: int | None = None,
) -> Text:
    """
    Render a maze as styled Rich Text, optionally revealing only the first
    `revealed_steps` squares of the precomputed solution path.
    """
    if isinstance(path, list):
        limit = (
            len(path)
            if revealed_steps is None
            else max(0, min(revealed_steps, len(path)))
        )
        revealed_slice = path[:limit]
        revealed_set = set(revealed_slice)
        head = revealed_slice[-1] if 0 < limit < len(path) else None
        solved = len(path) > 0 and limit >= len(path)
    else:
        revealed_set = set()
        head = None
        solved = False

    text = Text()
    last_row = len(grid) - 1
    for r, row in enumerate(grid):
        for c, cell in enumerate(row):
            coord = (r, c)
            if cell == "#":
                text.append("██", style="bright_black")
            elif cell == "S":
                style = (
                    "bold black on bright_green"
                    if coord in revealed_set
                    else "bold black on green"
                )
                text.append("SS", style=style)
            elif cell == "E":
                style = "bold black on bright_green" if solved else "bold white on red"
                text.append("EE", style=style)
            elif coord == head:
                text.append("▓▓", style="bold bright_yellow")
            elif coord in revealed_set:
                style = "bold bright_green" if solved else "bold bright_cyan"
                text.append("▒▒", style=style)
            else:
                text.append("  ")
        if r < last_row:
            text.append("\n")

    return text


def _build_maze_panel(item: MazeItem, step: int) -> Panel:
    """Build a Rich Panel for a single maze at animation frame `step`."""
    if not isinstance(item.path, list):
        border_style = "red"
        subtitle = "[bold red]No path (-1)[/]"
        body = render_rich_maze(item.grid, item.path)
    else:
        total = len(item.path)
        revealed = min(step, total)
        step_count = max(total - 1, 0)
        if revealed == 0:
            border_style = "bright_black"
            subtitle = f"[dim]Ready ({step_count} steps)[/]"
        elif revealed < total:
            border_style = "cyan"
            subtitle = f"[cyan]Square {revealed}/{total}[/]"
        else:
            border_style = "green"
            subtitle = f"[bold green]Solved ({step_count} steps)[/]"
        body = render_rich_maze(item.grid, item.path, revealed_steps=revealed)

    return Panel(
        Align.center(body),
        title=f"[bold]{item.title}[/]",
        subtitle=subtitle,
        border_style=border_style,
        padding=(0, 1),
    )


def build_maze_grid_renderable(
    items: Sequence[MazeItem],
    step: int,
    speed: float,
    max_steps: int,
    rows: int = 3,
    cols: int = 3,
) -> Group:
    """Compose the header, rows x cols maze grid, and legend into one renderable."""
    capacity = rows * cols
    visible_items = list(items[:capacity])

    solved_count = sum(
        1
        for item in visible_items
        if isinstance(item.path, list) and len(item.path) > 0 and step >= len(item.path)
    )
    solvable_count = sum(1 for item in visible_items if isinstance(item.path, list))

    header = Text.assemble(
        ("Maze Solution Playback", "bold white"),
        ("  •  ", "dim"),
        (f"Speed: {speed:g} sq/s", "bold cyan"),
        ("  •  ", "dim"),
        (f"Frame: {min(step, max_steps)}/{max_steps}", "bold yellow"),
        ("  •  ", "dim"),
        (f"Solved: {solved_count}/{solvable_count}", "bold green"),
    )

    grid_table = Table.grid(padding=(0, 1))
    for _ in range(cols):
        grid_table.add_column(justify="center")

    for r in range(rows):
        row_panels: list[Panel] = []
        for c in range(cols):
            idx = r * cols + c
            if idx < len(visible_items):
                row_panels.append(_build_maze_panel(visible_items[idx], step))
            else:
                row_panels.append(
                    Panel(Text("Empty", style="dim"), border_style="bright_black")
                )
        grid_table.add_row(*row_panels)

    legend = Text.assemble(
        ("ST", "bold black on green"),
        (" Start  ", "dim"),
        ("ED", "bold white on red"),
        (" Exit  ", "dim"),
        ("██", "bright_black"),
        (" Wall  ", "dim"),
        ("▓▓", "bold bright_yellow"),
        (" Current  ", "dim"),
        ("▒▒", "bold bright_cyan"),
        (" Path  ", "dim"),
        ("▒▒", "bold bright_green"),
        (" Solved", "dim"),
    )

    return Group(Align.center(header), grid_table, Align.center(legend))


def animate_maze_grid(
    items: Sequence[MazeItem],
    speed: float = 8.0,
    rows: int = 3,
    cols: int = 3,
    screen: bool = False,
    console: Console | None = None,
) -> None:
    """
    Animate precomputed maze solutions one square at a time in a rows x cols grid.

    Args:
        items: Mazes paired with their precomputed shortest paths.
        speed: Playback rate in revealed squares per second (must be > 0).
        rows: Number of grid rows (default 3).
        cols: Number of grid columns (default 3).
        screen: Use terminal alternate screen buffer if True.
        console: Optional Rich Console instance.
    """
    if speed <= 0:
        raise ValueError("speed must be greater than 0")

    capacity = rows * cols
    visible = list(items[:capacity])
    max_steps = max(
        (len(item.path) for item in visible if isinstance(item.path, list)),
        default=0,
    )
    delay = 1.0 / speed
    refresh_rate = max(10, min(60, int(speed) + 4))

    initial = build_maze_grid_renderable(
        visible, 0, speed, max_steps, rows=rows, cols=cols
    )
    with Live(
        initial,
        console=console,
        refresh_per_second=refresh_rate,
        screen=screen,
    ) as live:
        for step in range(max_steps + 1):
            live.update(
                build_maze_grid_renderable(
                    visible, step, speed, max_steps, rows=rows, cols=cols
                )
            )
            if step < max_steps:
                time.sleep(delay)
