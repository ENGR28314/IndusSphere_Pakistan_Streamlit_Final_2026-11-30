# IndusSphere UAV & Drone Telemetry Integration Guide (GitHub & Streamlit Cloud)

## Overview
Because the sandbox environment only exposes file metadata for uploaded ZIP archives rather than raw file bytes, this package provides the complete, drop-in **UAV & Drone Integration Add-On** ready to merge directly into your `IndusSphere` repository before pushing to GitHub and deploying on Streamlit Community Cloud.

## Package Structure
```text
├── src/indussphere/engines/uav_integration_engine.py   # Core 10-domain UAV telemetry & sensor engine
├── uav_integration_engine.py                            # Root-level compatibility shim
├── uav_dashboard_tab.py                                 # Streamlit UI tab + Folium map layer helper
├── data/uav_telemetry_template.csv                      # Ready-to-upload CSV flight log template
├── tests/test_uav_integration_engine.py                 # Pytest suite for GitHub Actions CI
└── UAV_GITHUB_STREAMLIT_INTEGRATION.md                  # This setup guide
```

## Step-by-Step Merge into Your Repository

### 1. Copy Files into Your Local IndusSphere Folder
Unzip this archive into the root of your existing `IndusSphere` repository so the paths merge cleanly:
- `src/indussphere/engines/uav_integration_engine.py`
- `uav_integration_engine.py`
- `uav_dashboard_tab.py`
- `data/uav_telemetry_template.csv`
- `tests/test_uav_integration_engine.py`

### 2. Wire the Tab into `app.py`
Open `app.py`, import `render_uav_integration_tab`, and mount it inside your main Streamlit tab layout:

```python
from uav_dashboard_tab import render_uav_integration_tab

# Add "UAV & Drone Telemetry" to your existing st.tabs(...) list:
with tab_uav:
    render_uav_integration_tab()
```

### 3. Optional: Add the Map Overlay in `interactive_pakistan_map.py`
Import `add_uav_missions_layer` from `uav_dashboard_tab` to render drone survey markers on your Folium map:

```python
from uav_dashboard_tab import add_uav_missions_layer, _build_sample_flights

folium_map = add_uav_missions_layer(folium_map, _build_sample_flights())
```

### 4. Push to GitHub & Deploy on Streamlit Cloud
No extra packages are required beyond your existing `requirements.txt` (`streamlit`, `pandas`, `folium`). Run `pytest` locally to verify `tests/test_uav_integration_engine.py`, commit all files, push to your `main` branch on GitHub, and Streamlit Community Cloud will automatically redeploy.
