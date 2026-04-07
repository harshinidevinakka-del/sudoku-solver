# Sudoku Solver Project Report

## Overview

This project is a desktop Sudoku solver built with Python and `tkinter`. It was upgraded from a single-script implementation into a cleaner, more maintainable application with a separated Sudoku engine, stronger validation, automated tests, and Windows packaging support.

## Problem Statement

The goal of this task is to create a program that accepts an unsolved Sudoku puzzle, solves it automatically using a suitable algorithm such as backtracking, and displays the completed Sudoku grid.

This project fulfills that requirement through a dedicated solving engine in `engine.py` and a desktop interface in `sudoku_solver.py`.

## Objectives Completed

- Built a functional desktop Sudoku application
- Implemented a recursive backtracking solver with MRV optimization
- Added puzzle generation with uniqueness checks
- Improved user experience with hints, notes, timer, validation, and progress tracking
- Added persistent statistics with safer file handling
- Refactored the project into clearer modules
- Added automated tests for engine and helper logic
- Prepared the project for Windows executable packaging

## Task Satisfaction

The required task is fully satisfied because the project:

- represents Sudoku puzzles as a 9x9 input grid
- solves incomplete puzzles automatically
- uses recursive backtracking as the core technique
- validates legal moves before placing numbers
- displays the solved Sudoku grid in the application

In addition to the base requirement, the project also includes puzzle generation, hints, notes, difficulty estimates, validation, persistent stats, and a packaged Windows executable.

## Algorithm Used

The solver uses recursive backtracking with an MRV-style heuristic:

1. Search for an empty cell in the puzzle.
2. Compute valid candidate numbers for that position.
3. Prefer the empty cell with the minimum remaining valid values.
4. Try each valid number recursively.
5. If a contradiction is found, backtrack and try another number.
6. Continue until the grid is fully solved.

This method is appropriate for Sudoku because it systematically explores valid possibilities while pruning illegal choices early.

## Technical Improvements

### Architecture

- Moved pure Sudoku logic into `engine.py`
- Kept GUI logic inside `sudoku_solver.py`
- Added reusable helper functions for stats normalization and note copying

### Correctness Fixes

- Fixed timer behavior so a new game starts at `00:00`
- Fixed undo/redo so full game state is restored
- Replaced silent exception handling with explicit persistence error reporting
- Ensured generated puzzles have exactly one solution

### Quality Improvements

- Added difficulty analysis metadata for generated and active puzzles
- Added Windows build metadata and a custom app icon
- Added automated unit tests and syntax verification
- Improved screen-fit layout behavior for better usability
- Added a direct top-panel hint shortcut for stuck users
- Improved assisted completion handling after hint usage

## Input And Output

### Input

The program accepts a Sudoku grid where:

- digits `1` to `9` represent fixed or entered values
- `0` represents an empty cell

### Output

The program displays:

- the solved Sudoku board after running the solver
- a visual completed grid inside the desktop interface

### Example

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

## Testing

Verified with:

```bash
py -m py_compile sudoku_solver.py engine.py tests\test_engine.py tests\test_app_helpers.py
py -m unittest discover -s tests -v
```

## Deliverables

- `engine.py`
- `sudoku_solver.py`
- `tests/test_engine.py`
- `tests/test_app_helpers.py`
- `build_windows.bat`
- `assets/app_icon.ico`
- `assets/app_version_info.txt`
- `scripts/make_icon.ps1`

## Outcome

The final project is suitable for an internship submission because it demonstrates:

- algorithm implementation
- desktop UI development
- state management
- debugging and bug fixing
- code refactoring
- test coverage
- basic release engineering

## Future Enhancements

If the project is extended further, possible additions include:

- auto pencil notes
- smarter logic-based hints
- pause and resume support
- custom puzzle import/export
- mistake counters and challenge modes
