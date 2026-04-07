"""Pure Sudoku engine utilities."""

from __future__ import annotations

from random import shuffle

Board = list[list[int]]

BUILTIN_PUZZLES: dict[str, Board] = {
    "Easy": [
        [5, 3, 0, 0, 7, 0, 0, 0, 0],
        [6, 0, 0, 1, 9, 5, 0, 0, 0],
        [0, 9, 8, 0, 0, 0, 0, 6, 0],
        [8, 0, 0, 0, 6, 0, 0, 0, 3],
        [4, 0, 0, 8, 0, 3, 0, 0, 1],
        [7, 0, 0, 0, 2, 0, 0, 0, 6],
        [0, 6, 0, 0, 0, 0, 2, 8, 0],
        [0, 0, 0, 4, 1, 9, 0, 0, 5],
        [0, 0, 0, 0, 8, 0, 0, 7, 9],
    ],
    "Medium": [
        [0, 0, 0, 2, 6, 0, 7, 0, 1],
        [6, 8, 0, 0, 7, 0, 0, 9, 0],
        [1, 9, 0, 0, 0, 4, 5, 0, 0],
        [8, 2, 0, 1, 0, 0, 0, 4, 0],
        [0, 0, 4, 6, 0, 2, 9, 0, 0],
        [0, 5, 0, 0, 0, 3, 0, 2, 8],
        [0, 0, 9, 3, 0, 0, 0, 7, 4],
        [0, 4, 0, 0, 5, 0, 0, 3, 6],
        [7, 0, 3, 0, 1, 8, 0, 0, 0],
    ],
    "Hard": [
        [0, 0, 0, 0, 0, 0, 0, 1, 2],
        [0, 0, 0, 0, 3, 5, 0, 0, 0],
        [0, 0, 0, 6, 0, 0, 0, 7, 0],
        [7, 0, 0, 0, 0, 0, 3, 0, 0],
        [0, 0, 0, 4, 0, 0, 8, 0, 0],
        [1, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 1, 2, 0, 0, 0, 0],
        [0, 8, 0, 0, 0, 0, 0, 4, 0],
        [0, 5, 0, 0, 0, 0, 6, 0, 0],
    ],
    "Expert": [
        [8, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 3, 6, 0, 0, 0, 0, 0],
        [0, 7, 0, 0, 9, 0, 2, 0, 0],
        [0, 5, 0, 0, 0, 7, 0, 0, 0],
        [0, 0, 0, 0, 4, 5, 7, 0, 0],
        [0, 0, 0, 1, 0, 0, 0, 3, 0],
        [0, 0, 1, 0, 0, 0, 0, 6, 8],
        [0, 0, 8, 5, 0, 0, 0, 1, 0],
        [0, 9, 0, 0, 0, 0, 4, 0, 0],
    ],
}

DIFFICULTY_REMOVALS = {"Easy": 36, "Medium": 46, "Hard": 54, "Expert": 60}


def copy_board(board: Board) -> Board:
    return [row[:] for row in board]


def is_valid(board: Board, row: int, col: int, num: int) -> bool:
    for idx in range(9):
        if idx != col and board[row][idx] == num:
            return False
        if idx != row and board[idx][col] == num:
            return False

    box_row, box_col = (row // 3) * 3, (col // 3) * 3
    for r in range(box_row, box_row + 3):
        for c in range(box_col, box_col + 3):
            if (r != row or c != col) and board[r][c] == num:
                return False
    return True


def get_candidates(board: Board, row: int, col: int) -> set[int]:
    used = set(board[row])
    used.update(board[r][col] for r in range(9))

    box_row, box_col = (row // 3) * 3, (col // 3) * 3
    for r in range(box_row, box_row + 3):
        for c in range(box_col, box_col + 3):
            used.add(board[r][c])
    used.discard(0)
    return set(range(1, 10)) - used


def find_mrv(board: Board) -> tuple[tuple[int, int] | None, set[int]]:
    best_count = None
    best_pos = None
    best_candidates: set[int] = set()

    for row in range(9):
        for col in range(9):
            if board[row][col] != 0:
                continue

            candidates = get_candidates(board, row, col)
            if best_count is None or len(candidates) < best_count:
                best_count = len(candidates)
                best_pos = (row, col)
                best_candidates = candidates
                if best_count == 0:
                    return best_pos, set()

    return best_pos, best_candidates


def solve_board(board: Board) -> bool:
    position, candidates = find_mrv(board)
    if position is None:
        return True

    row, col = position
    for num in sorted(candidates):
        board[row][col] = num
        if solve_board(board):
            return True
    board[row][col] = 0
    return False


def count_solutions(board: Board, limit: int = 2) -> int:
    position, candidates = find_mrv(board)
    if position is None:
        return 1
    if not candidates:
        return 0

    row, col = position
    total = 0
    for num in sorted(candidates):
        board[row][col] = num
        total += count_solutions(board, limit=limit)
        if total >= limit:
            board[row][col] = 0
            return total
    board[row][col] = 0
    return total


def solved_copy(board: Board) -> Board | None:
    solved = copy_board(board)
    if solve_board(solved):
        return solved
    return None


def is_complete_and_valid(board: Board) -> bool:
    return all(board[row][col] and is_valid(board, row, col, board[row][col]) for row in range(9) for col in range(9))


def analyze_difficulty(board: Board) -> dict[str, float | int | str]:
    empty_cells = [(row, col) for row in range(9) for col in range(9) if board[row][col] == 0]
    if not empty_cells:
        return {"label": "Solved", "score": 0, "empties": 0, "singles": 0, "avg_candidates": 0.0}

    candidate_sizes = [len(get_candidates(board, row, col)) for row, col in empty_cells]
    singles = sum(1 for size in candidate_sizes if size == 1)
    avg_candidates = sum(candidate_sizes) / len(candidate_sizes)
    empties = len(empty_cells)

    score = empties * 1.5 + avg_candidates * 10 - singles * 0.75
    if score < 55:
        label = "Easy"
    elif score < 75:
        label = "Medium"
    elif score < 95:
        label = "Hard"
    else:
        label = "Expert"

    return {
        "label": label,
        "score": round(score, 1),
        "empties": empties,
        "singles": singles,
        "avg_candidates": round(avg_candidates, 2),
    }


def generate_puzzle_with_metadata(difficulty: str = "Easy") -> tuple[Board, Board, dict[str, float | int | str]]:
    board = [[0] * 9 for _ in range(9)]
    numbers = list(range(1, 10))
    shuffle(numbers)
    for col, value in enumerate(numbers):
        board[0][col] = value

    solve_board(board)
    solution = copy_board(board)

    cells = [(row, col) for row in range(9) for col in range(9)]
    shuffle(cells)
    removals_target = DIFFICULTY_REMOVALS.get(difficulty, DIFFICULTY_REMOVALS["Easy"])
    removed = 0

    for row, col in cells:
        if removed >= removals_target:
            break

        backup = board[row][col]
        board[row][col] = 0
        if count_solutions(copy_board(board), limit=2) == 1:
            removed += 1
        else:
            board[row][col] = backup

    return board, solution, analyze_difficulty(board)


def generate_puzzle(difficulty: str = "Easy") -> tuple[Board, Board]:
    board, solution, _metadata = generate_puzzle_with_metadata(difficulty)
    return board, solution
