import asyncio
from dataclasses import asdict

import httpx

from scanner_engine.checks import (
    check_reflected_xss,
    check_security_headers,
    check_sensitive_paths,
    check_sqli_indicators,
    check_tls,
)
from scanner_engine.crawler import crawl_site
from scanner_engine.safety import ensure_safe_target
from scanner_engine.types import RawFinding


async def run_scan(target_url: str, timeout_seconds: int, max_pages: int, concurrency: int) -> list[dict]:
    ensure_safe_target(target_url)
    limits = httpx.Limits(max_keepalive_connections=concurrency, max_connections=concurrency)
    timeout = httpx.Timeout(timeout_seconds)

    async with httpx.AsyncClient(timeout=timeout, limits=limits, headers={"User-Agent": "AegisScan/1.0"}) as client:
        pages = await crawl_site(target_url, client, max_pages=max_pages)
        if target_url not in pages:
            pages.append(target_url)

        findings: list[RawFinding] = []
        findings.extend(await check_sensitive_paths(target_url, client))

        sem = asyncio.Semaphore(concurrency)

        async def scan_page(page: str) -> list[RawFinding]:
            async with sem:
                result: list[RawFinding] = []
                result.extend(await check_tls(page, client))
                result.extend(await check_security_headers(page, client))
                result.extend(await check_reflected_xss(page, client))
                result.extend(await check_sqli_indicators(page, client))
                return result

        chunks = await asyncio.gather(*(scan_page(page) for page in pages), return_exceptions=True)
        for chunk in chunks:
            if isinstance(chunk, Exception):
                continue
            findings.extend(chunk)

    dedup: dict[tuple[str, str], RawFinding] = {}
    for finding in findings:
        key = (finding.finding_type, finding.endpoint)
        if key not in dedup or dedup[key].indicator < finding.indicator:
            dedup[key] = finding

    return [asdict(item) for item in dedup.values()]
