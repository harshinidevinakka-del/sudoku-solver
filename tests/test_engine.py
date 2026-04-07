import unittest

from engine import BUILTIN_PUZZLES, analyze_difficulty, copy_board, count_solutions, generate_puzzle, generate_puzzle_with_metadata, is_complete_and_valid, is_valid, solve_board, solved_copy


class EngineTests(unittest.TestCase):
    def test_solver_solves_builtin_puzzle(self) -> None:
        board = copy_board(BUILTIN_PUZZLES["Medium"])
        solved = solve_board(board)
        self.assertTrue(solved)
        self.assertTrue(is_complete_and_valid(board))

    def test_solved_copy_does_not_mutate_input(self) -> None:
        board = copy_board(BUILTIN_PUZZLES["Easy"])
        original = copy_board(board)
        solved = solved_copy(board)
        self.assertEqual(board, original)
        self.assertIsNotNone(solved)
        self.assertTrue(is_complete_and_valid(solved))

    def test_invalid_move_is_detected(self) -> None:
        board = copy_board(BUILTIN_PUZZLES["Easy"])
        board[0][2] = 5
        self.assertFalse(is_valid(board, 0, 2, 5))

    def test_generator_returns_unique_solvable_puzzle(self) -> None:
        puzzle, solution = generate_puzzle("Easy")
        self.assertTrue(is_complete_and_valid(solution))
        self.assertEqual(count_solutions(copy_board(puzzle), limit=2), 1)
        solved = solved_copy(puzzle)
        self.assertEqual(solved, solution)

    def test_analyze_difficulty_returns_expected_shape(self) -> None:
        analysis = analyze_difficulty(BUILTIN_PUZZLES["Hard"])
        self.assertIn(analysis["label"], {"Easy", "Medium", "Hard", "Expert"})
        self.assertGreater(analysis["empties"], 0)
        self.assertGreaterEqual(analysis["avg_candidates"], 0.0)

    def test_generator_metadata_matches_generated_board(self) -> None:
        puzzle, solution, analysis = generate_puzzle_with_metadata("Medium")
        self.assertTrue(is_complete_and_valid(solution))
        self.assertEqual(analysis["empties"], sum(1 for row in puzzle for value in row if value == 0))


if __name__ == "__main__":
    unittest.main()
