# SEBAL Field Validation Center

The SEBAL page now includes a structured field-validation workflow. Upload paired rows containing independent field ET and the corresponding SEBAL ET estimate, with site/date metadata where available. CSV, XLSX and XLS are accepted.

## Primary ET references
- Eddy covariance ET
- Lysimeter ET
- Documented field water-balance ET
- Another documented independent field ET reference

Air temperature, relative humidity, wind speed, solar radiation, soil moisture and surface temperature are supporting observations. They are summarized separately and are not treated as observed ET by themselves.

## Pairing and quality control
- Each row must represent the same site and comparable time period for the observed and SEBAL ET values.
- Optional field and SEBAL acquisition-date columns can be checked for matching calendar dates. If only one date column is supplied, the app assumes the row is already paired and asks the user to confirm temporal comparability.
- Optional site, quality-flag and calibration/validation-role columns support filtering. Use independent validation records only; calibration/training data must not be included.
- Optional latitude/longitude columns support spatial residual mapping; invalid coordinates are excluded from that map.
- Missing/non-numeric ET pairs and unreadable dates are excluded and the retained sample size is reported.

## Units
ET inputs are converted to mm/day. Supported units include mm/day, m/day and kg/m²/s only when it is a 24-hour mean mass flux. Latent heat flux in W/m² is convertible only when it is a daily mean latent heat flux; MJ/m²/day is accepted only when it represents latent heat energy. Do not select these conversions for solar radiation or net radiation. The conversion uses latent heat of vaporization 2.45 MJ/kg and is an approximation.

## Metrics and plots
MBE, MAE, RMSE, rRMSE, MAPE (excluding zero observed ET), R², NSE, regression slope/intercept and sample size are reported. Interactive charts include observed-vs-estimated ET with a 1:1 line, residual analysis, date-wise comparison when dates exist, and a spatial error map when coordinates exist. A CSV of retained paired records is downloadable.

## Scientific safeguards
The app does not fabricate field data. Metrics require a user confirmation of independent field provenance and pairing. Weather, soil-moisture and surface-temperature data are supporting evidence, not ET ground truth by themselves. Results characterize only the uploaded sample and do not automatically validate the full Indus Basin. Review measurement uncertainty, temporal support, representativeness, land-cover mix and sampling design.

## Important limitation
The app checks paired-row metadata and can compare separate date columns, but it cannot independently prove that field and satellite observations represent the same footprint, overpass window or aggregation period. The user must verify this scientifically before confirming validation.
