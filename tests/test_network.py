import pandas as pd
import pytest

from orbit.analytics.network import build_label_transition_network


def sample_events():
    return pd.DataFrame({
        "case": [
            "A", "A", "A",
            "B", "B",
            "C", "C", "C",
            "D", "D", "D",
            "E", "E",
        ],
        "label": [
            "X", "Y", "X",
            "X", "Y",
            "P", None, "Q",
            "A", "B", "C",
            "Z", "Z",
        ],
        "timestamp": [
            "2024-01-01T00:00:00Z",
            "2024-01-01T01:00:00Z",
            "2024-01-01T02:00:00Z",
            "2024-01-02T00:00:00Z",
            "2024-01-02T01:00:00Z",
            "2024-01-03T00:00:00Z",
            "2024-01-03T01:00:00Z",
            "2024-01-03T02:00:00Z",
            "2024-01-04T00:00:00Z",
            "2024-01-04T00:00:00Z",
            "2024-01-04T01:00:00Z",
            "2024-01-05T00:00:00Z",
            "2024-01-05T01:00:00Z",
        ],
    })


def test_network_counts_directed_edges_and_distinct_cases():
    result = build_label_transition_network(
        sample_events(), "case", "label", "timestamp"
    )
    edges = result["edges"].set_index(["from_label", "to_label"])
    assert edges.loc[("X", "Y"), "event_count"] == 2
    assert edges.loc[("X", "Y"), "case_count"] == 2
    assert edges.loc[("Y", "X"), "event_count"] == 1
    assert edges.loc[("Y", "X"), "case_count"] == 1
    assert result["diagnostics"]["cases_with_label_changes"] == 2


def test_network_does_not_bridge_missing_labels_or_timestamp_ties():
    result = build_label_transition_network(
        sample_events(), "case", "label", "timestamp"
    )
    edges = result["edges"]
    assert not (
        (edges["from_label"] == "P") & (edges["to_label"] == "Q")
    ).any()
    assert not (
        (edges["from_label"] == "A") & (edges["to_label"] == "C")
    ).any()
    assert result["diagnostics"]["ambiguous_timestamp_pairs"] == 2
    assert result["diagnostics"]["missing_label_pairs"] == 2
    assert result["diagnostics"]["unchanged_label_pairs"] == 1


def test_minimum_case_threshold_filters_graph_not_raw_edge_table():
    result = build_label_transition_network(
        sample_events(), "case", "label", "timestamp", min_edge_cases=2
    )
    assert len(result["edges"]) == 2
    assert result["graph"].has_edge("X", "Y")
    assert set(result["graph"].nodes) == {"X", "Y"}
    assert not result["graph"].has_edge("Y", "X")
    assert result["diagnostics"]["edges_retained"] == 1


def test_network_handles_no_observed_changes():
    frame = pd.DataFrame({
        "case": ["A", "A"],
        "label": ["Same", "Same"],
        "timestamp": ["2024-01-01T00:00:00Z", "2024-01-01T01:00:00Z"],
    })
    result = build_label_transition_network(frame, "case", "label", "timestamp")
    assert result["edges"].empty
    assert result["graph"].number_of_edges() == 0
    assert result["graph"].number_of_nodes() == 0
    assert result["diagnostics"]["unchanged_label_pairs"] == 1


def test_network_validates_columns_and_threshold():
    with pytest.raises(ValueError, match="Missing required columns"):
        build_label_transition_network(sample_events(), "case", "unknown", "timestamp")
    with pytest.raises(ValueError, match="at least 1"):
        build_label_transition_network(
            sample_events(), "case", "label", "timestamp", min_edge_cases=0
        )
