from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def test_externalized_catalogs_are_nonempty_and_have_headers():
    for name in ("deserts.csv", "forest_types.csv", "parks_catalog.csv", "china_hydropower_catalog.csv"):
        frame = pd.read_csv(ROOT / "data" / name)
        assert not frame.empty, name
        assert len(frame.columns) >= 2, name
