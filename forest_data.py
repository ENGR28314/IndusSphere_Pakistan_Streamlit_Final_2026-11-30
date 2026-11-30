"""Load the forest_types.csv catalog robustly on Streamlit Cloud and local installs."""
from pathlib import Path
import pandas as pd

_BASE_DIR = Path(__file__).resolve().parent
_CANDIDATES = (
    _BASE_DIR / "data" / "forest_types.csv",
    _BASE_DIR / "forest_types.csv",
)
_DATA = next((path for path in _CANDIDATES if path.is_file()), None)

if _DATA is None:
    searched = ", ".join(str(path) for path in _CANDIDATES)
    raise FileNotFoundError(
        "Required catalog 'forest_types.csv' was not found. "
        f"Searched: {searched}. Include the catalog in the project root "
        "or in the data/ directory when uploading to GitHub."
    )

FOREST_TYPES = pd.read_csv(_DATA).fillna("")
