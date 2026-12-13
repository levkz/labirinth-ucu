"""Core unit tests for pathfinder, maze I/O, parser, generator, and CLI."""

import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

import cli
from generator import generate_maze
from maze_io import read_maze, validate, write_maze
from parser import parse_text, to_text
from pathfinder import SearchTrace, find_shortest_path, trace_shortest_path


class TestPathfinder(unittest.TestCase):
    """Tests for BFS shortest-path search and trace recording."""

    def test_shortest_path_prefers_shorter_route(self) -> None:
        grid = [
            list("#######"),
            list("#S...E#"),
            list("#.###.#"),
            list("#.....#"),
            list("#######"),
        ]
        path = find_shortest_path(grid)
        self.assertIsInstance(path, list)
        assert isinstance(path, list)
        self.assertEqual(len(path), 5)
        self.assertEqual(path[0], (1, 1))
        self.assertEqual(path[-1], (1, 5))
        for (r1, c1), (r2, c2) in zip(path, path[1:]):
            self.assertEqual(abs(r1 - r2) + abs(c1 - c2), 1)
        for r, c in path:
            self.assertNotEqual(grid[r][c], "#")

    def test_unsolvable_maze_returns_minus_one(self) -> None:
        grid = [
            list("#######"),
            list("#S.#.E#"),
            list("#..#..#"),
            list("#######"),
        ]
        self.assertEqual(find_shortest_path(grid), -1)

    def test_invalid_and_edge_inputs_return_minus_one(self) -> None:
        base = [
            list("#####"),
            list("#S.E#"),
            list("#####"),
        ]
        self.assertEqual(find_shortest_path([]), -1)
        self.assertEqual(find_shortest_path([["S", "."], ["E"]]), -1)
        self.assertEqual(find_shortest_path([list("#..E#")]), -1)
        self.assertEqual(find_shortest_path([list("#S..#")]), -1)
        self.assertEqual(find_shortest_path(base, start=(-1, 0), end=(1, 3)), -1)
        self.assertEqual(find_shortest_path(base, start=(1, 1), end=(0, 0)), -1)

    def test_adjacent_and_same_start_end(self) -> None:
        adjacent = [
            list("####"),
            list("#SE#"),
            list("####"),
        ]
        self.assertEqual(find_shortest_path(adjacent), [(1, 1), (1, 2)])
        self.assertEqual(find_shortest_path(adjacent, start=(1, 1), end=(1, 1)), [(1, 1)])

    def test_trace_shortest_path_matches_bfs(self) -> None:
        grid = read_maze("sample_maze.csv")
        expected_path = find_shortest_path(grid)
        trace = trace_shortest_path(grid)

        self.assertEqual(trace.path, expected_path)
        self.assertEqual(trace.start, (1, 1))
        self.assertEqual(trace.steps[0].current, (1, 1))
        self.assertEqual(trace.steps[-1].current, (2, 5))

        invalid_trace = trace_shortest_path(grid, start=(-1, 0), end=(2, 5))
        self.assertEqual(invalid_trace, SearchTrace(start=None, steps=[], path=-1))


class TestCoreModules(unittest.TestCase):
    """Tests for maze_io, parser, generator, and CLI integration."""

    def test_read_maze_csv_txt_and_write_roundtrip(self) -> None:
        csv_grid = read_maze("sample_maze.csv")
        txt_grid = read_maze("sample_mazes/01_corridor.txt")
        self.assertEqual((len(csv_grid), len(csv_grid[0])), (5, 8))
        self.assertEqual((len(txt_grid), len(txt_grid[0])), (7, 11))

        with tempfile.TemporaryDirectory() as tmp_dir:
            out_path = Path(tmp_dir) / "roundtrip.csv"
            write_maze(txt_grid, str(out_path))
            self.assertEqual(read_maze(str(out_path)), txt_grid)

    def test_validate_rejects_invalid_mazes(self) -> None:
        invalid_cases = [
            [],
            [["S", "."], ["E"]],
            [list("#S.X#"), list("#..E#")],
            [list("#..E#")],
            [list("#S..#")],
            [list("#S.S#"), list("#..E#")],
        ]
        for grid in invalid_cases:
            with self.subTest(grid=grid):
                with self.assertRaises(ValueError):
                    validate(grid)

    def test_parse_text_and_to_text(self) -> None:
        dense = "\n#####\n#S.E#\n#####\n"
        comma = "#,#,#,#,#\n#,S,.,E,#\n#,#,#,#,#"
        grid_dense, s1, e1 = parse_text(dense)
        grid_comma, s2, e2 = parse_text(comma)

        self.assertEqual(grid_dense, grid_comma)
        self.assertEqual((s1, e1), ((1, 1), (1, 3)))
        self.assertEqual((s2, e2), ((1, 1), (1, 3)))

        original = [row[:] for row in grid_dense]
        rendered = to_text(grid_dense, [(1, 1), (1, 2), (1, 3)])
        self.assertEqual(rendered, "#####\n#S*E#\n#####")
        self.assertEqual(grid_dense, original)

    def test_generate_maze_valid_solvable_and_seeded(self) -> None:
        with self.assertRaises(ValueError):
            generate_maze(4, 5)
        with self.assertRaises(ValueError):
            generate_maze(5, 4)

        for rows, cols in ((7, 11), (6, 8)):
            grid = generate_maze(rows, cols, seed=42)
            self.assertEqual(len(grid), rows)
            self.assertTrue(all(len(row) == cols for row in grid))
            validate(grid)
            self.assertIsInstance(find_shortest_path(grid), list)

        self.assertEqual(generate_maze(9, 13, seed=42), generate_maze(9, 13, seed=42))

    def test_cli_solve_and_benchmark(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            path_file = Path(tmp_dir) / "path.csv"
            json_file = Path(tmp_dir) / "bench.json"

            with contextlib.redirect_stdout(io.StringIO()):
                solve_code = cli.main(["solve", "-i", "sample_maze.csv", "-q", "-o", str(path_file)])
            self.assertEqual(solve_code, 0)
            saved_coords = [
                tuple(map(int, line.split(",")))
                for line in path_file.read_text(encoding="utf-8").splitlines()
            ]
            self.assertEqual(saved_coords, find_shortest_path(read_maze("sample_maze.csv")))

            err_buf = io.StringIO()
            with contextlib.redirect_stderr(err_buf):
                missing_code = cli.main(["solve", "-i", "nonexistent_file.csv"])
            self.assertEqual(missing_code, 1)
            self.assertTrue(err_buf.getvalue().strip())

            with contextlib.redirect_stdout(io.StringIO()):
                bench_code = cli.main(
                    ["benchmark", "--sizes", "5x5", "7x7", "-r", "1", "--seed", "42", "-o", str(json_file)]
                )
            self.assertEqual(bench_code, 0)
            results = json.loads(json_file.read_text(encoding="utf-8"))
            self.assertEqual(len(results), 2)
            for item in results:
                self.assertEqual(
                    set(item),
                    {"size", "cells", "time_ms", "best_ms", "memory_kb", "path_length"},
                )


if __name__ == "__main__":
    unittest.main()
