"""Runtime and peak memory benchmarking utilities for the maze solver."""

import csv
import json
import time
import tracemalloc
from pathlib import Path
from typing import Any

from generator import generate_maze
from parser import Coord
from pathfinder import find_shortest_path

DEFAULT_SIZES: list[tuple[int, int]] = [
    (10, 10),
    (50, 50),
    (100, 100),
    (500, 500),
    (1000, 1000),
]


def run_benchmarks(
    sizes: list[tuple[int, int]] | None = None,
    repeats: int = 3,
    seed: int | None = None,
) -> list[dict[str, Any]]:
    """Measure BFS runtime and peak memory across maze dimensions."""
    if repeats < 1:
        raise ValueError("repeats must be at least 1")

    results: list[dict[str, Any]] = []
    for idx, (h, w) in enumerate(sizes or DEFAULT_SIZES):
        maze_seed = None if seed is None else seed + idx
        grid = generate_maze(h, w, seed=maze_seed)

        times_ms: list[float] = []
        path: list[Coord] | int = -1
        for _ in range(repeats):
            start_t = time.perf_counter()
            path = find_shortest_path(grid)
            times_ms.append((time.perf_counter() - start_t) * 1000)

        # Measure peak memory separately because tracemalloc adds timing overhead.
        tracemalloc.start()
        find_shortest_path(grid)
        peak_bytes = tracemalloc.get_traced_memory()[1]
        tracemalloc.stop()

        results.append(
            {
                "size": f"{h}x{w}",
                "cells": h * w,
                "time_ms": round(sum(times_ms) / repeats, 2),
                "best_ms": round(min(times_ms), 2),
                "memory_kb": round(peak_bytes / 1024, 1),
                "path_length": -1 if isinstance(path, int) else len(path),
            }
        )
    return results


def format_benchmark_table(results: list[dict[str, Any]]) -> str:
    """Format benchmark results as an aligned text table."""
    fmt = "{:<12} | {:>10} | {:>10} | {:>10} | {:>11} | {:>8}"
    header = fmt.format("Size", "Cells", "Time (ms)", "Best (ms)", "Memory (KB)", "Path Len")
    rows = [header, "-" * len(header)]
    for item in results:
        rows.append(
            fmt.format(
                item["size"],
                f"{item['cells']:,}",
                f"{item['time_ms']:.2f}",
                f"{item['best_ms']:.2f}",
                f"{item['memory_kb']:.1f}",
                item["path_length"],
            )
        )
    return "\n".join(rows)


def save_benchmark_results(results: list[dict[str, Any]], path: str | Path) -> None:
    """Save benchmark results to a JSON or CSV file."""
    if not results:
        raise ValueError("No benchmark results to save")

    out_path = Path(path)
    if out_path.suffix.lower() == ".json":
        with open(out_path, "w", encoding="utf-8") as fh:
            json.dump(results, fh, indent=2)
    else:
        with open(out_path, "w", encoding="utf-8", newline="") as fh:
            writer = csv.DictWriter(fh, fieldnames=list(results[0]))
            writer.writeheader()
            writer.writerows(results)
