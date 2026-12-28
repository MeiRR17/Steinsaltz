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

    def test_mixed_coordinates_and_legacy_index(self):
        import sqlite3
        import hashlib
        from passage_coordinates import yerushalmi_rows
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "manifest.json").write_text("{}")
            index = root / "search.db"
            doc = {"sectionNames":["Chapter","Halakhah","Line"],"language":"he","text":[[["תורה"]]]}
            with patch.object(engine, "ROOT", root), patch.object(engine, "catalog", return_value=[]):
                self.assertEqual(engine.build(index), 0)
                with sqlite3.connect(index) as db:
                    self.assertEqual(engine.insert_passages(db, yerushalmi_rows("Synthetic", doc)), 1)
                    engine.insert_passages(db, engine.bavli_rows("Bavli", [["תורה"]]))
                self.assertEqual(engine.search(index, "תורה", book="Synthetic"), [{"book":"Synthetic","chapter":1,"halakhah":1,"line":1,"body":"תורה"}])
                self.assertEqual(engine.search(index, "תורה", book="Bavli"), [{"book":"Bavli","daf":"1a","line":1,"body":"תורה"}])
                legacy = root / "legacy.db"
                with sqlite3.connect(legacy) as db:
                    db.execute("CREATE VIRTUAL TABLE passages USING fts5(book UNINDEXED, daf UNINDEXED, line UNINDEXED, body UNINDEXED, normalized)")
                    db.execute("CREATE TABLE metadata (manifest_sha256 TEXT NOT NULL)")
                    db.execute("INSERT INTO metadata VALUES (?)", (hashlib.sha256(b"{}").hexdigest(),))
                    db.execute("INSERT INTO passages VALUES (?,?,?,?,?)", ("Bavli","2a",1,"תורה","תורה"))
                self.assertEqual(engine.search(legacy, "תורה"), [{"book":"Bavli","daf":"2a","line":1,"body":"תורה"}])

if __name__ == "__main__":
    unittest.main()
