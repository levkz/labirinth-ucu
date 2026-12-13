"""Terminal 3x3 maze solution animator built with Rich."""

from __future__ import annotations

import argparse
from collections.abc import Sequence
from pathlib import Path

from generator import generate_maze
from parser import load_csv, parse_text
from pathfinder import trace_shortest_path
from visualization import MazeItem, animate_maze_grid

# Nine 7x11 mazes with distinct layouts and path lengths so panels finish at
# different times across the 3x3 grid.
SAMPLE_MAZES: tuple[tuple[str, str], ...] = (
    (
        "Maze 1 · Corridor",
        """
        ###########
        #S..#.....#
        #.#.#.###.#
        #.#...#...#
        #.#####.#.#
        #.......#E#
        ###########
        """,
    ),
    (
        "Maze 2 · Serpentine",
        """
        ###########
        #S#.......#
        #.#.#####.#
        #.#.....#.#
        #.#####.#.#
        #.......#E#
        ###########
        """,
    ),
    (
        "Maze 3 · Split Gate",
        """
        ###########
        #S....#...#
        ###.#.#.#.#
        #...#...#.#
        #.###.###.#
        #........E#
        ###########
        """,
    ),
    (
        "Maze 4 · Twin Loops",
        """
        ###########
        #...#....E#
        #.#.#.###.#
        #.#...#...#
        #S###.#.#.#
        #.....#...#
        ###########
        """,
    ),
    (
        "Maze 5 · Center Twist",
        """
        ###########
        #S..#.....#
        ###.#.###.#
        #...#...#.#
        #.#.###.#.#
        #.#.....#E#
        ###########
        """,
    ),
    (
        "Maze 6 · Backtrack",
        """
        ###########
        #.....#..E#
        #.###.#.#.#
        #.#.....#.#
        #.#.###.#.#
        #S..#.....#
        ###########
        """,
    ),
    (
        "Maze 7 · Open Fork",
        """
        ###########
        #S..#.....#
        #.#...###.#
        #...#.#...#
        ###.#.#.###
        #........E#
        ###########
        """,
    ),
    (
        "Maze 8 · Reverse",
        """
        ###########
        #E..#.....#
        #.#.#.###.#
        #.#.....#.#
        #.#####.#.#
        #.......#S#
        ###########
        """,
    ),
    (
        "Maze 9 · Long Detour",
        """
        ###########
        #S........#
        #########.#
        #.#E....#.#
        #.#.###.#.#
        #.........#
        ###########
        """,
    ),
)


UNSOLVABLE_MAZE: tuple[str, str] = (
    "Maze 9 · Unsolvable",
    """
    ###########
    #S..#.....#
    #.#.#.###.#
    #.#...#E#.#
    #.#####.#.#
    #.....#.#.#
    ###########
    """,
)


def _positive_float(value: str) -> float:
    """Parse a positive float CLI argument."""
    try:
        parsed = float(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(f"invalid speed value: {value!r}") from exc
    if parsed <= 0:
        raise argparse.ArgumentTypeError("speed must be greater than 0")
    return parsed


def _build_maze_item(title: str, grid: list[list[str]], start=None, end=None) -> MazeItem:
    """Trace BFS on `grid` and package it into a MazeItem."""
    trace = trace_shortest_path(grid, start, end)
    return MazeItem(title=title, grid=grid, path=trace.path, trace=trace)


def load_maze_items(
    inputs: Sequence[str] | None = None,
    use_generator: bool = False,
    include_unsolvable: bool = False,
    count: int = 9,
) -> list[MazeItem]:
    """Build up to `count` traced MazeItem instances for the 3x3 display."""
    items: list[MazeItem] = []

    if inputs:
        for raw_path in inputs[:count]:
            path_obj = Path(raw_path)
            grid, start, end = load_csv(path_obj)
            items.append(_build_maze_item(path_obj.stem, grid, start, end))

    if use_generator:
        idx = len(items)
        while len(items) < count:
            solvable = not (include_unsolvable and len(items) == count - 1)
            grid = generate_maze(rows=7, cols=11, seed=idx, solvable=solvable)
            items.append(_build_maze_item(f"Generated #{idx + 1}", grid))
            idx += 1
        return items

    sample_idx = 0
    while len(items) < count and sample_idx < len(SAMPLE_MAZES):
        if include_unsolvable and len(items) == count - 1:
            title, raw_text = UNSOLVABLE_MAZE
        else:
            title, raw_text = SAMPLE_MAZES[sample_idx]
        grid, start, end = parse_text(raw_text)
        items.append(_build_maze_item(title, grid, start, end))
        sample_idx += 1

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
        metavar="CSV",
        help="optional .csv maze files to display (up to 9; remaining slots use sample mazes)",
    )
    parser.add_argument(
        "-g",
        "--use-generator",
        action="store_true",
        help="fill slots using generator.generate_maze instead of built-in sample mazes",
    )
    parser.add_argument(
        "--include-unsolvable",
        action="store_true",
        help="replace the 9th slot with an unsolvable maze to demonstrate exhausted BFS",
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
        include_unsolvable=args.include_unsolvable,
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
