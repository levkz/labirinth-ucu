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

from pathfinder import BFSStep, SearchTrace

type Grid = list[list[str]]
type Coord = tuple[int, int]
type PathResult = list[Coord] | int
type AnimationMode = Literal["bfs", "wave", "path"]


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
    visited: frozenset[Coord] = frozenset()
    frontier: frozenset[Coord] = frozenset()
    current: frozenset[Coord] = frozenset()
    path_revealed: tuple[Coord, ...] = ()
    path_head: Coord | None = None
    total_visited: int = 0
    queue_size: int = 0
    path_total: int = 0

    @classmethod
    def with_defaults(
        cls,
        phase: Literal["ready", "searching", "tracing", "solved", "failed"],
        *,
        visited: frozenset[Coord] = frozenset(),
        frontier: frozenset[Coord] = frozenset(),
        current: frozenset[Coord] = frozenset(),
        path_revealed: tuple[Coord, ...] = (),
        path_head: Coord | None = None,
        total_visited: int = 0,
        queue_size: int = 0,
        path_total: int = 0,
    ) -> Self:
        """Build a MazeFrameState with default empty/zero values for omitted fields."""
        return cls(
            phase=phase,
            visited=visited,
            frontier=frontier,
            current=current,
            path_revealed=path_revealed,
            path_head=path_head,
            total_visited=total_visited,
            queue_size=queue_size,
            path_total=path_total,
        )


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

    timeline: list[MazeFrameState] = [
        MazeFrameState.with_defaults("ready", path_total=path_total)
    ]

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
                MazeFrameState.with_defaults(
                    "searching",
                    visited=frozenset(visited),
                    frontier=frozenset(frontier),
                    current=current_cells,
                    total_visited=len(visited),
                    queue_size=len(frontier),
                    path_total=path_total,
                )
            )

    if path_list is None:
        timeline.append(
            MazeFrameState.with_defaults(
                "failed",
                visited=frozenset(visited),
                total_visited=len(visited),
            )
        )
        return timeline

    frozen_visited = frozenset(visited)
    if mode != "path" and item.trace is not None:
        timeline.append(
            MazeFrameState.with_defaults(
                "solved",
                visited=frozen_visited,
                path_revealed=tuple(path_list),
                total_visited=len(frozen_visited),
                path_total=len(path_list),
            )
        )
        return timeline

    for k in range(1, len(path_list) + 1):
        is_done = k == len(path_list)
        timeline.append(
            MazeFrameState.with_defaults(
                "solved" if is_done else "tracing",
                visited=frozen_visited,
                path_revealed=tuple(path_list[:k]),
                path_head=None if is_done else path_list[k - 1],
                total_visited=len(frozen_visited),
                path_total=len(path_list),
            )
        )

    return timeline


def _frame_from_revealed(
    path: PathResult | None, revealed_steps: int | None
) -> MazeFrameState:
    """Build a MazeFrameState for direct path-only rendering."""
    if not isinstance(path, list):
        return MazeFrameState.with_defaults("failed" if path == -1 else "ready")

    limit = (
        len(path) if revealed_steps is None else max(0, min(revealed_steps, len(path)))
    )
    revealed_slice = tuple(path[:limit])
    is_done = len(path) > 0 and limit >= len(path)
    return MazeFrameState.with_defaults(
        "solved" if is_done else ("tracing" if limit > 0 else "ready"),
        path_revealed=revealed_slice,
        path_head=revealed_slice[-1] if 0 < limit < len(path) else None,
        path_total=len(path),
    )


_CELL_TOKENS: dict[str, tuple[str, str | None]] = {
    "wall": ("██", "bright_black"),
    "empty": ("  ", None),
    "start": ("SS", "bold black on green"),
    "start_active": ("SS", "bold black on bright_green"),
    "exit": ("EE", "bold white on red"),
    "exit_frontier": ("EE", "bold white on magenta"),
    "exit_current": ("EE", "bold black on bright_yellow"),
    "exit_solved": ("EE", "bold black on bright_green"),
    "head": ("▓▓", "bold bright_yellow"),
    "path": ("▒▒", "bold bright_cyan"),
    "path_solved": ("▒▒", "bold bright_green"),
    "current": ("▓▓", "bold bright_yellow"),
    "frontier": ("▒▒", "bold magenta"),
    "visited": ("░░", "blue"),
    "visited_failed": ("░░", "dim red"),
}

_PANEL_BORDER_STYLES: dict[str, str] = {
    "ready": "bright_black",
    "searching": "yellow",
    "tracing": "cyan",
    "solved": "green",
    "failed": "red",
}

_MODE_LABELS: dict[AnimationMode, str] = {
    "bfs": "BFS (node)",
    "wave": "BFS (wave)",
    "path": "Path only",
}

_BFS_LEGEND: tuple[tuple[str, str], ...] = (
    ("start", "Start"),
    ("exit", "Exit"),
    ("wall", "Wall"),
    ("current", "Current"),
    ("frontier", "Queue"),
    ("visited", "Visited"),
    ("path_solved", "Path"),
)

_LEGEND_ENTRIES: dict[AnimationMode, tuple[tuple[str, str], ...]] = {
    "path": (
        ("start", "Start"),
        ("exit", "Exit"),
        ("wall", "Wall"),
        ("head", "Current"),
        ("path", "Path"),
        ("path_solved", "Solved"),
    ),
    "bfs": _BFS_LEGEND,
    "wave": _BFS_LEGEND,
}


def _resolve_exit_key(coord: Coord, state: MazeFrameState) -> str:
    """Choose the token key for the exit cell `'E'`."""
    if state.phase == "solved":
        return "exit_solved"
    if coord in state.current:
        return "exit_current"
    if coord in state.frontier:
        return "exit_frontier"
    return "exit"


def _resolve_cell_key(
    cell: str,
    coord: Coord,
    state: MazeFrameState,
    path_set: set[Coord],
) -> str:
    """Map a grid cell and frame state to a key in `_CELL_TOKENS`."""
    if cell == "#":
        return "wall"
    if cell == "S":
        active_start = coord in path_set or coord in state.visited
        return "start_active" if active_start else "start"
    if cell == "E":
        return _resolve_exit_key(coord, state)

    overlays = (
        (coord == state.path_head, "head"),
        (coord in path_set, "path_solved" if state.phase == "solved" else "path"),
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


def _format_panel_subtitle(frame: MazeFrameState) -> str:
    """Format the panel subtitle string for the current frame phase."""
    step_count = max(frame.path_total - 1, 0)
    formatters = {
        "ready": lambda: (
            f"[dim]Ready ({step_count} steps)[/]"
            if frame.path_total > 0
            else "[dim]Ready (no exit)[/]"
        ),
        "searching": lambda: (
            f"[yellow]BFS {frame.total_visited} · Q:{frame.queue_size}[/]"
        ),
        "tracing": lambda: (
            f"[cyan]Path {len(frame.path_revealed)}/{frame.path_total}[/]"
        ),
        "solved": lambda: (
            f"[bold green]{step_count} steps · {frame.total_visited} vis[/]"
            if frame.total_visited > 0
            else f"[bold green]Solved ({step_count} steps)[/]"
        ),
        "failed": lambda: (
            f"[bold red]No path · {frame.total_visited} vis[/]"
            if frame.total_visited > 0
            else "[bold red]No path (-1)[/]"
        ),
    }
    return formatters[frame.phase]()


def _build_legend(mode: AnimationMode) -> Text:
    """Build the footer legend from `_CELL_TOKENS` for the active mode."""
    legend = Text()
    entries = _LEGEND_ENTRIES[mode]
    for idx, (token_key, label) in enumerate(entries):
        glyph, style = _CELL_TOKENS[token_key]
        legend.append(glyph, style=style)
        suffix = f" {label}" if idx == len(entries) - 1 else f" {label}  "
        legend.append(suffix, style="dim")
    return legend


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

    text = Text()
    last_row = len(grid) - 1
    for r, row in enumerate(grid):
        for c, cell in enumerate(row):
            token_key = _resolve_cell_key(cell, (r, c), state, path_set)
            glyph, style = _CELL_TOKENS[token_key]
            text.append(glyph, style=style)
        if r < last_row:
            text.append("\n")

    return text


def _build_maze_panel(item: MazeItem, frame: MazeFrameState) -> Panel:
    """Build a Rich Panel for a single maze at the given `MazeFrameState`."""
    body = render_rich_maze(item.grid, item.path, frame=frame)
    return Panel(
        Align.center(body),
        title=f"[bold]{item.title}[/]",
        subtitle=_format_panel_subtitle(frame),
        border_style=_PANEL_BORDER_STYLES[frame.phase],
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

    header = Text.assemble(
        ("Maze Algorithm Playback", "bold white"),
        ("  •  ", "dim"),
        (f"Mode: {_MODE_LABELS[mode]}", "bold magenta"),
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

    return Group(Align.center(header), grid_table, Align.center(_build_legend(mode)))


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
        visible,
        0,
        speed,
        max_steps,
        rows=rows,
        cols=cols,
        timelines=timelines,
        mode=mode,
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
