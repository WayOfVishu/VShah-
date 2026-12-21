"""Price providers -- DS1 (equity, 5 years) and DS4 (index, 2 years).

Three implementations behind one protocol:

    YFinanceProvider      no key, the default. Unofficial Yahoo endpoint.
    AlphaVantageProvider  keyed, 25 requests/day free. The fallback.
    SyntheticPriceProvider  no network. Always available, so the pipeline runs
                            on a fresh clone with nothing configured.

One substantive data decision: **use adjusted close for returns, raw close for
levels.** Yahoo's `Adj Close` is back-adjusted for splits and dividends, so a
return computed from it is continuous across a split. Raw close shows a
3-for-1 split as a -67% day.

SCAFFOLD: `__init__` and `available()` are wired so the registry can be built
and `py run.py providers` works. Every fetch body is pseudocode for you.
"""

from __future__ import annotations

import logging
from datetime import timedelta

import numpy as np
import pandas as pd

from ..windows import DateWindow
from .base import OHLCV_COLUMNS, BaseProvider, DiskCache, ProviderError, RateLimiter

log = logging.getLogger(__name__)

__all__ = ["YFinanceProvider", "AlphaVantageProvider", "SyntheticPriceProvider"]


def _normalize(frame: pd.DataFrame, source_map: dict[str, str]) -> pd.DataFrame:
    """Coerce a vendor frame to the canonical OHLCV schema.

    Missing columns are filled rather than raised on -- indices have no volume,
    and some providers omit `adj_close`. Without the adj_close -> close
    fallback every index in DS4 would come back with a NaN return column.
    """
    # Pseudocode:
    #   out = empty frame on pd.to_datetime(frame.index)
    #   for canonical, vendor in source_map: out[canonical] = to_numeric(frame[vendor]) if present
    #   if no adj_close but close exists: adj_close = close
    #   any OHLCV_COLUMNS still missing -> NaN column
    #   reorder to OHLCV_COLUMNS, sort by date, name the index "date"
    raise NotImplementedError("_normalize")


class YFinanceProvider(BaseProvider):
    """Yahoo Finance via the `yfinance` package. Default for DS1 and DS4.

    No key, generous history, covers indices (`^GSPC`, `^IXIC`) with the same
    call as equities. Unofficial, so it changes shape without notice and
    rate-limits when swept -- the disk cache makes both survivable.
    """

    name = "yfinance"

    def __init__(self, cache: DiskCache | None = None) -> None:
        super().__init__(cache)
        self._limiter = RateLimiter(0.6)

    def available(self) -> bool:
        try:
            import yfinance  # noqa: F401
            return True
        except ImportError:
            return False

    def fetch_prices(self, symbol: str, window: DateWindow) -> pd.DataFrame:
        # Pseudocode:
        #   cache hit (self.cache.get_frame(name, "prices", symbol, window))? return it
        #   import yfinance (ImportError -> ProviderError)
        #   self._limiter.wait()
        #   raw = yf.Ticker(symbol).history(start, end, interval="1d",
        #                                   auto_adjust=False, actions=False)
        #       (auto_adjust=False so we get BOTH Close and Adj Close)
        #   any exception or empty result -> ProviderError
        #   frame = _normalize(raw, {"open": "Open", ..., "adj_close": "Adj Close", "volume": "Volume"})
        #   frame = self.clip_frame(frame, window); cache.put_frame(...); return frame
        raise NotImplementedError("YFinanceProvider.fetch_prices")


class AlphaVantageProvider(BaseProvider):
    """Alpha Vantage `TIME_SERIES_DAILY_ADJUSTED`. Keyed fallback.

    25 requests per day: not enough for a training sweep, plenty for serving
    the web app when Yahoo rate-limits.
    """

    name = "alphavantage"
    BASE_URL = "https://www.alphavantage.co/query"

    def __init__(self, api_key: str | None, cache: DiskCache | None = None) -> None:
        super().__init__(cache)
        self.api_key = api_key
        self._limiter = RateLimiter(12.0)  # 5 requests/minute on the free tier

    def available(self) -> bool:
        return bool(self.api_key)

    def fetch_prices(self, symbol: str, window: DateWindow) -> pd.DataFrame:
        # Pseudocode:
        #   cache hit? return it
        #   no api_key -> ProviderError("ALPHAVANTAGE_API_KEY is not set")
        #   limiter.wait(); requests.get(BASE_URL, params={function: TIME_SERIES_DAILY_ADJUSTED,
        #       symbol, outputsize: "full" (compact is only 100 bars), apikey}, timeout=30)
        #   raise_for_status; payload = json; failures -> ProviderError
        #   quota exhaustion comes back as HTTP 200 with a "Note" or "Information" key
        #       -> ProviderError("alphavantage rate limit: ...")
        #   series = payload["Time Series (Daily)"], missing -> ProviderError
        #   raw = DataFrame.from_dict(series, orient="index")
        #   _normalize with "1. open" .. "4. close", "5. adjusted close", "6. volume"
        #   clip, cache, return
        raise NotImplementedError("AlphaVantageProvider.fetch_prices")


class SyntheticPriceProvider(BaseProvider):
    """Deterministic fake prices. No network, always available.

    Exists so a fresh clone runs `py run.py demo` with no keys, the tests are
    fast and offline, and the ML side can be developed with no connection.

    It deliberately contains NO relationship between the price series and the
    synthetic text. A model trained on synthetic data should score near zero.
    If it scores well, the pipeline is leaking.
    """

    name = "synthetic"

    def __init__(self, cache: DiskCache | None = None, annual_drift: float = 0.08,
                 annual_vol: float = 0.28) -> None:
        super().__init__(cache)
        self.drift = annual_drift
        self.vol = annual_vol

    def available(self) -> bool:
        return True

    def fetch_prices(self, symbol: str, window: DateWindow) -> pd.DataFrame:
        # Pseudocode: geometric Brownian motion with volatility clustering
        #   idx = business days from window.start to window.end - 1 day; n = len(idx)
        #   n == 0 -> empty frame with OHLCV_COLUMNS and an empty "date" index
        #   rng seeded from the symbol (same symbol -> same series every run)
        #   dt = 1/252
        #   vol_mult = 1 + 0.45 * sin(linspace(0, 6*pi, n) + random phase)
        #   sigma = self.vol * vol_mult
        #   shocks = normal(n) * sigma * sqrt(dt)
        #   log_path = cumsum((drift - sigma^2 / 2) * dt + shocks)
        #   close = uniform(20, 400) * exp(log_path)
        #   intraday = |normal(n)| * sigma * sqrt(dt) * close
        #   open = close - normal(n) * intraday * 0.5
        #   high = max(open, close) + intraday/2; low = min(open, close) - intraday/2
        #   adj_close = close (no synthetic splits); volume = random ints 5e5..5e7
        #   return self.clip_frame(frame, window)
        raise NotImplementedError("SyntheticPriceProvider.fetch_prices")
