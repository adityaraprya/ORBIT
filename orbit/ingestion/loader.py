from __future__ import annotations

from pathlib import Path
import tempfile
import pandas as pd


def load_event_log(source) -> pd.DataFrame:
    """Load CSV or XES/XES.GZ event logs without modifying source data."""
    name = getattr(source, "name", str(source))
    lower_name = name.lower()
    suffix = Path(name).suffix.lower()

    if suffix == ".csv":
        return pd.read_csv(source, dtype_backend="numpy_nullable")

    if suffix == ".xes" or lower_name.endswith(".xes.gz"):
        try:
            import pm4py
        except ImportError as exc:
            raise RuntimeError("Install pm4py to read XES files.") from exc

        staged_suffix = ".xes.gz" if lower_name.endswith(".xes.gz") else ".xes"
        with tempfile.NamedTemporaryFile(suffix=staged_suffix) as temp:
            if hasattr(source, "getvalue"):
                temp.write(source.getvalue())
            else:
                position = source.tell() if hasattr(source, "tell") else None
                if hasattr(source, "seek"):
                    source.seek(0)
                temp.write(source.read())
                if position is not None and hasattr(source, "seek"):
                    source.seek(position)
            temp.flush()
            return pm4py.read_xes(temp.name)

    raise ValueError("Unsupported file. Upload a CSV or XES/XES.GZ event log.")
