import unittest
from sebal_sector_integration import SEBAL_SECTOR_MATRIX, sector_dataframe

class TestSEBALSectorIntegration(unittest.TestCase):
    def test_sector_registry_has_broad_coverage(self):
        df = sector_dataframe()
        self.assertGreaterEqual(len(df), 10)
        self.assertTrue(df["project_section"].is_unique)
        self.assertTrue(all(df["limitations"].str.len() > 20))

if __name__ == "__main__":
    unittest.main()
