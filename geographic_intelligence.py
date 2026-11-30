"""Streamlit Geographic Intelligence Portal backed by the bundled project catalogue.

The catalogue deliberately labels representative point locations and simplified
line traces. It does not claim authoritative administrative or surveyed extents.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd
import plotly.graph_objects as go

PROJECT_ROOT = Path(__file__).resolve().parent
CATALOG_CANDIDATES = (
    PROJECT_ROOT / "data" / "geography_catalog.json",
    PROJECT_ROOT / "geography_catalog.json",
    PROJECT_ROOT / "web" / "public" / "geography_catalog.json",
)
LAYER_LABELS = {
    "administrative_regions": "Province / territory locators",
    "rivers": "Rivers",
    "canals": "Link canals",
    "confluences": "River confluences",
    "dams": "Dams / hydropower sites",
    "barrages": "Barrages / headworks",
    "lakes": "Lakes / reservoirs",
    "deserts": "Deserts",
    "forests": "Forests",
    "parks": "National parks",
    "glaciers": "Glaciers / cryosphere",
    "hydropower_projects": "Hydropower projects",
    "solar_projects": "Solar projects",
}
LAYER_COLORS = {
    "administrative_regions": "#183f49", "rivers": "#2589bd", "canals": "#56a6c9",
    "confluences": "#226aaf", "dams": "#8d5d30", "barrages": "#a66b32",
    "lakes": "#2998b4", "deserts": "#c68b35", "forests": "#34845e",
    "parks": "#6a9a45", "glaciers": "#78b8d2", "hydropower_projects": "#7656a5",
    "solar_projects": "#d5a12e",
}


def load_geography_catalog() -> dict[str, Any]:
    for path in CATALOG_CANDIDATES:
        if path.is_file():
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
                if isinstance(data, dict) and isinstance(data.get("features"), list):
                    return data
            except (OSError, json.JSONDecodeError):
                continue
    return {"metadata": {"feature_count": 0, "limitations": ["Geographic catalogue is missing or unreadable."]}, "features": []}


def build_geography_figure(features: list[dict[str, Any]]) -> go.Figure:
    fig = go.Figure()
    line_features = [f for f in features if f.get("geometry_type") == "line" and f.get("path")]
    for feature in line_features:
        path = feature.get("path", [])
        if len(path) < 2:
            continue
        fig.add_trace(go.Scattergeo(
            lat=[p[0] for p in path], lon=[p[1] for p in path],
            mode="lines", name=f"{LAYER_LABELS.get(feature.get('layer'), feature.get('layer'))}: {feature.get('name', '')}",
            line={"color": LAYER_COLORS.get(feature.get("layer"), "#2589bd"), "width": 2.5 if feature.get("layer") == "rivers" else 1.8, "dash": "dash" if feature.get("layer") == "canals" else "solid"},
            text=[feature.get("description", "")], hovertemplate=f"<b>{feature.get('name','')}</b><br>%{{text}}<extra></extra>",
        ))
    point_features = [f for f in features if f.get("geometry_type") != "line" and isinstance(f.get("lat"), (int, float)) and isinstance(f.get("lon"), (int, float))]
    grouped: dict[str, list[dict[str, Any]]] = {}
    for feature in point_features:
        grouped.setdefault(str(feature.get("layer", "other")), []).append(feature)
    for layer, items in grouped.items():
        fig.add_trace(go.Scattergeo(
            lat=[f["lat"] for f in items], lon=[f["lon"] for f in items],
            text=[f.get("name", "") for f in items],
            customdata=[[f.get("description", ""), f.get("region", ""), f.get("location_quality", "")] for f in items],
            mode="markers+text" if layer == "administrative_regions" else "markers",
            textposition="top center", name=LAYER_LABELS.get(layer, layer),
            marker={"size": 9 if layer == "administrative_regions" else 7, "color": LAYER_COLORS.get(layer, "#267e77"), "line": {"color": "white", "width": 1}},
            hovertemplate="<b>%{text}</b><br>%{customdata[0]}<br>Region: %{customdata[1]}<br>Location type: %{customdata[2]}<extra></extra>",
        ))
    fig.update_layout(
        height=690, margin={"l": 0, "r": 0, "t": 35, "b": 0},
        legend={"orientation": "h", "yanchor": "bottom", "y": -0.12, "x": 0},
        geo={"scope": "asia", "projection_type": "natural earth", "showland": True,
             "landcolor": "#edf3ef", "showocean": True, "oceancolor": "#e5f2f5",
             "showlakes": True, "lakecolor": "#c8e5ef", "showcountries": True,
             "countrycolor": "#b8c8c4", "lonaxis": {"range": [60, 79]}, "lataxis": {"range": [23, 38]}},
    )
    return fig


def render_geographic_intelligence_page() -> None:
    import streamlit as st

    st.title("🗺️ Interactive Pakistan Geographic Intelligence Portal")
    st.caption("A unified, selectable map of the geographic inventories bundled with IndusSphere Pakistan.")
    catalog = load_geography_catalog()
    features = catalog.get("features", [])
    metadata = catalog.get("metadata", {})
    if not features:
        st.error("The geographic catalogue could not be loaded. Ensure data/geography_catalog.json is included in the deployment.")
        return
    available_layers = list(dict.fromkeys(str(f.get("layer", "other")) for f in features))
    layer_options = {LAYER_LABELS.get(layer, layer): layer for layer in available_layers}
    default_labels = [label for label in layer_options if label]
    left, right = st.columns([2, 1])
    with left:
        selected_labels = st.multiselect("Visible map layers", list(layer_options), default=default_labels)
    with right:
        search = st.text_input("Search geographic features", placeholder="e.g. Indus, Tarbela, Manchar")
    selected_layers = {layer_options[label] for label in selected_labels}
    visible = [f for f in features if f.get("layer") in selected_layers]
    if search.strip():
        q = search.strip().casefold()
        visible = [f for f in visible if q in " ".join(str(f.get(k, "")) for k in ("name", "description", "region", "source")).casefold()]
    point_count = sum(f.get("geometry_type") != "line" for f in visible)
    line_count = len(visible) - point_count
    m1, m2, m3 = st.columns(3)
    m1.metric("Catalogue records", len(features))
    m2.metric("Visible point records", point_count)
    m3.metric("Visible line features", line_count)
    st.plotly_chart(build_geography_figure(visible), use_container_width=True, config={"scrollZoom": True, "displaylogo": False, "responsive": True})
    table_rows = [{"Name": f.get("name"), "Layer": LAYER_LABELS.get(f.get("layer"), f.get("layer")),
                   "Region": f.get("region", ""), "Geometry": f.get("geometry_type", "point"),
                   "Latitude": f.get("lat"), "Longitude": f.get("lon"),
                   "Location quality": f.get("location_quality", ""), "Description": f.get("description", ""),
                   "Source": f.get("source", "")} for f in visible]
    with st.expander("Browse mapped features and catalogue attributes", expanded=False):
        st.dataframe(pd.DataFrame(table_rows), use_container_width=True, hide_index=True)
        st.download_button("⬇️ Download visible geographic records (CSV)", pd.DataFrame(table_rows).to_csv(index=False).encode("utf-8-sig"), "indussphere_geographic_features.csv", "text/csv")
        st.download_button("⬇️ Download complete geographic catalogue (JSON)", json.dumps(catalog, ensure_ascii=False, indent=2).encode("utf-8"), "indussphere_geography_catalog.json", "application/json")
    limitations = metadata.get("limitations", [])
    st.warning("Geographic accuracy note: this is a reference visualization, not a survey-grade GIS. Province/territory markers are locators, not boundary polygons; river/canal traces and asset locations are representative rather than surveyed extents. No SEBAL ET raster is fabricated.")
    if limitations:
        with st.expander("Catalogue limitations and source notes"):
            for note in limitations:
                st.markdown(f"- {note}")
