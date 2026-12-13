"""Terminal 3x3 maze solution animator built with Rich."""

from __future__ import annotations

import argparse
from collections.abc import Sequence
from pathlib import Path

from generator import generate_maze
from maze_io import read_maze
from pathfinder import trace_shortest_path
from visualization import MazeItem, animate_maze_grid

SAMPLE_MAZE_DIR = Path(__file__).with_name("sample_mazes")


def _positive_float(value: str) -> float:
    """Parse a positive float CLI argument."""
    try:
        parsed = float(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(f"invalid speed value: {value!r}") from exc
    if parsed <= 0:
        raise argparse.ArgumentTypeError("speed must be greater than 0")
    return parsed


def _build_maze_item(title: str, grid: list[list[str]]) -> MazeItem:
    """Trace BFS on `grid` and package it into a MazeItem."""
    trace = trace_shortest_path(grid)
    return MazeItem(title=title, grid=grid, path=trace.path, trace=trace)


def _format_sample_title(stem: str) -> str:
    """'01_corridor' -> 'Maze 1 : Corridor'."""
    parts = stem.split("_", maxsplit=1)
    if len(parts) == 2 and parts[0].isdigit():
        label = parts[1].replace("_", " ").title()
        return f"Maze {int(parts[0])} : {label}"
    return stem.replace("_", " ").title()


def load_maze_items(
    inputs: Sequence[str] | None = None,
    use_generator: bool = False,
    count: int = 9,
    sample_dir: str | Path = SAMPLE_MAZE_DIR,
) -> list[MazeItem]:
    """Build up to `count` traced MazeItem instances for the 3x3 display."""
    items: list[MazeItem] = []

    if inputs:
        for raw_path in inputs[:count]:
            path_obj = Path(raw_path)
            grid = read_maze(str(path_obj))
            items.append(_build_maze_item(path_obj.stem, grid))

    if use_generator:
        idx = len(items)
        while len(items) < count:
            grid = generate_maze(rows=7, cols=11, seed=idx)
            items.append(_build_maze_item(f"Generated #{idx + 1}", grid))
            idx += 1
        return items

    if len(items) < count:
        sample_files = sorted(Path(sample_dir).glob("*.txt"))
        for path_obj in sample_files:
            if len(items) >= count:
                break
            grid = read_maze(str(path_obj))
            items.append(_build_maze_item(_format_sample_title(path_obj.stem), grid))

    return items


def build_parser() -> argparse.ArgumentParser:
    """Create the CLI argument parser for the 3x3 maze animator."""
    parser = argparse.ArgumentParser(
        prog="animate-mazes",
        description="Animate BFS exploration and shortest-path solutions across a 3x3 terminal grid.",
    )
    parser.add_argument(
        "-s",
        "--speed",
        type=_positive_float,
        default=8.0,
        help="animation frames per second (default: 8.0)",
    )
    parser.add_argument(
        "-m",
        "--mode",
        choices=("bfs", "wave", "path"),
        default="bfs",
        help="visualization mode: 'bfs' (node-by-node), 'wave' (by depth), or 'path' (solution only)",
    )
    parser.add_argument(
        "-i",
        "--inputs",
        nargs="+",
        metavar="FILE",
        help="optional .csv or .txt maze files to display (up to 9; remaining slots use sample_mazes/)",
    )
    parser.add_argument(
        "-g",
        "--use-generator",
        action="store_true",
        help="fill slots using generator.generate_maze instead of sample_mazes/",
    )
    parser.add_argument(
        "--alt-screen",
        action="store_true",
        help="run animation in the terminal alternate screen buffer",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Run the 3x3 terminal maze visualization program."""
    args = build_parser().parse_args(argv)
    items = load_maze_items(
        inputs=args.inputs,
        use_generator=args.use_generator,
        count=9,
    )
    animate_maze_grid(
        items,
        speed=args.speed,
        rows=3,
        cols=3,
        screen=args.alt_screen,
        mode=args.mode,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
