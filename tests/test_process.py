import pandas as pd

from orbit.analytics.process import (
    case_metrics,
    categorical_change_counts,
    process_variants,
)


def sample():
    return pd.DataFrame({
        "case": ["A", "A", "A", "B", "B"],
        "activity": ["Open", "Assign", "Close", "Open", "Close"],
        "timestamp": [
            "2024-01-01T00:00:00Z",
            "2024-01-01T01:00:00Z",
            "2024-01-01T03:00:00Z",
            "2024-01-02T00:00:00Z",
            "2024-01-02T02:00:00Z",
        ],
        "group": ["X", "Y", "Y", "X", None],
    })


def test_case_metrics_elapsed_span_and_counts():
    result = case_metrics(sample(), "case", "activity", "timestamp").set_index("case")
    assert result.loc["A", "event_count"] == 3
    assert result.loc["A", "activity_count"] == 3
    assert result.loc["A", "elapsed_hours"] == 3.0


def test_process_variants_count_ordered_sequences():
    result = process_variants(sample(), "case", "activity", "timestamp")
    assert result.iloc[0]["cases"] == 1
    assert result.iloc[0]["variant"] == "Open → Assign → Close"


def test_categorical_change_proxy_ignores_missing_pairs():
    result = categorical_change_counts(
        sample(), "case", "activity", "timestamp", "group"
    ).set_index("case_id")
    assert result.loc["A", "label_changes"] == 1
    assert result.loc["B", "label_changes"] == 0
