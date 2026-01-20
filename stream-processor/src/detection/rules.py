"""
Rule definitions for MVP malicious detection.

Rules are intentionally simple and explainable.
"""

SQLI_PATTERNS = [
    r"(?i)\bunion\b.*\bselect\b",
    r"(?i)\binformation_schema\b",
    r"(?i)\bor\s+1=1\b",
    r"(?i)\bsleep\(",
    r"(?i)\/\*.*\*\/",
    r"(?i)--",
]

XSS_PATTERNS = [
    r"(?i)<script",
    r"(?i)javascript:",
    r"(?i)\bonerror=",
    r"(?i)\bonload=",
]

TRAVERSAL_PATTERNS = [
    r"\.\./",
    r"(?i)%2e%2e%2f",
    r"(?i)/etc/passwd",
]

SENSITIVE_PATHS = [
    "/.env",
    "/phpmyadmin",
    "/xmlrpc.php",
    "/wp-login.php",
    "/wp-admin",
]

SCANNER_UA = [
    r"(?i)\bsqlmap\b",
    r"(?i)\bnikto\b",
    r"(?i)\bnmap\b",
    r"(?i)\bacunetix\b",
    r"(?i)\bwpscan\b",
]