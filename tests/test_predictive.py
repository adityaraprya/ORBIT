import pandas as pd
import pytest

from orbit.analytics.predictive import build_early_case_dataset, fit_early_risk_model


def sample_events():
    rows = []
    for i in range(60):
        start = pd.Timestamp("2020-01-01", tz="UTC") + pd.Timedelta(days=i * 3)
        span = pd.Timedelta(days=8 if i % 3 else 1)
        rows.extend([
            {
                "case": f"C{i}", "activity": "Accepted",
                "timestamp": start.isoformat(),
                "lifecycle:transition": "Awaiting Assignment",
                "product": f"P{i % 4}", "impact": "High" if i % 2 else "Low",
            },
            {
                "case": f"C{i}", "activity": "Completed",
                "timestamp": (start + span).isoformat(),
                "lifecycle:transition": "Closed",
                "product": f"P{i % 4}", "impact": "High" if i % 2 else "Low",
            },
        ])
    return pd.DataFrame(rows)


def test_early_case_dataset_uses_first_event_features_and_observed_span():
    result = build_early_case_dataset(sample_events(), "case", "activity", "timestamp")
    assert len(result) == 60
    row = result.set_index("case_id").loc["C0"]
    assert row["first_activity"] == "Accepted"
    assert row["first_lifecycle_status"] == "Awaiting Assignment"
    assert row["observed_span_hours"] == 24
    assert bool(row["long_observed_span"]) is False


def test_early_case_dataset_excludes_single_event_cases():
    frame = sample_events()
    frame = pd.concat([frame, pd.DataFrame([{
        "case": "SINGLE", "activity": "Accepted",
        "timestamp": "2020-01-01T00:00:00Z",
        "lifecycle:transition": "Awaiting Assignment",
        "product": "P1", "impact": "Low",
    }])], ignore_index=True)
    result = build_early_case_dataset(frame, "case", "activity", "timestamp")
    assert "SINGLE" not in set(result["case_id"])


def test_predictive_model_uses_chronological_holdout_and_returns_metrics():
    data = build_early_case_dataset(sample_events(), "case", "activity", "timestamp")
    model, metrics, split, scored = fit_early_risk_model(data)
    assert split["train_cases"] == 48
    assert split["test_cases"] == 12
    assert split["train_end"] < split["test_start"]
    assert set(metrics["model"]) == {"Prior baseline", "Logistic regression"}
    assert scored["risk_score"].between(0, 1).all()


def test_predictive_model_rejects_small_dataset():
    data = build_early_case_dataset(sample_events(), "case", "activity", "timestamp").head(10)
    with pytest.raises(ValueError, match="Not enough cases"):
        fit_early_risk_model(data)
