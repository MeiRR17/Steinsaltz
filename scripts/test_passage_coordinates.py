import unittest
from passage_coordinates import bavli_rows, yerushalmi_rows

class CoordinatesTests(unittest.TestCase):
    def test_bavli_legacy_shape(self):
        self.assertEqual(list(bavli_rows("test", [[], [], ["", "בדיקה"]])), [{"book":"test","daf":"2a","line":2,"body":"בדיקה"}])
    def test_yerushalmi_shape(self):
        doc = {"sectionNames":["Chapter","Halakhah","Line"],"language":"he","text":[[],[[],["בדיקה"]]]}
        self.assertEqual(list(yerushalmi_rows("test",doc)), [{"book":"test","chapter":2,"halakhah":2,"line":1,"body":"בדיקה"}])

if __name__ == "__main__":
    unittest.main()
