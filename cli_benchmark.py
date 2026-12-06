"""CLI and benchmarks for the maze solver."""
import argparse, csv, json, time, tracemalloc

from generator import generate_maze
from parser import load_csv, to_text
from pathfinder import find_shortest_path
from visualization import render_unicode

SIZES = [(10, 10), (50, 50), (100, 100), (500, 500), (1000, 1000)]


def get_size(s):
    # "100x200" або просто "100"
    try:
        p = s.lower().split('x')
        h = int(p[0])
        w = int(p[1]) if len(p) > 1 else h
    except ValueError:
        raise argparse.ArgumentTypeError("size should be like 100x100, not " + s)
    return h, w


def run_benchmarks(sizes=None, repeats=3, seed=42):
    out = []
    for h, w in (sizes or SIZES):
        grid = generate_maze(h, w, seed=seed, solvable=True)

        times = []
        for _ in range(repeats):
            t = time.perf_counter()
            path = find_shortest_path(grid)
            times.append((time.perf_counter() - t) * 1000)

        # пам'ять міряю окремо бо tracemalloc дуже гальмує
        tracemalloc.start()
        find_shortest_path(grid)
        peak = tracemalloc.get_traced_memory()[1]
        tracemalloc.stop()

        out.append({
            'size': str(h) + 'x' + str(w),
            'cells': h * w,
            'time_ms': round(sum(times) / repeats, 2),
            'best_ms': round(min(times), 2),
            'memory_kb': round(peak / 1024, 1),
            'path_length': -1 if isinstance(path, int) else len(path),
            'algorithm': 'BFS',
        })
    return out


def print_table(res):
    line = '{:<12} | {:>10} | {:>10} | {:>10} | {:>11} | {:>8} | {}'
    top = line.format('Size', 'Cells', 'Time (ms)', 'Best (ms)', 'Memory (KB)', 'Path Len', 'Algorithm')
    rows = [top, '-' * len(top)]
    for r in res:
        rows.append(line.format(r['size'], format(r['cells'], ','), '%.2f' % r['time_ms'],
                                '%.2f' % r['best_ms'], '%.1f' % r['memory_kb'],
                                r['path_length'], r['algorithm']))
    return '\n'.join(rows)


def main(argv=None):
    ap = argparse.ArgumentParser(prog='maze-solver', description='Shortest path in a maze')
    ap.add_argument('-i', '--input', help='path to the .csv maze')
    ap.add_argument('-g', '--generate', action='store_true', help='use a generated maze')
    ap.add_argument('-s', '--size', type=get_size, default=(7, 11), help='size of generated maze, e.g. 100x100')
    ap.add_argument('--seed', type=int, default=42)
    ap.add_argument('-b', '--benchmark', action='store_true', help='run benchmarks')
    ap.add_argument('--sizes', type=get_size, nargs='+', help='e.g. 100x100 1000x1000')
    ap.add_argument('-r', '--repeats', type=int, default=3, help='runs per size')
    ap.add_argument('--save-results', metavar='FILE', help='save benchmark table (.csv or .json)')
    ap.add_argument('-o', '--output', metavar='FILE', help='save the path to a file')
    ap.add_argument('-u', '--unicode', action='store_true', help='unicode blocks')
    args = ap.parse_args(argv)

    out = []

    if args.benchmark:
        if args.repeats < 1:
            return '--repeats must be at least 1'
        res = run_benchmarks(args.sizes, args.repeats, args.seed)
        out.append('\033[1m=== Benchmark Results ===\033[0m')
        out.append(print_table(res))

        f = args.save_results
        if f:
            if f.endswith('.json'):
                with open(f, 'w', encoding='utf-8') as fh:
                    json.dump(res, fh, indent=2)
            else:
                with open(f, 'w', newline='', encoding='utf-8') as fh:
                    wr = csv.DictWriter(fh, fieldnames=list(res[0]))
                    wr.writeheader()
                    wr.writerows(res)
            out.append('Results saved to ' + f)

    # що саме розв'язуємо
    if args.input:
        try:
            grid, start, end = load_csv(args.input)
        except (OSError, ValueError) as e:
            return 'Could not load %s: %s' % (args.input, e)
        title = '=== Loaded Maze: ' + args.input + ' ==='
    elif args.generate or not args.benchmark:
        h, w = args.size
        grid = generate_maze(h, w, seed=args.seed)
        start = end = None
        title = '=== Generated Maze %dx%d ===' % (h, w)
    else:
        return '\n\n'.join(out)

    t = time.perf_counter()
    path = find_shortest_path(grid, start, end)
    ms = (time.perf_counter() - t) * 1000

    out.append('\033[1m' + title + '\033[0m')
    out.append(render_unicode(grid, path) if args.unicode else to_text(grid, path))

    if path == -1:
        out.append('\033[31mNo path from S to E (-1)\033[0m')
    else:
        out.append('\033[32mPath found: %d cells, %.2f ms\033[0m' % (len(path) if isinstance(path, list) else -1, ms))
        out.append('Output: ' + str(path))

    if args.output:
        with open(args.output, 'w', encoding='utf-8') as fh:
            if isinstance(path, int):
                fh.write('-1\n')
            else:
                for r, c in path:
                    fh.write(f'{r},{c}\n')
        out.append('Path saved to ' + args.output)

    return '\n\n'.join(out)


if __name__ == '__main__':
    print(main())