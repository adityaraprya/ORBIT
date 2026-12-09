import pandas as pd
import pytest

from orbit.analytics.statistics import (
    build_case_level_gap_dataset,
    kruskal_group_comparisons,
    fit_gap_risk_model,
)


def pair_sample():
    return pd.DataFrame({
        "case_id": ["A", "A", "B", "C", "D", "E", "F", "G"],
        "interevent_hours": [150, 160, 20, 170, 30, 180, 40, 190],
        "product": ["P1", "P1", "P1", "P2", "P2", "P2", "P3", "P3"],
        "impact": ["Low", "Low", "Low", "High", "High", "High", "Medium", "Medium"],
    })


def test_case_level_dataset_aggregates_repeated_pairs_and_flags_long_gap():
    result = build_case_level_gap_dataset(pair_sample(), top_n_products=2)
    row = result.set_index("case_id").loc["A"]
    assert len(result) == 7
    assert row["pair_count"] == 2
    assert row["median_gap_hours"] == 155
    assert bool(row["long_gap"]) is True
    assert set(result["product_group"]) == {"P1", "P2", "Other products"}


def test_case_level_dataset_rejects_case_metadata_conflicts():
    frame = pair_sample()
    frame.loc[1, "product"] = "P2"
    with pytest.raises(ValueError, match="varies within a case"):
        build_case_level_gap_dataset(frame)


def test_kruskal_comparison_returns_no_test_for_single_group():
    result = kruskal_group_comparisons(
        pd.DataFrame({"group": ["A", "A"], "median_gap_hours": [1, 2]}),
        "group", min_group_size=1,
    )
    assert result["groups"] == 1
    assert pd.isna(result["p_value"])


def test_logistic_model_returns_odds_ratio_table():
    rows = []
    for i in range(120):
        product = "P1" if i < 60 else "P2"
        impact = "Low" if i % 2 == 0 else "High"
        long_gap = (i % 4 != 0) if product == "P1" else (i % 4 == 0)
        rows.append({
            "long_gap": long_gap,
            "product_group": product,
            "impact_group": impact,
        })
    model, table, fitted = fit_gap_risk_model(pd.DataFrame(rows))
    assert len(fitted) == 120
    assert {"odds_ratio", "ci_lower", "ci_upper", "p_value"}.issubset(table.columns)
    assert model.nobs == 120
