"""
Time utilities: parsing Apache timestamps and producing ingestion timestamps.
"""

from datetime import datetime, timezone
from typing import Tuple


def now_iso_utc() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def apache_ts_to_iso_and_ms(ts_str: str) -> Tuple[str, int]:
    """
    Parses Apache timestamp such as: "17/Jan/2026:14:29:52 +0100"
    Returns ISO-8601 (UTC) and epoch milliseconds.
    """
    dt = datetime.strptime(ts_str, "%d/%b/%Y:%H:%M:%S %z")
    dt_utc = dt.astimezone(timezone.utc)
    iso = dt_utc.isoformat().replace("+00:00", "Z")
    ms = int(dt_utc.timestamp() * 1000)
    return iso, ms