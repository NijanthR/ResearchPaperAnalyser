import asyncio
import httpx
import requests
import os
import re
import time
from datetime import datetime
from urllib.parse import quote
import arxiv
from ddgs import DDGS
from app.agents.router import AgentState
from app.core.config import settings

os.environ["USE_TF"] = "0"

# Patch requests session to enforce default timeout of 4s
if not hasattr(requests.Session, "_patched"):
    requests.Session._patched = True
    _original_request = requests.Session.request
    def _patched_request(self, method, url, *args, **kwargs):
        if 'timeout' not in kwargs:
            kwargs['timeout'] = 4.0
        return _original_request(self, method, url, *args, **kwargs)
    requests.Session.request = _patched_request

# In-memory TTL Cache for fast repeated search queries
_SEARCH_CACHE: dict[str, tuple[float, list[dict]]] = {}
CACHE_TTL_SECONDS = 600  # 10 minutes
MAX_CACHE_ENTRIES = 200

def _get_cache(query: str):
    clean_key = re.sub(r'[^a-z0-9]', '', query.lower().strip())
    if not clean_key:
        return None
    if clean_key in _SEARCH_CACHE:
        cached_time, results = _SEARCH_CACHE[clean_key]
        if time.time() - cached_time < CACHE_TTL_SECONDS:
            return results
        else:
            del _SEARCH_CACHE[clean_key]
    return None

def _set_cache(query: str, results: list[dict]):
    clean_key = re.sub(r'[^a-z0-9]', '', query.lower().strip())
    if not clean_key:
        return
    if len(_SEARCH_CACHE) >= MAX_CACHE_ENTRIES:
        oldest_key = min(_SEARCH_CACHE.keys(), key=lambda k: _SEARCH_CACHE[k][0])
        del _SEARCH_CACHE[oldest_key]
    _SEARCH_CACHE[clean_key] = (time.time(), results)

def is_pdf_url(url: str) -> bool:
    if not url:
        return False
    url_lower = url.lower()
    clean_url = url_lower.split('?')[0].split('#')[0]
    return clean_url.endswith(".pdf") or "/pdf/" in url_lower or "/pdf?" in url_lower

def deduplicate_results(results: list[dict]) -> list[dict]:
    seen_titles = set()
    unique = []
    for r in results:
        title_lower = r.get("title", "").lower().strip()
        norm_title = re.sub(r'[^a-z0-9]', '', title_lower)
        if not norm_title or norm_title in seen_titles:
            continue
        seen_titles.add(norm_title)
        unique.append(r)
    return unique

def search_arxiv_sync(query: str) -> list[dict]:
    """Fetch research papers from arXiv API with fast response."""
    try:
        client = arxiv.Client(page_size=20, delay_seconds=0, num_retries=0)
        search = arxiv.Search(
            query=query,
            max_results=20,
            sort_by=arxiv.SortCriterion.Relevance
        )
        results = []
        for r in client.results(search):
            pdf_url = r.pdf_url
            if pdf_url:
                pdf_url = pdf_url.replace("http://", "https://")
            
            results.append({
                "title": r.title.replace("\n", " ").strip(),
                "authors": [a.name for a in r.authors],
                "year": r.published.year if r.published else datetime.now().year,
                "abstract": r.summary.replace("\n", " ").strip() if r.summary else "",
                "pdf_url": pdf_url or "",
                "source": "arXiv",
                "citation": 0,
                "doi": r.doi or ""
            })
        return results
    except Exception as e:
        print(f"arXiv search warning: {e}")
        return []

def search_ddg_sync(query: str) -> list[dict]:
    """Search DuckDuckGo with fallback for direct PDF links."""
    results = []
    try:
        search_query = f"{query} filetype:pdf"
        allowed_domains = ["arxiv.org", "openreview.net", "aclanthology.org", "thecvf.com", "pmlr.compiler", "neurips.cc"]
        forbidden_domains = ["linkedin.com", "youtube.com", "medium.com", "github.com", "facebook.com", "twitter.com"]
        
        with DDGS(timeout=3.0) as ddgs:
            for r in ddgs.text(search_query, max_results=15):
                href = r.get("href", "").lower()
                if any(fd in href for fd in forbidden_domains):
                    continue
                    
                is_pdf = is_pdf_url(href)
                is_trusted = any(domain in href for domain in allowed_domains)
                
                if not (is_pdf or is_trusted):
                    continue
                    
                results.append({
                    "title": r.get("title", "").replace("\n", " ").strip(),
                    "authors": ["Web Author"],
                    "year": datetime.now().year,
                    "abstract": r.get("body", "").replace("\n", " ").strip(),
                    "pdf_url": r.get("href", ""),
                    "source": "DuckDuckGo",
                    "citation": 0,
                    "doi": ""
                })
    except Exception as e:
        print(f"DDG search notice: {e}")
    return results

async def search_semantic_scholar(query: str, client: httpx.AsyncClient) -> list[dict]:
    """Search Semantic Scholar Graph API with strict fast timeout."""
    encoded_query = quote(query)
    url = f"https://api.semanticscholar.org/graph/v1/paper/search?query={encoded_query}&limit=20&fields=title,authors,abstract,openAccessPdf,citationCount,year,externalIds"
    headers = {}
    if settings.SEMANTIC_SCHOLAR_API_KEY:
        headers["x-api-key"] = settings.SEMANTIC_SCHOLAR_API_KEY
    try:
        response = await client.get(url, headers=headers, timeout=2.5)
        if response.status_code == 200:
            data = response.json()
            results = []
            for item in data.get("data", []):
                pdf = item.get("openAccessPdf")
                pdf_url = pdf.get("url") if pdf else ""
                
                if not pdf_url:
                    continue
                    
                doi = item.get("externalIds", {}).get("DOI", "")
                
                results.append({
                    "title": item.get("title", "").replace("\n", " ").strip(),
                    "authors": [a.get("name", "") for a in item.get("authors", [])],
                    "year": item.get("year") or datetime.now().year,
                    "abstract": (item.get("abstract") or "").replace("\n", " ").strip(),
                    "pdf_url": pdf_url,
                    "source": "Semantic Scholar",
                    "citation": item.get("citationCount", 0) or 0,
                    "doi": doi
                })
            return results
    except Exception as e:
        # Fast silent fallback
        pass
    return []

async def fetch_all_sources(query: str) -> list[dict]:
    """Fetch from all search sources concurrently with tight timeouts and caching."""
    if not query or not query.strip():
        return []
        
    # Check in-memory cache first
    cached = _get_cache(query)
    if cached is not None:
        return cached

    async with httpx.AsyncClient(timeout=4.0) as client:
        s2_task = search_semantic_scholar(query, client)
        arxiv_task = asyncio.wait_for(asyncio.to_thread(search_arxiv_sync, query), timeout=3.5)
        ddg_task = asyncio.wait_for(asyncio.to_thread(search_ddg_sync, query), timeout=3.0)
        
        results = await asyncio.gather(
            s2_task, arxiv_task, ddg_task,
            return_exceptions=True
        )
        
        all_papers = []
        for res in results:
            if isinstance(res, list):
                all_papers.extend(res)
                
        # Filter for valid PDF URLs and deduplicate
        pdf_papers = [p for p in all_papers if is_pdf_url(p.get("pdf_url"))]
        unique_papers = deduplicate_results(pdf_papers)
        
        # Sort by citations (highest first)
        unique_papers.sort(key=lambda p: p.get("citation", 0), reverse=True)
        
        # Cache results
        _set_cache(query, unique_papers)
        return unique_papers

def search_agent(state: AgentState) -> dict:
    """Synchronous agent wrapper for research graph workflow."""
    query = state.get("query")
    if not query:
        if state.get("messages"):
            query = state["messages"][-1].content
        else:
            query = ""
    
    try:
        all_papers = asyncio.run(fetch_all_sources(query))
    except Exception as e:
        print(f"Search agent execution error: {e}")
        all_papers = []
        
    if not all_papers:
        return {"results": {"search_results": [], "message": "No publicly accessible PDF research papers were found for this query."}}
        
    return {"results": {"search_results": all_papers}}
