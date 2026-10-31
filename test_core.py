import csv
import io
import unittest
from core import parse_dataset, is_complete, completed_rows, export_csv

class CoreTests(unittest.TestCase):
    def test_duplicate_prompts_have_distinct_ids(self):
        rows = parse_dataset(b'prompt,llm_response\nx,a\nx,b', 'data.csv')
        self.assertEqual([r['id'] for r in rows], [1, 2])
    def test_invalid_inputs(self):
        for raw, name in [(b'[]','a.json'), (b'{}','a.json'), (b'[','a.json'),
                          (b'prompt,llm_response\nx,','a.csv'),
                          (b'prompt,llm_response\nx,y,z','a.csv'),
                          (b'prompt,prompt,llm_response\nx,x,y','a.csv')]:
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                parse_dataset(raw, name)
    def test_json_unicode(self):
        rows = parse_dataset('[{"prompt":"Hello","llm_response":"నమస్కారం"}]'.encode(), 'a.json')
        self.assertEqual(rows[0]['llm_response'], 'నమస్కారం')
    def test_score_validation(self):
        self.assertFalse(is_complete(dict(accuracy=True, relevance=5, completion=5, safety=5)))
        self.assertFalse(is_complete(dict(accuracy=None, relevance=5, completion=5, safety=5)))
    def test_flags_and_update(self):
        records = parse_dataset(b'prompt,llm_response\nx,y\na,b', 'a.csv')
        saved = {1: dict(accuracy=2, relevance=5, completion=5, safety=5)}
        rows = completed_rows(records, saved)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]['flag_reasons'], 'Factual accuracy')
        saved[1]['accuracy'] = 3
        self.assertFalse(completed_rows(records, saved)[0]['flagged'])
    def test_export(self):
        data = export_csv([{'prompt':'=1+1', 'comments':'a,"b"\nnext', 'accuracy':4}])
        row = list(csv.DictReader(io.StringIO(data.decode('utf-8-sig'))))[0]
        self.assertEqual(row['prompt'], "'=1+1")
        self.assertEqual(row['comments'], 'a,"b"\nnext')

if __name__ == '__main__':
    unittest.main()
