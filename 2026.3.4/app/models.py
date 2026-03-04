from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class Paper:
    id: str
    title: str
    summary: str
    published: datetime
    updated: datetime
    authors: list[str]
    categories: list[str]
    arxiv_url: str
    pdf_url: str
