import httpx
import trafilatura

HEADERS = {"User-Agent": "Mozilla/5.0 (CiteScout research bot)"}


def fetch_text(url: str, timeout: float = 10.0) -> str:
    """URL se clean article text. Fail hone pe khaali string (crash nahi)."""
    try:
        resp = httpx.get(url, headers=HEADERS, timeout=timeout, follow_redirects=True)
        resp.raise_for_status()
    except httpx.HTTPError:
        return ""
    return trafilatura.extract(resp.text) or ""