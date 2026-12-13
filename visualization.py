"""
visualization.py — Maze and path visualization module (Lev's branch).

Provides both terminal/Unicode rendering and graphical Matplotlib plots
for Jupyter Notebook & UI presentation.

NOTE: Current implementation is a mock scaffold for the project structure
and notebook preview.
"""

import time
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any, Literal, Self

from rich.align import Align
from rich.console import Console, Group
from rich.live import Live
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from pathfinder import SearchTrace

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
    """Container pairing a maze grid with its display title and BFS trace."""

    title: str
    grid: Grid
    trace: SearchTrace


@dataclass(frozen=True)
class MazeFrameState:
    """Visual state of a single maze at one animation frame."""

    phase: Literal["ready", "searching", "solved", "failed"]
    visited: frozenset[Coord] = frozenset()
    frontier: frozenset[Coord] = frozenset()
    current: frozenset[Coord] = frozenset()
    path: frozenset[Coord] = frozenset()

    @classmethod
    def with_defaults(
        cls,
        phase: Literal["ready", "searching", "solved", "failed"],
        *,
        visited: frozenset[Coord] = frozenset(),
        frontier: frozenset[Coord] = frozenset(),
        current: frozenset[Coord] = frozenset(),
        path: frozenset[Coord] = frozenset(),
    ) -> Self:
        """Build a MazeFrameState with default empty sets for omitted fields."""
        return cls(
            phase=phase, visited=visited, frontier=frontier, current=current, path=path
        )


def build_maze_timeline(item: MazeItem) -> list[MazeFrameState]:
    """Precompute the sequence of BFS frames for a single maze."""
    trace = item.trace
    timeline: list[MazeFrameState] = [MazeFrameState.with_defaults("ready")]
    visited: set[Coord] = set()
    frontier: set[Coord] = {trace.start} if trace.start is not None else set()

    for step in trace.steps:
        frontier.discard(step.current)
        visited.add(step.current)
        frontier.update(step.discovered)
        timeline.append(
            MazeFrameState.with_defaults(
                "searching",
                visited=frozenset(visited),
                frontier=frozenset(frontier),
                current=frozenset({step.current}),
            )
        )

    final_phase: Literal["solved", "failed"] = (
        "solved" if isinstance(trace.path, list) else "failed"
    )
    final_path = frozenset(trace.path) if isinstance(trace.path, list) else frozenset()
    timeline.append(
        MazeFrameState.with_defaults(
            final_phase, visited=frozenset(visited), path=final_path
        )
    )
    return timeline


_CELL_TOKENS: dict[str, tuple[str, str | None]] = {
    "wall": ("██", "bright_black"),
    "empty": ("  ", None),
    "start": ("SS", "bold black on green"),
    "exit": ("EE", "bold white on red"),
    "exit_solved": ("EE", "bold black on bright_green"),
    "current": ("▓▓", "bold bright_yellow"),
    "frontier": ("▒▒", "bold magenta"),
    "visited": ("░░", "blue"),
    "visited_failed": ("░░", "dim red"),
    "path": ("▒▒", "bold bright_green"),
}

_PANEL_BORDER_STYLES: dict[str, str] = {
    "ready": "bright_black",
    "searching": "yellow",
    "solved": "green",
    "failed": "red",
}

_LEGEND_ENTRIES: tuple[tuple[str, str], ...] = (
    ("start", "Start"),
    ("exit", "Exit"),
    ("wall", "Wall"),
    ("current", "Current"),
    ("frontier", "Queue"),
    ("visited", "Visited"),
    ("path", "Path"),
)


def _resolve_cell_key(cell: str, coord: Coord, state: MazeFrameState) -> str:
    """Map a grid cell and frame state to a key in `_CELL_TOKENS`."""
    if cell == "#":
        return "wall"
    if cell == "S":
        return "start"
    if cell == "E":
        return "exit_solved" if state.phase == "solved" else "exit"

    overlays = (
        (coord in state.path, "path"),
        (coord in state.current, "current"),
        (coord in state.frontier, "frontier"),
        (
            coord in state.visited,
            "visited_failed" if state.phase == "failed" else "visited",
        ),
    )
    for matches, token_key in overlays:
        if matches:
            return token_key
    return "empty"


def _format_panel_subtitle(frame: MazeFrameState, path: PathResult) -> str:
    """Format the panel subtitle string for the current frame phase."""
    step_count = len(path) - 1 if isinstance(path, list) else 0
    visited_count = len(frame.visited)
    formatters = {
        "ready": lambda: (
            f"[dim]Ready ({step_count} steps)[/]"
            if isinstance(path, list)
            else "[dim]Ready[/]"
        ),
        "searching": lambda: f"[yellow]BFS {visited_count} · Q:{len(frame.frontier)}[/]",
        "solved": lambda: f"[bold green]{step_count} steps · {visited_count} vis[/]",
        "failed": lambda: f"[bold red]No path · {visited_count} vis[/]",
    }
    return formatters[frame.phase]()


def _build_legend() -> Text:
    """Build the footer legend from `_CELL_TOKENS`."""
    legend = Text()
    for idx, (token_key, label) in enumerate(_LEGEND_ENTRIES):
        glyph, style = _CELL_TOKENS[token_key]
        legend.append(glyph, style=style)
        suffix = f" {label}" if idx == len(_LEGEND_ENTRIES) - 1 else f" {label}  "
        legend.append(suffix, style="dim")
    return legend


def render_rich_maze(grid: Grid, state: MazeFrameState) -> Text:
    """Render a maze as styled Rich Text for the given `MazeFrameState`."""
    text = Text()
    last_row = len(grid) - 1
    for r, row in enumerate(grid):
        for c, cell in enumerate(row):
            glyph, style = _CELL_TOKENS[_resolve_cell_key(cell, (r, c), state)]
            text.append(glyph, style=style)
        if r < last_row:
            text.append("\n")
    return text


def _build_maze_panel(item: MazeItem, frame: MazeFrameState) -> Panel:
    """Build a Rich Panel for a single maze at `frame`."""
    return Panel(
        Align.center(render_rich_maze(item.grid, frame)),
        title=f"[bold]{item.title}[/]",
        subtitle=_format_panel_subtitle(frame, item.trace.path),
        border_style=_PANEL_BORDER_STYLES[frame.phase],
        padding=(0, 1),
    )


def build_maze_grid_renderable(
    items: Sequence[MazeItem],
    timelines: Sequence[Sequence[MazeFrameState]],
    step: int,
    speed: float,
    max_steps: int,
) -> Group:
    """Compose the header, 3x3 maze grid, and legend into one renderable."""
    frames = [tl[min(step, len(tl) - 1)] for tl in timelines]
    done = sum(1 for frame in frames if frame.phase in ("solved", "failed"))

    header = Text.assemble(
        ("Maze BFS Playback", "bold white"),
        ("  •  ", "dim"),
        (f"Speed: {speed:g} sq/s", "bold cyan"),
        ("  •  ", "dim"),
        (f"Frame: {min(step, max_steps)}/{max_steps}", "bold yellow"),
        ("  •  ", "dim"),
        (f"Done: {done}/{len(items)}", "bold green"),
    )

    grid_table = Table.grid(padding=(0, 1))
    for _ in range(3):
        grid_table.add_column(justify="center")

    for r in range(3):
        row_panels = [
            _build_maze_panel(items[r * 3 + c], frames[r * 3 + c])
            for c in range(3)
            if r * 3 + c < len(items)
        ]
        if row_panels:
            grid_table.add_row(*row_panels)

    return Group(Align.center(header), grid_table, Align.center(_build_legend()))


def animate_maze_grid(
    items: Sequence[MazeItem],
    speed: float = 8.0,
    console: Console | None = None,
) -> None:
    """Animate BFS exploration across a 3x3 terminal grid."""
    if speed <= 0:
        raise ValueError("speed must be greater than 0")

    visible = list(items[:9])
    timelines = [build_maze_timeline(item) for item in visible]
    max_steps = max((len(tl) - 1 for tl in timelines), default=0)
    delay = 1.0 / speed
    refresh_rate = max(10, min(60, int(speed) + 4))

    initial = build_maze_grid_renderable(visible, timelines, 0, speed, max_steps)
    with Live(initial, console=console, refresh_per_second=refresh_rate) as live:
        for step in range(1, max_steps + 1):
            time.sleep(delay)
            live.update(
                build_maze_grid_renderable(visible, timelines, step, speed, max_steps)
            )
