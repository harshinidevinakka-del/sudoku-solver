import tempfile
import unittest
from pathlib import Path

from sudoku_solver import DEFAULT_STATS, copy_notes, load_stats, normalize_stats, save_stats


class AppHelperTests(unittest.TestCase):
    def test_copy_notes_creates_deep_copy(self) -> None:
        notes = [[{1, 2}] + [set() for _ in range(8)]] + [[set() for _ in range(9)] for _ in range(8)]
        cloned = copy_notes(notes)
        cloned[0][0].add(3)
        self.assertEqual(notes[0][0], {1, 2})
        self.assertEqual(cloned[0][0], {1, 2, 3})

    def test_normalize_stats_fills_missing_fields(self) -> None:
        stats = normalize_stats({"streak": 5})
        self.assertEqual(stats["streak"], 5)
        self.assertEqual(stats["best_times"], {})
        self.assertEqual(stats["total_solved"], 0)
        self.assertEqual(stats["total_auto"], 0)

    def test_save_and_load_stats_round_trip(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "stats.json"
            stats = {"streak": 2, "best_times": {"Easy": 42}, "total_solved": 3, "total_auto": 1}
            error = save_stats(stats, str(path))
            loaded, warning = load_stats(str(path))
        self.assertIsNone(error)
        self.assertIsNone(warning)
        self.assertEqual(loaded, stats)

    def test_load_stats_recovers_from_invalid_json(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "stats.json"
            path.write_text("{bad json", encoding="utf-8")
            loaded, warning = load_stats(str(path))
        self.assertEqual(loaded, DEFAULT_STATS)
        self.assertIsNotNone(warning)


if __name__ == "__main__":
    unittest.main()
