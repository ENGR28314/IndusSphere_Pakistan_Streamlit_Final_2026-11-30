"""SEBAL field-data quality control, paired validation and visualization.

Validation metrics are only computed from paired independent field ET and SEBAL
ET values. Meteorological/soil/surface observations are supporting evidence, not
ET ground truth by themselves.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

PRIMARY_METHODS = [
    "Eddy covariance ET", "Lysimeter ET", "Field water balance ET",
    "Other independent field ET reference",
]
SUPPORTING_MEASUREMENTS = [
    "Air temperature", "Relative humidity", "Wind speed", "Solar radiation",
    "Soil moisture", "Surface temperature", "Other supporting observation",
]
ET_UNIT_FACTORS = {
    "mm/day": 1.0, "mm d-1": 1.0, "mm/day (daily total)": 1.0,
    "m/day": 1000.0, "kg/m²/s (24-hour mean flux)": 86400.0,
}
LATENT_HEAT_VAPORIZATION_MJ_KG = 2.45


def convert_et_to_mm_day(values, unit: str):
    """Convert supported ET-equivalent units to mm/day.

    W/m² and MJ/m²/day are accepted only when explicitly identified as latent
    heat flux/energy and converted using lambda=2.45 MJ/kg. This is not valid
    for arbitrary net radiation or total solar radiation columns.
    """
    arr = pd.to_numeric(pd.Series(values), errors="coerce").to_numpy(dtype=float)
    if unit in ET_UNIT_FACTORS:
        return arr * ET_UNIT_FACTORS[unit]
    if unit == "W/m² latent heat flux (daily mean)":
        return arr * 86400.0 / (LATENT_HEAT_VAPORIZATION_MJ_KG * 1_000_000.0)
    if unit == "MJ/m²/day latent heat energy":
        return arr / LATENT_HEAT_VAPORIZATION_MJ_KG
    raise ValueError(f"Unsupported ET unit: {unit}")


def calculate_validation_metrics(observed, estimated) -> dict:
    """Calculate ET metrics from paired finite observations in mm/day."""
    obs = pd.to_numeric(pd.Series(observed), errors="coerce").to_numpy(dtype=float)
    est = pd.to_numeric(pd.Series(estimated), errors="coerce").to_numpy(dtype=float)
    if obs.shape != est.shape:
        raise ValueError("Observed and estimated ET arrays must have the same length.")
    mask = np.isfinite(obs) & np.isfinite(est)
    obs, est = obs[mask], est[mask]
    n = int(obs.size)
    if n < 2:
        raise ValueError("At least two paired valid observations are required.")
    error = est - obs
    bias, mae = float(np.mean(error)), float(np.mean(np.abs(error)))
    rmse = float(np.sqrt(np.mean(error ** 2)))
    obs_mean = float(np.mean(obs))
    rrmse = float(rmse / abs(obs_mean) * 100.0) if abs(obs_mean) > 1e-12 else float("nan")
    nonzero = np.abs(obs) > 1e-12
    mape = float(np.mean(np.abs(error[nonzero] / obs[nonzero])) * 100.0) if nonzero.any() else float("nan")
    denom = float(np.sum((obs - obs_mean) ** 2))
    nse = float(1.0 - np.sum(error ** 2) / denom) if denom > 1e-12 else float("nan")
    if np.std(obs) > 1e-12 and np.std(est) > 1e-12:
        r2 = float(np.corrcoef(obs, est)[0, 1] ** 2)
    else:
        r2 = float("nan")
    if np.std(obs) > 1e-12:
        slope, intercept = (float(v) for v in np.polyfit(obs, est, 1))
    else:
        slope, intercept = float("nan"), float("nan")
    return {
        "n": n, "MBE_mm_day": bias, "MAE_mm_day": mae,
        "RMSE_mm_day": rmse, "rRMSE_percent": rrmse,
        "MAPE_percent_nonzero_observed": mape, "R2": r2, "NSE": nse,
        "regression_slope": slope, "regression_intercept": intercept,
    }


def _metric_frame(observed, estimated):
    return pd.DataFrame({"Observed ET (mm/day)": observed, "SEBAL ET (mm/day)": estimated}).dropna()


def render_sebal_validation_panel(st, read_uploaded_table) -> None:
    """Render a transparent upload, matching, QC, validation and chart workflow."""
    st.info(
        "Status: NOT FIELD-VALIDATED until suitable independent field ET observations "
        "are uploaded, matched and assessed. Weather, soil-moisture and surface-temperature "
        "measurements support interpretation but are not automatically ET reference data."
    )
    st.markdown("**Primary validation references:** Eddy covariance ET, lysimeter ET, or a documented independent field water-balance ET estimate.  \n"
                "**Supporting observations:** air temperature, relative humidity, wind speed, solar radiation, soil moisture and surface temperature.")
    template = pd.DataFrame(columns=[
        "site_id", "date", "latitude", "longitude", "observed_et", "observed_et_unit",
        "sebal_et", "sebal_et_unit", "measurement_method", "quality_flag",
        "dataset_role", "measurement_uncertainty_mm_day",
    ])
    st.download_button(
        "⬇️ Download field-validation CSV template", template.to_csv(index=False).encode("utf-8"),
        "sebal_field_validation_template.csv", "text/csv", key="sebal_field_validation_template_download_v2",
    )
    upload = st.file_uploader(
        "Upload paired field observations and SEBAL estimates (CSV/XLSX/XLS)",
        type=["csv", "xlsx", "xls"], key="sebal_field_validation_upload_v2",
    )
    if upload is None:
        st.caption("No field dataset uploaded. Validation metrics and validation charts remain unavailable.")
        return
    try:
        df = read_uploaded_table(upload)
        if df.empty:
            st.warning("The uploaded table is empty.")
            return
        st.write("**Uploaded data preview**")
        st.dataframe(df.head(30), use_container_width=True, hide_index=True)
        numeric = [c for c in df.columns if pd.to_numeric(df[c], errors="coerce").notna().any()]
        if len(numeric) < 2:
            st.warning("At least two numeric columns are needed for observed ET and SEBAL ET.")
            return
        st.subheader("1. Identify primary ET reference and SEBAL estimate")
        st.markdown("**Primary reference type** identifies the source of observed ET. Supporting measurements are retained as contextual evidence and are not used as ET truth unless they are converted through a separately justified method.")
        a, b = st.columns(2)
        obs_col = a.selectbox("Observed field ET column", numeric, key="sebal_val_obs_col_v2")
        est_opts = [c for c in numeric if c != obs_col]
        est_col = b.selectbox("SEBAL estimated ET column", est_opts, key="sebal_val_est_col_v2")
        c, d = st.columns(2)
        method = c.selectbox("Field reference method", PRIMARY_METHODS + ["Other / not specified"], key="sebal_val_method_v2")
        obs_unit = c.selectbox("Observed ET unit", list(ET_UNIT_FACTORS) + ["W/m² latent heat flux (daily mean)", "MJ/m²/day latent heat energy"], key="sebal_obs_unit_v2")
        est_unit = d.selectbox("SEBAL ET unit", ["mm/day", "mm d-1", "mm/day (daily total)", "m/day"], key="sebal_est_unit_v2")
        st.markdown("**Supporting field observations (optional)**")
        support_numeric = [x for x in numeric if x not in {obs_col, est_col}]
        supporting_cols = st.multiselect(
            "Select supporting columns (temperature, humidity, wind, radiation, soil moisture, surface temperature, etc.)",
            support_numeric, key="sebal_val_supporting_cols_v2",
        )
        if supporting_cols:
            st.caption("Supporting columns are summarized separately; they are not included in ET validation metrics.")
            support_summary = df[supporting_cols].apply(pd.to_numeric, errors="coerce").describe().T
            st.dataframe(support_summary, use_container_width=True)
        date_cols = [x for x in df.columns if any(k in str(x).lower() for k in ["date", "time", "timestamp"])]
        id_cols = [x for x in df.columns if any(k in str(x).lower() for k in ["site", "station", "location", "pixel_id"])]
        lat_cols = [x for x in df.columns if str(x).lower() in {"lat", "latitude"}]
        lon_cols = [x for x in df.columns if str(x).lower() in {"lon", "long", "longitude", "lng"}]
        st.subheader("2. Match and quality-control records")
        date_col = st.selectbox("Field observation date/time column (optional)", ["(not supplied)"] + date_cols, key="sebal_val_date_v2")
        sebal_date_cols = [x for x in date_cols if x != date_col and any(k in str(x).lower() for k in ["sebal", "satellite", "image", "acquisition"])]
        sebal_date_col = st.selectbox("Separate SEBAL image/acquisition date column (optional)", ["(same row/date)"] + sebal_date_cols, key="sebal_val_sebal_date_v2")
        site_col = st.selectbox("Site/station identifier (optional)", ["(not supplied)"] + id_cols, key="sebal_val_site_v2")
        quality_cols = [x for x in df.columns if "quality" in str(x).lower() or "flag" in str(x).lower()]
        quality_col = st.selectbox("Quality flag column (optional)", ["(not supplied)"] + quality_cols, key="sebal_val_quality_v2")
        role_cols = [x for x in df.columns if "role" in str(x).lower() or "split" in str(x).lower() or "dataset" in str(x).lower()]
        role_col = st.selectbox("Calibration/validation role column (optional)", ["(not supplied)"] + role_cols, key="sebal_val_role_v2")
        allowed_quality = None
        if quality_col != "(not supplied)":
            values = [str(v) for v in df[quality_col].dropna().unique().tolist()]
            allowed_quality = st.multiselect("Accepted quality-flag values", values, default=values, key="sebal_val_quality_values_v2")
        working = df.copy()
        if quality_col != "(not supplied)":
            working = working[working[quality_col].astype(str).isin(allowed_quality)]
        if role_col != "(not supplied)":
            roles = [str(v) for v in working[role_col].dropna().unique().tolist()]
            validation_roles = st.multiselect("Include independent validation records only", roles, default=[r for r in roles if "valid" in r.lower() or "test" in r.lower()], key="sebal_val_roles_v2")
            if not validation_roles:
                st.warning("Select the independent validation split. Do not combine calibration/training observations with validation observations.")
                return
            working = working[working[role_col].astype(str).isin(validation_roles)]
        if date_col != "(not supplied)":
            parsed_dates = pd.to_datetime(working[date_col], errors="coerce", utc=True)
            bad_dates = int(parsed_dates.isna().sum())
            working = working.assign(_validation_date=parsed_dates).dropna(subset=["_validation_date"])
            st.caption(f"Parsed field dates: {len(working)} valid; {bad_dates} missing/unreadable date records excluded.")
            if sebal_date_col != "(same row/date)":
                sebal_dates = pd.to_datetime(working[sebal_date_col], errors="coerce", utc=True)
                same_day = sebal_dates.notna() & (sebal_dates.dt.date == working["_validation_date"].dt.date)
                working = working.loc[same_day].copy()
                st.caption(f"Rows retained after exact calendar-date matching of field and SEBAL acquisitions: {len(working)}.")
            else:
                st.caption("SEBAL and field dates are assumed to be paired in each row. Confirm that acquisition dates and temporal aggregation periods are comparable.")
        if site_col != "(not supplied)":
            working = working[working[site_col].notna() & working[site_col].astype(str).str.strip().ne("")]
        try:
            obs = convert_et_to_mm_day(working[obs_col], obs_unit)
            est = convert_et_to_mm_day(working[est_col], est_unit)
        except Exception as exc:
            st.error(str(exc)); return
        working = working.assign(_observed_et=obs, _sebal_et=est)
        paired = working[np.isfinite(working["_observed_et"]) & np.isfinite(working["_sebal_et"])].copy()
        if paired.empty:
            st.warning("No complete paired finite ET records remain after quality filtering.")
            return
        st.caption(f"Records after quality/date/site filtering: {len(paired)}. Date/site fields are metadata checks; rows must represent the same site, date and comparable time period in both ET columns.")
        uncertainty_cols = [x for x in df.columns if "uncertainty" in str(x).lower()]
        if uncertainty_cols:
            ucol = st.selectbox("Measurement uncertainty column (optional, mm/day)", uncertainty_cols, key="sebal_val_uncertainty_v2")
            u = pd.to_numeric(paired[ucol], errors="coerce").dropna()
            if not u.empty:
                st.metric("Mean reported field measurement uncertainty", f"{u.mean():.3f} mm/day")
        st.subheader("3. Independent validation")
        if method == "Other / not specified":
            st.warning("Select a documented independent ET reference method before calculating validation metrics. Weather-station variables alone are supporting observations, not observed ET.")
            return
        st.warning("Confirm that the selected observed ET is an independent primary field reference and that calibration data are excluded.")
        confirmed = st.checkbox(
            "I confirm these are independent field ET measurements paired to SEBAL estimates at matching sites/dates and compatible periods; they are not synthetic, reanalysis-only or calibration data.",
            key="sebal_val_independent_confirm_v2",
        )
        if not confirmed:
            st.warning("No validation metrics will be calculated until independence and pairing are confirmed.")
            return
        if len(paired) < 2:
            st.warning("At least two paired records are required to calculate the requested metrics.")
            return
        try:
            metrics = calculate_validation_metrics(paired["_observed_et"], paired["_sebal_et"])
        except Exception as exc:
            st.error(f"Validation metrics could not be calculated: {exc}"); return
        st.success(f"Metrics calculated from {metrics['n']} paired records using {method}. These results describe only this uploaded sample.")
        st.caption("MAPE excludes zero observed ET values. R², NSE and regression coefficients may be undefined for constant observations.")
        m = st.columns(4)
        m[0].metric("MBE", f"{metrics['MBE_mm_day']:.3f} mm/day")
        m[1].metric("MAE", f"{metrics['MAE_mm_day']:.3f} mm/day")
        m[2].metric("RMSE", f"{metrics['RMSE_mm_day']:.3f} mm/day")
        m[3].metric("rRMSE", f"{metrics['rRMSE_percent']:.2f}%" if np.isfinite(metrics['rRMSE_percent']) else "N/A")
        m2 = st.columns(4)
        m2[0].metric("MAPE", f"{metrics['MAPE_percent_nonzero_observed']:.2f}%" if np.isfinite(metrics['MAPE_percent_nonzero_observed']) else "N/A")
        m2[1].metric("R²", f"{metrics['R2']:.3f}" if np.isfinite(metrics['R2']) else "N/A")
        m2[2].metric("NSE", f"{metrics['NSE']:.3f}" if np.isfinite(metrics['NSE']) else "N/A")
        m2[3].metric("Sample size", str(metrics["n"]))
        st.write("**Regression:** estimated ET = slope × observed ET + intercept")
        st.dataframe(pd.DataFrame([metrics]), use_container_width=True, hide_index=True)
        paired["Residual (SEBAL − observed), mm/day"] = paired["_sebal_et"] - paired["_observed_et"]
        st.subheader("4. Interactive validation visualizations")
        fig = px.scatter(paired, x="_observed_et", y="_sebal_et", hover_data=[c for c in [site_col, date_col] if c != "(not supplied)"], title="Observed vs estimated ET")
        low = float(min(paired["_observed_et"].min(), paired["_sebal_et"].min()))
        high = float(max(paired["_observed_et"].max(), paired["_sebal_et"].max()))
        fig.add_trace(go.Scatter(x=[low, high], y=[low, high], mode="lines", name="1:1 reference"))
        fig.update_layout(xaxis_title="Observed field ET (mm/day)", yaxis_title="SEBAL estimated ET (mm/day)")
        st.plotly_chart(fig, use_container_width=True)
        st.plotly_chart(px.scatter(paired, x="_observed_et", y="Residual (SEBAL − observed), mm/day", hover_data=[c for c in [site_col, date_col] if c != "(not supplied)"], title="Residual analysis"), use_container_width=True)
        if date_col != "(not supplied)":
            daily = paired.groupby("_validation_date", as_index=False).agg(observed_et_mm_day=("_observed_et", "mean"), sebal_et_mm_day=("_sebal_et", "mean"))
            st.plotly_chart(px.line(daily, x="_validation_date", y=["observed_et_mm_day", "sebal_et_mm_day"], markers=True, title="Daily / date-wise ET comparison"), use_container_width=True)
        if len(lat_cols) and len(lon_cols):
            lat_col, lon_col = lat_cols[0], lon_cols[0]
            paired[lat_col] = pd.to_numeric(paired[lat_col], errors="coerce")
            paired[lon_col] = pd.to_numeric(paired[lon_col], errors="coerce")
            spatial = paired.dropna(subset=[lat_col, lon_col]).copy()
            spatial = spatial[spatial[lat_col].between(-90, 90) & spatial[lon_col].between(-180, 180)]
            if not spatial.empty:
                spatial["Absolute error (mm/day)"] = (spatial["_sebal_et"] - spatial["_observed_et"]).abs()
                st.plotly_chart(px.scatter_mapbox(spatial, lat=lat_col, lon=lon_col, color="Absolute error (mm/day)", hover_name=site_col if site_col != "(not supplied)" else None, zoom=4, title="Spatial validation residuals", mapbox_style="open-street-map"), use_container_width=True)
            else:
                st.caption("No valid latitude/longitude records are available for the spatial validation map.")
        st.download_button("⬇️ Download paired validation results CSV", paired.to_csv(index=False).encode("utf-8"), "sebal_validation_results.csv", "text/csv", key="sebal_val_results_download_v2")
        st.caption("Field validation is limited to the uploaded sample and its measurement uncertainty, spatial coverage, land-cover mix and season. It does not automatically validate the full Indus Basin.")
    except Exception as exc:
        st.error(f"Could not process the field-validation dataset: {exc}")
