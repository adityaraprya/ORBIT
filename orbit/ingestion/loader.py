from __future__ import annotations

from pathlib import Path
import tempfile
import pandas as pd


def load_event_log(source) -> pd.DataFrame:
    """Load CSV or XES event logs into a DataFrame without changing source data."""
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

        # PM4Py's XES importer expects a filesystem path. Streamlit uploads are
        # file-like, so stage the uploaded bytes in a temporary file.
        suffixes = ".xes.gz" if lower_name.endswith(".xes.gz") else ".xes"
        with tempfile.NamedTemporaryFile(suffix=suffixes) as temp:
            if hasattr(source, "getvalue"):
                temp.write(source.getvalue())
            else:
                current = source.tell() if hasattr(source, "tell") else None
                if hasattr(source, "seek"):
                    source.seek(0)
                temp.write(source.read())
                if current is not None and hasattr(source, "seek"):
                    source.seek(current)
            temp.flush()
            return pm4py.read_xes(temp.name)

    raise ValueError("Unsupported file. Upload a CSV or XES/XES.GZ event log.")
