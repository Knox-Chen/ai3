from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Iterable

import feedparser
import httpx
from dateutil import parser as date_parser

from .models import Paper


ARXIV_API_URL = "https://export.arxiv.org/api/query"


def _build_search_query(categories: Iterable[str]) -> str:
    cats = [c.strip() for c in categories if c.strip()]
    if not cats:
        cats = ["cs.AI", "cs.LG", "stat.ML"]
    return " OR ".join([f"cat:{c}" for c in cats])


def _to_dt(value: str) -> datetime:
    # arXiv feed timestamps are ISO-like; use dateutil for robustness.
    dt = date_parser.parse(value)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def _paper_from_entry(entry) -> Paper:
    arxiv_url = entry.get("link", "")
    pdf_url = ""
    for l in entry.get("links", []) or []:
        if l.get("type") == "application/pdf":
            pdf_url = l.get("href", "")
            break
    if not pdf_url and arxiv_url:
        pdf_url = arxiv_url.replace("/abs/", "/pdf/") + ".pdf"

    authors = [a.get("name", "").strip() for a in (entry.get("authors", []) or []) if a.get("name")]
    categories = [t.get("term", "").strip() for t in (entry.get("tags", []) or []) if t.get("term")]

    return Paper(
        id=str(entry.get("id", "")).strip(),
        title=str(entry.get("title", "")).replace("\n", " ").strip(),
        summary=str(entry.get("summary", "")).strip(),
        published=_to_dt(entry.get("published", "")),
        updated=_to_dt(entry.get("updated", entry.get("published", ""))),
        authors=authors,
        categories=categories,
        arxiv_url=arxiv_url,
        pdf_url=pdf_url,
    )


async def fetch_recent_papers(
    *,
    categories: list[str],
    max_results: int,
    days: int = 7,
    timeout_s: float = 20.0,
) -> tuple[list[Paper], dict]:
    """
    Fetch recent papers from arXiv API and filter to last `days` by published time.

    Returns (papers, meta).
    """
    max_results = max(1, min(int(max_results), 200))
    search_query = _build_search_query(categories)

    params = {
        "search_query": search_query,
        "sortBy": "submittedDate",
        "sortOrder": "descending",
        "start": 0,
        "max_results": max_results,
    }

    async with httpx.AsyncClient(timeout=timeout_s, headers={"User-Agent": "weekly-ai-research-local/1.0"}) as client:
        resp = await client.get(ARXIV_API_URL, params=params)
        resp.raise_for_status()
        feed = feedparser.parse(resp.text)

    now = datetime.now(timezone.utc)
    since = now - timedelta(days=days)

    papers: list[Paper] = []
    for entry in feed.entries or []:
        try:
            p = _paper_from_entry(entry)
        except Exception:
            continue
        if p.published >= since:
            papers.append(p)

    meta = {
        "source": "arXiv API",
        "query": search_query,
        "max_results": max_results,
        "days": days,
        "fetched_at": now.isoformat(),
        "since": since.isoformat(),
    }
    return papers, meta

