# 2048 — Python + Pygame

Полноценная модульная игра 2048 с анимированным перемещением плиток, эффектом появления, частицами, анимированным фоном и конфетти при победе. Структура проекта повторяет организацию репозитория-примера: код игры расположен в пакете `game_2048`, а `README.md`, `requirements.txt` и `.gitignore` находятся в корне.

## Структура проекта

```text
game-2048-pygame/
├── game_2048/
│   ├── __init__.py
│   ├── __main__.py
│   ├── main.py
│   ├── settings.py
│   ├── board.py
│   ├── game.py
│   └── renderer.py
│
├── .gitignore
├── README.md
└── requirements.txt
```

## Что находится в модулях

| Файл | Назначение |
|---|---|
| `settings.py` | Размеры окна, FPS, цвета и размеры игрового поля |
| `board.py` | Матрица 4×4, появление плиток, сдвиги и объединения |
| `game.py` | Счёт, рекорд, победа, окончание игры и управление ходами |
| `renderer.py` | Отрисовка, плавное движение плиток, частицы, фоновые и финальные эффекты |
| `main.py` | Инициализация Pygame, события и главный игровой цикл |
| `__main__.py` | Запуск пакета командой `python -m game_2048` |

## Установка и запуск в Windows PowerShell

Открой папку `game-2048-pygame` в VS Code.

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python -m game_2048
```

Альтернативный запуск:

```powershell
python -m game_2048.main
```

Если PowerShell не разрешает активировать окружение, запускай Python из `.venv` напрямую:

```powershell
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m game_2048
```

## Запуск в Windows CMD

```bat
py -m venv .venv
.venv\Scripts\activate.bat
pip install -r requirements.txt
python -m game_2048
```

## Управление

- Стрелки или `W`, `A`, `S`, `D` — перемещение плиток.
- `R` — начать новую игру.
- `Esc` — закрыть игру.
- Кнопка «Заново» в окне — начать новую игру мышью.



## Правила игры

Поле состоит из 16 клеток. После успешного хода в свободной клетке появляется плитка со значением 2 или 4. При столкновении двух соседних одинаковых плиток они объединяются в одну с удвоенным значением. За объединение начисляются очки. Цель — получить плитку 2048. Партия заканчивается, когда на поле нет свободных клеток и соседних одинаковых плиток.


Из корневой папки проекта выполни:

```powershell
python -m unittest discover -s tests -v
```

