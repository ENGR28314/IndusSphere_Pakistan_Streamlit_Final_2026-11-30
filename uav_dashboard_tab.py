"""
Streamlit UI Tab for IndusSphere UAV & Drone Telemetry Integration.

Provides CSV/JSON flight log ingestion, multi-domain sensor calibration
(SEBAL, IWT, Irrigation, Hydrology, Energy, Telecom), and interactive
spatial mission plotting.
"""

from __future__ import annotations

import json
import pandas as pd
import streamlit as st

from uav_integration_engine import (
    DronePayloadType,
    TargetDomain,
    UAVFlightMetadata,
    UAVIntegrationEngine,
    UAVSensorObservation,
)


def _build_sample_flights() -> list[dict]:
    """Returns representative Pakistan Indus Basin UAV mission records."""
    return [
        {
            "flight_id": "UAV-MUL-101",
            "platform_model": "DJI Matrice 350 RTK",
            "operator_agency": "IndusSphere Agro-Hydro Unit",
            "payload_type": DronePayloadType.RADIOMETRIC_THERMAL.value,
            "domain": TargetDomain.SEBAL_VALIDATION.value,
            "latitude": 30.1575,
            "longitude": 71.5249,
            "altitude_agl_m": 120.0,
            "gsd_cm_per_px": 3.2,
            "basin_zone": "Lower Bari Doab / Multan",
            "metrics": {
                "uav_et_actual_mm_day": 5.6,
                "satellite_et_actual_mm_day": 4.7,
                "radiometric_lst_k": 305.4,
                "ndvi_mean": 0.71,
            },
        },
        {
            "flight_id": "UAV-CHN-204",
            "platform_model": "VTOL Fixed-Wing LiDAR",
            "operator_agency": "PCIW Technical Monitoring",
            "payload_type": DronePayloadType.LIDAR.value,
            "domain": TargetDomain.IWT_COMPLIANCE.value,
            "latitude": 32.6710,
            "longitude": 74.1850,
            "altitude_agl_m": 240.0,
            "gsd_cm_per_px": 4.8,
            "basin_zone": "Marala Headworks / Chenab",
            "metrics": {
                "structure_name": "Marala Barrage Approach",
                "river_name": "Chenab",
                "lidar_pondage_mcm": 28.4,
                "treaty_max_pondage_mcm": 30.0,
                "spillway_gates_open": 4,
            },
        },
        {
            "flight_id": "UAV-QAS-309",
            "platform_model": "Thermal Quadcopter",
            "operator_agency": "AEDB / Solar O&M",
            "payload_type": DronePayloadType.RADIOMETRIC_THERMAL.value,
            "domain": TargetDomain.SOLAR_ENERGY.value,
            "latitude": 29.3833,
            "longitude": 71.8167,
            "altitude_agl_m": 65.0,
            "gsd_cm_per_px": 1.8,
            "basin_zone": "Quaid-e-Azam Solar Park, Bahawalpur",
            "metrics": {
                "plant_name": "QASP 400MW Block",
                "thermal_hotspot_panels": 14,
                "offline_inverter_strings": 2,
                "estimated_mw_loss": 0.42,
            },
        },
        {
            "flight_id": "UAV-TRB-412",
            "platform_model": "Tethered Relay UAV",
            "operator_agency": "WAPDA Telemetry Wing",
            "payload_type": DronePayloadType.RF_TELEMETRY_RELAY.value,
            "domain": TargetDomain.TELECOM_RELAY.value,
            "latitude": 34.0880,
            "longitude": 72.6980,
            "altitude_agl_m": 180.0,
            "gsd_cm_per_px": 10.0,
            "basin_zone": "Tarbela Upstream Gorge",
            "metrics": {
                "scada_station_id": "WAPDA-TRB-UP04",
                "uplink_rssi_dbm": -74.5,
                "packets_relayed": 14820,
                "wapda_hf_radio_bridge": True,
            },
        },
    ]


def _parse_uploaded_records(uploaded_file) -> list[dict]:
    """Parses uploaded JSON or CSV drone mission files into normalized dicts."""
    if uploaded_file.name.endswith(".json"):
        raw = json.load(uploaded_file)
        return raw if isinstance(raw, list) else [raw]

    df = pd.read_csv(uploaded_file)
    records = []
    for _, row in df.iterrows():
        metrics_raw = row.get("metrics", "{}")
        metrics = json.loads(metrics_raw) if isinstance(metrics_raw, str) else {}
        records.append(
            {
                "flight_id": str(row.get("flight_id", "UAV-UPLOAD")),
                "platform_model": str(row.get("platform_model", "Commercial UAV")),
                "operator_agency": str(row.get("operator_agency", "Field Team")),
                "payload_type": str(row.get("payload_type", DronePayloadType.OPTICAL_RGB.value)),
                "domain": str(row.get("domain", TargetDomain.GEO_ESG_SIMULATION.value)),
                "latitude": float(row.get("latitude", 30.3753)),
                "longitude": float(row.get("longitude", 69.3451)),
                "altitude_agl_m": float(row.get("altitude_agl_m", 100.0)),
                "gsd_cm_per_px": float(row.get("gsd_cm_per_px", 5.0)),
                "basin_zone": str(row.get("basin_zone", "Indus Basin")),
                "metrics": metrics,
            }
        )
    return records


def render_uav_integration_tab() -> None:
    """Renders the UAV & Drone Telemetry tab inside IndusSphere's Streamlit app."""
    st.subheader("UAV & Drone Multi-Sector Telemetry Hub")
    st.caption(
        "Ingest radiometric thermal, multispectral, LiDAR, and RF relay missions "
        "into SEBAL, IWT, Irrigation, Hydrology, Energy, and SCADA pipelines."
    )

    col_up, col_opt = st.columns([2, 1])
    with col_up:
        uploaded = st.file_uploader(
            "Upload Drone Telemetry Log (.json or .csv)",
            type=["json", "csv"],
            key="uav_telemetry_uploader",
        )
    with col_opt:
        domain_filter = st.selectbox(
            "Filter Target Engine",
            options=["ALL"] + [d.value for d in TargetDomain],
            key="uav_domain_filter",
        )

    raw_records = _parse_uploaded_records(uploaded) if uploaded else _build_sample_flights()
    engine = UAVIntegrationEngine()

    processed_rows = []
    map_points = []

    for rec in raw_records:
        if domain_filter != "ALL" and rec["domain"] != domain_filter:
            continue

        obs = UAVSensorObservation(
            metadata=UAVFlightMetadata(
                flight_id=rec["flight_id"],
                platform_model=rec["platform_model"],
                operator_agency=rec["operator_agency"],
                payload_type=DronePayloadType(rec["payload_type"]),
                latitude=rec["latitude"],
                longitude=rec["longitude"],
                altitude_agl_m=rec["altitude_agl_m"],
                gsd_cm_per_px=rec["gsd_cm_per_px"],
                basin_zone=rec.get("basin_zone", "Indus Basin"),
            ),
            domain=TargetDomain(rec["domain"]),
            metrics=rec.get("metrics", {}),
        )
        outcome = engine.ingest_observation(obs)

        processed_rows.append(
            {
                "Flight ID": rec["flight_id"],
                "Domain": rec["domain"],
                "Payload": rec["payload_type"],
                "Basin Zone": rec.get("basin_zone", "Indus Basin"),
                "Target Engine": outcome.get("target_module", ""),
                "GSD (cm)": outcome.get("gsd_cm", 0.0),
                "Audit Hash (SHA-256)": outcome.get("audit_hash", "")[:16] + "...",
                "Engine Output": json.dumps(
                    {k: v for k, v in outcome.items() if k not in {"flight_id", "audit_hash", "gsd_cm", "target_module"}}
                ),
            }
        )
        map_points.append(
            {
                "lat": rec["latitude"],
                "lon": rec["longitude"],
                "flight_id": rec["flight_id"],
                "domain": rec["domain"],
                "basin_zone": rec.get("basin_zone", "Indus Basin"),
            }
        )

    m1, m2, m3 = st.columns(3)
    m1.metric("Active UAV Missions", len(processed_rows))
    m2.metric("Mean Ground Resolution", f"{round(sum(r['GSD (cm)'] for r in processed_rows) / max(1, len(processed_rows)), 2)} cm/px")
    m3.metric("Verified Audit Chains", len(processed_rows))

    if map_points:
        st.markdown("#### Mission Geolocation Overlay")
        st.map(pd.DataFrame(map_points), latitude="lat", longitude="lon", size=25)

    st.markdown("#### Processed Domain Adapter Payloads")
    st.dataframe(pd.DataFrame(processed_rows), use_container_width=True, hide_index=True)

    st.download_button(
        label="Export Cryptographically Signed UAV Audit Log (JSON)",
        data=engine.export_summary_json(),
        file_name="indussphere_uav_audit_log.json",
        mime="application/json",
    )


def add_uav_missions_layer(folium_map, uav_records: list[dict]):
    """Adds toggleable UAV flight markers to an existing Folium Pakistan map."""
    import folium

    uav_group = folium.FeatureGroup(name="UAV / Drone Survey Missions", show=True)
    for item in uav_records:
        popup_html = (
            f"<b>{item['flight_id']}</b><br>"
            f"Domain: {item['domain']}<br>"
            f"Payload: {item['payload_type']}<br>"
            f"Zone: {item.get('basin_zone', 'Indus Basin')}"
        )
        folium.CircleMarker(
            location=[item["latitude"], item["longitude"]],
            radius=7,
            color="#0ea5e9",
            fill=True,
            fill_color="#0284c7",
            fill_opacity=0.85,
            popup=folium.Popup(popup_html, max_width=260),
        ).add_to(uav_group)
    uav_group.add_to(folium_map)
    return folium_map
