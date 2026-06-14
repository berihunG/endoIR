
import requests
from bs4 import BeautifulSoup
from urllib.parse import quote_plus

def search_web(query, max_results=5):
    try:
        url = f"https://duckduckgo.com/html/?q={quote_plus(query)}"
        headers = {"User-Agent": "Mozilla/5.0"}
        response = requests.get(url, headers=headers, timeout=8)
        soup = BeautifulSoup(response.text, "html.parser")
        results = []
        for result in soup.select(".result")[:max_results]:
            title_el = result.select_one(".result__title")
            link_el = result.select_one(".result__a")
            snippet_el = result.select_one(".result__snippet")
            if title_el and link_el:
                results.append({
                    "title": title_el.get_text(" ", strip=True),
                    "url": link_el.get("href", ""),
                    "snippet": snippet_el.get_text(" ", strip=True) if snippet_el else "",
                    "source_type": "Website"
                })
        if results:
            return results
    except Exception:
        pass
    return [{"title": f"Website result for: {query}", "url": "https://example.com", "snippet": "Demo fallback result. Internet or live web search may be unavailable.", "source_type": "Website"}]

def search_semantic_scholar(query, max_results=5):
    try:
        url = "https://api.semanticscholar.org/graph/v1/paper/search"
        params = {"query": query, "limit": max_results, "fields": "title,abstract,year,authors,url"}
        response = requests.get(url, params=params, timeout=10)
        data = response.json()
        results = []
        for paper in data.get("data", []):
            authors = ", ".join([a.get("name", "") for a in paper.get("authors", [])[:3]])
            results.append({"title": paper.get("title", "Untitled Paper"), "url": paper.get("url", ""), "snippet": paper.get("abstract") or "No abstract available.", "year": paper.get("year", ""), "authors": authors, "source_type": "Research Paper"})
        if results:
            return results
    except Exception:
        pass
    return [{"title": f"Research paper result for: {query}", "url": "https://www.semanticscholar.org/", "snippet": "Demo fallback result. Live academic search may be unavailable.", "year": "", "authors": "", "source_type": "Research Paper"}]

def search_openalex(query, max_results=5):
    try:
        url = "https://api.openalex.org/works"
        params = {"search": query, "per-page": max_results}
        response = requests.get(url, params=params, timeout=10)
        data = response.json()
        results = []
        for work in data.get("results", []):
            title = work.get("title", "Untitled Work")
            year = work.get("publication_year", "")
            source = ((work.get("primary_location", {}) or {}).get("source", {}) or {})
            results.append({"title": title, "url": work.get("id", ""), "snippet": f"Publication year: {year}. Source: {source.get('display_name', 'Unknown')}", "year": year, "authors": "", "source_type": "OpenAlex Repository"})
        if results:
            return results
    except Exception:
        pass
    return [{"title": f"Repository result for: {query}", "url": "https://openalex.org/", "snippet": "Demo fallback result. Live repository search may be unavailable.", "year": "", "authors": "", "source_type": "Repository"}]
