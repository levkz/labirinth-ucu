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
from typing import Any, Literal, TypeAlias

from rich.align import Align
from rich.console import Console, Group
from rich.live import Live
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from pathfinder import BFSStep, SearchTrace

Grid: TypeAlias = list[list[str]]
Coord: TypeAlias = tuple[int, int]
PathResult: TypeAlias = list[Coord] | int
AnimationMode: TypeAlias = Literal["bfs", "wave", "path"]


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
    """Container pairing a maze grid with its display title, path, and optional BFS trace."""

    title: str
    grid: Grid
    path: PathResult
    trace: SearchTrace | None = None


@dataclass(frozen=True)
class MazeFrameState:
    """Visual state of a single maze at one animation frame."""

    phase: Literal["ready", "searching", "tracing", "solved", "failed"]
    visited: frozenset[Coord]
    frontier: frozenset[Coord]
    current: frozenset[Coord]
    path_revealed: tuple[Coord, ...]
    path_head: Coord | None
    total_visited: int
    queue_size: int
    path_total: int


def _group_steps(steps: list[BFSStep], mode: AnimationMode) -> list[list[BFSStep]]:
    """Group BFS steps into per-node (`bfs`) or per-depth (`wave`) chunks."""
    if mode == "bfs":
        return [[step] for step in steps]

    grouped: list[list[BFSStep]] = []
    for step in steps:
        if grouped and grouped[-1][0].depth == step.depth:
            grouped[-1].append(step)
        else:
            grouped.append([step])
    return grouped


def build_maze_timeline(
    item: MazeItem,
    mode: AnimationMode = "bfs",
) -> list[MazeFrameState]:
    """Precompute the sequence of visual frames for a maze in the given mode."""
    path_list = item.path if isinstance(item.path, list) else None
    path_total = len(path_list) if path_list is not None else 0

    ready_frame = MazeFrameState(
        phase="ready",
        visited=frozenset(),
        frontier=frozenset(),
        current=frozenset(),
        path_revealed=(),
        path_head=None,
        total_visited=0,
        queue_size=0,
        path_total=path_total,
    )
    timeline: list[MazeFrameState] = [ready_frame]

    visited: set[Coord] = set()
    if mode != "path" and item.trace is not None:
        trace = item.trace
        frontier: set[Coord] = {trace.start} if trace.start is not None else set()
        for chunk in _group_steps(trace.steps, mode):
            current_cells = frozenset(step.current for step in chunk)
            frontier.difference_update(current_cells)
            visited.update(current_cells)
            for step in chunk:
                frontier.update(step.discovered)

            timeline.append(
                MazeFrameState(
                    phase="searching",
                    visited=frozenset(visited),
                    frontier=frozenset(frontier),
                    current=current_cells,
                    path_revealed=(),
                    path_head=None,
                    total_visited=len(visited),
                    queue_size=len(frontier),
                    path_total=path_total,
                )
            )

    if path_list is None:
        timeline.append(
            MazeFrameState(
                phase="failed",
                visited=frozenset(visited),
                frontier=frozenset(),
                current=frozenset(),
                path_revealed=(),
                path_head=None,
                total_visited=len(visited),
                queue_size=0,
                path_total=0,
            )
        )
        return timeline

    frozen_visited = frozenset(visited)
    if mode != "path" and item.trace is not None:
        timeline.append(
            MazeFrameState(
                phase="solved",
                visited=frozen_visited,
                frontier=frozenset(),
                current=frozenset(),
                path_revealed=tuple(path_list),
                path_head=None,
                total_visited=len(frozen_visited),
                queue_size=0,
                path_total=len(path_list),
            )
        )
        return timeline

    for k in range(1, len(path_list) + 1):
        is_done = k == len(path_list)
        timeline.append(
            MazeFrameState(
                phase="solved" if is_done else "tracing",
                visited=frozen_visited,
                frontier=frozenset(),
                current=frozenset(),
                path_revealed=tuple(path_list[:k]),
                path_head=None if is_done else path_list[k - 1],
                total_visited=len(frozen_visited),
                queue_size=0,
                path_total=len(path_list),
            )
        )

    return timeline


def _frame_from_revealed(path: PathResult | None, revealed_steps: int | None) -> MazeFrameState:
    """Build a MazeFrameState for direct path-only rendering."""
    if not isinstance(path, list):
        return MazeFrameState(
            phase="failed" if path == -1 else "ready",
            visited=frozenset(),
            frontier=frozenset(),
            current=frozenset(),
            path_revealed=(),
            path_head=None,
            total_visited=0,
            queue_size=0,
            path_total=0,
        )

    limit = len(path) if revealed_steps is None else max(0, min(revealed_steps, len(path)))
    revealed_slice = tuple(path[:limit])
    is_done = len(path) > 0 and limit >= len(path)
    return MazeFrameState(
        phase="solved" if is_done else ("tracing" if limit > 0 else "ready"),
        visited=frozenset(),
        frontier=frozenset(),
        current=frozenset(),
        path_revealed=revealed_slice,
        path_head=revealed_slice[-1] if 0 < limit < len(path) else None,
        total_visited=0,
        queue_size=0,
        path_total=len(path),
    )


def render_rich_maze(
    grid: Grid,
    path: PathResult | None = None,
    revealed_steps: int | None = None,
    frame: MazeFrameState | None = None,
) -> Text:
    """
    Render a maze as styled Rich Text from either a `MazeFrameState` (BFS + path)
    or a simple `path` / `revealed_steps` pair.
    """
    state = frame if frame is not None else _frame_from_revealed(path, revealed_steps)
    path_set = set(state.path_revealed)
    solved = state.phase == "solved"
    failed = state.phase == "failed"

    text = Text()
    last_row = len(grid) - 1
    for r, row in enumerate(grid):
        for c, cell in enumerate(row):
            coord = (r, c)
            if cell == "#":
                text.append("██", style="bright_black")
            elif cell == "S":
                active_start = coord in path_set or coord in state.visited
                style = "bold black on bright_green" if active_start else "bold black on green"
                text.append("SS", style=style)
            elif cell == "E":
                if solved:
                    style = "bold black on bright_green"
                elif coord in state.current:
                    style = "bold black on bright_yellow"
                elif coord in state.frontier:
                    style = "bold white on magenta"
                else:
                    style = "bold white on red"
                text.append("EE", style=style)
            elif coord == state.path_head:
                text.append("▓▓", style="bold bright_yellow")
            elif coord in path_set:
                style = "bold bright_green" if solved else "bold bright_cyan"
                text.append("▒▒", style=style)
            elif coord in state.current:
                text.append("▓▓", style="bold bright_yellow")
            elif coord in state.frontier:
                text.append("▒▒", style="bold magenta")
            elif coord in state.visited:
                text.append("░░", style="dim red" if failed else "blue")
            else:
                text.append("  ")
        if r < last_row:
            text.append("\n")

    return text


def _build_maze_panel(item: MazeItem, frame: MazeFrameState) -> Panel:
    """Build a Rich Panel for a single maze at the given `MazeFrameState`."""
    step_count = max(frame.path_total - 1, 0)
    if frame.phase == "ready":
        border_style = "bright_black"
        subtitle = (
            f"[dim]Ready ({step_count} steps)[/]"
            if frame.path_total > 0
            else "[dim]Ready (no exit)[/]"
        )
    elif frame.phase == "searching":
        border_style = "yellow"
        subtitle = f"[yellow]BFS {frame.total_visited} · Q:{frame.queue_size}[/]"
    elif frame.phase == "tracing":
        border_style = "cyan"
        subtitle = f"[cyan]Path {len(frame.path_revealed)}/{frame.path_total}[/]"
    elif frame.phase == "solved":
        border_style = "green"
        if frame.total_visited > 0:
            subtitle = f"[bold green]{step_count} steps · {frame.total_visited} vis[/]"
        else:
            subtitle = f"[bold green]Solved ({step_count} steps)[/]"
    else:
        border_style = "red"
        if frame.total_visited > 0:
            subtitle = f"[bold red]No path · {frame.total_visited} vis[/]"
        else:
            subtitle = "[bold red]No path (-1)[/]"

    body = render_rich_maze(item.grid, item.path, frame=frame)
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
    timelines: Sequence[Sequence[MazeFrameState]] | None = None,
    mode: AnimationMode = "bfs",
) -> Group:
    """Compose the header, rows x cols maze grid, and legend into one renderable."""
    capacity = rows * cols
    visible_items = list(items[:capacity])
    resolved_timelines = (
        list(timelines[:capacity])
        if timelines is not None
        else [build_maze_timeline(item, mode=mode) for item in visible_items]
    )

    frames = [tl[min(step, len(tl) - 1)] for tl in resolved_timelines]
    finished_count = sum(1 for frame in frames if frame.phase in ("solved", "failed"))
    mode_label = {"bfs": "BFS (node)", "wave": "BFS (wave)", "path": "Path only"}[mode]

    header = Text.assemble(
        ("Maze Algorithm Playback", "bold white"),
        ("  •  ", "dim"),
        (f"Mode: {mode_label}", "bold magenta"),
        ("  •  ", "dim"),
        (f"Speed: {speed:g} sq/s", "bold cyan"),
        ("  •  ", "dim"),
        (f"Frame: {min(step, max_steps)}/{max_steps}", "bold yellow"),
        ("  •  ", "dim"),
        (f"Done: {finished_count}/{len(visible_items)}", "bold green"),
    )

    grid_table = Table.grid(padding=(0, 1))
    for _ in range(cols):
        grid_table.add_column(justify="center")

    for r in range(rows):
        row_panels: list[Panel] = []
        for c in range(cols):
            idx = r * cols + c
            if idx < len(visible_items):
                row_panels.append(_build_maze_panel(visible_items[idx], frames[idx]))
            else:
                row_panels.append(
                    Panel(Text("Empty", style="dim"), border_style="bright_black")
                )
        grid_table.add_row(*row_panels)

    if mode == "path":
        legend = Text.assemble(
            ("SS", "bold black on green"),
            (" Start  ", "dim"),
            ("EE", "bold white on red"),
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
    else:
        legend = Text.assemble(
            ("SS", "bold black on green"),
            (" Start  ", "dim"),
            ("EE", "bold white on red"),
            (" Exit  ", "dim"),
            ("██", "bright_black"),
            (" Wall  ", "dim"),
            ("▓▓", "bold bright_yellow"),
            (" Current  ", "dim"),
            ("▒▒", "bold magenta"),
            (" Queue  ", "dim"),
            ("░░", "blue"),
            (" Visited  ", "dim"),
            ("▒▒", "bold bright_green"),
            (" Path", "dim"),
        )

    return Group(Align.center(header), grid_table, Align.center(legend))


def animate_maze_grid(
    items: Sequence[MazeItem],
    speed: float = 8.0,
    rows: int = 3,
    cols: int = 3,
    screen: bool = False,
    console: Console | None = None,
    mode: AnimationMode = "bfs",
) -> None:
    """
    Animate maze search/solution steps in a rows x cols terminal grid.

    Args:
        items: Mazes paired with their paths and optional BFS traces.
        speed: Playback rate in frames per second (must be > 0).
        rows: Number of grid rows (default 3).
        cols: Number of grid columns (default 3).
        screen: Use terminal alternate screen buffer if True.
        console: Optional Rich Console instance.
        mode: Animation mode: 'bfs' (node-by-node), 'wave' (by depth), or 'path' (solution only).
    """
    if speed <= 0:
        raise ValueError("speed must be greater than 0")

    capacity = rows * cols
    visible = list(items[:capacity])
    timelines = [build_maze_timeline(item, mode=mode) for item in visible]
    max_steps = max((len(tl) - 1 for tl in timelines), default=0)
    delay = 1.0 / speed
    refresh_rate = max(10, min(60, int(speed) + 4))

    initial = build_maze_grid_renderable(
        visible, 0, speed, max_steps, rows=rows, cols=cols, timelines=timelines, mode=mode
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
                    visible,
                    step,
                    speed,
                    max_steps,
                    rows=rows,
                    cols=cols,
                    timelines=timelines,
                    mode=mode,
                )
            )
            if step < max_steps:
                time.sleep(delay)
