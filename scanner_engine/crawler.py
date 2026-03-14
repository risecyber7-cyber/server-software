from collections import deque
from urllib.parse import urljoin, urlparse, urldefrag

import httpx
from bs4 import BeautifulSoup


def normalize_url(url: str) -> str:
    clean, _ = urldefrag(url)
    return clean.rstrip("/") if clean.endswith("/") else clean


async def crawl_site(base_url: str, client: httpx.AsyncClient, max_pages: int = 50) -> list[str]:
    base = urlparse(base_url)
    visited: set[str] = set()
    queue = deque([normalize_url(base_url)])

    while queue and len(visited) < max_pages:
        current = queue.popleft()
        if current in visited:
            continue

        try:
            response = await client.get(current, follow_redirects=True)
        except Exception:
            continue

        visited.add(current)
        if "text/html" not in response.headers.get("content-type", ""):
            continue

        soup = BeautifulSoup(response.text, "html.parser")
        for anchor in soup.find_all("a", href=True):
            next_url = normalize_url(urljoin(current, anchor["href"]))
            parsed = urlparse(next_url)
            if parsed.netloc == base.netloc and next_url not in visited:
                queue.append(next_url)

    return list(visited)
