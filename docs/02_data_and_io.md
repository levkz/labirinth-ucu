# 02. Дані лабіринту, файли та парсинг (`maze_io.py`, `parser.py`)

Будь-яка програма починається з даних. Перш ніж шукати шлях або малювати красиву картинку, лабіринт потрібно завантажити з диска (або з тексту) у зручну для Python матрицю `list[list[str]]` і переконатися, що вхідний файл не містить помилок. За це відповідають два файли: [`../maze_io.py`](../maze_io.py) та [`../parser.py`](../parser.py).

---

## 1. Як виглядає лабіринт на диску та в пам'яті

Проєкт підтримує два формати текстових файлів:

1. **Формат CSV (через кому)** — наприклад, [`../sample_maze.csv`](../sample_maze.csv) (розмір 5 × 8):
   ```text
   #,#,#,#,#,#,#,#
   #,S,.,.,#,.,.,#
   #,.,#,.,#,E,.,#
   #,.,.,.,.,.,.,#
   #,#,#,#,#,#,#,#
   ```
2. **Щільний текстовий формат (`.txt`, без ком)** — наприклад, [`../sample_mazes/01_corridor.txt`](../sample_mazes/01_corridor.txt) (розмір 7 × 11):
   ```text
   ###########
   #S..#.....#
   #.#.#.###.#
   #.#...#...#
   #.#####.#.#
   #.......#E#
   ###########
   ```

Обидва формати після читання перетворюються на однакову структуру в пам'яті — **матрицю `Grid`**, тобто `list[list[str]]`. Наприклад, для `sample_maze.csv`:
- `grid[0]` = `['#', '#', '#', '#', '#', '#', '#', '#']`
- `grid[1][1]` = `'S'`
- `grid[2][5]` = `'E'`

### Набір готових прикладів `sample_mazes/`
У папці `sample_mazes/` лежать 9 лабіринтів розміру `7 × 11`, кожен із яких перевіряє окрему ситуацію:

| Файл | Особливість лабіринту |
| --- | --- |
| [`../sample_mazes/01_corridor.txt`](../sample_mazes/01_corridor.txt) | Базовий лабіринт із коридорами (`S` угорі ліворуч, `E` внизу праворуч) |
| [`../sample_mazes/02_serpentine.txt`](../sample_mazes/02_serpentine.txt) | Довгий змійкоподібний маршрут |
| [`../sample_mazes/03_split_gate.txt`](../sample_mazes/03_split_gate.txt) | Декілька розгалужень між `S` та `E` |
| [`../sample_mazes/04_twin_loops.txt`](../sample_mazes/04_twin_loops.txt) | Петлі (цикли) та старт посередині зліва, а фініш угорі праворуч |
| [`../sample_mazes/05_center_twist.txt`](../sample_mazes/05_center_twist.txt) | Закручений прохід через центр |
| [`../sample_mazes/06_backtrack.txt`](../sample_mazes/06_backtrack.txt) | Старт знизу зліва, фініш угорі праворуч, із тупиками |
| [`../sample_mazes/07_open_fork.txt`](../sample_mazes/07_open_fork.txt) | Ширші відкриті ділянки з кількома шляхами різної довжини |
| [`../sample_mazes/08_reverse.txt`](../sample_mazes/08_reverse.txt) | Зворотний напрямок: `E` угорі ліворуч, `S` внизу праворуч |
| [`../sample_mazes/09_long_detour.txt`](../sample_mazes/09_long_detour.txt) | Пастка: `E` геометрично близько до `S`, але відділена стіною — доводиться робити довгий обхід |

---

## 2. Модуль [`../maze_io.py`](../maze_io.py) — читання, запис і сувора валідація

Цей файл — основний «прикордонний контроль» для вхідних файлів у проєкті (саме його викликає [`../cli.py`](../cli.py) та [`../demo.ipynb`](../demo.ipynb)).

На початку оголошена константа-множина допустимих символів:
```python
ALLOWED = {"S", "E", ".", "#"}
```

### `read_maze(path: str) -> list[list[str]]`
Читає файл рядок за рядком і будує матрицю `grid`:
1. Відкриває файл через `with open(path, encoding="utf-8") as file:`.
2. Для кожного рядка викликає `line = line.strip()` — прибирає пробіли та переноси `\n` по краях.
3. `if not line: continue` — порожні рядки пропускає (щоб випадковий порожній рядок у кінці файлу не зламав матрицю).
4. **Автоматично розпізнає формат**:
   - якщо `"," in line` — це CSV: розбиває `line.split(",")` і чистить пробіли навколо кожної клітинки `[cell.strip() for cell in line.split(",")]`;
   - інакше — це щільний текст: `list(line)` розбиває рядок на окремі символи (`"S.#"` → `['S', '.', '#']`).
5. Додає отриманий `row` у `grid`.
6. **Одразу викликає `validate(grid)`** і лише потім повертає `grid`. Якщо файл відсутній, Python сам підніме `FileNotFoundError`, а якщо лабіринт некоректний — `validate` підніме `ValueError`.

### `validate(grid: list[list[str]]) -> None`
Перевіряє 4 обов'язкові правила; при порушенні будь-якого піднімає `ValueError` із зрозумілим повідомленням:

1. **Не порожній**: `if not grid: raise ValueError("Maze is empty")`.
2. **Прямокутник $n \times m$**: бере ширину першого рядка `width = len(grid[0])` і перевіряє кожен рядок: якщо `len(row) != width`, піднімає `ValueError("Maze is not rectangular")`.
3. **Лише допустимі символи**: для кожної клітинки `cell` перевіряє `if cell not in ALLOWED:`, інакше `ValueError(f"Unknown symbol: {cell}")`.
4. **Рівно один старт `S` і один фініш `E`**:
   ```python
   starts = sum(row.count("S") for row in grid)
   ends = sum(row.count("E") for row in grid)
   if starts != 1 or ends != 1:
       raise ValueError("Maze must have exactly one S and one E")
   ```

Якщо всі 4 перевірки пройдені, функція просто завершується (повертає `None`).

### `write_maze(grid: list[list[str]], path: str) -> None`
Зворотна операція: зберігає матрицю `grid` у файл у форматі CSV. Для кожного рядка виконує:
```python
file.write(",".join(row) + "\n")
```
Тут `",".join(row)` склеює `['S', '.', '#']` у рядок `"S,.,#"`, а `"\n"` переводить курсор на новий рядок. Якщо файл за цим шляхом уже існував, режим `"w"` перезапише його.

---

## 3. Модуль [`../parser.py`](../parser.py) — спільні типи, пошук `S`/`E` і текстове перетворення

Чому в проєкті є і `maze_io.py`, і `parser.py`? Під час командної розробки проєкту:
- [`../parser.py`](../parser.py) спочатку був створений як спільний каркас (звідси коментарі `[MOCK]` та `TODO` у рядках для CSV), який надав **спільні типи**, **пошук координат `S`/`E`** та **роботу з текстом у пам'яті** (`parse_text`, `to_text`).
- [`../maze_io.py`](../maze_io.py) реалізував повноцінне файлове читання/запис із суворою функцією `validate`.

У підсумку інші модулі активно користуються обома файлами:
- [`../pathfinder.py`](../pathfinder.py) і [`../visualization.py`](../visualization.py) беруть із `parser.py` типи `Grid`, `Coord` і функцію `find_endpoints`.
- [`../cli.py`](../cli.py) використовує `read_maze` із `maze_io.py` та `Grid`, `to_text` із `parser.py`.

### Спільні типи та константи
```python
type Grid = list[list[str]]
type Coord = tuple[int, int]

WALL = "#"
EMPTY = "."
START = "S"
END = "E"
```
Тепер замість `list[list[str]]` можна коротко писати `Grid`, а замість `tuple[int, int]` — `Coord`.

### `find_endpoints(grid: Grid) -> tuple[Coord | None, Coord | None]`
Проходить по всіх клітинках із подвійним `enumerate`:
```python
for r, row in enumerate(grid):
    for c, cell in enumerate(row):
        if cell == START:
            start = (r, c)
        elif cell == END:
            end = (r, c)
return start, end
```
- Якщо `S` або `E` у матриці немає, відповідне значення залишиться `None`.
- *Дрібна деталь для уважного читача*: якщо матриця не пройшла `validate` і в ній випадково дві літери `S`, цикл перезапише змінну `start` і поверне **останню** знайдену позицію.

### `parse_text(maze_text: str) -> tuple[Grid, Coord | None, Coord | None]`
Коли лабіринт уже лежить у змінній-рядку (наприклад, у тесті або в [`../demo.ipynb`](../demo.ipynb), а не в окремому файлі), `parse_text` перетворює цей багаторядковий текст на кортеж `(grid, start, end)`:
1. `maze_text.strip().splitlines()` обрізає крайні переноси рядків і розбиває текст на список рядків.
2. Залишає непорожні рядки після `.strip()`.
3. Кожен рядок розбирає або по комі `"," in line`, або посимвольно `list(line)`.
4. Викликає `find_endpoints(grid)` і повертає одразу три речі: `(grid, start, end)`.

> Зверніть увагу: на відміну від `read_maze`, `parse_text` не викликає `validate(grid)` — тобто приймає навіть неповний або нестандартний текст (саме тому в `demo.ipynb` вона зручна для швидких тестових прикладів).

### `to_text(grid: Grid, path: list[Coord] | int | None = None) -> str`
Перетворює матрицю назад у зручний багаторядковий ASCII-текст, а якщо передали знайдений шлях `path`, малює його зірочками `*`:
```python
rendered = [row[:] for row in grid]
if isinstance(path, list):
    for r, c in path:
        if rendered[r][c] not in (START, END):
            rendered[r][c] = "*"
return "\n".join("".join(row) for row in rendered)
```
Зверніть увагу на три важливі моменти:
1. `[row[:] for row in grid]` копіює матрицю, щоб не змінювати оригінал `grid` зірочками `*`.
2. `if isinstance(path, list):` — на випадок, якщо шляху не знайшли (тоді `path == -1`, тобто `int`) або шлях узагалі не передавали (`path is None`). У таких випадках зірочки просто не ставляться.
3. `not in (START, END)` — щоб зірочка `*` не затерла літери `S` і `E` на початку та в кінці маршруту.

### `load_csv(...)` і `save_csv(...)`
Це початкові `[MOCK]`-обгортки над стандартним модулем Python `csv` (`csv.reader` та `csv.writer` із `newline=""`). Вони демонструють роботу стандартної бібліотеки `csv`: `load_csv` читає рядки, прибираючи порожні клітинки `if cell.strip() != ""`, і знаходить `S`/`E`, а `save_csv` записує матрицю через `writer.writerows(grid)`. У фінальному CLI та тестах для файлів використовується суворіший [`../maze_io.py`](../maze_io.py).

---

## 4. Швидкий приклад: шлях даних крізь `maze_io` і `parser`

Уявімо, що ми маємо [`../sample_maze.csv`](../sample_maze.csv) і знайдений шлях `path = [(1, 1), (1, 2), (1, 3), (2, 3), (3, 3), (3, 4), (3, 5), (2, 5)]`:

1. `grid = read_maze("sample_maze.csv")`
   - Читає 5 рядків, розбиває по комі `,`.
   - `validate(grid)` підтверджує: матриця $5 \times 8$, усі символи з `{"S", "E", ".", "#"}`, є одна `S` та одна `E`.
2. `start, end = find_endpoints(grid)` → `(1, 1), (2, 5)`.
3. `print(to_text(grid, path))` виведе:
   ```text
   ########
   #S**#..#
   #.#*#E.#
   #..*** #
   ########
   ```
   *(У 4-му рядку праворуч від зірочок залишаться крапки `.`: `#..***.#`.)*

---

**Навігація:** [← Попередній розділ: 01. Основи Python](01_python_essentials.md) | [Зміст](README.md) | [Наступний розділ: 03. Пошук найкоротшого шляху →](03_pathfinding_bfs.md)
