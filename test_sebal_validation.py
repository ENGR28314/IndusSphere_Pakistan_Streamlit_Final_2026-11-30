import unittest
import numpy as np
from sebal_validation import calculate_validation_metrics, convert_et_to_mm_day

class TestSEBALValidation(unittest.TestCase):
    def test_metrics_exact_match(self):
        m = calculate_validation_metrics([2, 4, 6], [2, 4, 6])
        self.assertEqual(m["n"], 3)
        self.assertAlmostEqual(m["RMSE_mm_day"], 0.0)
        self.assertAlmostEqual(m["MAE_mm_day"], 0.0)
        self.assertAlmostEqual(m["MBE_mm_day"], 0.0)
        self.assertAlmostEqual(m["R2"], 1.0)
        self.assertAlmostEqual(m["NSE"], 1.0)
        self.assertAlmostEqual(m["regression_slope"], 1.0)

    def test_nan_pairs_are_excluded(self):
        m = calculate_validation_metrics([2, np.nan, 6], [3, 9, 5])
        self.assertEqual(m["n"], 2)
        self.assertAlmostEqual(m["MBE_mm_day"], 0.0)

    def test_requires_two_pairs(self):
        with self.assertRaises(ValueError):
            calculate_validation_metrics([2], [2])

    def test_length_mismatch(self):
        with self.assertRaises(ValueError):
            calculate_validation_metrics([1, 2], [1])

    def test_unit_conversions(self):
        self.assertAlmostEqual(convert_et_to_mm_day([0.005], "m/day")[0], 5.0)
        self.assertAlmostEqual(convert_et_to_mm_day([1.0], "kg/m²/s (24-hour mean flux)")[0], 86400.0)
        self.assertAlmostEqual(convert_et_to_mm_day([1.0], "MJ/m²/day latent heat energy")[0], 1/2.45)
        self.assertAlmostEqual(convert_et_to_mm_day([100.0], "W/m² latent heat flux (daily mean)")[0], 100*86400/(2.45*1_000_000))

    def test_unsupported_unit_rejected(self):
        with self.assertRaises(ValueError):
            convert_et_to_mm_day([5], "degrees C")

if __name__ == "__main__":
    unittest.main()
