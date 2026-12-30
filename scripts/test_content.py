import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from bs4 import BeautifulSoup
from content_audit import inspect_page, load_volume, report


class ContentTests(unittest.TestCase):
    def test_not_a_card(self):
        doc = BeautifulSoup('<main><h1>Product</h1><p>Compare pricing and plans</p>'
                            '<article>One</article><article>Two</article></main>', 'html.parser')
        result = inspect_page(doc, 'https://example.org/', {'concepts':['fees|pricing']}, 2026)
        self.assertIn('pricing', result['intro'])
        self.assertFalse(any('gaps' in s for s in result['notes']))

    def test_volume_is_separate(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            (root/'keywords').mkdir()
            path = root/'keywords/volume.csv'
            header = 'keyword,monthly_searches,provider,market,language,period,as_of\n'
            line = 'Test,0,Fixture,US,en,12 months,2026-01-01\n'
            path.write_text(header+line)
            results = report(root, root, {}, {}, [['test',1,200],['other',0,10]])
            self.assertEqual(results['keywords'][0]['volume']['monthly_searches'],0)
            self.assertIsNone(results['keywords'][1]['volume'])
            path.write_text(header+line+line)
            with self.assertRaises(ValueError):
                load_volume(path)


if __name__ == '__main__':
    unittest.main()
