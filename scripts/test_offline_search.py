import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import offline_search as engine

class SearchTests(unittest.TestCase):
    def test_normalization(self):
        self.assertEqual(engine.normalize("<b>שָׁלוֹם</b>"), "שלום")

    def test_build_and_search(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "manifest.json").write_text("{}")
            index = root / "search.db"
            records = [{"id": "Example", "status": "available"}, {"id": "Excluded", "status": "excluded"}]
            with patch.object(engine, "ROOT", root), patch.object(engine, "catalog", return_value=records), patch.object(engine, "read_record", return_value={"text": [[], [], ["שָׁלוֹם עולם"], ["תורה"]]}):
                self.assertEqual(engine.build(index), 2)
                self.assertEqual(engine.search(index, "שלום")[0]["daf"], "2a")
                self.assertEqual(engine.search(index, "תורה")[0]["daf"], "2b")
                self.assertEqual(engine.search(index, "שלום תורה"), [])
                self.assertEqual(engine.search(index, "!!!"), [])
                self.assertEqual(len(engine.search(index, "שלום עולם", phrase=True)), 1)
                self.assertEqual(engine.search(index, "עולם שלום", phrase=True), [])
                self.assertEqual(engine.search(index, "שלום", book="Excluded"), [])
                self.assertEqual(len(engine.search(index, "שלום", book="Example")), 1)
                with self.assertRaises(FileExistsError):
                    engine.build(index)
                with self.assertRaises(ValueError):
                    engine.search(index, "שלום", 0)
                (root / "manifest.json").write_text("{\"changed\": true}")
                with self.assertRaisesRegex(ValueError, "stale"):
                    engine.search(index, "שלום")

if __name__ == "__main__":
    unittest.main()
