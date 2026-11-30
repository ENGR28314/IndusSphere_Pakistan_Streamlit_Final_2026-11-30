"""Load the china_hydropower_catalog.csv catalog robustly on Streamlit Cloud and local installs."""
from pathlib import Path
import pandas as pd

_BASE_DIR = Path(__file__).resolve().parent
_CANDIDATES = (
    _BASE_DIR / "data" / "china_hydropower_catalog.csv",
    _BASE_DIR / "china_hydropower_catalog.csv",
)
_DATA = next((path for path in _CANDIDATES if path.is_file()), None)

if _DATA is None:
    searched = ", ".join(str(path) for path in _CANDIDATES)
    raise FileNotFoundError(
        "Required catalog 'china_hydropower_catalog.csv' was not found. "
        f"Searched: {searched}. Include the catalog in the project root "
        "or in the data/ directory when uploading to GitHub."
    )

CHINA_HYDRO = pd.read_csv(_DATA).fillna("")
