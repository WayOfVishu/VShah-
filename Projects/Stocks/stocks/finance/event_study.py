"""Event studies and market-efficiency anomalies -- BKM 9CE, Chapter 11.

Chapter 11 is the chapter that argues this project might not work, and it is
worth implementing for that reason before any other.

**The uncomfortable part first.** Weak-form EMH says everything derivable from
past prices and volume is already in the price, which if true makes every
`tech_*` and `ret_*` feature in `features/tabular.py` worthless. Semistrong
extends that to all public information. Taken at face value, the honest
expected R-squared of this entire pipeline is zero. Markets are efficient
enough that active management struggles to beat its costs, and not so
efficient that no analysis is worthwhile -- that gap is where the project lives.

**The useful part.** LO3's event-study method. Abnormal return is what is left
of a day's move after the market's own move is removed:

    e_t = r_t - (alpha + beta * r_Mt)

Chapter 11 adds the cumulative version (CAR) over a window, and the rule that
alpha and beta must be estimated from a period well separated from the event.

**Why CAR belongs in a feature row.** The sentiment brief says what was *said*
about a company. CAR says how much the market *moved* on firm-specific news over
the same window. Heavy negative coverage with no negative CAR means the news was
already priced; heavy coverage with a large CAR means it was not.

SCAFFOLD: every body below is pseudocode for you to implement.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

__all__ = [
    "SIZE_EFFECT_SPREAD",
    "EventWindow",
    "abnormal_return",
    "abnormal_return_series",
    "cumulative_abnormal_return",
    "momentum_12_1",
    "long_horizon_reversal",
]

# Chapter 11, F3: the smallest-firm NYSE decile beat the largest by this much
# per year, 1926-2015, and the gap survives CAPM risk adjustment.
SIZE_EFFECT_SPREAD = 0.0765


@dataclass(frozen=True, slots=True)
class EventWindow:
    """A cumulative abnormal return measured over a span of days."""

    car: float                   # cumulative abnormal return over the window
    mean_abnormal: float         # per-day average
    std_abnormal: float          # per-day dispersion, for the t-statistic
    n_days: int

    @property
    def tstat(self) -> float:
        """CAR divided by its standard error under independence.

        The independence assumption is the weak link: abnormal returns on
        consecutive days are not independent when the event is a slow
        information release. Read it as a rough screen, not as inference.
        """
        # Pseudocode:
        #   if fewer than 2 days or std is 0/NaN: return NaN
        #   return car / (std_abnormal * sqrt(n_days))
        raise NotImplementedError("EventWindow.tstat")


def abnormal_return(
    actual_return: float, market_return: float, alpha: float, beta: float
) -> float:
    """Chapter 11, F2: one period's abnormal return.

        e_t = r_t - (alpha + beta * r_Mt)

    Example 11.3: alpha 0.05%, beta 0.8, market +1%, stock +2% gives an
    expected 0.85% and an abnormal 1.15%.

    Note these are **total** returns, not excess returns -- Chapter 11's market
    model regresses r on r_M directly, where Chapter 8's SCL uses excess form.
    """
    # Pseudocode: actual_return - (alpha + beta * market_return)
    raise NotImplementedError("abnormal_return")


def abnormal_return_series(
    stock_returns: pd.Series,
    market_returns: pd.Series,
    alpha: float,
    beta: float,
) -> pd.Series:
    """`abnormal_return` over aligned series (Chapter 11, F1 and F2).

    `alpha` and `beta` are passed in rather than estimated here: LO3 requires
    the benchmark parameters to come from a period well separated from the
    event. The caller fits on the estimation window and measures on the event
    window.
    """
    # Pseudocode:
    #   inner-join stock and market on dates, drop NaNs
    #   return stock - (alpha + beta * market), named "abnormal"
    raise NotImplementedError("abnormal_return_series")


def cumulative_abnormal_return(
    stock_returns: pd.Series,
    market_returns: pd.Series,
    alpha: float,
    beta: float,
    window: int | None = None,
) -> EventWindow:
    """CAR over the last `window` days (all of them if None).

    Abnormal returns are summed rather than compounded, which is the standard
    event-study convention and is exact for log returns (used everywhere here).
    """
    # Pseudocode:
    #   resid = abnormal_return_series(...)
    #   if window given: keep only the last `window` values
    #   drop NaNs; n = count
    #   if n == 0: return EventWindow with NaNs and n_days 0
    #   return EventWindow(car = sum, mean_abnormal = mean,
    #                      std_abnormal = sample std (NaN if n == 1), n_days = n)
    raise NotImplementedError("cumulative_abnormal_return")


def momentum_12_1(prices: pd.Series) -> float:
    """The standard momentum specification: 12-month return, skipping the last month.

    The academic measure deliberately **excludes the most recent month**: at
    the one-month horizon stocks show short-term *reversal*, the opposite sign
    to momentum. Including it mixes two opposing effects.

    This is why `eq_ret_252d` is not a momentum feature.
    """
    # Pseudocode:
    #   drop NaNs; need at least 253 prices, else NaN
    #   return log(price 21 trading days ago / price 252 trading days ago)
    #       i.e. iloc[-22] over iloc[-253]
    raise NotImplementedError("momentum_12_1")


def long_horizon_reversal(prices: pd.Series) -> float:
    """Return over years 2-3 back, the horizon at which winners become losers.

    Emitted with the **sign flipped** so that a positive value means "reversal
    predicts an increase" -- the stock did badly two-to-three years ago and the
    anomaly says it is due a rebound. A Ridge coefficient on a feature whose
    name states its expected direction is something a human can sanity-check.
    """
    # Pseudocode:
    #   drop NaNs; need at least 757 prices (~3 years), else NaN
    #   return MINUS log(price 1 year ago / price 3 years ago)
    #       i.e. -log(iloc[-253] / iloc[-757])
    raise NotImplementedError("long_horizon_reversal")
