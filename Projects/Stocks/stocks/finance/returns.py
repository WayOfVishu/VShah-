"""Return arithmetic -- Bodie/Kane/Marcus 9CE, Chapter 5.

Every function here maps to a numbered formula on the Chapter 5 key-formulas
page, and the mapping is written in the docstring so you can check the code
against the source rather than trusting it.

One convention that runs through the whole project: **all rates are decimals**,
never percentages. 8% is `0.08`. Mixing the two is the single most common way
to get a plausible-looking wrong answer out of this kind of code -- a Sharpe
ratio comes out 100x too small and still looks like a number -- so there is no
percent-accepting variant of anything here.

SCAFFOLD: every body below is pseudocode for you to implement.
tests/test_finance.py pins the textbook's worked examples -- run it as you go.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

__all__ = [
    "simple_returns",
    "log_returns",
    "holding_period_return",
    "annualize",
    "effective_annual_rate",
    "arithmetic_mean_return",
    "geometric_mean_return",
    "real_rate_exact",
    "real_rate_approx",
    "forward_log_return",
]

# Trading days in a year. 252 is the standard convention for both NYSE and TSX
# and is what every annualisation below assumes.
TRADING_DAYS_PER_YEAR = 252


def simple_returns(prices: pd.Series) -> pd.Series:
    """Period-over-period simple return, r_t = P_t / P_{t-1} - 1."""
    # Pseudocode:
    #   for each t: price today / price yesterday - 1   (first entry is NaN)
    #   hint: pandas has a one-call method for this
    raise NotImplementedError("simple_returns")


def log_returns(prices: pd.Series) -> pd.Series:
    """Continuously compounded return, ln(P_t / P_{t-1}).

    Preferred as the model target over simple returns for two reasons that
    matter here: log returns add across time (a 21-day return is the sum of 21
    daily ones, so a rolling sum is the correct aggregation), and they are far
    closer to symmetric, which suits the squared-error losses in `pipeline.py`.
    """
    # Pseudocode:
    #   divide each price by the previous price (shift the series by 1)
    #   take the natural log of that ratio
    raise NotImplementedError("log_returns")


def holding_period_return(p_start: float, p_end: float, income: float = 0.0) -> float:
    """HPR = (P_end - P_start + income) / P_start.

    `income` is any cash thrown off over the holding period -- dividends for a
    stock, coupons for a bond. Note this is the total-return definition, so if
    you are feeding it a dividend-adjusted price series you should leave
    `income` at zero or you will count dividends twice.
    """
    # Pseudocode:
    #   if p_start <= 0: raise ValueError
    #   return (price gain + income) / p_start
    raise NotImplementedError("holding_period_return")


def annualize(total_return: float, years: float) -> float:
    """Chapter 5, F2: 1 + r_annual = (1 + r_total)^(1/T).

    Converts a return earned over `years` into the equivalent constant annual
    rate, which is what makes horizons of different lengths comparable.
    """
    # Pseudocode:
    #   if years <= 0: raise ValueError
    #   return (1 + total_return) raised to (1 / years), minus 1
    raise NotImplementedError("annualize")


def effective_annual_rate(apr: float, periods_per_year: int) -> float:
    """EAR = (1 + APR/n)^n - 1; the n -> infinity limit is exp(APR) - 1.

    Chapter 5, LO2. Restates any quoted rate as if it compounded exactly once a
    year, so a monthly-compounding instrument can be compared with a quarterly
    one. Pass `periods_per_year=0` for continuous compounding.
    """
    # Pseudocode:
    #   if periods_per_year == 0: continuous case, return exp(apr) - 1
    #       (np.expm1 is the numerically careful way)
    #   if periods_per_year < 0: raise ValueError
    #   return (1 + apr / n) ** n - 1
    raise NotImplementedError("effective_annual_rate")


def arithmetic_mean_return(returns: pd.Series) -> float:
    """The simple average. The correct estimator of *next period's* expected return."""
    # Pseudocode:
    #   return the plain mean of the series, as a float
    raise NotImplementedError("arithmetic_mean_return")


def geometric_mean_return(returns: pd.Series) -> float:
    """Chapter 5, F4: 1 + g = [(1+r_1)...(1+r_n)]^(1/n).

    The constant rate that compounds to the same terminal wealth as the actual
    sequence. Always <= the arithmetic mean, with the gap roughly half the
    variance for near-normal returns.

    Use the geometric mean to describe what an investment *did*, and the
    arithmetic mean to forecast what it *will do* next period. Reporting the
    arithmetic mean as historical performance overstates it, which is a known
    way to make a backtest look better than it was.
    """
    # Pseudocode:
    #   drop NaNs; if nothing left: return NaN
    #   if any return <= -100%: return -1.0  (position wiped out, product is 0)
    #   average of log(1 + r), then exp(that) - 1
    #       (same as the n-th root of the product, but no overflow on long series)
    raise NotImplementedError("geometric_mean_return")


def real_rate_exact(nominal: float, inflation: float) -> float:
    """Chapter 5, F1 (exact Fisher): 1 + r_real = (1 + r_nom) / (1 + i).

    >>> round(real_rate_exact(0.08, 0.05), 4)
    0.0286
    """
    # Pseudocode:
    #   return (1 + nominal) / (1 + inflation) - 1
    raise NotImplementedError("real_rate_exact")


def real_rate_approx(nominal: float, inflation: float) -> float:
    """Chapter 5, F1 (approximation): r_real ~= r_nom - i.

    Overstates the real rate by a factor of (1 + i). At 8% nominal and 5%
    inflation that is 3.00% against a true 2.86% -- 14 basis points, which is
    material at bond-desk scale and negligible at this project's scale. Kept
    alongside the exact form so the difference is visible rather than assumed.
    """
    # Pseudocode:
    #   return nominal - inflation
    raise NotImplementedError("real_rate_approx")


def forward_log_return(prices: pd.Series, horizon_days: int) -> pd.Series:
    """The model target: cumulative log return over the NEXT `horizon_days` bars.

    Indexed at time t, valued with information from t+1 .. t+horizon. Because
    log returns are additive, this is a forward-looking rolling sum, which is
    computed here as a difference of log prices:

        y_t = ln(P_{t+h}) - ln(P_t)

    The final `horizon_days` entries are NaN by construction -- those dates do
    not have their future yet. Do not fill them. Drop the rows. Imputing a
    target is not a missing-data problem, it is fabricating labels.
    """
    # Pseudocode:
    #   if horizon_days < 1: raise ValueError
    #   log_p = log of prices
    #   return log_p shifted BACKWARDS by horizon_days (i.e. the future value)
    #          minus log_p
    raise NotImplementedError("forward_log_return")
