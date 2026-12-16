"""Module D: web discovery and source-grounded legal research."""
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup
from ddgs import DDGS

# Curated starting points. Results are still checked and displayed individually.
LEGAL_DOMAINS = [
    "indiankanoon.org",
    "sci.gov.in",
    "main.sci.gov.in",
    "legislative.gov.in",
    "indiacode.nic.in",
    "egazette.nic.in",
    "nclt.gov.in",
]


def discover_sources(query: str, domains: list[str], max_results: int = 6) -> list[dict]:
    results = []
    seen = set()
    with DDGS() as ddgs:
        for domain in domains:
            search_query = f"site:{domain} {query}"
            try:
                hits = ddgs.text(search_query, max_results=2)
            except Exception:
                continue
            for hit in hits or []:
                url = hit.get("href") or hit.get("url")
                if not url or url in seen:
                    continue
                host = (urlparse(url).hostname or "").lower()
                if not any(host == d or host.endswith("." + d) for d in domains):
                    continue
                seen.add(url)
                results.append({
                    "title": hit.get("title", url),
                    "url": url,
                    "snippet": hit.get("body", ""),
                    "domain": host,
                })
                if len(results) >= max_results:
                    return results
    return results


def fetch_page(url: str, timeout: int = 15) -> str:
    headers = {"User-Agent": "LegalCaseAnalysisPrototype/0.1 (educational research)"}
    response = requests.get(url, headers=headers, timeout=timeout)
    response.raise_for_status()
    content_type = response.headers.get("Content-Type", "").lower()
    if "text/html" not in content_type and "application/xhtml" not in content_type:
        raise ValueError("The source did not return an HTML page.")
    soup = BeautifulSoup(response.text, "html.parser")
    for node in soup(["script", "style", "nav", "footer", "header", "noscript"]):
        node.decompose()
    text = soup.get_text(" ", strip=True)
    return " ".join(text.split())[:12000]


def conduct_research(query: str, domains: list[str], max_results: int = 6) -> dict:
    """Discover, fetch and synthesize accessible pages; preserve source URLs."""
    from .llm import generate

    sources = discover_sources(query, domains, max_results=max_results)
    fetched = []
    for source in sources:
        try:
            text = fetch_page(source["url"])
            if len(text) < 250:
                raise ValueError("Very little readable text was returned.")
            fetched.append({**source, "text": text})
        except Exception as exc:
            fetched.append({**source, "error": str(exc)})

    usable = [s for s in fetched if s.get("text")]
    if not usable:
        return {
            "answer": "I could not retrieve readable pages for this query. Try a different wording or source domain.",
            "sources": fetched,
        }

    context = "\n\n".join(
        f"SOURCE {i}: {s['title']}\nURL: {s['url']}\nCONTENT: {s['text']}"
        for i, s in enumerate(usable, 1)
    )
    prompt = f"""Prepare a concise legal research brief for this question:
{query}

Use only the source content below. Do not fabricate legal provisions, judgments,
dates, quotations or citations. If sources conflict or are incomplete, say so.
Distinguish what the sources expressly state from cautious interpretation.
Cite claims inline as [Source 1], [Source 2], etc. Mention when the available
sources are insufficient to reach a conclusion.

RETRIEVED SOURCES:
{context}"""
    answer = generate(
        prompt,
        system="You are a cautious legal research assistant. Provide research information, not legal advice.",
        timeout=240,
    )
    return {"answer": answer, "sources": fetched}
