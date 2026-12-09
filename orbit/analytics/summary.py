from __future__ import annotations

import pandas as pd


def _timestamps(frame: pd.DataFrame, column: str) -> pd.Series:
    return pd.to_datetime(frame[column], errors="coerce", utc=True)


def build_summary(frame: pd.DataFrame, case_col: str, activity_col: str, time_col: str) -> dict:
    required = [case_col, activity_col, time_col]
    missing = [c for c in required if c not in frame.columns]
    if missing:
        raise ValueError(f"Missing selected columns: {missing}")

    ts = _timestamps(frame, time_col)
    valid_case = frame[case_col].notna()
    valid_activity = frame[activity_col].notna()
    valid_time = ts.notna()

    quality = pd.DataFrame([
        {"check": "Rows / events", "count": len(frame), "interpretation": "Total uploaded event records"},
        {"check": "Missing case identifiers", "count": int((~valid_case).sum()), "interpretation": "Rows without a case key"},
        {"check": "Missing activity values", "count": int((~valid_activity).sum()), "interpretation": "Rows without an activity"},
        {"check": "Unparseable timestamps", "count": int((~valid_time).sum()), "interpretation": "Timestamp could not be parsed"},
        {"check": "Duplicate rows", "count": int(frame.duplicated().sum()), "interpretation": "Exact duplicate records; not automatically removed"},
    ])
    notes = [
        "Elapsed case duration, if calculated later, must not be interpreted as active handling time.",
        "Exact duplicate rows are flagged, not automatically deleted.",
        "Case and event counts are distinct measures.",
    ]
    return {
        "cases": int(frame.loc[valid_case, case_col].nunique()),
        "events": int(len(frame)),
        "activities": int(frame.loc[valid_activity, activity_col].nunique()),
        "cases_with_valid_timestamps": int(frame.loc[valid_case & valid_time, case_col].nunique()),
        "notes": notes,
        "quality_frame": quality,
    }


def activity_counts(frame: pd.DataFrame, activity_col: str) -> pd.DataFrame:
    return (frame[activity_col].dropna().astype(str).value_counts()
            .rename_axis("activity").reset_index(name="count"))


def transition_counts(frame: pd.DataFrame, case_col: str, activity_col: str, time_col: str) -> pd.DataFrame:
    work = frame[[case_col, activity_col, time_col]].copy()
    work["_timestamp"] = _timestamps(work, time_col)
    work = work.dropna(subset=[case_col, activity_col, "_timestamp"])
    work = work.sort_values([case_col, "_timestamp"], kind="stable")
    work["_next"] = work.groupby(case_col)[activity_col].shift(-1)
    pairs = work.dropna(subset=["_next"])
    if pairs.empty:
        return pd.DataFrame(columns=["from_activity", "to_activity", "count"])
    return (pairs.groupby([activity_col, "_next"]).size().reset_index(name="count")
            .rename(columns={activity_col: "from_activity", "_next": "to_activity"})
            .sort_values("count", ascending=False))
