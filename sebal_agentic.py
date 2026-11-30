"""SEBAL Agentic Assessment Center presets and evidence profiling helpers.

The module does not run SEBAL itself. It organizes user questions and computes
transparent descriptive summaries from uploaded tabular data only.
"""
from __future__ import annotations

SEBAL_QUESTION_PRESETS = {
    "Indus Basin — spatial and seasonal ETa assessment": (
        "Analyse the spatial and seasonal distribution of actual evapotranspiration (ETa) "
        "across the Indus Basin. Compare regions and seasons only where the supplied datasets "
        "support the comparison, and identify important data gaps."
    ),
    "Punjab — crop and seasonal water use": (
        "Assess ETa patterns across Punjab's major agricultural districts and Rabi/Kharif seasons. "
        "Compare with crop-water requirements only when crop, period, area, and units are available."
    ),
    "Sindh — Lower Indus Plain and irrigation": (
        "Evaluate ETa patterns in the Lower Indus Plain and identify canal command areas that "
        "may need further irrigation investigation. Do not infer conveyance or application efficiency "
        "from ETa alone."
    ),
    "Drought — ETa, NDVI, rainfall and temperature": (
        "Assess possible agricultural drought signals by comparing ETa, NDVI, rainfall, temperature "
        "and soil-moisture indicators where available. Explain conflicting signals and time-period limits."
    ),
    "Canal commands — head, middle and tail": (
        "Compare ETa across canal-head, middle and tail command areas where georeferenced and "
        "time-matched observations are supplied. Identify the additional flow, crop and field data "
        "needed before drawing irrigation-performance conclusions."
    ),
    "Reservoir surroundings — terrestrial ET and vegetation": (
        "Assess vegetation and terrestrial ET patterns around major reservoirs. Clearly distinguish "
        "land-surface evapotranspiration from open-water evaporation and state whether the supplied "
        "method can estimate the latter."
    ),
    "Climate — multi-year ETa comparison": (
        "Compare ETa across the supplied years or seasons and examine possible relationships with "
        "rainfall and temperature variability. Do not attribute causation from correlation alone."
    ),
    "Ecosystems — forests, rangelands and wetlands": (
        "Compare ETa and vegetation indicators across forests, rangelands, wetlands and agricultural "
        "landscapes, accounting for land-cover class, season, resolution and data quality."
    ),
    "Validation — field data readiness and uncertainty": (
        "Assess whether independent field observations are available to validate SEBAL ET estimates. "
        "Prepare a validation design and calculate error metrics only when paired, compatible observations "
        "and estimates are actually supplied."
    ),
    "Pakistan — provincial decision-support assessment": (
        "Prepare a Pakistan-wide SEBAL assessment with provincial comparisons, maps and charts only "
        "where spatial data support them, uncertainty discussion, and evidence-proportionate recommendations."
    ),
    "Urban, mining and industrial land-surface assessment": (
        "Assess ETa, vegetation and land-surface patterns around urban, mining and industrial areas. "
        "Do not treat remotely sensed ET as a measure of industrial process-water consumption."
    ),
    "Solar energy — site vegetation and surface conditions": (
        "Assess vegetation and land-surface conditions around solar-energy installations. Do not infer "
        "photovoltaic performance or panel efficiency from SEBAL outputs alone."
    ),
}

SEBAL_EVIDENCE_POLICY = """
MANDATORY SEBAL EVIDENCE AND CLAIM CLASSIFICATION
Organize every finding under these three distinct headings:
A. CALCULATED FROM UPLOADED DATA: Report only transparent calculations actually performed
from the supplied files or explicit model outputs. State file, field/column, formula or
aggregation, unit, row/sample count, date range and geographic coverage. The supplied
descriptive profile contains basic numeric summaries only; it is NOT a new SEBAL run.
Do not invent ETa, ET0, energy-flux, area, trend, validation or accuracy values.
B. INTERPRETATION FROM AVAILABLE DATASETS: Explain patterns or relationships supported
by supplied data and clearly label them as interpretations, not direct measurements or
causal proof. Identify the datasets and their temporal/spatial compatibility.
C. RECOMMENDATIONS REQUIRING FIELD VERIFICATION: Put all unverified operational,
irrigation, crop, water-allocation, ecological and engineering recommendations here.
Specify the field measurements, independent observations, responsible expertise and
verification needed before implementation.

If no field measurements are uploaded, explicitly state: NOT FIELD-VALIDATED.
Do not report MBE, MAE, RMSE, rRMSE, MAPE, R-squared or NSE unless compatible paired
independent observations and estimates are present and the calculation is actually
performed. Never describe missing data as zero. Distinguish actual uploaded observations,
satellite/model outputs, user assumptions, illustrative examples and missing evidence.
SEBAL estimates terrestrial evapotranspiration; do not equate ETa with river discharge,
reservoir storage, open-water evaporation, crop yield, canal conveyance efficiency or
industrial process-water use. State when the available implementation or inputs cannot
answer a requested question. Do not claim live Earth Engine processing unless it was run.
"""

def summarize_uploaded_tabular_files(files) -> str:
    """Create deterministic descriptive summaries from uploaded CSV/XLSX files."""
    import io
    import pandas as pd

    blocks = []
    for uploaded in files or []:
        name = getattr(uploaded, "name", "uploaded_file")
        raw = uploaded.getvalue()
        suffix = name.lower().rsplit(".", 1)[-1] if "." in name else ""
        try:
            if suffix == "csv":
                frame = pd.read_csv(io.BytesIO(raw), nrows=100000)
            elif suffix in ("xlsx", "xls"):
                frame = pd.read_excel(io.BytesIO(raw), nrows=100000)
            else:
                continue
            lines = [
                f"FILE: {name}",
                "CALCULATION STATUS: deterministic descriptive statistics calculated from uploaded tabular records below; not a SEBAL computation.",
                f"Rows read (maximum 100,000): {len(frame)}",
                f"Columns: {', '.join(map(str, frame.columns))}",
                f"Missing cells: {int(frame.isna().sum().sum())}",
            ]
            numeric = frame.select_dtypes(include="number")
            if numeric.empty:
                lines.append("No numeric columns detected; no numeric summaries calculated.")
            else:
                lines.append("Numeric-column summaries (count, mean, median, minimum, maximum, sum):")
                for col in numeric.columns[:40]:
                    series = pd.to_numeric(numeric[col], errors="coerce").dropna()
                    if series.empty:
                        continue
                    lines.append(
                        f"- {col}: count={len(series)}, mean={series.mean():.6g}, "
                        f"median={series.median():.6g}, min={series.min():.6g}, "
                        f"max={series.max():.6g}, sum={series.sum():.6g}. "
                        "Units are not inferred; use only units stated in source metadata."
                    )
            blocks.append("\n".join(lines))
        except Exception as exc:
            blocks.append(f"FILE: {name}\nTabular summary unavailable: {type(exc).__name__}: {exc}")
    return "\n\n".join(blocks) if blocks else "No CSV/XLSX descriptive summaries were calculated."
