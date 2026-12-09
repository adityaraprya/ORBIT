from __future__ import annotations

from pathlib import Path
import pandas as pd


def load_event_log(source) -> pd.DataFrame:
    """Load CSV or XES event logs into a tabular DataFrame.

    CSV is read as strings initially to avoid silently coercing identifiers.
    XES parsing uses PM4Py and returns its event DataFrame.
    """
    name = getattr(source, "name", str(source))
    suffix = Path(name).suffix.lower()

    if suffix == ".csv":
        return pd.read_csv(source, dtype_backend="numpy_nullable")
    if suffix in {".xes", ".gz"} or name.lower().endswith(".xes.gz"):
        try:
            import pm4py
        except ImportError as exc:
            raise RuntimeError("Install pm4py to read XES files.") from exc
        return pm4py.read_xes(source)
    raise ValueError("Unsupported file. Upload a CSV or XES event log.")
