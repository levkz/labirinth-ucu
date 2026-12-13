"""Terminal BFS maze animation module built with Rich."""

from dataclasses import dataclass
import time
from typing import Literal, Self

from rich.align import Align
from rich.console import Console, Group
from rich.live import Live
from rich.panel import Panel
from rich.text import Text

from pathfinder import Coord, Grid, PathResult, SearchTrace


@dataclass(frozen=True)
class MazeFrameState:
    """Visual state of a maze at one animation frame."""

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


def build_maze_timeline(trace: SearchTrace) -> list[MazeFrameState]:
    """Precompute the sequence of BFS frames for a single `SearchTrace`."""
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

_STATIC_CELL_KEYS: dict[str, str] = {
    "#": "wall",
    "S": "start",
}

_SUBTITLE_TEMPLATES: dict[str, str] = {
    "ready": "[dim]Ready ({steps} steps)[/]",
    "searching": "[yellow]BFS {visited} · Q:{queue}[/]",
    "solved": "[bold green]{steps} steps · {visited} vis[/]",
    "failed": "[bold red]No path · {visited} vis[/]",
}


def _resolve_cell_key(cell: str, coord: Coord, state: MazeFrameState) -> str:
    """Map a grid cell and frame state to a key in `_CELL_TOKENS`."""
    if cell in _STATIC_CELL_KEYS:
        return _STATIC_CELL_KEYS[cell]
    if cell == "E":
        return "exit_solved" if state.phase == "solved" else "exit"
    if coord in state.path:
        return "path"
    if coord in state.current:
        return "current"
    if coord in state.frontier:
        return "frontier"
    if coord in state.visited:
        return "visited_failed" if state.phase == "failed" else "visited"
    return "empty"


def _format_panel_subtitle(frame: MazeFrameState, path: PathResult) -> str:
    """Format the panel subtitle string for the current frame phase."""
    if frame.phase == "ready" and not isinstance(path, list):
        return "[dim]Ready[/]"
    return _SUBTITLE_TEMPLATES[frame.phase].format(
        steps=len(path) - 1 if isinstance(path, list) else 0,
        visited=len(frame.visited),
        queue=len(frame.frontier),
    )


def _build_legend() -> Text:
    """Build the footer legend from `_CELL_TOKENS`."""
    legend = Text()
    for idx, (token_key, label) in enumerate(_LEGEND_ENTRIES):
        glyph, style = _CELL_TOKENS[token_key]
        legend.append(glyph, style=style)
        suffix = f" {label}" if idx == len(_LEGEND_ENTRIES) - 1 else f" {label}  "
        legend.append(suffix, style="dim")
    return legend


_LEGEND = _build_legend()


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


def build_maze_renderable(
    grid: Grid,
    path: PathResult,
    frame: MazeFrameState,
    step: int,
    max_steps: int,
    speed: float,
    title: str,
) -> Group:
    """Compose the header, maze panel, and legend into one renderable."""
    header = Text.assemble(
        ("Maze BFS Playback", "bold white"),
        ("  •  ", "dim"),
        (f"Speed: {speed:g} sq/s", "bold cyan"),
        ("  •  ", "dim"),
        (f"Frame: {step}/{max_steps}", "bold yellow"),
    )
    panel = Panel(
        Align.center(render_rich_maze(grid, frame)),
        title=f"[bold]{title}[/]",
        subtitle=_format_panel_subtitle(frame, path),
        border_style=_PANEL_BORDER_STYLES[frame.phase],
        padding=(0, 1),
    )
    return Group(Align.center(header), Align.center(panel), Align.center(_LEGEND))


def animate_maze(
    grid: Grid,
    trace: SearchTrace,
    speed: float = 8.0,
    title: str = "Maze BFS",
    console: Console | None = None,
) -> None:
    """Animate BFS exploration for a single maze in the terminal."""
    if speed <= 0:
        raise ValueError("speed must be greater than 0")

    timeline = build_maze_timeline(trace)
    max_steps = len(timeline) - 1
    delay = 1.0 / speed
    refresh_rate = max(10, min(60, int(speed) + 4))

    initial = build_maze_renderable(grid, trace.path, timeline[0], 0, max_steps, speed, title)
    with Live(initial, console=console, refresh_per_second=refresh_rate) as live:
        for step in range(1, max_steps + 1):
            time.sleep(delay)
            live.update(
                build_maze_renderable(
                    grid, trace.path, timeline[step], step, max_steps, speed, title
                )
            )
