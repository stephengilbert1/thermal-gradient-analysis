# file_index.py
import pandas as pd
from pathlib import Path

def build_file_index(data_root: Path, file_name: str) -> pd.DataFrame:
    """Index every file_name under data_root, tagging month + transformer folder.

    Used as a standalone sanity check before loading — confirms full
    coverage across the month/transformer grid without reading any
    actual readings.
    """
    rows = []
    for f in data_root.rglob(file_name):
        rows.append({
            "path":                str(f.relative_to(data_root)),
            "transformer_folder":  f.parent.name,
            "month_folder":        f.parent.parent.name,
        })
    return pd.DataFrame(rows)