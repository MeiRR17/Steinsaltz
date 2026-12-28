import unittest
from yerushalmi_schema import Passage, iter_passages

def fixture(text):
    return {"sectionNames": ["Chapter", "Halakhah", "Line"], "language": "he", "text": text}

class SchemaTests(unittest.TestCase):
    def test_coordinates_and_gaps(self):
        self.assertEqual(list(iter_passages(fixture([[["", "בדיקה"], []], [[" ", "דוגמה"]]]))), [Passage(1,1,2,"בדיקה"), Passage(2,1,2,"דוגמה")])
    def test_empty(self):
        self.assertEqual(list(iter_passages(fixture([]))), [])
    def test_invalid_nesting(self):
        for value in [None, "text", [None], [[None]], [[[1]]]]:
            with self.subTest(value=value), self.assertRaises(ValueError):
                list(iter_passages(fixture(value)))
    def test_wrong_schema(self):
        doc = fixture([])
        doc["sectionNames"] = ["Daf", "Line"]
        with self.assertRaises(ValueError):
            list(iter_passages(doc))
    def test_wrong_language(self):
        doc = fixture([])
        doc["language"] = "en"
        with self.assertRaises(ValueError):
            list(iter_passages(doc))

if __name__ == "__main__":
    unittest.main()
