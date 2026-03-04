from __future__ import annotations

import json
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .models import Paper


def _dt_to_iso(dt: datetime) -> str:
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc).isoformat()


def _dt_from_iso(value: str) -> datetime:
    # datetime.fromisoformat supports offsets; ensure tz-aware.
    dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def cache_path() -> Path:
    return Path("data") / "cache.json"


def load_cache() -> dict[str, Any] | None:
    p = cache_path()
    if not p.exists():
        return None
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return None


def save_cache(payload: dict[str, Any]) -> None:
    p = cache_path()
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def papers_to_json(papers: list[Paper]) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for p in papers:
        d = asdict(p)
        d["published"] = _dt_to_iso(p.published)
        d["updated"] = _dt_to_iso(p.updated)
        out.append(d)
    return out


def papers_from_json(items: list[dict[str, Any]]) -> list[Paper]:
    out: list[Paper] = []
    for it in items:
        out.append(
            Paper(
                id=str(it.get("id", "")),
                title=str(it.get("title", "")),
                summary=str(it.get("summary", "")),
                published=_dt_from_iso(str(it.get("published"))),
                updated=_dt_from_iso(str(it.get("updated"))),
                authors=list(it.get("authors", []) or []),
                categories=list(it.get("categories", []) or []),
                arxiv_url=str(it.get("arxiv_url", "")),
                pdf_url=str(it.get("pdf_url", "")),
            )
        )
    return out

