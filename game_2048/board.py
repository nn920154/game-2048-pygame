"""Логика игрового поля 2048. Этот модуль не зависит от Pygame."""

import random

from game_2048.settings import GRID_SIZE


class Board:
    """Хранит клетки и выполняет перемещения и объединения плиток."""

    def __init__(self):
        self.grid = []
        self.last_animations = []
        self.last_merge_targets = []
        self.reset()

    def reset(self):
        """Создаёт новое пустое поле и добавляет две стартовые плитки."""
        self.grid = [
            [0 for _ in range(GRID_SIZE)]
            for _ in range(GRID_SIZE)
        ]
        self.last_animations = []
        self.last_merge_targets = []
        self.add_random_tile()
        self.add_random_tile()

    def add_random_tile(self):
        """Добавляет 2 или 4 в случайную свободную клетку.

        Возвращает (строка, столбец, значение) или None, если места нет.
        """
        empty_cells = []

        for row in range(GRID_SIZE):
            for col in range(GRID_SIZE):
                if self.grid[row][col] == 0:
                    empty_cells.append((row, col))

        if not empty_cells:
            return None

        row, col = random.choice(empty_cells)
        value = 4 if random.random() < 0.1 else 2
        self.grid[row][col] = value
        return row, col, value

    @staticmethod
    def _merge_line(line):
        """Сдвигает линию влево и объединяет пары равных значений."""
        numbers = [value for value in line if value != 0]
        merged = []
        gained_score = 0
        index = 0

        while index < len(numbers):
            if (
                index + 1 < len(numbers)
                and numbers[index] == numbers[index + 1]
            ):
                new_value = numbers[index] * 2
                merged.append(new_value)
                gained_score += new_value
                index += 2
            else:
                merged.append(numbers[index])
                index += 1

        merged.extend([0] * (GRID_SIZE - len(merged)))
        return merged, gained_score

    def _process_line(self, coordinates, old_grid, new_grid):
        """Перемещает одну линию и записывает траектории плиток.

        coordinates идут от края, к которому выполняется сдвиг.
        """
        source_tiles = []

        for row, col in coordinates:
            value = old_grid[row][col]
            if value:
                source_tiles.append((value, (row, col)))

        output_index = 0
        index = 0
        gained_score = 0

        while index < len(source_tiles):
            first_value, first_source = source_tiles[index]
            target = coordinates[output_index]

            if (
                index + 1 < len(source_tiles)
                and source_tiles[index + 1][0] == first_value
            ):
                second_value, second_source = source_tiles[index + 1]
                merged_value = first_value * 2
                new_grid[target[0]][target[1]] = merged_value
                gained_score += merged_value

                self.last_animations.append({
                    "value": first_value,
                    "source": first_source,
                    "target": target,
                    "merged": True,
                })
                self.last_animations.append({
                    "value": second_value,
                    "source": second_source,
                    "target": target,
                    "merged": True,
                })
                self.last_merge_targets.append({
                    "position": target,
                    "value": merged_value,
                })
                index += 2
            else:
                new_grid[target[0]][target[1]] = first_value

                if first_source != target:
                    self.last_animations.append({
                        "value": first_value,
                        "source": first_source,
                        "target": target,
                        "merged": False,
                    })
                index += 1

            output_index += 1

        return gained_score

    def move(self, direction):
        """Сдвигает поле и сохраняет данные для анимации.

        Возвращает (поле_изменилось, заработанные_очки).
        """
        if direction not in ("left", "right", "up", "down"):
            raise ValueError(f"Неизвестное направление: {direction}")

        old_grid = [row[:] for row in self.grid]
        new_grid = [
            [0 for _ in range(GRID_SIZE)]
            for _ in range(GRID_SIZE)
        ]

        self.last_animations = []
        self.last_merge_targets = []
        gained_score = 0

        for index in range(GRID_SIZE):
            if direction == "left":
                coordinates = [(index, col) for col in range(GRID_SIZE)]
            elif direction == "right":
                coordinates = [
                    (index, col)
                    for col in range(GRID_SIZE - 1, -1, -1)
                ]
            elif direction == "up":
                coordinates = [(row, index) for row in range(GRID_SIZE)]
            else:
                coordinates = [
                    (row, index)
                    for row in range(GRID_SIZE - 1, -1, -1)
                ]

            gained_score += self._process_line(
                coordinates, old_grid, new_grid
            )

        changed = new_grid != old_grid

        if changed:
            self.grid = new_grid
        else:
            self.last_animations = []
            self.last_merge_targets = []

        return changed, gained_score

    def can_move(self):
        """Возвращает True, если есть пустая клетка или пара для объединения."""
        for row in range(GRID_SIZE):
            for col in range(GRID_SIZE):
                if self.grid[row][col] == 0:
                    return True

                if (
                    col + 1 < GRID_SIZE
                    and self.grid[row][col] == self.grid[row][col + 1]
                ):
                    return True

                if (
                    row + 1 < GRID_SIZE
                    and self.grid[row][col] == self.grid[row + 1][col]
                ):
                    return True

        return False

    def has_won(self):
        """Проверяет, появилась ли плитка со значением 2048."""
        return any(2048 in row for row in self.grid)
