from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.stats import kruskal
import statsmodels.api as sm
import statsmodels.formula.api as smf


def build_case_level_gap_dataset(
    pair_details: pd.DataFrame,
    product_col: str = "product",
    impact_col: str = "impact",
    threshold_hours: float = 144.0,
    top_n_products: int = 12,
) -> pd.DataFrame:
    """Reduce repeated Resolved→Closed pairs to one median-gap row per case.

    Product and impact must be constant within a case (ignoring nulls).
    The gap is an adjacent-event timestamp difference, not verified waiting
    time, active work time, or an SLA measure.
    """
    required = {"case_id", "interevent_hours", product_col, impact_col}
    missing = sorted(required.difference(pair_details.columns))
    if missing:
        raise ValueError(f"Missing required columns: {missing}")
    if threshold_hours <= 0 or top_n_products < 1:
        raise ValueError("threshold_hours and top_n_products must be positive")

    work = pair_details.dropna(subset=["case_id", "interevent_hours"]).copy()
    if work.empty:
        return pd.DataFrame(columns=[
            "case_id", "median_gap_hours", "pair_count", "product",
            "impact", "long_gap", "product_group", "impact_group",
        ])

    def constant_value(values: pd.Series, label: str):
        unique = values.dropna().astype(str).unique()
        if len(unique) > 1:
            raise ValueError(f"{label} varies within a case; case-level modelling is unsafe")
        return unique[0] if len(unique) else "Unknown"

    rows = []
    for case_id, group in work.groupby("case_id", sort=False):
        rows.append({
            "case_id": case_id,
            "median_gap_hours": float(group["interevent_hours"].median()),
            "pair_count": int(len(group)),
            "product": constant_value(group[product_col], product_col),
            "impact": constant_value(group[impact_col], impact_col),
        })
    result = pd.DataFrame(rows)
    result["long_gap"] = result["median_gap_hours"] >= threshold_hours
    top_products = result["product"].value_counts().head(top_n_products).index
    result["product_group"] = result["product"].where(
        result["product"].isin(top_products), "Other products"
    )
    result["impact_group"] = result["impact"]
    return result


def kruskal_group_comparisons(
    case_data: pd.DataFrame,
    group_col: str,
    value_col: str = "median_gap_hours",
    min_group_size: int = 30,
) -> dict:
    """Kruskal–Wallis comparison and epsilon-squared effect-size estimate."""
    if group_col not in case_data or value_col not in case_data:
        raise ValueError("Requested grouping or value column is missing")
    work = case_data[[group_col, value_col]].dropna()
    groups = [
        values[value_col].to_numpy()
        for _, values in work.groupby(group_col)
        if len(values) >= min_group_size
    ]
    if len(groups) < 2:
        return {"groups": len(groups), "n": sum(map(len, groups)),
                "statistic": float("nan"), "p_value": float("nan"),
                "epsilon_squared": float("nan")}
    statistic, p_value = kruskal(*groups)
    n = sum(map(len, groups))
    k = len(groups)
    epsilon_squared = max(0.0, (statistic - k + 1) / (n - k))
    return {
        "groups": k, "n": n, "statistic": float(statistic),
        "p_value": float(p_value), "epsilon_squared": float(epsilon_squared),
    }


def fit_gap_risk_model(
    case_data: pd.DataFrame,
    min_impact_size: int = 30,
):
    """Fit exploratory case-level logistic regression with HC3 robust errors.

    Outcome: median Resolved→Closed inter-event gap >= 144 hours.
    Predictors: pooled product category and impact category.
    """
    required = {"long_gap", "product_group", "impact_group"}
    missing = sorted(required.difference(case_data.columns))
    if missing:
        raise ValueError(f"Missing model columns: {missing}")
    work = case_data[list(required)].dropna().copy()
    if work["long_gap"].nunique() < 2:
        raise ValueError("The long-gap outcome must contain both classes")

    impact_counts = work["impact_group"].value_counts()
    rare_impacts = impact_counts[impact_counts < min_impact_size].index
    work = work[~work["impact_group"].isin(rare_impacts)].copy()
    work["impact_model"] = work["impact_group"]
    if work["product_group"].nunique() < 2 or work["impact_model"].nunique() < 2:
        raise ValueError("At least two product and impact groups are required after rare-impact exclusion")

    product_reference = (
        "Other products"
        if "Other products" in set(work["product_group"])
        else sorted(work["product_group"].astype(str).unique())[0]
    )
    impact_reference = (
        "Low"
        if "Low" in set(work["impact_model"])
        else sorted(work["impact_model"].astype(str).unique())[0]
    )
    work["product_reference"] = product_reference
    work["impact_reference"] = impact_reference
    formula = (
        "long_gap ~ C(product_group, Treatment(reference="
        + repr(product_reference)
        + ")) + C(impact_model, Treatment(reference="
        + repr(impact_reference)
        + "))"
    )

    model = smf.glm(
        formula,
        data=work,
        family=sm.families.Binomial(),
    ).fit(cov_type="HC3")

    ci = model.conf_int()
    rows = []
    for term in model.params.index:
        if term == "Intercept":
            continue
        rows.append({
            "term": term,
            "odds_ratio": float(np.exp(model.params[term])),
            "ci_lower": float(np.exp(ci.loc[term, 0])),
            "ci_upper": float(np.exp(ci.loc[term, 1])),
            "p_value": float(model.pvalues[term]),
        })
    return model, pd.DataFrame(rows), work
