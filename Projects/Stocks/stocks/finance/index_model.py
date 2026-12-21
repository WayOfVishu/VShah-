"""The single-index model -- Bodie/Kane/Marcus 9CE, Chapter 8.

This is the most useful chapter in the course for this project, because it is
the one that says something about a *single stock* rather than a portfolio, and
a single stock is what the web app is asked about.

The central idea (Chapter 8, F1): a security's total risk splits cleanly into
two uncorrelated pieces.

    sigma_i^2  =  beta_i^2 * sigma_M^2   +   sigma^2(e_i)
    total          systematic                firm-specific

Systematic risk comes from the stock's exposure to the market and cannot be
diversified away. Firm-specific risk is everything else, and it averages out in
a large portfolio.

Why that decomposition earns its place in a forecasting pipeline: the two
halves are driven by *different datasets*. Systematic risk is what DS2 (the
indices) speaks to. Firm-specific risk is what DS3 (the synthesised sentiment
brief) speaks to. Regressing the stock on the index and keeping the residual is
what separates the two signals, so the sentiment features are asked to explain
firm-specific moves rather than competing with the index to re-explain market
moves the index already accounts for.

`fit_scl` is therefore not decoration -- `features/tabular.py` calls it, and
`residual_series` produces the cleanest single target this project has.

SCAFFOLD: every body below is pseudocode for you to implement.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from .returns import TRADING_DAYS_PER_YEAR

__all__ = [
    "SCLResult",
    "fit_scl",
    "residual_series",
    "rolling_beta",
    "information_ratio",
    "treynor_black_weights",
    "combined_sharpe_squared",
]


@dataclass(frozen=True, slots=True)
class SCLResult:
    """Output of the Security Characteristic Line regression (Chapter 8, F2).

        R_i = alpha_i + beta_i * R_M + e_i        where R = r - r_f

    Field names mirror the textbook's notation so the code and the chapter can
    be read side by side. The example in the chapter -- Suncor on the S&P/TSX,
    60 months of 2013-2017 -- yields alpha 0.0016, beta 1.1048, R-square 0.2052,
    and is reproduced as a regression test in tests/test_finance.py.
    """

    alpha: float                 # intercept: non-market expected excess return
    beta: float                  # slope: sensitivity to the index
    r_squared: float             # Chapter 8, F4: fraction of variance the market explains
    residual_std: float          # sigma(e_i): firm-specific risk
    alpha_stderr: float
    beta_stderr: float
    n_obs: int
    periods_per_year: int

    @property
    def alpha_tstat(self) -> float:
        # Pseudocode: alpha / alpha_stderr (NaN if stderr is 0)
        raise NotImplementedError("SCLResult.alpha_tstat")

    @property
    def beta_tstat(self) -> float:
        # Pseudocode: beta / beta_stderr (NaN if stderr is 0)
        raise NotImplementedError("SCLResult.beta_tstat")

    @property
    def annualized_alpha(self) -> float:
        """Alpha scaled to a year. Returns compound, so this is not alpha * periods."""
        # Pseudocode: (1 + alpha) ^ periods_per_year - 1
        raise NotImplementedError("SCLResult.annualized_alpha")

    @property
    def correlation(self) -> float:
        """sqrt(R^2), signed by beta -- the chapter reports this alongside R-square."""
        # Pseudocode: sign(beta) * sqrt(max(r_squared, 0))
        raise NotImplementedError("SCLResult.correlation")

    @property
    def systematic_variance_share(self) -> float:
        """Same number as R-square, named for what it means in F1's decomposition."""
        # Pseudocode: return r_squared
        raise NotImplementedError("SCLResult.systematic_variance_share")

    @property
    def firm_specific_variance_share(self) -> float:
        """1 - R^2. The share of variance that DS2/DS3 text features have to explain."""
        # Pseudocode: return 1 - r_squared
        raise NotImplementedError("SCLResult.firm_specific_variance_share")

    @property
    def information_ratio(self) -> float:
        """Chapter 8, F5: alpha / sigma(e). Reward per unit of firm-specific risk.

        The right risk-adjusted measure for a single stock, where the Sharpe
        ratio is not -- Sharpe charges the name for diversifiable risk, this
        does not.
        """
        # Pseudocode: alpha / residual_std (NaN if residual_std is 0)
        raise NotImplementedError("SCLResult.information_ratio")


def fit_scl(
    stock_excess: pd.Series,
    market_excess: pd.Series,
    periods_per_year: int = TRADING_DAYS_PER_YEAR,
) -> SCLResult:
    """Regress stock excess returns on market excess returns (Chapter 8, F2).

    Both inputs must be **excess** returns (r - r_f), not total returns. The
    chapter is emphatic about this and the reason is economic, not cosmetic: it
    is the spread between the market return and the risk-free rate that signals
    good or bad macro news. An 8% return was disappointing when bills yielded
    10% and excellent when they yielded 3%, and a regression on total returns
    cannot tell those apart.

    Ordinary least squares on one regressor is a closed form (np.polyfit with
    degree 1 does it), and the standard errors below are the textbook formulas
    rather than anything exotic -- no statsmodels needed.

    The two series are inner-joined on their index first, so a stock that did
    not trade on a day the index did is dropped rather than silently misaligned
    by one bar. Misalignment by one bar is a real and very hard-to-spot way to
    manufacture alpha out of nothing.
    """
    # Pseudocode:
    #   join stock and market on their dates (inner join), drop NaN rows
    #   n = number of rows; if n < 3: raise ValueError
    #   x = market column, y = stock column (as float arrays)
    #   fit y = alpha + beta * x by least squares
    #   resid = y - (alpha + beta * x)
    #   ss_res = sum(resid^2); ss_tot = sum((y - mean y)^2)
    #   r_squared = 1 - ss_res / ss_tot   (NaN if ss_tot is 0)
    #   resid_var = ss_res / (n - 2)       -- two parameters were estimated
    #   sxx = sum((x - mean x)^2)
    #   beta_se  = sqrt(resid_var / sxx)
    #   alpha_se = sqrt(resid_var * (1/n + mean(x)^2 / sxx))
    #   return SCLResult(alpha, beta, r_squared, sqrt(resid_var),
    #                    alpha_se, beta_se, n, periods_per_year)
    raise NotImplementedError("fit_scl")


def residual_series(
    stock_excess: pd.Series, market_excess: pd.Series, scl: SCLResult | None = None
) -> pd.Series:
    """The e_i series: the stock's return with the market's influence removed.

    This is the most useful single output of the module for the ML side. A
    model trained to predict raw stock returns spends most of its capacity
    re-learning "the market went up". A model trained on residuals is being
    asked the question the news datasets can actually answer: what did this
    company do that the market did not?

    Consider it as an alternative target in `features/assemble.py` -- it is
    wired up there behind `target="residual"`.
    """
    # Pseudocode:
    #   if no scl given: scl = fit_scl(stock_excess, market_excess)
    #   inner-join the two series on dates, drop NaNs
    #   return stock - (scl.alpha + scl.beta * market)
    raise NotImplementedError("residual_series")


def rolling_beta(
    stock_excess: pd.Series, market_excess: pd.Series, window: int = 126
) -> pd.Series:
    """Beta estimated over a trailing window, as a time-varying feature.

    A single beta over five years is one number that assumes the relationship
    never changed. It always changed. 126 bars is roughly six months -- long
    enough for a stable estimate, short enough to move when the business does.

    The *direction* of this series is often the informative part: a beta that
    has been climbing means the name is becoming more macro-sensitive, which
    shifts predictive weight from DS3 (sentiment) toward DS2 (the indices).
    """
    # Pseudocode:
    #   inner-join on dates, drop NaNs
    #   beta_t = rolling covariance(stock, market) / rolling variance(market)
    #            over the trailing `window` bars
    #   return that series, named "rolling_beta"
    raise NotImplementedError("rolling_beta")


def information_ratio(alpha: float, residual_std: float) -> float:
    """Chapter 8, F5: alpha / sigma(e). Free function for use outside SCLResult."""
    # Pseudocode: alpha / residual_std (NaN if residual_std is 0)
    raise NotImplementedError("information_ratio")


def treynor_black_weights(alphas: pd.Series, residual_variances: pd.Series) -> pd.Series:
    """Chapter 8, F6: w_i proportional to alpha_i / sigma^2(e_i), normalized to sum 1.

    Given per-security alphas and residual variances, this gives the optimal
    active-portfolio weights. Securities with negative alpha get negative
    (short) weights, and the weights are scaled to sum to one.

    Not needed to forecast one stock, but this is where the project goes if you
    extend it from "predict this ticker" to "rank a universe and build a
    portfolio" -- the model's per-name predicted alpha feeds straight in here.
    """
    # Pseudocode:
    #   ratios = alpha_i / residual_variance_i, dropping NaNs
    #   total = sum of ratios; if total == 0: raise ValueError
    #   return ratios / total
    raise NotImplementedError("treynor_black_weights")


def combined_sharpe_squared(market_sharpe: float, active_information_ratio: float) -> float:
    """Chapter 8, F5: S_P^2 = S_M^2 + [alpha_A / sigma(e_A)]^2.

    The optimally combined portfolio's squared Sharpe ratio is the passive
    index's plus the square of the active portfolio's information ratio. Since
    the second term cannot be negative, security analysis can only help -- if it
    is implemented optimally.

    That last clause is the load-bearing one, and it is the honest frame for
    this whole project: the ceiling on how much a forecasting model can add is
    set by its information ratio, and information ratios that survive
    out-of-sample testing are small. `evaluate.py` reports this number so the
    result is stated in the units the textbook uses.
    """
    # Pseudocode: market_sharpe^2 + active_information_ratio^2
    raise NotImplementedError("combined_sharpe_squared")
