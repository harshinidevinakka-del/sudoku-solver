# Sudoku Solver

A Python desktop Sudoku solver built with `tkinter` and a backtracking-based solving engine.

## Task Alignment

This project satisfies the assignment requirement to:

- take an unsolved Sudoku grid as input
- solve the puzzle automatically using a suitable algorithm
- display the completed Sudoku grid after solving

The solving engine is implemented in [engine.py](/C:/Users/N%20HARSHINI%20DEVI/OneDrive/Desktop/sudoku_solver/engine.py) using recursive backtracking with an MRV-style heuristic to reduce search time.

## Highlights

- Clean desktop UI with difficulty presets
- Recursive backtracking solver with MRV heuristic
- Random puzzle generator with uniqueness checks
- Hint system and pencil-note mode
- Undo/redo with full state snapshots
- Live validation, timer, progress bar, and streak tracking
- Persistent stats saved to `stats.json`
- Windows executable available in `dist\SudokuSolver.exe`

## Project Structure

```text
sudoku_solver/
|-- engine.py             # Pure Sudoku logic
|-- sudoku_solver.py      # Tkinter GUI application
|-- build_windows.bat     # PyInstaller packaging script
|-- PROJECT_REPORT.md     # Submission-ready summary
|-- assets/
|   |-- app_icon.ico
|   `-- app_version_info.txt
|-- scripts/
|   `-- make_icon.ps1
|-- tests/
|   `-- test_engine.py    # Automated tests for the engine
|   `-- test_app_helpers.py
|-- requirements.txt
`-- README.md
```

## Requirements

- Python 3.10+
- `tkinter` available in your Python installation
- Windows recommended for the packaged `.exe`

No third-party packages are required.

## Run The App

```bash
py sudoku_solver.py
```

## Run The Tests

```bash
py -m unittest discover -s tests -v
```

## How To Use

1. Launch the application.
2. Load a built-in puzzle by choosing a difficulty, or generate a new one.
3. Enter values into empty cells or use the solver to complete the puzzle automatically.
4. Click `Solve` to display the completed Sudoku grid.
5. Use `Validate`, `Hint`, `Undo`, `Redo`, `Notes`, and `Clear` as needed.

Tip:
- The top `HINTS` panel is clickable and can be used as a shortcut for help.
- If a cell is selected, the hint system prefers that empty cell.

## Build A Windows Executable

Install PyInstaller once:

```bash
py -m pip install pyinstaller
```

Then run:

```bash
build_windows.bat
```

The packaged application will be created at `dist\SudokuSolver.exe`.

The build flow also generates a project icon and applies Windows version metadata.

## Algorithm Overview

The solver follows these steps:

1. Find an empty cell in the Sudoku grid.
2. Compute all valid candidate numbers for that cell.
3. Prefer cells with the fewest candidates first using an MRV-style heuristic.
4. Try each candidate recursively.
5. If a choice leads to a contradiction, backtrack and try the next value.
6. When all cells are filled legally, the puzzle is solved.

This approach is efficient, easy to explain in an interview, and directly satisfies the task requirement to use backtracking or another suitable solving technique.

## Sample Input And Output

Example unsolved grid:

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

Solved output:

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

## Demo Checklist

Use this order for an internship demo:

1. Launch the app and show the polished board UI, timer, progress bar, and streak box.
2. Switch between preset difficulties and point out the live difficulty estimate.
3. Enter values by mouse and keyboard, then demonstrate notes mode.
4. Show undo/redo restoring the full game state.
5. Use validation and hint features.
6. Generate a random puzzle and explain that uniqueness is enforced.
7. Auto-solve a puzzle and describe the MRV-based backtracking engine.
8. Reopen the app and show that stats persist through `stats.json`.

## Viva Preparation

Be ready to explain:

- why backtracking works for Sudoku
- how candidate checking avoids illegal moves
- how MRV improves performance by choosing harder cells first
- how the GUI and engine are separated for maintainability
- what extra features were added beyond the base task

## Screenshots

Recommended screenshots for a final submission:

- main board with an active puzzle
- notes mode in use
- generated puzzle with estimated difficulty
- completion popup with stats
- packaged executable inside `dist\`

## Resume Bullet Ideas

- Built a desktop Sudoku solver in Python using `tkinter`, including a responsive game UI, keyboard controls, hint system, validation flow, and persistent player stats.
- Implemented an MRV-optimized backtracking engine and unique puzzle generation logic, improving solution quality and keeping generated puzzles valid.
- Refactored the project into separate engine and UI modules, fixed timer and undo/redo state bugs, and added automated tests for core logic and persistence helpers.
- Prepared the project for release with Windows executable packaging, custom icon generation, and version metadata support.

## Core Design

### `engine.py`

This module contains the Sudoku engine:

- board copying helpers
- validity checking
- candidate generation
- MRV-based backtracking solver
- solution counting for uniqueness
- random puzzle generation

Because the engine is separate from the GUI, it is easier to test and maintain.

### `sudoku_solver.py`

This module contains the desktop app:

- board rendering
- keyboard and mouse input
- note mode
- hint flow
- timer and progress display
- difficulty estimate for the active board
- stats persistence
- puzzle completion popup

## Recent Improvements

- Fixed the timer so new games start at `00:00`
- Fixed undo/redo so notes, selection, timer, and counters restore correctly
- Replaced silent save/load failures with explicit error handling
- Added uniqueness checks to generated puzzles
- Added puzzle difficulty analysis metadata
- Made the layout adapt better to different screen sizes
- Made the top `HINTS` panel clickable as a direct help action
- Improved assisted-run handling and completion locking
- Added automated tests for the Sudoku engine
- Added helper tests for persistence and note copying
- Added a Windows packaging script for executable builds
- Added generated app icon and Windows executable version metadata
- Cleaned up documentation and structure for maintainability
