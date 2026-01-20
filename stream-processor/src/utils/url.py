"""
URL utilities: split request target into path and query.
"""

from typing import Optional, Tuple
from urllib.parse import urlsplit


def split_path_query(request_target: str) -> Tuple[str, Optional[str]]:
    """
    Splits a request target like "/path?x=1" into ("/path", "x=1").
    """
    parts = urlsplit(request_target)
    path = parts.path or "/"
    query = parts.query if parts.query else None
    return path, query