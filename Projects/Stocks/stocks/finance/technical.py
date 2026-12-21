"""Technical analysis and its behavioural rationale -- BKM 9CE, Chapter 12.

Chapter 12 is where the textbook stops arguing that price patterns cannot exist
and starts offering a mechanism for why they might.

**The mechanism.** The disposition effect -- investors hold losers too long and
sell winners too early -- generates real price momentum *even when fundamental
value follows a pure random walk*. Overconfidence links trading volume to
subsequent returns, which is why technicians watch volume alongside price.

**The counter-argument.** Technical signals are defined loosely enough that they
can be fitted to almost any chart after the fact. A `GridSearchCV` over hundreds
of feature-model combinations on a couple of thousand overlapping rows is a
data-mining machine. That is why every function in this module is a *feature*
rather than a *signal* -- none of them return a buy or sell, they return a
number the model may or may not find useful.

**What is missing and why.** The trin statistic (F3) has no data source: it
needs market-wide advancing/declining issue counts and volumes, which no
provider in `ingest/` serves. It is implemented because the formula is
verifiable, and not wired into `features/tabular.py`.

SCAFFOLD: every body below is pseudocode for you to implement.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

__all__ = [
    "moving_average",
    "ma_crossover_state",
    "ma_crossover_age",
    "relative_strength",
    "relative_strength_trend",
    "trin",
    "parity_ratio",
    "parity_premium",
]


def moving_average(prices: pd.Series, window: int = 50) -> pd.Series:
    """Chapter 12, F2: the simple n-day moving average.

        MA_t = (P_t + P_{t-1} + ... + P_{t-n+1}) / n

    Trailing only, never centred. A centred moving average is the single most
    effective way to leak the future into a price feature.
    """
    # Pseudocode:
    #   trailing rolling mean over `window` bars (first window-1 values are NaN)
    raise NotImplementedError("moving_average")


def ma_crossover_state(prices: pd.Series, window: int = 50) -> float:
    """Where price sits relative to its moving average: +1 above, -1 below.

    `tech_sma_dist_*` (the distance from the average) strictly contains this
    sign, but a tree has to spend a split to recover a sign from a continuous
    feature -- handing it over directly costs one column and saves that split.
    """
    # Pseudocode:
    #   drop NaNs; ma = moving_average(prices, window)
    #   if fewer than `window` prices or the last ma is not finite: return NaN
    #   return +1.0 if last price >= last ma else -1.0
    raise NotImplementedError("ma_crossover_state")


def ma_crossover_age(prices: pd.Series, window: int = 50, max_lookback: int = 252) -> float:
    """Trading days since price last crossed its moving average.

    The signal a technician acts on is the *crossing*, not the state.

    Returns `max_lookback` when no crossing is found in the window, rather than
    NaN: "no crossing in a year" is a real observation about a persistent trend,
    and imputing it as missing would replace a genuine extreme with a typical
    value.
    """
    # Pseudocode:
    #   drop NaNs; ma = moving_average(prices, window)
    #   side = sign(price - ma) per bar, keep finite values, last max_lookback bars
    #   if fewer than 2 bars: return NaN
    #   current = side of the last bar
    #   walk backwards from the last bar, counting steps (age = 0, 1, 2, ...):
    #       the first bar whose side differs from current (and isn't 0): return age
    #   no crossing found: return max_lookback
    raise NotImplementedError("ma_crossover_age")


def relative_strength(stock_prices: pd.Series, benchmark_prices: pd.Series,
                      window: int = 63) -> float:
    """Relative strength: the stock's return over the benchmark's, same window.

    **How this differs from beta.** Beta is a regression slope over years,
    describing how the stock *co-moves* with the index. This is a simple return
    difference over one recent window, describing whether it *outperformed*.
    The two are close to orthogonal, and both belong in the row.
    """
    # Pseudocode:
    #   drop NaNs from both; if either has <= window prices: return NaN
    #   stock_ret = log(last stock price / stock price `window` bars earlier)
    #   bench_ret = same for the benchmark
    #   return stock_ret - bench_ret
    raise NotImplementedError("relative_strength")


def relative_strength_trend(stock_prices: pd.Series, benchmark_prices: pd.Series,
                            window: int = 63) -> float:
    """Change in relative strength: this window's, minus the preceding window's.

    A stock that outperformed by 5% last quarter and 8% this quarter is a
    different case from one that outperformed by 8% and then 5%, and a
    single-window measure reports them identically.
    """
    # Pseudocode:
    #   drop NaNs; if either series has <= 2 * window prices: return NaN
    #   spread(offset) = relative strength over the window ending `offset` bars ago
    #   return spread(0) - spread(window)
    raise NotImplementedError("relative_strength_trend")


def trin(
    advancing_volume: float, n_advancing: int,
    declining_volume: float, n_declining: int,
) -> float:
    """Chapter 12, F3: the trin statistic, a volume-weighted breadth measure.

        Trin = (declining volume / n declining) / (advancing volume / n advancing)

    Above 1.0 is conventionally read as bearish. **Not wired into the feature
    pipeline** -- no provider serves the inputs.
    """
    # Pseudocode:
    #   if any count <= 0 or advancing_volume <= 0: return NaN
    #   return (declining volume per declining issue) / (advancing volume per advancing issue)
    raise NotImplementedError("trin")


def parity_ratio(split_a: float, split_b: float) -> float:
    """Chapter 12, F1: the fair price ratio for profit-sharing "Siamese twin" shares.

    Royal Dutch and Shell split all profits 60/40, so Royal Dutch should always
    trade at exactly 60/40 = 1.5 times Shell. It did not.
    """
    # Pseudocode: split_a / split_b (NaN if split_b is 0)
    raise NotImplementedError("parity_ratio")


def parity_premium(actual_ratio: float, fair_ratio: float) -> float:
    """Chapter 12, F1: fractional deviation from Law-of-One-Price parity.

        premium = (actual - fair) / fair

    Being right about value and being right about the next thirty days are
    different claims -- the honest caveat on every alpha this project produces.
    """
    # Pseudocode: (actual - fair) / fair (NaN if fair is 0)
    raise NotImplementedError("parity_premium")
