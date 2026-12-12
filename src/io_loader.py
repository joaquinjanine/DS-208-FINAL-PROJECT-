"""Raw data ingestion utilities for listings.csv."""

import io
from pathlib import Path
import pandas as pd


def load_raw_listings(filepath: str | Path = "data/raw/listings.csv") -> pd.DataFrame:
    """Load the raw listings CSV while stripping non-CSV binary wrapper bytes.

    The raw export contains protobuf/Drive wrapper bytes before the
    ``listing_id,source_id`` header and trailing metadata bytes after the
    final record. This function locates the clean UTF-8 CSV payload without
    modifying the source file on disk.

    Args:
        filepath: Path to the untouched raw CSV file in ``data/raw/``.

    Returns:
        A ``pandas.DataFrame`` containing the 5,515 raw nationwide listings.

    Raises:
        FileNotFoundError: If ``filepath`` does not exist.
        ValueError: If the expected CSV header cannot be located in the file.
    """
    path = Path(filepath)
    if not path.exists():
        raise FileNotFoundError(f"Raw data file not found at: {path}")

    raw_bytes = path.read_bytes()
    header_marker = b"listing_id,source_id"
    start_idx = raw_bytes.find(header_marker)
    if start_idx == -1:
        raise ValueError("Could not locate 'listing_id,source_id' header in raw file.")

    end_marker = b"\xb8\x01\x03\xc2\x01"
    end_idx = raw_bytes.find(end_marker, start_idx)
    if end_idx == -1:
        end_idx = len(raw_bytes)

    csv_text = raw_bytes[start_idx:end_idx].decode("utf-8", errors="replace")
    return pd.read_csv(io.StringIO(csv_text))
