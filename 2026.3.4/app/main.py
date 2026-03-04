from __future__ import annotations

from datetime import datetime, timezone

from fastapi import FastAPI, Query, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from .arxiv import fetch_recent_papers
from .cache import load_cache, papers_from_json, papers_to_json, save_cache
from .summarize import make_weekly_summary


app = FastAPI(title="Weekly AI Research (Local)")

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")


def _split_csv(value: str | None) -> list[str]:
    if not value:
        return []
    return [x.strip() for x in value.split(",") if x.strip()]


@app.get("/", response_class=HTMLResponse)
async def index(
    request: Request,
    categories: str = Query(default="cs.AI,cs.LG,stat.ML", description="Comma-separated arXiv categories"),
    max_results: int = Query(default=50, ge=1, le=200),
    force_refresh: bool = Query(default=False),
):
    cats = _split_csv(categories)

    cache = None if force_refresh else load_cache()
    if cache and cache.get("params") == {"categories": cats, "max_results": max_results}:
        papers = papers_from_json(cache.get("papers", []) or [])
        meta = cache.get("meta", {}) or {}
        from_cache = True
    else:
        papers, meta = await fetch_recent_papers(categories=cats, max_results=max_results, days=7)
        save_cache(
            {
                "params": {"categories": cats, "max_results": max_results},
                "meta": meta,
                "papers": papers_to_json(papers),
                "saved_at": datetime.now(timezone.utc).isoformat(),
            }
        )
        from_cache = False

    weekly = make_weekly_summary(papers)

    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "papers": papers,
            "weekly": weekly,
            "meta": meta,
            "from_cache": from_cache,
            "categories": ",".join(cats),
            "max_results": max_results,
            "force_refresh": force_refresh,
        },
    )


@app.get("/refresh")
async def refresh(
    categories: str = Query(default="cs.AI,cs.LG,stat.ML"),
    max_results: int = Query(default=50, ge=1, le=200),
):
    url = f"/?categories={categories}&max_results={max_results}&force_refresh=true"
    return RedirectResponse(url=url, status_code=302)

