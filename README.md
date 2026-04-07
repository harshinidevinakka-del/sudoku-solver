# Sudoku Solver

A Python Sudoku solver with a `tkinter` desktop interface and a backtracking-based solving engine.

## Overview

This project solves Sudoku puzzles automatically and displays the completed grid in a desktop application. It also includes helpful extras such as puzzle generation, hints, validation, notes, undo/redo, progress tracking, and persistent stats.

## Features

- Automatic Sudoku solving
- Backtracking solver with MRV-style cell selection
- Desktop GUI built with `tkinter`
- Difficulty presets and random puzzle generation
- Hint system and notes mode
- Validation, undo/redo, timer, and progress bar
- Persistent stats saved to `stats.json`

## Project Files

```text
sudoku_solver/
|-- engine.py
|-- sudoku_solver.py
|-- tests/
|   |-- test_engine.py
|   `-- test_app_helpers.py
|-- assets/
|-- scripts/
|-- build_windows.bat
|-- PROJECT_REPORT.md
`-- README.md
```

## Requirements

- Python 3.10 or later
- `tkinter`

## Run

```bash
py sudoku_solver.py
```

## Run Tests

```bash
py -m unittest discover -s tests -v
```

## Build Windows Executable

```bash
py -m pip install pyinstaller
build_windows.bat
```

The executable is created at `dist\SudokuSolver.exe`.

## Algorithm

The solver uses recursive backtracking:

1. Find an empty cell.
2. Compute valid numbers for that cell.
3. Prefer cells with fewer choices first.
4. Try each valid number recursively.
5. Backtrack if a choice leads to an invalid state.

## Sample Sudoku

Input:

```text
5 3 0 0 7 0 0 0 0
6 0 0 1 9 5 0 0 0
0 9 8 0 0 0 0 6 0
8 0 0 0 6 0 0 0 3
4 0 0 8 0 3 0 0 1
7 0 0 0 2 0 0 0 6
0 6 0 0 0 0 2 8 0
0 0 0 4 1 9 0 0 5
0 0 0 0 8 0 0 7 9
```

Output:

```text
5 3 4 6 7 8 9 1 2
6 7 2 1 9 5 3 4 8
1 9 8 3 4 2 5 6 7
8 5 9 7 6 1 4 2 3
4 2 6 8 5 3 7 9 1
7 1 3 9 2 4 8 5 6
9 6 1 5 3 7 2 8 4
2 8 7 4 1 9 6 3 5
3 4 5 2 8 6 1 7 9
```
