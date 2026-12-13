"""Maze and benchmark visualization utilities (Unicode, Rich, Matplotlib)."""

import time
from typing import Any

from rich.console import Console
from rich.live import Live
from rich.panel import Panel
from rich.text import Text

from parser import Coord, Grid
from pathfinder import PathResult, SearchTrace

_BASE_CELLS: dict[str, tuple[str, str | None]] = {
    "#": ("██", "bright_black"),
    "S": ("SS", "bold black on green"),
    "E": ("EE", "bold white on red"),
}


def render_unicode(grid: Grid, path: PathResult | None = None) -> str:
    """Render the maze and optional shortest path using Unicode blocks."""
    symbol_map = {
        "#": "██",
        ".": "  ",
        "S": "SS",
        "E": "EE",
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

    return "\n".join(lines)


def _cell_style(
    cell: str,
    coord: Coord,
    visited: set[Coord],
    frontier: set[Coord],
    current: Coord | None,
    path: set[Coord],
) -> tuple[str, str | None]:
    """Return the (glyph, style) pair for a single maze cell."""
    if cell in _BASE_CELLS:
        return _BASE_CELLS[cell]
    if coord in path:
        return "▒▒", "bold bright_green"
    if coord == current:
        return "▓▓", "bold bright_yellow"
    if coord in frontier:
        return "▒▒", "bold magenta"
    if coord in visited:
        return "░░", "blue"
    return "  ", None


def render_maze(
    grid: Grid,
    visited: set[Coord],
    frontier: set[Coord],
    current: Coord | None = None,
    path: set[Coord] | None = None,
) -> Text:
    """Render the maze as styled Rich Text."""
    path_cells = path or set()
    text = Text()
    for r, row in enumerate(grid):
        for c, cell in enumerate(row):
            glyph, style = _cell_style(cell, (r, c), visited, frontier, current, path_cells)
            text.append(glyph, style=style)
        if r < len(grid) - 1:
            text.append("\n")
    return text


def maze_panel(
    grid: Grid,
    title: str,
    subtitle: str,
    border: str,
    visited: set[Coord],
    frontier: set[Coord],
    current: Coord | None = None,
    path: set[Coord] | None = None,
) -> Panel:
    """Wrap the rendered maze inside a Rich Panel."""
    return Panel.fit(
        render_maze(grid, visited, frontier, current, path),
        title=f"[bold]{title}[/]",
        subtitle=subtitle,
        border_style=border,
    )


def show_maze(grid: Grid, path: PathResult | None = None, title: str = "Maze") -> None:
    """Render a maze and optional shortest path with Rich."""
    if path == -1:
        panel = maze_panel(grid, title, "[bold red]No path (-1)[/]", "red", set(), set())
    elif isinstance(path, list):
        status = f"[bold green]Solved ({max(len(path) - 1, 0)} steps)[/]"
        panel = maze_panel(grid, title, status, "green", set(), set(), path=set(path))
    else:
        panel = maze_panel(grid, title, "[dim]Maze layout[/]", "bright_black", set(), set())
    Console().print(panel)


def animate_maze(
    grid: Grid,
    trace: SearchTrace,
    speed: float = 8.0,
    title: str = "Maze BFS",
) -> None:
    """Animate BFS exploration for a single maze in the terminal."""
    if speed <= 0:
        raise ValueError("speed must be greater than 0")

    console = Console()
    if console.is_terminal and grid:
        req_width = len(grid[0]) * 2 + 2
        req_height = len(grid) + 2
        if req_width > console.width or req_height > console.height:
            raise ValueError(
                f"Maze ({len(grid)}x{len(grid[0])}, needs {req_width}x{req_height} chars) "
                f"exceeds terminal size ({console.width}x{console.height})"
            )

    visited: set[Coord] = set()
    frontier: set[Coord] = {trace.start} if trace.start is not None else set()
    delay = 1.0 / speed

    initial = maze_panel(grid, title, "[dim]Ready[/]", "bright_black", visited, frontier)
    with Live(initial, console=console, refresh_per_second=30) as live:
        for step in trace.steps:
            time.sleep(delay)
            frontier.discard(step.current)
            visited.add(step.current)
            frontier.update(step.discovered)
            status = f"[yellow]Visited: {len(visited)} | Queue: {len(frontier)}[/]"
            live.update(maze_panel(grid, title, status, "yellow", visited, frontier, step.current))

        time.sleep(delay)
        if isinstance(trace.path, list):
            status = f"[bold green]Solved ({max(len(trace.path) - 1, 0)} steps)[/]"
            final = maze_panel(grid, title, status, "green", visited, set(), path=set(trace.path))
        else:
            final = maze_panel(grid, title, "[bold red]No path[/]", "red", visited, set())
        live.update(final)


def plot_benchmarks(results: list[dict[str, Any]]) -> None:
    """Visualize benchmark runtime results across maze sizes."""
    if not results:
        raise ValueError("No benchmark results to plot")

    import matplotlib.pyplot as plt

    labels = [item["size"] for item in results]
    times = [item["time_ms"] for item in results]

    fig, ax = plt.subplots(figsize=(7, 3.8))
    bars = ax.bar(labels, times, color="#3b82f6", edgecolor="#1d4ed8")
    ax.set_title("Shortest Path Search Runtime", fontsize=12, fontweight="bold")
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
