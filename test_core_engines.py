import numpy as np
import pandas as pd
import pytest

from indussphere.engines.hydrology_engine import monthly_water_balance
from indussphere.engines.flood_engine import flood_scenario
from indussphere.engines.crop_water_engine import crop_water_requirement
from indussphere.engines.monte_carlo_engine import monte_carlo_risk, summarize
from indussphere.engines.iwt_compliance_engine import ExchangeRecord, classify_record, gap_score
from indussphere.engines.iwt_data_exchange_engine import normalize_exchange_df, compare_dataset_coverage

def test_monthly_water_balance_accounts_for_shortage_and_storage():
    result = monthly_water_balance([5, 0], [3, 4], storage0=2, capacity=10)
    assert list(result["Release"]) == [3.0, 4.0]
    assert list(result["Shortage"]) == [0.0, 0.0]
    assert result.iloc[-1]["End storage"] == 0.0

def test_monthly_water_balance_rejects_mismatched_series():
    with pytest.raises(ValueError):
        monthly_water_balance([1, 2], [1], 0, 10)

def test_flood_scenario_is_bounded_and_reports_runoff_volume():
    result = flood_scenario(100, 10, 0.5, 20, 2)
    assert result["runoff_volume_m3"] == pytest.approx(500_000)
    assert 0 <= result["risk_index"] <= 100

def test_crop_water_requirement_units_and_nonnegative_values():
    result = crop_water_requirement(100, 1.2, effective_rainfall_mm=20, area_ha=2, efficiency=0.5)
    assert result["ETc_mm"] == pytest.approx(120)
    assert result["Net irrigation_mm"] == pytest.approx(100)
    assert result["Gross irrigation volume_m3"] == pytest.approx(4000)

def test_monte_carlo_is_reproducible_for_fixed_seed():
    a = monte_carlo_risk(n=100, seed=7)
    b = monte_carlo_risk(n=100, seed=7)
    pd.testing.assert_frame_equal(a, b)
    summary = summarize(a)
    assert 0 <= summary["mean"] <= 100
    assert 0 <= summary["high_pct"] <= 100

def test_iwt_screening_is_not_a_legal_verdict():
    record = ExchangeRecord(date="2026-01-01", river="Chenab", dataset="Flow", frequency="Unknown", channel="Other / unspecified", prior_notice="No")
    result = classify_record(record)
    assert result["legal_status"] == "Requires treaty-text and evidence assessment"
    assert gap_score(record) == 3

def test_iwt_dataset_normalization_and_coverage():
    raw = pd.DataFrame([{"Date":"2026-01-01", "River":"Indus", "Gauge/Discharge":"123"}])
    normalized = normalize_exchange_df(raw)
    assert list(normalized.columns) == ["date", "river", "gauge_discharge", "reservoir_releases", "canal_withdrawals", "channel", "frequency", "prior_notice", "source"]
    coverage = compare_dataset_coverage(raw)
    assert coverage.iloc[0]["dataset_fields_supplied"] == 1
