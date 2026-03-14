from urllib.parse import urlencode, urlparse, parse_qs, urlunparse

import httpx

from scanner_engine.types import RawFinding


SECURITY_HEADERS = [
    "Content-Security-Policy",
    "X-Frame-Options",
    "X-Content-Type-Options",
    "Strict-Transport-Security",
]


async def check_security_headers(url: str, client: httpx.AsyncClient) -> list[RawFinding]:
    findings: list[RawFinding] = []
    try:
        response = await client.get(url)
    except Exception:
        return findings

    missing = [header for header in SECURITY_HEADERS if header not in response.headers]
    if missing:
        findings.append(
            RawFinding(
                finding_type="Missing Security Headers",
                endpoint=url,
                description="Important security headers are missing.",
                evidence=", ".join(missing),
                remediation="Add recommended security headers at reverse proxy/application level.",
                indicator=min(0.95, 0.3 + len(missing) * 0.12),
                status_code=response.status_code,
                response_length=len(response.text),
            )
        )
    return findings


async def check_reflected_xss(url: str, client: httpx.AsyncClient) -> list[RawFinding]:
    findings: list[RawFinding] = []
    parsed = urlparse(url)
    params = parse_qs(parsed.query)
    if not params:
        return findings

    payload = "<xss-test-marker>"
    mutated = {k: payload for k in params.keys()}
    query = urlencode(mutated, doseq=True)
    test_url = urlunparse(parsed._replace(query=query))

    try:
        response = await client.get(test_url)
    except Exception:
        return findings

    if payload in response.text:
        findings.append(
            RawFinding(
                finding_type="Reflected XSS Indicator",
                endpoint=test_url,
                description="Input reflected in response without sanitization indicators.",
                evidence=f"Payload marker reflected: {payload}",
                remediation="Apply output encoding and strict input validation.",
                indicator=0.78,
                status_code=response.status_code,
                response_length=len(response.text),
            )
        )
    return findings


async def check_sqli_indicators(url: str, client: httpx.AsyncClient) -> list[RawFinding]:
    findings: list[RawFinding] = []
    parsed = urlparse(url)
    params = parse_qs(parsed.query)
    if not params:
        return findings

    baseline = None
    try:
        base_resp = await client.get(url)
        baseline = base_resp.status_code, len(base_resp.text)
    except Exception:
        pass

    payload = "' OR '1'='1"
    mutated = {k: payload for k in params.keys()}
    query = urlencode(mutated, doseq=True)
    test_url = urlunparse(parsed._replace(query=query))

    try:
        response = await client.get(test_url)
    except Exception:
        return findings

    error_markers = ["sql syntax", "database error", "mysql", "postgresql", "sqlite"]
    body_lower = response.text.lower()
    has_error_marker = any(marker in body_lower for marker in error_markers)
    behavior_shift = False

    if baseline:
        status_changed = response.status_code != baseline[0]
        size_delta = abs(len(response.text) - baseline[1])
        behavior_shift = status_changed or size_delta > 500

    if has_error_marker or behavior_shift:
        findings.append(
            RawFinding(
                finding_type="SQL Injection Indicator",
                endpoint=test_url,
                description="Response behavior changed with SQL-like payload.",
                evidence=f"error_marker={has_error_marker}, behavior_shift={behavior_shift}",
                remediation="Use parameterized queries and server-side validation.",
                indicator=0.84 if has_error_marker else 0.68,
                status_code=response.status_code,
                response_length=len(response.text),
            )
        )
    return findings


async def check_tls(url: str, client: httpx.AsyncClient) -> list[RawFinding]:
    findings: list[RawFinding] = []
    parsed = urlparse(url)
    if parsed.scheme != "https":
        findings.append(
            RawFinding(
                finding_type="TLS Not Enforced",
                endpoint=url,
                description="Target does not use HTTPS for scanned endpoint.",
                evidence="scheme=http",
                remediation="Enforce HTTPS and redirect all HTTP traffic.",
                indicator=0.72,
                status_code=0,
                response_length=0,
            )
        )
    return findings


async def check_sensitive_paths(base_url: str, client: httpx.AsyncClient) -> list[RawFinding]:
    findings: list[RawFinding] = []
    paths = ["/.env", "/.git/config", "/debug", "/admin"]

    for path in paths:
        url = base_url.rstrip("/") + path
        try:
            response = await client.get(url)
        except Exception:
            continue

        if response.status_code == 200 and len(response.text) > 0:
            findings.append(
                RawFinding(
                    finding_type="Potential Sensitive Path Exposure",
                    endpoint=url,
                    description="Endpoint returned successful response for sensitive/common path.",
                    evidence=f"HTTP {response.status_code}, length={len(response.text)}",
                    remediation="Restrict access and disable unnecessary debug/admin endpoints.",
                    indicator=0.7,
                    status_code=response.status_code,
                    response_length=len(response.text),
                )
            )

    return findings
