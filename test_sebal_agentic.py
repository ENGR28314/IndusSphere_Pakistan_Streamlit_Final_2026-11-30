from io import BytesIO

import pandas as pd

from sebal_agentic import (
    SEBAL_QUESTION_PRESETS,
    SEBAL_EVIDENCE_POLICY,
    summarize_uploaded_tabular_files,
)


class Uploaded:
    def __init__(self, name, content):
        self.name = name
        self._content = content

    def getvalue(self):
        return self._content


def test_question_presets_cover_core_sebal_use_cases():
    assert len(SEBAL_QUESTION_PRESETS) >= 10
    assert any("Indus Basin" in key for key in SEBAL_QUESTION_PRESETS)
    assert any("Validation" in key for key in SEBAL_QUESTION_PRESETS)


def test_policy_separates_calculation_interpretation_and_field_verification():
    assert "CALCULATED FROM UPLOADED DATA" in SEBAL_EVIDENCE_POLICY
    assert "INTERPRETATION FROM AVAILABLE DATASETS" in SEBAL_EVIDENCE_POLICY
    assert "RECOMMENDATIONS REQUIRING FIELD VERIFICATION" in SEBAL_EVIDENCE_POLICY
    assert "NOT FIELD-VALIDATED" in SEBAL_EVIDENCE_POLICY


def test_tabular_summary_calculates_descriptive_statistics_from_upload():
    frame = pd.DataFrame({"ETa_mm_day": [2.0, 4.0, 6.0], "district": ["A", "A", "B"]})
    buffer = BytesIO()
    frame.to_csv(buffer, index=False)
    uploaded = Uploaded("observations.csv", buffer.getvalue())
    summary = summarize_uploaded_tabular_files([uploaded])
    assert "observations.csv" in summary
    assert "ETa_mm_day" in summary
    assert "mean=4" in summary
    assert "not a SEBAL computation" in summary


def test_non_tabular_files_are_not_misrepresented_as_numeric_calculations():
    uploaded = Uploaded("notes.pdf", b"some document text")
    summary = summarize_uploaded_tabular_files([uploaded])
    assert "No CSV/XLSX descriptive summaries were calculated." == summary
