"""FP-06 smoke test for frozen raw input (not a full data/UX test)."""
import unittest
from src.snapshot import verify_snapshot, EXPECTED_ROWS, EXPECTED_COLUMNS, RAW_SHA256


class SnapshotTest(unittest.TestCase):
    def test_raw_snapshot(self):
        result = verify_snapshot()
        self.assertEqual(result["rows"], EXPECTED_ROWS)
        self.assertEqual(result["columns"], len(EXPECTED_COLUMNS))
        self.assertEqual(result["raw_sha256"], RAW_SHA256)


if __name__ == "__main__":
    unittest.main()
