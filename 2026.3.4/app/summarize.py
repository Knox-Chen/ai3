from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass
from typing import Iterable

from .models import Paper


_SENT_SPLIT = re.compile(r"(?<=[.!?。！？])\s+")
_WORD = re.compile(r"[A-Za-z][A-Za-z0-9_\-]+|[\u4e00-\u9fff]+")


@dataclass(frozen=True)
class WeeklySummary:
    headline: str
    bullets: list[str]
    keywords: list[str]


def _sentences(text: str) -> list[str]:
    t = " ".join((text or "").split())
    if not t:
        return []
    parts = _SENT_SPLIT.split(t)
    return [p.strip() for p in parts if p.strip()]


def _tokens(text: str) -> list[str]:
    return [m.group(0).lower() for m in _WORD.finditer(text or "")]


def _top_keywords(texts: Iterable[str], k: int = 12) -> list[str]:
    c = Counter()
    for t in texts:
        for tok in _tokens(t):
            if len(tok) <= 2:
                continue
            c[tok] += 1
    return [w for w, _ in c.most_common(k)]


def _score_sentence(sent: str, word_weights: dict[str, float]) -> float:
    toks = _tokens(sent)
    if not toks:
        return 0.0
    score = 0.0
    for t in toks:
        score += word_weights.get(t, 0.0)
    # Prefer concise, information-dense sentences
    return score / math.sqrt(len(toks))


def make_weekly_summary(papers: list[Paper], max_bullets: int = 8) -> WeeklySummary:
    if not papers:
        return WeeklySummary(
            headline="本周暂无抓取到符合条件的新论文",
            bullets=["你可以尝试扩大分类范围或提高 max_results。"],
            keywords=[],
        )

    texts = []
    for p in papers:
        texts.append(p.title)
        texts.append(p.summary)

    keywords = _top_keywords(texts, k=12)

    # Build lightweight TF weights.
    tf = Counter()
    for t in texts:
        tf.update(_tokens(t))
    total = sum(tf.values()) or 1
    word_weights = {w: cnt / total for w, cnt in tf.items() if len(w) > 2}

    # Candidate sentences from abstracts.
    candidates: list[tuple[float, str]] = []
    for p in papers:
        for s in _sentences(p.summary)[:8]:
            if len(s) < 40:
                continue
            candidates.append((_score_sentence(s, word_weights), s))

    candidates.sort(key=lambda x: x[0], reverse=True)

    bullets: list[str] = []
    seen = set()
    for _, s in candidates:
        key = s.lower()
        if key in seen:
            continue
        seen.add(key)
        bullets.append(s)
        if len(bullets) >= max(3, min(max_bullets, 12)):
            break

    headline = f"本周 AI 论文速览：{len(papers)} 篇（基于 arXiv 最近 7 天）"
    return WeeklySummary(headline=headline, bullets=bullets or ["本周论文摘要较短，已收集列表供你逐篇阅读。"], keywords=keywords)

