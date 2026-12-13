"""Terminal maze BFS animator built with Rich."""

import argparse
from collections.abc import Sequence
from pathlib import Path
import random

from generator import generate_maze
from maze_io import read_maze
from pathfinder import trace_shortest_path
from visualization import animate_maze

DEFAULT_MAZE_FILE = Path(__file__).with_name("sample_mazes") / "01_corridor.txt"


def _positive_float(value: str) -> float:
    """Parse a positive float CLI argument."""
    try:
        parsed = float(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(f"invalid speed value: {value!r}") from exc
    if parsed <= 0:
        raise argparse.ArgumentTypeError("speed must be greater than 0")
    return parsed


def _parse_size(value: str) -> tuple[int, int]:
    """Parse 'NxM' or 'N' into (rows, cols) with minimum 5x5."""
    parts = value.lower().split("x")
    try:
        rows = int(parts[0])
        cols = int(parts[1]) if len(parts) == 2 else rows
    except ValueError as exc:
        raise argparse.ArgumentTypeError(f"size should be NxM (e.g. 11x15), not {value!r}") from exc
    if len(parts) > 2 or rows < 5 or cols < 5:
        raise argparse.ArgumentTypeError(f"size dimensions must be at least 5x5: {value!r}")
    return rows, cols


def load_maze(
    input_path: str | None = None,
    generate_size: tuple[int, int] | None = None,
    seed: int | None = None,
) -> tuple[str, list[list[str]]]:
    """Load a single maze from generator or file."""
    if generate_size is not None:
        rows, cols = generate_size
        if seed is not None:
            random.seed(seed)
        grid = generate_maze(rows, cols)
        return f"Generated {len(grid)}x{len(grid[0])}", grid

    path_obj = Path(input_path) if input_path else DEFAULT_MAZE_FILE
    return path_obj.stem, read_maze(str(path_obj))


def build_parser() -> argparse.ArgumentParser:
    """Create the CLI argument parser for the maze animator."""
    parser = argparse.ArgumentParser(
        prog="animate-mazes",
        description="Animate BFS exploration for a generated n x m maze or input file.",
    )
    parser.add_argument(
        "-s",
        "--speed",
        type=_positive_float,
        default=8.0,
        help="animation frames per second (default: 8.0)",
    )
    source = parser.add_mutually_exclusive_group()
    source.add_argument(
        "-g",
        "--generate",
        nargs="?",
        const=(7, 11),
        type=_parse_size,
        metavar="NxM",
        help="generate and animate an n x m maze (default: 7x11)",
    )
    source.add_argument(
        "-i",
        "--input",
        metavar="FILE",
        help="animate a .csv or .txt maze file",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=None,
        help="optional random seed for --generate",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Run the terminal maze visualization program."""
    args = build_parser().parse_args(argv)
    title, grid = load_maze(input_path=args.input, generate_size=args.generate, seed=args.seed)
    animate_maze(grid, trace_shortest_path(grid), speed=args.speed, title=title)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
