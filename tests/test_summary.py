import pandas as pd

from orbit.analytics.summary import build_summary, transition_counts


def sample():
    return pd.DataFrame({
        "case": ["A", "A", "B"],
        "activity": ["Open", "Resolve", "Open"],
        "timestamp": ["2023-01-01T00:00:00Z", "2023-01-01T01:00:00Z", "bad"],
    })


def test_summary_counts_cases_and_events():
    result = build_summary(sample(), "case", "activity", "timestamp")
    assert result["cases"] == 2
    assert result["events"] == 3
    assert result["activities"] == 2
    assert result["cases_with_valid_timestamps"] == 1


def test_transition_counts():
    result = transition_counts(sample(), "case", "activity", "timestamp")
    assert len(result) == 1
    assert result.iloc[0]["from_activity"] == "Open"
    assert result.iloc[0]["to_activity"] == "Resolve"
