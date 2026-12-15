import unittest
from scripts.check_resume import scan_ranges

class RangeTest(unittest.TestCase):
    def test_ranges(self):
        for sample in ['20–50单','5%至10%','3.5～5.5万','1,000-2,000次','6—10人','3个月到5个月']:
            self.assertEqual([v for v,_ in scan_ranges('<main><p>'+sample+'</p></main>')],[sample])
    def test_dates(self):
        for sample in ['2018-2020','2020.07 – 2023.02','2021-04 至今','2020年5月至2022年6月']:
            self.assertFalse(list(scan_ranges('<main>'+sample+'</main>')))
    def test_scope(self):
        self.assertEqual([v for v,_ in scan_ranges('<button>4-5</button><main><b>20</b>–30人</main>')],['20–30人'])
