import unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from verify_data import catalog,read_record
from generate import daf,gem,normalized
class SnapshotTests(unittest.TestCase):
 def test_catalog(self):
  rows=catalog()
  self.assertEqual(len(rows),40)
  self.assertEqual(rows[0]['id'],'Berakhot')
  self.assertEqual(rows[-1]['id'],'Niddah')
  self.assertEqual(sum(r['status']=='available' for r in rows),37)
  self.assertEqual(sum(r.get('nonempty_sides',0) for r in rows),5349)
 def test_all_sources(self):
  for item in catalog():
   if item['status']=='available':
    with self.subTest(book=item['id']):read_record(item)
 def test_shabbat(self):
  r=next(r for r in catalog() if r['id']=='Shabbat')
  self.assertEqual(r['nonempty_sides'],312)
  self.assertEqual(r['missing_indices'],[])
  self.assertEqual(daf(r['first_nonempty_index']),'ב ע״א')
  self.assertEqual(daf(r['last_nonempty_index']),'קנז ע״ב')
 def test_daf_labels(self):
  self.assertEqual(daf(65),'לג ע״ב')
  self.assertEqual(daf(49),'כה ע״ב')
  self.assertEqual(gem(15),'טו')
  self.assertEqual(gem(16),'טז')
 def test_canonical_hebrew(self):
  self.assertEqual(normalized('וּכּ'),normalized('וּכּ'))
  self.assertNotEqual(normalized('וּ'),normalized('ו'))
 def test_expected_blank(self):
  r=next(r for r in catalog() if r['id']=='Nazir')
  self.assertEqual(r['expected_blank_indices'],[65])
  self.assertEqual(r['missing_indices'],[65])
 def test_normalization(self):
  self.assertEqual(normalized('א[ב] (ג)\u200d'), normalized('ג) [ב[ א)'))
if __name__=='__main__':unittest.main()
