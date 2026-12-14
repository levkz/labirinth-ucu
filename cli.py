"""Unified CLI entrypoint for solving, animating, and benchmarking mazes."""

import argparse
import sys
import time
from pathlib import Path

from benchmark import format_benchmark_table, run_benchmarks, save_benchmark_results
from generator import generate_maze
from maze_io import read_maze
from parser import Grid, to_text
from pathfinder import find_shortest_path, trace_shortest_path
from visualization import animate_maze, render_unicode, show_maze

DEFAULT_MAZE_FILE = Path(__file__).with_name("sample_mazes") / "01_corridor.txt"
MAX_DISPLAY_DIM = 40
MAX_DISPLAY_COORDS = 50


def parse_size(value: str) -> tuple[int, int]:
    """Parse 'NxM' or 'N' into (rows, cols), enforcing a 5x5 minimum."""
    parts = value.lower().split("x")
    if len(parts) > 2:
        raise argparse.ArgumentTypeError(f"size must be NxM or N, got {value!r}")
    try:
        rows = int(parts[0])
        cols = int(parts[1]) if len(parts) == 2 else rows
    except ValueError as exc:
        raise argparse.ArgumentTypeError(f"size must be NxM or N, got {value!r}") from exc
    if rows < 5 or cols < 5:
        raise argparse.ArgumentTypeError(f"minimum maze size is 5x5, got {rows}x{cols}")
    return rows, cols


def _load_or_generate(
    input_path: str | None,
    generate_size: tuple[int, int] | None,
    seed: int | None,
) -> tuple[Grid, str]:
    """Load a maze from file or generate one if requested."""
    if generate_size is not None:
        rows, cols = generate_size
        return generate_maze(rows, cols, seed=seed), f"Generated {rows}x{cols}"

    path = Path(input_path) if input_path else DEFAULT_MAZE_FILE
    return read_maze(str(path)), path.stem


def _add_source_args(parser: argparse.ArgumentParser) -> None:
    """Register shared maze-source options on a subparser."""
    source = parser.add_mutually_exclusive_group()
    source.add_argument("-i", "--input", metavar="FILE", help="load a .csv or .txt maze file")
    source.add_argument(
        "-g",
        "--generate",
        nargs="?",
        const=(7, 11),
        type=parse_size,
        metavar="NxM",
        help="generate an NxM maze (default: 7x11)",
    )
    parser.add_argument("--seed", type=int, help="random seed for maze generation")


def _handle_solve(args: argparse.Namespace) -> None:
    """Execute the `solve` subcommand."""
    grid, title = _load_or_generate(args.input, args.generate, args.seed)
    start_t = time.perf_counter()
    path = find_shortest_path(grid)
    elapsed_ms = (time.perf_counter() - start_t) * 1000

    rows, cols = len(grid), len(grid[0])
    if not args.quiet:
        if rows <= MAX_DISPLAY_DIM and cols <= MAX_DISPLAY_DIM:
            if args.style == "rich":
                show_maze(grid, path, title=title)
            elif args.style == "unicode":
                print(render_unicode(grid, path))
            else:
                print(to_text(grid, path))
        else:
            print(
                f"{title} ({rows}x{cols}): grid display skipped "
                f"(exceeds {MAX_DISPLAY_DIM}x{MAX_DISPLAY_DIM})."
            )

    if isinstance(path, int):
        print("No path from S to E (-1)")
    else:
        print(f"Path found: {len(path)} cells ({max(len(path) - 1, 0)} steps) in {elapsed_ms:.2f} ms")
        if not args.quiet:
            if len(path) <= MAX_DISPLAY_COORDS:
                print(f"Coordinates: {path}")
            else:
                print(f"Coordinates: {path[0]} -> ... -> {path[-1]} ({len(path)} cells; use -o FILE to save)")

    if args.output:
        with open(args.output, "w", encoding="utf-8") as fh:
            if isinstance(path, int):
                fh.write("-1\n")
            else:
                for r, c in path:
                    fh.write(f"{r},{c}\n")
        print(f"Path saved to {args.output}")


def _handle_animate(args: argparse.Namespace, parser: argparse.ArgumentParser) -> None:
    """Execute the `animate` subcommand."""
    if args.speed <= 0:
        parser.error("--speed must be greater than 0")
    grid, title = _load_or_generate(args.input, args.generate, args.seed)
    animate_maze(grid, trace_shortest_path(grid), speed=args.speed, title=title)


def _handle_benchmark(args: argparse.Namespace, parser: argparse.ArgumentParser) -> None:
    """Execute the `benchmark` subcommand."""
    if args.repeats < 1:
        parser.error("--repeats must be at least 1")
    results = run_benchmarks(sizes=args.sizes, repeats=args.repeats, seed=args.seed)
    print(format_benchmark_table(results))

    if args.output:
        save_benchmark_results(results, args.output)
        print(f"Results saved to {args.output}")


def build_parser() -> argparse.ArgumentParser:
    """Construct the top-level CLI argument parser."""
    parser = argparse.ArgumentParser(prog="maze", description="Shortest path finder and visualizer for mazes.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    solve_p = subparsers.add_parser("solve", help="find the shortest path in a maze")
    _add_source_args(solve_p)
    solve_p.add_argument(
        "--style",
        choices=("rich", "unicode", "ascii"),
        default="rich",
        help="output display style (default: rich)",
    )
    solve_p.add_argument("-q", "--quiet", action="store_true", help="print summary only")
    solve_p.add_argument("-o", "--output", metavar="FILE", help="save shortest path coordinates to FILE")

    anim_p = subparsers.add_parser("animate", help="animate BFS exploration in the terminal")
    _add_source_args(anim_p)
    anim_p.add_argument("--speed", type=float, default=8.0, help="steps per second (default: 8.0)")

    bench_p = subparsers.add_parser("benchmark", help="benchmark BFS runtime and peak memory")
    bench_p.add_argument("--sizes", type=parse_size, nargs="+", metavar="NxM", help="maze sizes to benchmark")
    bench_p.add_argument("-r", "--repeats", type=int, default=3, help="runs per size (default: 3)")
    bench_p.add_argument("--seed", type=int, help="base random seed for generated benchmark mazes")
    bench_p.add_argument("-o", "--output", metavar="FILE", help="save benchmark results (.csv or .json)")

    return parser


def main(argv: list[str] | None = None) -> int:
    """CLI entry point."""
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        if args.command == "solve":
            _handle_solve(args)
        elif args.command == "animate":
            _handle_animate(args, parser)
        elif args.command == "benchmark":
            _handle_benchmark(args, parser)
    except (OSError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
