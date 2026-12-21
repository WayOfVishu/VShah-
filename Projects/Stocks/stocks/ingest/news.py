"""Text providers -- DS2 (news baseline), DS3 (recent news + community).

    GdeltProvider      no key, the default. Worldwide news index, 2015-present.
    NewsApiProvider    keyed. DS3 only -- the free tier caps at 30 days back.
    RedditProvider     keyed. Community sentiment for DS3.
    SyntheticTextProvider  offline fallback.

**The archive problem, which shapes every choice here.** DS2 needs articles
from 12 to 2 months ago. NewsAPI's free tier stops at 30 days, most others at
7. GDELT is the default because it is the one free source that indexes back to
2015, which is what makes the historical walk-forward sweep possible.

**What GDELT does and does not give you.** Article *metadata* -- URL, title,
date, source, tone -- not article *bodies*. The default here is metadata-only;
`fetch_full_text=True` is opt-in. Headlines are dense with sentiment, and GDELT
ships its own tone score per article.

SCAFFOLD: `__init__` and `available()` are wired so the registry can be built.
Every fetch body and helper is pseudocode for you.
"""

from __future__ import annotations

import hashlib
import logging
import re
import time
from datetime import date, datetime, timedelta, timezone

import numpy as np

from ..windows import DateWindow
from .base import BaseProvider, DiskCache, Document, ProviderError, RateLimiter

log = logging.getLogger(__name__)

__all__ = ["GdeltProvider", "NewsApiProvider", "RedditProvider", "SyntheticTextProvider"]

# GDELT publishes no rate limit and sends no Retry-After header -- it simply
# starts returning 429, and keeps doing so for some minutes after you stop.
# Five seconds empirically survives a sustained sweep; 1.2s did not, and the
# failure was quiet (every chunk 429s and the bundle completes with zero docs).
MIN_INTERVAL = 5.0


def _doc_id(*parts: str) -> str:
    # Pseudocode: first 16 hex chars of sha1("|".join(parts))
    raise NotImplementedError("_doc_id")


def _gdelt_query(term: str) -> str:
    """Quote a bare search term; pass a formed boolean expression through.

    A bare ticker has to be quoted, or GDELT tokenises it. But
    `MacroTextProvider.combined_query()` already returns a quoted disjunction,
    and quoting *that* again makes GDELT match nothing -- silently.
    """
    # Pseudocode:
    #   t = term stripped
    #   if t starts with "(" or already contains a double quote: return t
    #   else return t wrapped in double quotes
    raise NotImplementedError("_gdelt_query")


class GdeltProvider(BaseProvider):
    """GDELT DOC 2.0 API. Default provider for DS2, DS3, and DS5.

    Two API quirks, both producing silent wrong answers:

    1. A query is capped at 250 records, applied *after* sorting. So
       `fetch_documents` chunks the window into `chunk_days` slices for even
       coverage across the window.
    2. `tone` is GDELT's own sentiment score (roughly -10 to +10 in practice),
       carried into `Document.score` as a free sanity check.
    """

    name = "gdelt"
    kind = "news"
    BASE_URL = "https://api.gdeltproject.org/api/v2/doc/doc"
    CHUNK_DAYS = 21

    def __init__(self, cache: DiskCache | None = None, fetch_full_text: bool = False,
                 chunk_days: int | None = None, min_interval: float = MIN_INTERVAL,
                 max_retries: int = 3) -> None:
        super().__init__(cache)
        self.fetch_full_text = fetch_full_text
        # Every call costs at least `min_interval` seconds, and a bundle makes
        # ~20, so chunk size is the main lever on sweep runtime.
        self.chunk_days = chunk_days or self.CHUNK_DAYS
        self.max_retries = max_retries
        self._limiter = RateLimiter(min_interval)

    def _get(self, params: dict):
        """One GDELT call, with backoff on 429."""
        # Pseudocode:
        #   for attempt in range(max_retries):
        #       limiter.wait()
        #       try:
        #           resp = requests.get(BASE_URL, params, timeout=30,
        #                               headers={"User-Agent": "stocks-research/0.1"})
        #           if 429: sleep(MIN_INTERVAL * 2**attempt), remember the error, retry
        #           raise_for_status(); return resp.json()
        #               (GDELT serves HTML error pages with status 200 -> json() can raise)
        #       except anything: remember it, sleep the same backoff
        #   raise ProviderError(f"gdelt request failed after {max_retries} attempts: ...")
        raise NotImplementedError("GdeltProvider._get")

    def available(self) -> bool:
        try:
            import requests  # noqa: F401
            return True
        except ImportError:
            return False

    def fetch_documents(self, query: str, window: DateWindow, limit: int = 500) -> list[Document]:
        # Pseudocode:
        #   cache hit (get_documents(name, kind, query, window))? return it
        #   per_chunk = clamp(limit // (window.days // chunk_days), 20, 250)
        #   walk cursor from window.start to window.end in chunk_days steps
        #   (stop early once limit docs are collected):
        #       payload = _get({query: f"{_gdelt_query(query)} sourcelang:english",
        #                       mode: "artlist", format: "json", maxrecords: per_chunk,
        #                       startdatetime/enddatetime: "%Y%m%d000000", sort: "hybridrel"})
        #       on ProviderError: log, count a failure, move to the next chunk
        #       for each article:
        #           published = _parse_gdelt_date(seendate); skip if None or outside window
        #           skip empty titles
        #           Document(doc_id=_doc_id(url, title), published, title,
        #                    text=_fetch_article_text(url) if fetch_full_text else "",
        #                    source=domain, kind="news", url, score=_safe_float(tone),
        #                    metadata={language, country})
        #   if EVERY chunk failed: raise ProviderError (never cache an empty
        #       rate-limited pull -- it poisons later runs)
        #   if some failed: log.warning that coverage is uneven
        #   clip_documents to window, cap at limit, cache, return
        raise NotImplementedError("GdeltProvider.fetch_documents")


class NewsApiProvider(BaseProvider):
    """NewsAPI.org. Keyed, **DS3 only**, and **off unless explicitly allowed**.

    *Technical.* The free tier serves the last 30 days, so a window starting
    earlier is refused rather than quietly truncated.

    *Contractual.* NewsAPI's Developer plan "may be used for development and
    testing in a development environment only". A hosted web app is
    production. Hence `available()` requires **both** a key and
    `NEWSAPI_ALLOW_NONPRODUCTION=true`. See `docs/api-terms.md`.
    """

    name = "newsapi"
    kind = "news"
    BASE_URL = "https://newsapi.org/v2/everything"
    FREE_TIER_DAYS = 30

    def __init__(self, api_key: str | None, cache: DiskCache | None = None,
                 allow_nonproduction: bool = False) -> None:
        super().__init__(cache)
        self.api_key = api_key
        self.allow_nonproduction = allow_nonproduction
        self._limiter = RateLimiter(1.0)

    def available(self) -> bool:
        if self.api_key and not self.allow_nonproduction:
            log.info(
                "NEWSAPI_API_KEY is set but NewsAPI stays disabled: its free plan is "
                "development-only and forbids production use. Set "
                "NEWSAPI_ALLOW_NONPRODUCTION=true if this is a dev environment. "
                "See docs/api-terms.md."
            )
        return bool(self.api_key and self.allow_nonproduction)

    def fetch_documents(self, query: str, window: DateWindow, limit: int = 500) -> list[Document]:
        # Pseudocode:
        #   oldest = today - FREE_TIER_DAYS; window.start before that -> ProviderError
        #       ("use the GDELT provider for anything older than 30 days")
        #   cache hit? return it
        #   no api_key -> ProviderError
        #   limiter.wait(); requests.get(BASE_URL, params={q, from, to, language: "en",
        #       sortBy: "publishedAt", pageSize: min(100, limit)},
        #       headers={"X-Api-Key": api_key}, timeout=30); failures -> ProviderError
        #   for each article: published = _parse_iso_date(publishedAt), skip if None
        #       Document(doc_id, published, title,
        #                text=description or content (content is truncated at 200 chars),
        #                source=source.name, kind="news", url)
        #   clip, cap, cache, return
        raise NotImplementedError("NewsApiProvider.fetch_documents")


class RedditProvider(BaseProvider):
    """Reddit via PRAW -- the "community perspective" half of DS3.

    **Hard limitation:** Reddit search cannot filter by date range, and
    Pushshift closed in 2023. So Reddit realistically serves **DS3 only**, and
    DS2's community half will be thin. `Document.kind` exists so the feature
    code can count news and community separately.

    `score` carries upvotes.
    """

    name = "reddit"
    kind = "community"
    SUBREDDITS = ("stocks", "investing", "wallstreetbets", "StockMarket", "SecurityAnalysis")

    def __init__(self, client_id: str | None, client_secret: str | None,
                 user_agent: str, cache: DiskCache | None = None) -> None:
        super().__init__(cache)
        self.client_id = client_id
        self.client_secret = client_secret
        self.user_agent = user_agent

    def available(self) -> bool:
        if not (self.client_id and self.client_secret):
            return False
        try:
            import praw  # noqa: F401
            return True
        except ImportError:
            return False

    def fetch_documents(self, query: str, window: DateWindow, limit: int = 500) -> list[Document]:
        # Pseudocode:
        #   cache hit? return it
        #   not available() -> ProviderError
        #   reddit = praw.Reddit(client_id, client_secret, user_agent, check_for_async=False)
        #   for each subreddit in SUBREDDITS (stop once limit reached):
        #       try:
        #           search(query, sort="new", time_filter="year", limit=limit // len(SUBREDDITS))
        #           for each post: published = UTC date of created_utc; skip outside window
        #               Document(doc_id=_doc_id(sub, post.id), published, title,
        #                        text=selftext[:20000], source=f"r/{sub}", kind="community",
        #                        url="https://reddit.com" + permalink, score=post.score,
        #                        metadata={num_comments, subreddit})
        #       except: log a warning (one dead subreddit must not kill DS3)
        #   clip, cap, cache, return
        raise NotImplementedError("RedditProvider.fetch_documents")


class SyntheticTextProvider(BaseProvider):
    """Deterministic fake documents. No network, always available.

    Sentiment here is **uncorrelated with the synthetic price series on
    purpose**: an end-to-end run on synthetic data should score at chance.
    """

    name = "synthetic"
    kind = "news"

    POSITIVE = [
        "{q} beat consensus estimates this quarter, with management raising full-year guidance.",
        "Analysts at three major banks upgraded {q} following stronger-than-expected margins.",
        "{q} announced a buyback programme, which the market read as a signal of confidence.",
        "Order backlog at {q} reached a multi-year high, easing concerns about demand.",
    ]
    NEGATIVE = [
        "{q} missed on revenue and withdrew its guidance for the second half.",
        "Regulatory scrutiny of {q} intensified after a filing disclosed an ongoing investigation.",
        "Two senior executives departed {q} this month, renewing questions about strategy.",
        "Margin compression at {q} continued as input costs outpaced pricing power.",
    ]
    NEUTRAL = [
        "{q} will report earnings later this month; consensus expects little change.",
        "Trading volume in {q} was in line with its three-month average.",
        "{q} confirmed the date of its annual shareholder meeting.",
        "Sector-wide moves accounted for most of the change in {q} this week.",
    ]

    def available(self) -> bool:
        return True

    def fetch_documents(self, query: str, window: DateWindow, limit: int = 500) -> list[Document]:
        # Pseudocode:
        #   rng seeded from (query upper-cased, window.start, window.end)
        #   n = min(limit, max(10, window.days * 2))    (~2 docs a day)
        #   offsets = n random day offsets inside the window, sorted
        #   for i, offset: published = window.start + offset; skip outside window
        #       bucket = POSITIVE / NEGATIVE / NEUTRAL with p = 0.35 / 0.25 / 0.40
        #       title = one random template from bucket, formatted with q=query
        #       text  = 2-5 random templates from bucket, joined with spaces
        #       Document(doc_id, published, title, text, source="synthetic.example",
        #                kind="community" if i % 4 == 0 else "news", url=None,
        #                score=normal(0, 3), metadata={"synthetic": True})
        raise NotImplementedError("SyntheticTextProvider.fetch_documents")


# --- helpers -------------------------------------------------------------


def _safe_float(value) -> float | None:
    # Pseudocode: float(value), or None on TypeError / ValueError
    raise NotImplementedError("_safe_float")


def _parse_gdelt_date(raw: str) -> date | None:
    """GDELT stamps are `YYYYMMDDTHHMMSSZ`, occasionally `YYYYMMDDHHMMSS`."""
    # Pseudocode: keep only digits; fewer than 8 -> None; parse first 8 as %Y%m%d; bad -> None
    raise NotImplementedError("_parse_gdelt_date")


def _parse_iso_date(raw: str | None) -> date | None:
    # Pseudocode: None if empty; datetime.fromisoformat (replace trailing "Z" with "+00:00")
    #   .date(); ValueError -> None
    raise NotImplementedError("_parse_iso_date")


def _fetch_article_text(url: str | None, timeout: int = 15) -> str:
    """Best-effort body scrape for `fetch_full_text=True`.

    Returns "" rather than raising -- a missing body should degrade that one
    document to title-only. For real bodies, consider `trafilatura`.
    """
    # Pseudocode:
    #   no url -> ""
    #   try: GET url (timeout, same User-Agent), parse with BeautifulSoup("html.parser")
    #        remove script/style/nav/header/footer/aside tags
    #        keep <p> texts longer than 40 chars, join with newlines, cap at 50,000 chars
    #   except: log.debug, return ""
    raise NotImplementedError("_fetch_article_text")
