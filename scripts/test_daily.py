import tempfile
import unittest
from datetime import date
from pathlib import Path

from analytics import load, render
from daily import compare


class ReportTests(unittest.TestCase):
    def test_dates_and_rates(self):
        with tempfile.TemporaryDirectory() as folder:
            for name, start, end, count in [('later', '03', '04', 10), ('early', '01', '01', 10)]:
                (Path(folder)/f'{name}.csv').write_text(
                    f'# Property: Example\n# Start date: 202601{start}\n# End date: 202601{end}\n'
                    f'Landing page,Sessions,Key events\n/,{count},0\n/a,2,1\n/a,4,1\n')
            today = date(2026, 1, 8)
            data, warnings = load(Path(folder), 'Example', today)
            self.assertFalse(warnings)
            self.assertEqual(len(data), 2)
            self.assertNotIn('/a', data[0]['values'])
            output = render(data, {'paths': ['/']}, today)
            self.assertIn('| / | Sessions | 10 | 10 | -50.0% |', output)
            self.assertFalse(load(Path(folder), 'Other', today)[0])
            self.assertIn('Duplicate pages windows', ' '.join(render(data+data, {'paths': ['/']}, today)))

    def test_drift(self):
        rows = {'/': {'flags': [], 'canonical': ['/']}}
        self.assertFalse(compare(rows, rows))
        self.assertIn('canonical', compare(rows, {'/': {'flags': []}})[0])


if __name__ == '__main__':
    unittest.main()
