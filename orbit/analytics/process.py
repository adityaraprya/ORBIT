from __future__ import annotations

import pandas as pd


def prepare_event_log(
    frame: pd.DataFrame,
    case_col: str,
    activity_col: str,
    time_col: str,
    extra_cols: list[str] | None = None,
) -> pd.DataFrame:
    """Return a chronologically sorted, non-destructive analytical view."""
    required = [case_col, activity_col, time_col]
    missing = [column for column in required if column not in frame.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    selected = list(dict.fromkeys(required + (extra_cols or [])))
    missing_extra = [column for column in selected if column not in frame.columns]
    if missing_extra:
        raise ValueError(f"Missing optional analysis columns: {missing_extra}")

    work = frame[selected].copy()
    work["_orbit_timestamp"] = pd.to_datetime(work[time_col], errors="coerce", utc=True)
    work = work.dropna(subset=[case_col, activity_col, "_orbit_timestamp"])
    return work.sort_values(
        [case_col, "_orbit_timestamp"], kind="stable"
    ).reset_index(drop=True)


def case_metrics(
    frame: pd.DataFrame,
    case_col: str,
    activity_col: str,
    time_col: str,
) -> pd.DataFrame:
    """Compute event count and first-to-last elapsed span per case."""
    work = prepare_event_log(frame, case_col, activity_col, time_col)
    if work.empty:
        return pd.DataFrame(columns=[
            "case_id", "event_count", "activity_count",
            "first_event", "last_event", "elapsed_hours"
        ])

    result = work.groupby(case_col, sort=False).agg(
        event_count=(activity_col, "size"),
        activity_count=(activity_col, "nunique"),
        first_event=("_orbit_timestamp", "min"),
        last_event=("_orbit_timestamp", "max"),
    ).reset_index().rename(columns={case_col: "case_id"})
    result["elapsed_hours"] = (
        result["last_event"] - result["first_event"]
    ).dt.total_seconds() / 3600
    return result


def process_variants(
    frame: pd.DataFrame,
    case_col: str,
    activity_col: str,
    time_col: str,
    top_n: int = 20,
) -> pd.DataFrame:
    """Count distinct ordered activity sequences (variants) per case."""
    if top_n < 1:
        raise ValueError("top_n must be at least 1")
    work = prepare_event_log(frame, case_col, activity_col, time_col)
    if work.empty:
        return pd.DataFrame(columns=["variant", "cases", "share"])

    sequences = work.groupby(case_col, sort=False)[activity_col].agg(
        lambda values: tuple(str(value) for value in values)
    )
    counts = sequences.value_counts().head(top_n).rename_axis("variant").reset_index(name="cases")
    counts["variant"] = counts["variant"].map(lambda items: " → ".join(items))
    counts["share"] = counts["cases"] / len(sequences)
    return counts


def categorical_change_counts(
    frame: pd.DataFrame,
    case_col: str,
    activity_col: str,
    time_col: str,
    category_col: str,
) -> pd.DataFrame:
    """Count within-case changes in a categorical label.

    This is a label-change proxy only; it does not prove a human or team handoff.
    """
    work = prepare_event_log(
        frame, case_col, activity_col, time_col, extra_cols=[category_col]
    )
    if work.empty:
        return pd.DataFrame(columns=["case_id", "label_changes"])

    work["_previous"] = work.groupby(case_col, sort=False)[category_col].shift(1)
    work["_changed"] = (
        work[category_col].notna()
        & work["_previous"].notna()
        & work[category_col].astype("string").ne(work["_previous"].astype("string"))
    )
    return (
        work.groupby(case_col, sort=False)["_changed"].sum()
        .astype(int).rename("label_changes").reset_index()
        .rename(columns={case_col: "case_id"})
    )


def lifecycle_transition_counts(
    frame: pd.DataFrame,
    case_col: str,
    lifecycle_col: str,
    time_col: str,
) -> pd.DataFrame:
    """Summarize adjacent lifecycle/status transitions within each case.

    Inter-event gaps are timestamp differences between adjacent records, not
    verified status dwell time or active/waiting work time.
    """
    work = prepare_event_log(frame, case_col, lifecycle_col, time_col)
    grouped = work.groupby(case_col, sort=False)
    work["_next_status"] = grouped[lifecycle_col].shift(-1)
    work["_next_timestamp"] = grouped["_orbit_timestamp"].shift(-1)
    work["_interevent_hours"] = (
        work["_next_timestamp"] - work["_orbit_timestamp"]
    ).dt.total_seconds() / 3600
    pairs = work.dropna(subset=[lifecycle_col, "_next_status"])
    if pairs.empty:
        return pd.DataFrame(columns=[
            "from_status", "to_status", "count", "cases",
            "median_interevent_hours", "p90_interevent_hours",
        ])
    return (
        pairs.groupby([lifecycle_col, "_next_status"])
        .agg(
            count=(case_col, "size"),
            cases=(case_col, "nunique"),
            median_interevent_hours=("_interevent_hours", "median"),
            p90_interevent_hours=("_interevent_hours", lambda values: values.quantile(.90)),
        )
        .reset_index()
        .rename(columns={
            lifecycle_col: "from_status",
            "_next_status": "to_status",
        })
        .sort_values("count", ascending=False)
        .reset_index(drop=True)
    )
