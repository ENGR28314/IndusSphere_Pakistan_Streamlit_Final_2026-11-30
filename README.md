# IndusSphere Pakistan — Streamlit Project

This package contains the complete Python/Streamlit analytical workspace and the integrated **🌐 Geographic Intelligence Portal**.

## Run locally

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Streamlit opens at `http://localhost:8501`. The new Geographic Intelligence Portal is available in the left navigation. It provides 13 selectable catalogue layers, search, a Plotly map, feature details and CSV/JSON exports.

## GitHub / Streamlit Community Cloud

1. Extract this ZIP.
2. Upload the **contents** of the extracted folder into the root of your GitHub repository (not the ZIP file itself).
3. Preserve `app.py`, `data/`, `assets/`, `src/`, `.streamlit/`, requirements and all Python modules.
4. In Streamlit Community Cloud, select the repository and set the main file path to `app.py`.
5. Add any required API keys under **App settings → Secrets**. Never commit real keys to GitHub.

## Geographic data limitations

The catalogue is a reference visualization, not a survey-grade GIS. Province/territory entries are locator points, not boundary polygons; river/canal paths are simplified display traces; and asset locations do not represent surveyed extents. No SEBAL ET raster is fabricated. Add authoritative, licensed GIS data and actual GEE exports or user-uploaded geospatial rasters before professional use.

## Included capabilities

The existing IndusSphere modules, calculations, datasets, assets, SEBAL workflows, field-validation tools, IWT references, agentic assessment tools and source documents are retained. The new geography module is additive and does not replace the existing water map or other sections.
