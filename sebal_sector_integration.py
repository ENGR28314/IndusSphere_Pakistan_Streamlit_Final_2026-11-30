"""Cross-sector SEBAL use-case registry and Streamlit renderer.

SEBAL is a land-surface energy-balance / evapotranspiration method. The registry
maps existing IndusSphere subject areas to scientifically appropriate uses and
states where SEBAL alone is insufficient.
"""
from __future__ import annotations

import pandas as pd

SEBAL_SECTOR_MATRIX = [
    {
        "project_section": "Rivers, hydrology and basin water resources",
        "sector": "Hydrology / water resources",
        "sebal_role": "Estimate spatial and seasonal land-surface evapotranspiration (ET) across catchments and sub-basins.",
        "use_cases": "Catchment water-balance context; compare ET patterns between sub-basins and seasons; identify areas of elevated consumptive use.",
        "key_outputs": "ET rate / ET depth when temporally integrated; NDVI; land-surface temperature; net radiation and latent heat flux.",
        "limitations": "SEBAL ET is not river discharge, groundwater abstraction or a complete basin water balance. Rainfall, inflow, storage and return flows are separate observations.",
    },
    {
        "project_section": "Agriculture, crops and agro-economics",
        "sector": "Agriculture / crop water",
        "sebal_role": "Map actual crop/land-surface ET and its spatial variability during crop seasons.",
        "use_cases": "Crop-water stress screening; seasonal ET comparison; identify anomalous fields; support crop-water requirement assessments.",
        "key_outputs": "Actual ET estimates; NDVI; LST; albedo; ET anomaly against a suitable multi-year baseline.",
        "limitations": "SEBAL actual ET is not automatically crop ET requirement (ETc), irrigation demand or yield. Crop calendars, Kc, rainfall and field agronomy are needed.",
    },
    {
        "project_section": "Irrigation shortfall, canals and command areas",
        "sector": "Irrigation / command-area performance",
        "sebal_role": "Compare ET patterns within command areas, canal commands and irrigated/non-irrigated zones.",
        "use_cases": "Spatial screening of under-/over-utilized areas; seasonal command-area comparisons; prioritize field inspection and irrigation audits.",
        "key_outputs": "ET maps and zonal statistics; seasonal ET differences; crop/vegetation indicators.",
        "limitations": "SEBAL does not directly measure canal discharge, delivery efficiency, watercourse losses or farm-gate application. Flow and delivery records are needed.",
    },
    {
        "project_section": "Dams, reservoirs, barrages and storage planning",
        "sector": "Reservoir / water infrastructure",
        "sebal_role": "Assess terrestrial ET in reservoir catchments and surrounding command areas.",
        "use_cases": "Catchment ET context; land-cover and vegetation monitoring around infrastructure; compare upstream/downstream land ET.",
        "key_outputs": "Land ET, NDVI, LST and zonal statistics around user-defined buffers/catchments.",
        "limitations": "Open-water evaporation requires a water-specific method and quality controls; SEBAL land ET must not be presented as reservoir evaporation or storage change.",
    },
    {
        "project_section": "Climate, drought and disaster-risk context",
        "sector": "Climate / drought / disaster risk",
        "sebal_role": "Track ET and vegetation anomalies as indicators of land-surface response to dry or hot conditions.",
        "use_cases": "Drought monitoring support; heat/dryness screening; post-event land-surface recovery monitoring.",
        "key_outputs": "ET anomaly; LST anomaly; NDVI anomaly; seasonal and multi-year comparisons.",
        "limitations": "A single SEBAL scene does not establish drought severity, flood extent, hazard probability or climate attribution. Long-term baselines and independent hazard data are required.",
    },
    {
        "project_section": "Forests, parks, deserts and rangelands",
        "sector": "Forestry / ecosystems / rangelands",
        "sebal_role": "Estimate land ET and monitor vegetation/thermal patterns across natural and managed ecosystems.",
        "use_cases": "Ecosystem water-use screening; vegetation condition comparisons; identify seasonal changes in drylands and forest landscapes.",
        "key_outputs": "ET, NDVI, LST, albedo and land-cover-stratified summaries.",
        "limitations": "ET alone is not biodiversity, forest health or habitat condition. Species, canopy, ecological and field inventory data remain necessary.",
    },
    {
        "project_section": "Deserts, dryland agriculture and dry-fruit areas",
        "sector": "Drylands / horticulture",
        "sebal_role": "Compare ET and vegetation signals across oasis, orchard, rainfed and desert land covers.",
        "use_cases": "Screen orchard water-use patterns; identify irrigated patches; assess seasonal greenness and ET variability.",
        "key_outputs": "ET and NDVI summaries by land-cover class and season.",
        "limitations": "Sparse vegetation, bare soil, mixed pixels and advection can increase uncertainty; orchard-specific field checks are needed.",
    },
    {
        "project_section": "Mining, industry and energy infrastructure",
        "sector": "Mining / industrial land",
        "sebal_role": "Provide land-surface ET, thermal and vegetation context around mine sites and industrial footprints.",
        "use_cases": "Screen vegetation/land-cover change; compare reclaimed and disturbed land; monitor surrounding land-surface conditions.",
        "key_outputs": "LST, NDVI, albedo and ET around site boundaries or buffers.",
        "limitations": "SEBAL does not measure industrial process-water use, mine dewatering, emissions, or operational heat release. Those require facility records and dedicated monitoring.",
    },
    {
        "project_section": "Urban, regional development and settlements",
        "sector": "Urban / regional planning",
        "sebal_role": "Compare ET and surface-temperature patterns across urban green space, built-up areas and peri-urban agriculture.",
        "use_cases": "Urban green-space water-use screening; heat and vegetation planning context; peri-urban land-change assessment.",
        "key_outputs": "ET, LST, NDVI and land-cover zonal summaries.",
        "limitations": "Mixed urban pixels and anthropogenic heat complicate interpretation. SEBAL is not a building-energy or municipal water-demand model.",
    },
    {
        "project_section": "Solar projects and renewable-energy siting",
        "sector": "Solar / renewable energy",
        "sebal_role": "Provide surrounding land-surface temperature, vegetation and ET context for site screening.",
        "use_cases": "Monitor vegetation and land-surface change around solar facilities; assess nearby land/water context.",
        "key_outputs": "LST, NDVI, albedo and ET context layers.",
        "limitations": "SEBAL does not predict PV module temperature, solar irradiance, energy yield or panel performance. PV-specific models and ground irradiance data are required.",
    },
    {
        "project_section": "ESG, SDG, water security and reporting",
        "sector": "ESG / water governance",
        "sebal_role": "Provide spatially explicit land ET indicators to support transparent water-related screening and reporting.",
        "use_cases": "Water stewardship context; repeatable seasonal indicators; support prioritization and evidence gathering.",
        "key_outputs": "ET time series, anomalies, zonal summaries, maps and documented uncertainty.",
        "limitations": "SEBAL indicators alone do not demonstrate SDG achievement, water neutrality, compliance or verified water savings.",
    },
]

def sector_dataframe() -> pd.DataFrame:
    """Return a fresh dataframe of the SEBAL-to-sector mapping."""
    return pd.DataFrame(SEBAL_SECTOR_MATRIX)


def render_sebal_sector_matrix(st) -> None:
    """Render sector mapping in Streamlit without requiring Earth Engine."""
    df = sector_dataframe()
    st.caption(
        "SEBAL is a land-surface evapotranspiration and energy-balance method. "
        "These are sector-specific applications and decision-support linkages; "
        "they do not imply that every sector can be measured by SEBAL alone."
    )
    st.metric("Related project areas mapped", f"{len(df)}")
    st.dataframe(
        df[["project_section", "sector", "sebal_role", "key_outputs"]],
        use_container_width=True,
        hide_index=True,
    )
    choices = df["project_section"].tolist()
    selected = st.selectbox(
        "Explore a project area",
        choices,
        key="sebal_sector_detail_choice",
    )
    item = next(row for row in SEBAL_SECTOR_MATRIX if row["project_section"] == selected)
    st.markdown(f"**SEBAL role:** {item['sebal_role']}")
    st.markdown(f"**Potential applications:** {item['use_cases']}")
    st.markdown(f"**Outputs:** {item['key_outputs']}")
    st.warning(f"**Interpretation boundary:** {item['limitations']}")
    st.download_button(
        "⬇️ Download SEBAL sector integration matrix (CSV)",
        df.to_csv(index=False).encode("utf-8"),
        "indussphere_sebal_sector_integration.csv",
        "text/csv",
        key="sebal_sector_matrix_download",
    )
