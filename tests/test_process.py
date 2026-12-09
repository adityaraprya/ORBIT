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
    result = case_metrics(sample(), "case", "activity", "timestamp").set_index("case_id")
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


def test_lifecycle_transitions_are_separate_from_activity_sequences():
    from orbit.analytics.process import lifecycle_transition_counts

    frame = pd.DataFrame({
        "case": ["A", "A", "A", "B", "B"],
        "activity": ["Accepted", "Completed", "Queued", "Accepted", "Queued"],
        "status": ["Awaiting Assignment", "In Progress", "Resolved", "Awaiting Assignment", "Resolved"],
        "timestamp": [
            "2024-01-01T00:00:00Z",
            "2024-01-01T01:00:00Z",
            "2024-01-01T02:00:00Z",
            "2024-01-02T00:00:00Z",
            "2024-01-02T01:00:00Z",
        ],
    })
    result = lifecycle_transition_counts(frame, "case", "status", "timestamp")
    assert result.iloc[0]["from_status"] == "Awaiting Assignment"
    assert result.iloc[0]["to_status"] == "In Progress"
    assert result.iloc[0]["count"] == 1

def test_lifecycle_transition_metrics_include_case_count_and_event_gap():
    from orbit.analytics.process import lifecycle_transition_counts

    frame = pd.DataFrame({
        "case": ["A", "A", "B", "B"],
        "status": ["Queued", "In Progress", "Queued", "In Progress"],
        "timestamp": [
            "2024-01-01T00:00:00Z",
            "2024-01-01T02:00:00Z",
            "2024-01-02T00:00:00Z",
            "2024-01-02T04:00:00Z",
        ],
    })
    result = lifecycle_transition_counts(frame, "case", "status", "timestamp")
    row = result.iloc[0]
    assert row["count"] == 2
    assert row["cases"] == 2
    assert row["median_interevent_hours"] == 3.0
    assert row["p90_interevent_hours"] == 3.8


def test_lifecycle_pair_details_and_grouped_gap_summary():
    from orbit.analytics.process import (
        lifecycle_pair_details,
        grouped_lifecycle_gap_summary,
    )

    frame = pd.DataFrame({
        "case": ["A", "A", "B", "B", "C", "C"],
        "status": ["Resolved", "Closed", "Resolved", "Closed", "Resolved", "Closed"],
        "activity": ["Completed", "Completed", "Completed", "Completed", "Completed", "Completed"],
        "timestamp": [
            "2024-01-01T00:00:00Z", "2024-01-01T12:00:00Z",
            "2024-01-02T00:00:00Z", "2024-01-09T00:00:00Z",
            "2024-01-03T00:00:00Z", "2024-01-03T06:00:00Z",
        ],
        "impact": ["Low", "Low", "High", "High", "Low", "Low"],
    })
    details = lifecycle_pair_details(
        frame, "case", "status", "timestamp", "Resolved", "Closed", ["impact"]
    )
    assert len(details) == 3
    summary = grouped_lifecycle_gap_summary(details, "impact").set_index("impact")
    assert summary.loc["Low", "pairs"] == 2
    assert summary.loc["Low", "cases"] == 2
    assert summary.loc["Low", "median_gap_hours"] == 9.0
    assert summary.loc["High", "median_gap_hours"] == 168.0


def test_last_recorded_status_profile_keeps_activity_distinct():
    from orbit.analytics.process import last_recorded_status_profile

    frame = pd.DataFrame({
        "case": ["A", "A", "B", "B"],
        "status": ["In Progress", "In Call", "In Progress", "Resolved"],
        "activity": ["Accepted", "Completed", "Accepted", "Completed"],
        "timestamp": [
            "2024-01-01T00:00:00Z", "2024-01-01T01:00:00Z",
            "2024-01-02T00:00:00Z", "2024-01-02T02:00:00Z",
        ],
    })
    result = last_recorded_status_profile(
        frame, "case", "status", "timestamp", "activity"
    )
    row = result[result["last_status"] == "In Call"].iloc[0]
    assert row["last_activity"] == "Completed"
    assert row["cases"] == 1
    assert row["share"] == 0.5
