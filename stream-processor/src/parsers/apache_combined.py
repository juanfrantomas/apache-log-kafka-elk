"""
Apache 'combined' log parser.

Default Apache combined format resembles:
%h %l %u [%t] "%r" %>s %b "%{Referer}i" "%{User-agent}i"
"""

import re
from dataclasses import dataclass
from typing import Optional


APACHE_COMBINED_RE = re.compile(
    r'^(?P<client_ip>\S+) \S+ \S+ \[(?P<ts>[^\]]+)\] '
    r'"(?P<method>\S+) (?P<request>\S+) (?P<protocol>[^"]+)" '
    r'(?P<status>\d{3}) (?P<bytes>\S+) '
    r'"(?P<referer>[^"]*)" "(?P<user_agent>[^"]*)"'
)


@dataclass(frozen=True)
class ApacheCombinedParsed:
    client_ip: str
    ts_raw: str
    method: str
    request_target: str
    protocol: str
    status: int
    bytes_sent: int
    referer: Optional[str]
    user_agent: Optional[str]


class ApacheCombinedParseError(ValueError):
    pass


def parse_apache_combined(line: str) -> ApacheCombinedParsed:
    m = APACHE_COMBINED_RE.match(line)
    if not m:
        raise ApacheCombinedParseError("apache_combined_parse_failed")

    gd = m.groupdict()

    bytes_str = gd["bytes"]
    bytes_sent = int(bytes_str) if bytes_str.isdigit() else 0

    referer = gd.get("referer") or None
    user_agent = gd.get("user_agent") or None

    return ApacheCombinedParsed(
        client_ip=gd["client_ip"],
        ts_raw=gd["ts"],
        method=gd["method"],
        request_target=gd["request"],
        protocol=gd["protocol"],
        status=int(gd["status"]),
        bytes_sent=bytes_sent,
        referer=referer,
        user_agent=user_agent,
    )