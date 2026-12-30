from __future__ import print_function
import datetime
import os
import runpy
import unittest
mod = runpy.run_path(os.path.join(os.path.dirname(__file__), "..", "scripts", "check-dhuhr.py"))
solar = mod["solar_noon_minutes"]
class SolarNoonTests(unittest.TestCase):
    def test_tehran_range(self):
        for month in range(1, 13):
            minutes = solar(datetime.date(2026, month, 15), 51.389, 3.5)
            self.assertTrue(690 <= minutes <= 750)
    def test_longitude(self):
        day = datetime.date(2026, 3, 20)
        self.assertEqual(solar(day, 0, 0) - solar(day, 15, 0), 60)
    def test_offset(self):
        day = datetime.date(2026, 6, 1)
        self.assertEqual(solar(day, 0, 3.5) - solar(day, 0, 0), 210)
    def test_correction(self):
        day = datetime.date(2026, 1, 1)
        self.assertEqual(solar(day, 0, 0, 3) - solar(day, 0, 0), 3)
if __name__ == "__main__":
    unittest.main()
