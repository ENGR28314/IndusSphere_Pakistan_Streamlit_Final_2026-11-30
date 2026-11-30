# IndusSphere Pakistan — SEBAL cross-sector integration

## What was added
- A cross-sector SEBAL integration matrix covering hydrology/water resources, agriculture,
  irrigation command areas, dams/reservoir catchments, climate/drought/disaster context,
  forests/parks/rangelands, deserts/drylands, mining/industry, urban planning, solar siting,
  and ESG/water governance.
- A Streamlit explorer and CSV export for the sector mapping.
- A field-validation readiness panel with a blank CSV template and guarded validation metrics.
- Validation metrics are only calculated when a user uploads paired observed field ET and
  SEBAL-estimated ET values and confirms their provenance and independence.
- The previous sample file contained illustrative ET values. It has been changed to a
  header-only template so it cannot be mistaken for real field measurements.

## Scientific status
The project currently has no supplied field ET observations. Therefore, the SEBAL workflow
must be labelled **NOT FIELD-VALIDATED**. No RMSE, MAE, bias, R², NSE or accuracy claim is
reported until real, independent field observations are uploaded.

The existing Earth Engine SEBAL implementation remains a research/screening workflow.
It uses Landsat 8/9 surface reflectance and land-surface temperature, ERA5-Land inputs,
and HydroSHEDS basin geometry. The energy-balance parameterizations and hot/cold pixel
selection are approximations that require local evaluation. Satellite ET is not river
discharge, canal delivery, reservoir storage change, industrial process-water use, crop
yield, or reservoir open-water evaporation.

## Cross-sector interpretation
- Agriculture: actual ET screening is not automatically crop ET requirement (ETc), irrigation
  demand, or yield.
- Irrigation: SEBAL does not measure canal flow, watercourse loss, or farm-gate delivery.
- Hydrology: ET is one component of a water balance, not a complete basin balance.
- Reservoirs: land ET must not be presented as open-water evaporation or storage change.
- Climate/disaster: anomalies require multi-year baselines and independent hazard data.
- Forests/drylands: ET/NDVI/LST are indicators, not complete ecosystem condition assessments.
- Mining/industry: SEBAL does not measure process water, mine dewatering or emissions.
- Solar: SEBAL does not predict irradiance, PV module temperature or electricity yield.
- ESG: indicators do not independently prove compliance, water neutrality or SDG achievement.

## Future field validation
Use the blank `sebal_field_validation_template.csv` and provide paired values with:
- site ID and date;
- coordinates;
- observed ET (mm/day) with measurement method and quality flag;
- SEBAL ET (mm/day) sampled for the same location and comparable time period.

Keep calibration and independent validation sites separate. Ensure comparable temporal
support and document instrument uncertainty, footprint representativeness, cloud/quality
screening and land-cover class before interpreting metrics.
