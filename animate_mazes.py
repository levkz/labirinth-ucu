"""Terminal 3x3 maze BFS animator built with Rich."""

import argparse
from collections.abc import Sequence
from pathlib import Path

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


def load_maze_items(
    inputs: Sequence[str] | None = None,
    count: int = 9,
    sample_dir: str | Path = SAMPLE_MAZE_DIR,
) -> list[MazeItem]:
    """Load and trace up to `count` mazes from CLI inputs and `sample_dir`."""
    paths = [Path(raw) for raw in (inputs or ())]
    if len(paths) < count:
        paths.extend(sorted(Path(sample_dir).glob("*.txt"))[: count - len(paths)])

    return [
        MazeItem(title=p.stem, grid=(grid := read_maze(str(p))), trace=trace_shortest_path(grid))
        for p in paths[:count]
    ]


def build_parser() -> argparse.ArgumentParser:
    """Create the CLI argument parser for the 3x3 maze animator."""
    parser = argparse.ArgumentParser(
        prog="animate-mazes",
        description="Animate BFS exploration across a 3x3 terminal grid.",
    )
    parser.add_argument(
        "-s",
        "--speed",
        type=_positive_float,
        default=8.0,
        help="animation frames per second (default: 8.0)",
    )
    parser.add_argument(
        "-i",
        "--inputs",
        nargs="+",
        metavar="FILE",
        help="optional .csv or .txt maze files to display (up to 9; remaining slots use sample_mazes/)",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Run the 3x3 terminal maze visualization program."""
    args = build_parser().parse_args(argv)
    animate_maze_grid(load_maze_items(inputs=args.inputs), speed=args.speed)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
