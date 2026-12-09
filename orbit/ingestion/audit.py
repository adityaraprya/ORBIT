from __future__ import annotations

import argparse
from pathlib import Path
import pandas as pd


def audit_csv(path: str, case_col: str | None = None, activity_col: str | None = None,
              time_col: str | None = None) -> dict:
    frame = pd.read_csv(path, dtype_backend="numpy_nullable")
    report = {
        "file": str(path),
        "rows": int(len(frame)),
        "columns": int(len(frame.columns)),
        "column_names": list(map(str, frame.columns)),
        "duplicate_rows": int(frame.duplicated().sum()),
        "missing_by_column": {str(k): int(v) for k, v in frame.isna().sum().items()},
    }
    if case_col and case_col in frame:
        report["distinct_cases"] = int(frame[case_col].nunique(dropna=True))
    if activity_col and activity_col in frame:
        report["distinct_activities"] = int(frame[activity_col].nunique(dropna=True))
    if time_col and time_col in frame:
        parsed = pd.to_datetime(frame[time_col], errors="coerce", utc=True)
        report["unparseable_timestamps"] = int(parsed.isna().sum())
        report["min_timestamp"] = str(parsed.min()) if parsed.notna().any() else None
        report["max_timestamp"] = str(parsed.max()) if parsed.notna().any() else None
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description="Audit a CSV event log without modifying it.")
    parser.add_argument("--input", required=True, help="Path to source CSV")
    parser.add_argument("--case-col")
    parser.add_argument("--activity-col")
    parser.add_argument("--time-col")
    args = parser.parse_args()
    import json
    print(json.dumps(audit_csv(args.input, args.case_col, args.activity_col, args.time_col), indent=2))


if __name__ == "__main__":
    main()
