# Пояснення коду візуалізації, анімації та пошуку шляху

Цей посібник пояснює, як влаштовані файли [`pathfinder.py`](pathfinder.py), [`visualization.py`](visualization.py) та [`cli.py`](cli.py). Він написаний для студентів 1-го курсу, які знають базовий Python (списки, словники, множини, кортежі, цикли, функції).

---

## 1. Загальна ідея: як усе працює разом

Код розділено на три прості модулі (разом із [`maze_io.py`](maze_io.py) та [`generator.py`](generator.py)):

1. **Отримання лабіринту** ([`cli.py`](cli.py)):
   CLI-програма або генерує матрицю `n × m` через `generate_maze`, або читає її з `.csv`/`.txt` файлу через `read_maze`.
2. **Пошук шляху + запис кроків** ([`pathfinder.py`](pathfinder.py)):
   Алгоритм BFS (пошук у ширину) знаходить найкоротший шлях і записує кожну перевірену клітинку в `SearchTrace`.
3. **Статичний рендер, анімація та графіки** ([`visualization.py`](visualization.py)):
   - Для статичного виводу: `render_unicode` та `show_maze` (а для звичайного ASCII — `to_text` із [`parser.py`](parser.py)).
   - Для живої анімації в терміналі: `animate_maze` проходить циклом по кроках із `SearchTrace`, оновлює множини `visited` та `frontier` і перемальовує панель через `rich.live.Live`.
   - Для графіків бенчмарків: `plot_benchmarks` будує стовпчикову діаграму в `matplotlib`.

```text
  файл / генератор ──▶ trace_shortest_path() ──▶ цикл по trace.steps ──▶ Live.update()
     (матриця)            (SearchTrace)          (visited / frontier)   (кадр у термінал)
```

---

## 2. Як працюють зовнішні бібліотеки

### `rich` — кольори та жива анімація в терміналі ([`visualization.py`](visualization.py))
Термінал вміє виводити лише символи. Щоб з'явилися кольори або оновлення на одному місці, потрібні спеціальні керуючі коди (**ANSI escape-коди**). Бібліотека `rich` робить це за нас:

- **`Text`** — рядок із кольоровими стилями. Замість звичайного склеювання рядків ми додаємо фрагменти через `text.append("██", style="bright_black")`.
- **`Panel.fit(...)`** — малює рамку, підігнану точно під ширину і висоту тексту лабіринту, із заголовком (`title`), підписом знизу (`subtitle`) та кольором рамки (`border_style`).
- **`Console().print(panel)`** — виводить кольорову панель статично (працює і в терміналі, і в Jupyter Notebook).
- **`Live`** — відповідає за плавну анімацію без прокрутки екрана. Контекстний менеджер `with Live(initial, console=console, refresh_per_second=30) as live:` запам'ятовує, скільки рядків займає панель, і на кожному виклику `live.update(...)` повертає курсор угору та перемальовує панель на тому самому місці.

### `matplotlib` — графіки бенчмарків ([`visualization.py`](visualization.py))
`matplotlib` будує стовпчикові діаграми для звітів і `demo.ipynb`:

- **`matplotlib.pyplot` (`plt`)** — створює полотно (`plt.subplots()`) і показує графік (`plt.show()`).
- **`ax.bar(labels, times)`** — будує стовпчикову діаграму часу виконання бенчмарків для різних розмірів лабіринтів.

---

## 3. Корисні конструкції Python у коді

- **`type Grid = list[list[str]]`** (Python 3.12+) — псевдонім типу, щоб коротше записувати підказки типів у функціях.
- **`@dataclass(frozen=True)`** (у `pathfinder.py`) — автоматично генерує клас-контейнер даних (`__init__`, `__repr__`, `__eq__`) без зайвого коду.
- **`collections.deque`** — черга, у якій `popleft()` працює за $O(1)$ (на відміну від `list.pop(0)` за $O(n)$).
- **`set[Coord]`** — множина координат `(r, c)`, де перевірка `coord in visited` виконується миттєво (за $O(1)$ у середньому).
- **`pathlib.Path`** — зручний об'єкт для роботи зі шляхами до файлів (`path.stem` повертає ім'я файлу без розширення).
- **`argparse`** — стандартний модуль для розбору підкоманд і прапорців командного рядка (`solve`, `animate`, `benchmark`).

---

## 4. Розбір файлу [`pathfinder.py`](pathfinder.py)

Файл реалізує пошук найкоротшого шляху алгоритмом **BFS (пошук у ширину)** на сітці `(r, c)`.

- **`BFSStep(current, discovered)`** — один крок BFS: клітинка `current`, яку дістали з черги, та кортеж сусідів `discovered`, які щойно додали в чергу.
- **`SearchTrace(start, steps, path)`** — початкова точка `start`, список кроків `steps` і знайдений шлях `path` (або `-1`, якщо виходу немає).
- **`_resolve_valid_endpoints(grid, start, end)`** — перевіряє прямокутність матриці, межі та відсутність стін на `S`/`E`, а за потреби знаходить їх через `find_endpoints` із [`parser.py`](parser.py).
- **`_reconstruct_path(previous, start, end)`** — іде назад від `end` до `start` за посиланнями `previous[r][c]` і розвертає список у порядок `S → ... → E`.
- **`_run_bfs(grid, start, end, record_trace)`** — спільний алгоритм BFS для обох функцій нижче: використовує чергу `deque` і таблицю `previous`; якщо `record_trace=True`, зберігає кожне розширення в `steps`.
- **`find_shortest_path(...)`** — швидкий пошук без запису кроків (`record_trace=False`).
- **`trace_shortest_path(...)`** — пошук із записом кроків (`record_trace=True`) для анімації.

---

## 5. Розбір файлу [`visualization.py`](visualization.py)

Модуль об'єднує Unicode/Rich-відображення, живу анімацію в терміналі та графіки:

1. **`render_unicode(grid, path=None)`** — повертає компактне Unicode-представлення з блоків `██`, `SS`, `EE` і крапок `··` уздовж шляху.
2. **`_BASE_CELLS` і `_cell_style(cell, coord, visited, frontier, current, path)`** — повертає пару `(символ, колір)` для однієї клітинки `(r, c)`:
   - `#`, `S`, `E` беруться зі словника `_BASE_CELLS`;
   - далі перевіряються накладення у порядку пріоритету: фінальний шлях (`▒▒` зелений) → поточна клітинка (`▓▓` жовта) → черга (`▒▒` пурпурова) → уже відвідана (`░░` синя) → порожня (`  `).
   *(Кожна клітинка займає 2 символи по ширині, щоб у терміналі виглядати майже квадратною.)*
3. **`render_maze(grid, visited, frontier, current=None, path=None)`** — проходить по всіх рядках і стовпцях матриці та збирає кольоровий об'єкт `Text`.
4. **`maze_panel(...)`** — загортає результат `render_maze(...)` у рамку `Panel.fit(...)` із заголовком, підписом і кольором рамки.
5. **`show_maze(grid, path=None, title="Maze")`** — виводить статичну `rich`-панель через `Console().print(...)` (працює в терміналі й у `demo.ipynb`).
6. **`animate_maze(grid, trace, speed=8.0, title="Maze BFS")`**:
   - Перевіряє, що `speed > 0` і що лабіринт поміщається у поточне вікно термінала.
   - Створює порожню множину `visited` і початкову чергу `frontier = {trace.start}`.
   - Відкриває `with Live(initial, console=console, refresh_per_second=30) as live:`.
   - На кожному кроці `step` із `trace.steps`: робить паузу `1.0 / speed`, переносить `step.current` із `frontier` у `visited`, додає `step.discovered` у `frontier` і оновлює панель через `live.update(...)`.
   - Наприкінці показує фінальну зелену рамку з повним знайденим шляхом (або червону `"No path"`, якщо `trace.path == -1`).
7. **`plot_benchmarks(results)`** — будує стовпчикову діаграму часу виконання з результатів бенчмарку в `matplotlib`.

---

## 6. Розбір підкоманди `animate` у [`cli.py`](cli.py)

CLI-програма об'єднує розв'язання (`solve`), анімацію (`animate`) та бенчмарки (`benchmark`):

1. **`parse_size(value)`** — перетворює `"15x25"` або `"12"` на кортеж `(rows, cols)` і перевіряє мінімальний розмір `5×5`.
2. **`_handle_animate(args, parser)`**:
   - Перевіряє, що `--speed > 0`.
   - Якщо передано `-g` — генерує лабіринт через `generate_maze(rows, cols, seed=args.seed)`; інакше завантажує файл `args.input` (або стандартний [`sample_mazes/01_corridor.txt`](sample_mazes/01_corridor.txt)) функцією `read_maze` із [`maze_io.py`](maze_io.py).
   - Запускає `animate_maze(grid, trace_shortest_path(grid), speed=args.speed, title=title)`.

### Приклади запуску анімації
```bash
# Стандартний приклад зі швидкістю 10 кроків/с
python3 cli.py animate --speed 10

# Згенерований лабіринт 15×25 із фіксованим seed
python3 cli.py animate -g 15x25 --seed 42 --speed 15

# Лабіринт із файлу (CSV або TXT)
python3 cli.py animate -i sample_maze.csv --speed 10
```
