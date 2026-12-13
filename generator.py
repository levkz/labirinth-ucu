import random


def generate_maze(rows, cols, seed=None):
    """Повертає випадковий лабіринт розміром rows x cols."""
    if rows < 5 or cols < 5:
        raise ValueError("Розміри мають бути не менші за 5")

    rng = random.Random(seed)
    grid = []

    for _ in range(rows):
        grid.append(["#"] * cols)

    for i in range(1, rows - 1):
        for j in range(cols):
            if j % 2 == 1 and i % 2 ==1 and j != cols - 1:
                grid[i][j] = '.'


    stack = [(1, 1)]
    visited = {(1, 1)}
    path = [(1, 1)]

    while stack:
        directrions = []

        #up
        if stack[-1][0] - 2 > 0 and (stack[-1][0] - 2, stack[-1][1]) not in visited:
                directrions.append((stack[-1][0] - 2, stack[-1][1]))
        #down
        if stack[-1][0] + 2 < rows - 1 and (stack[-1][0] + 2, stack[-1][1]) not in visited:
                directrions.append((stack[-1][0] + 2, stack[-1][1]))
        #right
        if stack[-1][1] + 2 < cols - 1 and (stack[-1][0], stack[-1][1] + 2) not in visited:
                directrions.append((stack[-1][0], stack[-1][1] + 2))
        #left
        if stack[-1][1] - 2 > 0 and (stack[-1][0], stack[-1][1] - 2) not in visited:
                directrions.append((stack[-1][0], stack[-1][1] - 2))

        if len(directrions) == 0:
            stack.pop()
            continue

        move = rng.choice(directrions)

        x1, y1 = stack[-1]
        x2, y2 = move

        #зафарбовую між кроком точку
        path.append(((x1 + x2)//2, (y1 + y2)//2))
        stack.append(move)
        visited.add(move)

    for point in path:
        grid[point[0]][point[1]] = '.'


    grid[1][1] = 'S'

    #визначаю де має стояти кінець, якщо обидва не є непарними одночасно
    if rows % 2 == 1:
        end_r = rows - 2
    else:
        end_r = rows - 3

    if cols % 2 == 1:
        end_c = cols - 2
    else:
        end_c = cols - 3

    grid[end_r][end_c] = 'E'
    return grid

