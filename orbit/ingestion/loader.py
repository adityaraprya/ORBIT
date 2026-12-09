from __future__ import annotations

from pathlib import Path
import gzip
import tempfile

import pandas as pd


def load_event_log(source) -> pd.DataFrame:
    """Load CSV or XES/XES.GZ event logs as a pandas DataFrame."""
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

        # Read the upload once, preserving its cursor when it is file-like.
        if hasattr(source, "getvalue"):
            payload = source.getvalue()
        else:
            position = source.tell() if hasattr(source, "tell") else None
            if hasattr(source, "seek"):
                source.seek(0)
            payload = source.read()
            if position is not None and hasattr(source, "seek"):
                source.seek(position)

        # Decompress explicitly so behaviour does not depend on PM4Py's
        # handling of a .xes.gz filename or importer variant.
        if lower_name.endswith(".xes.gz"):
            payload = gzip.decompress(payload)

        with tempfile.NamedTemporaryFile(suffix=".xes") as temp:
            temp.write(payload)
            temp.flush()
            # The dashboard and analytics modules require a DataFrame, not
            # PM4Py's legacy EventLog object.
            return pm4py.read_xes(
                temp.name, return_legacy_log_object=False
            )

    raise ValueError("Unsupported file. Upload a CSV or XES/XES.GZ event log.")
