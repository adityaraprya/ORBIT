from __future__ import annotations

import gzip
from io import BytesIO

import pandas as pd

from orbit.ingestion.loader import load_event_log


XES = b"""<?xml version="1.0" encoding="UTF-8" ?>
<log xes.version="1.0" xmlns="http://www.xes-standard.org/">
  <trace>
    <string key="concept:name" value="CASE-1"/>
    <event>
      <string key="concept:name" value="Accepted"/>
      <date key="time:timestamp" value="2024-01-01T00:00:00.000+00:00"/>
    </event>
    <event>
      <string key="concept:name" value="Completed"/>
      <date key="time:timestamp" value="2024-01-01T01:00:00.000+00:00"/>
    </event>
  </trace>
</log>
"""


class NamedUpload(BytesIO):
    def __init__(self, name: str, payload: bytes):
        super().__init__(payload)
        self.name = name


def test_load_plain_xes_returns_dataframe():
    frame = load_event_log(NamedUpload("sample.xes", XES))

    assert isinstance(frame, pd.DataFrame)
    assert len(frame) == 2
    assert set(frame["concept:name"]) == {"Accepted", "Completed"}
    assert frame["case:concept:name"].nunique() == 1


def test_load_gzipped_xes_returns_dataframe():
    compressed = gzip.compress(XES)
    frame = load_event_log(NamedUpload("sample.xes.gz", compressed))

    assert isinstance(frame, pd.DataFrame)
    assert len(frame) == 2
    assert frame["case:concept:name"].nunique() == 1


def test_load_xes_restores_file_cursor():
    upload = NamedUpload("sample.xes", XES)
    upload.seek(7)

    load_event_log(upload)

    assert upload.tell() == 7


def test_load_csv_keeps_column_names_and_rows():
    upload = NamedUpload(
        "sample.csv",
        b"case_id,activity,timestamp\nC1,Open,2024-01-01T00:00:00Z\n",
    )
    frame = load_event_log(upload)

    assert list(frame.columns) == ["case_id", "activity", "timestamp"]
    assert len(frame) == 1
