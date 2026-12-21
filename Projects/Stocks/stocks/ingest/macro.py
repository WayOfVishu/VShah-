"""Macro providers -- DS5, the political and global-economic backdrop (6 months).

DS5 has two halves, and they are different in kind:

    text     political/economic news, from GDELT with macro queries
    numeric  interest rates, inflation, unemployment, VIX, from FRED

The numeric half is not optional. The Chapter 8 SCL regression is *defined* on
excess returns, and excess returns need a risk-free rate: FRED's DGS3MO. When
FRED is unavailable, `constant_risk_free` supplies a flat fallback and the code
that uses it says so out loud rather than silently assuming zero.

SCAFFOLD: `__init__` and `available()` are wired so the registry can be built.
Every fetch body is pseudocode for you.
"""

from __future__ import annotations

import logging
from datetime import timedelta

import numpy as np
import pandas as pd

from ..config import DEFAULT_FRED_SERIES
from ..windows import DateWindow
from .base import BaseProvider, DiskCache, Document, ProviderError, RateLimiter
from .news import GdeltProvider, SyntheticTextProvider

log = logging.getLogger(__name__)

__all__ = [
    "FredProvider",
    "MacroTextProvider",
    "SyntheticMacroProvider",
    "constant_risk_free",
    "MACRO_QUERIES",
]

# The DS5 text queries. Broad on purpose: DS5 is the shared backdrop that moves
# every stock together (the Chapter 8 "common macro factor"). Company-specific
# terms here would duplicate DS2/DS3.
MACRO_QUERIES = (
    "federal reserve interest rates",
    "inflation consumer prices",
    "recession economic outlook",
    "trade tariffs policy",
    "geopolitical conflict markets",
    "unemployment labor market",
)


class FredProvider(BaseProvider):
    """Federal Reserve Economic Data. Keyed, free, no meaningful rate limit.

    Register at https://fredaccount.stlouisfed.org/apikeys.
    """

    name = "fred"
    BASE_URL = "https://api.stlouisfed.org/fred/series/observations"

    def __init__(self, api_key: str | None, cache: DiskCache | None = None) -> None:
        super().__init__(cache)
        self.api_key = api_key
        self._limiter = RateLimiter(0.3)

    def available(self) -> bool:
        return bool(self.api_key)

    def fetch_series(self, series_id: str, window: DateWindow) -> pd.Series:
        """One FRED series over the window, forward-filled to daily.

        Forward-fill, never interpolate: on 15 March the most recent *known* CPI
        is February's. Interpolating would use March's number before it existed.
        """
        # Pseudocode:
        #   cache hit (get_frame(name, "series", series_id, window))? return its first column
        #   no api_key -> ProviderError("FRED_API_KEY is not set")
        #   limiter.wait(); requests.get(BASE_URL, params={series_id, api_key,
        #       file_type: "json", observation_start, observation_end}, timeout=30)
        #   failures -> ProviderError
        #   obs = payload["observations"], empty -> ProviderError
        #   FRED marks missing values with a literal "." -> replace with NaN, to_numeric
        #   Series indexed by parsed date (index name "date"), named series_id, ffill()
        #   cache as a one-column frame, return
        raise NotImplementedError("FredProvider.fetch_series")

    def fetch_panel(self, window: DateWindow,
                    series_ids: tuple[str, ...] = DEFAULT_FRED_SERIES) -> pd.DataFrame:
        """All configured series as one daily frame. A failed series is skipped."""
        # Pseudocode:
        #   for each sid: try fetch_series, on ProviderError log a warning and skip
        #   none succeeded -> ProviderError("no FRED series could be fetched")
        #   return DataFrame(columns).ffill()
        raise NotImplementedError("FredProvider.fetch_panel")

    def risk_free_series(self, window: DateWindow, series_id: str = "DGS3MO") -> pd.Series:
        """The annual risk-free rate as a decimal, daily.

        FRED quotes DGS3MO in percent (4.35 means 4.35%). This /100 is the one
        place that conversion happens.
        """
        # Pseudocode: (fetch_series(series_id, window) / 100).rename("risk_free")
        raise NotImplementedError("FredProvider.risk_free_series")


class MacroTextProvider(BaseProvider):
    """The text half of DS5: political and economic news via GDELT.

    **Built to be cheap.** Six queries over 14-day chunks would be 78
    rate-limited calls per six-month window. Two changes bring it to ~6:

    1. **One OR query instead of six** -- GDELT accepts boolean queries.
    2. **Coarser chunks** (30 days) -- DS5 is a slow-moving backdrop.

    Results are deduplicated by URL: one Fed decision is covered by hundreds of
    outlets.
    """

    name = "macro_text"
    kind = "macro"
    CHUNK_DAYS = 30

    def __init__(self, gdelt: GdeltProvider | None = None, cache: DiskCache | None = None) -> None:
        super().__init__(cache)
        self.gdelt = gdelt or GdeltProvider(cache=cache, chunk_days=self.CHUNK_DAYS)

    def available(self) -> bool:
        return self.gdelt.available()

    @staticmethod
    def combined_query(queries: tuple[str, ...] = MACRO_QUERIES) -> str:
        """The six macro topics as one GDELT boolean disjunction.

        GDELT quotes phrases and ORs them inside parentheses:
        `("a b" OR "c d")`.
        """
        # Pseudocode: "(" + " OR ".join each query wrapped in double quotes + ")"
        raise NotImplementedError("MacroTextProvider.combined_query")

    def fetch_documents(self, query: str, window: DateWindow, limit: int = 500) -> list[Document]:
        """`query` is ignored -- DS5 is ticker-independent by design.

        The parameter keeps the `TextProvider` protocol uniform. Being
        ticker-independent also means every symbol at the same as-of date hits
        the same cache entry.
        """
        # Pseudocode:
        #   cache hit (get_documents(name, kind, "macro", window))? return it
        #   try: for each doc from self.gdelt.fetch_documents(combined_query(), window, limit):
        #            key = doc.url or doc.title; skip if seen
        #            doc.kind = "macro"; keep it
        #   except: log a warning (keep whatever was collected)
        #   sort by published, clip_documents to the window, cap at limit
        #   cache, return
        raise NotImplementedError("MacroTextProvider.fetch_documents")


class SyntheticMacroProvider(BaseProvider):
    """Offline DS5 -- synthetic macro text plus a plausible numeric panel."""

    name = "synthetic"
    kind = "macro"

    def __init__(self, cache: DiskCache | None = None) -> None:
        super().__init__(cache)
        self._text = SyntheticTextProvider(cache)

    def available(self) -> bool:
        return True

    def fetch_documents(self, query: str, window: DateWindow, limit: int = 500) -> list[Document]:
        # Pseudocode: self._text.fetch_documents("the economy", window, limit),
        #   set each doc.kind = "macro", return
        raise NotImplementedError("SyntheticMacroProvider.fetch_documents")

    def fetch_panel(self, window: DateWindow,
                    series_ids: tuple[str, ...] = DEFAULT_FRED_SERIES) -> pd.DataFrame:
        # Pseudocode:
        #   idx = business days over the window (end exclusive)
        #   rng = default_rng(fixed seed)
        #   levels = {DGS3MO: 4.5, DGS10: 4.2, T10Y2Y: -0.3, CPIAUCSL: 310,
        #             UNRATE: 4.1, VIXCLS: 16}  (unknown series -> 1.0)
        #   each column = level + cumsum(normal(0, 0.02, n))   (a random walk)
        #   index name "date"
        raise NotImplementedError("SyntheticMacroProvider.fetch_panel")

    def risk_free_series(self, window: DateWindow, series_id: str = "DGS3MO") -> pd.Series:
        # Pseudocode: (fetch_panel(window)[series_id] / 100).rename("risk_free")
        raise NotImplementedError("SyntheticMacroProvider.risk_free_series")


def constant_risk_free(window: DateWindow, annual_rate: float = 0.04) -> pd.Series:
    """A flat risk-free rate, for when FRED is unavailable.

    Wrong in a stable, documented way -- whereas assuming zero silently turns
    every excess return into a total return. Callers should log when they fall
    back to this.
    """
    # Pseudocode: Series of annual_rate over business days in the window
    #   (end exclusive), index name "date", series name "risk_free"
    raise NotImplementedError("constant_risk_free")
