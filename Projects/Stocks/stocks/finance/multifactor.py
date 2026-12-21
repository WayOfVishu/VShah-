"""Multifactor models and the APT -- Bodie/Kane/Marcus 9CE, Chapter 10.

Chapter 8 summarises all systematic risk in one number. Chapter 10's objection
is that two stocks with the same market beta can respond completely differently
to an interest-rate shock, and collapsing that into a single beta throws the
difference away.

**Why this is not the same as several single-factor fits.**
`features/tabular.py` regresses the stock against four indices *separately*,
one univariate fit each. Four single-factor models are not a multifactor model.
Because the S&P 500 and the NASDAQ are correlated around 0.9,
`scl_gspc_beta` and `scl_ixic_beta` are largely the same number twice.
`fit_multifactor` runs one joint regression, so each loading is conditional on
the others, which is the quantity Chapter 10 is actually about.

**The factor proxies here are proxies, and the naming says so.** Real
Fama-French SMB and HML come from Ken French's data library. This module builds
`smb_proxy` and `hml_proxy` from long-short spreads between index ETFs, because
those are free, keyless, and already flowing through DS2. Read any loading
against them as directional, not comparable to a published FF loading.

The APT half of the chapter (F1, F4) is arbitrage logic rather than estimation:
a replicating portfolio matched on factor betas, and the riskless profit when
its expected return differs from the portfolio it replicates.

SCAFFOLD: every body below is pseudocode for you to implement.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from .returns import TRADING_DAYS_PER_YEAR

__all__ = [
    "MultiFactorResult",
    "fit_multifactor",
    "multifactor_expected_return",
    "replicating_weights",
    "arbitrage_profit",
    "smb_proxy",
    "hml_proxy",
]


@dataclass(frozen=True, slots=True)
class MultiFactorResult:
    """A joint regression of excess returns on several factors (Chapter 10, F3).

        R_i = alpha_i + sum_k beta_ik * F_k + e_i

    `betas` is ordered as the caller supplied the factors. Every loading is
    conditional on the others being in the model, which is the whole point --
    dropping a correlated factor will move the remaining loadings, sometimes a
    lot, and that is a property of the model rather than instability in it.
    """

    alpha: float
    betas: dict[str, float]
    r_squared: float
    adj_r_squared: float
    residual_std: float
    standard_errors: dict[str, float] = field(default_factory=dict)
    alpha_stderr: float = float("nan")
    n_obs: int = 0
    periods_per_year: int = TRADING_DAYS_PER_YEAR

    @property
    def alpha_tstat(self) -> float:
        # Pseudocode: alpha / alpha_stderr (NaN if stderr is 0 or missing)
        raise NotImplementedError("MultiFactorResult.alpha_tstat")

    @property
    def annualized_alpha(self) -> float:
        # Pseudocode: (1 + alpha) ^ periods_per_year - 1
        raise NotImplementedError("MultiFactorResult.annualized_alpha")

    @property
    def firm_specific_variance_share(self) -> float:
        """1 - R^2, as in Chapter 8 -- but against a richer systematic model.

        Worth comparing to the single-index `scl_*_firm_specific_share`. If the
        multifactor R-squared is much higher, the extra factors are explaining
        variance the single-index model was mislabelling as firm-specific.
        """
        # Pseudocode: 1 - r_squared
        raise NotImplementedError("MultiFactorResult.firm_specific_variance_share")

    def tstat(self, factor: str) -> float:
        # Pseudocode:
        #   se = standard error for this factor (may be missing)
        #   return betas[factor] / se, or NaN if se is missing/zero
        raise NotImplementedError("MultiFactorResult.tstat")


def fit_multifactor(
    stock_excess: pd.Series,
    factors: dict[str, pd.Series],
    periods_per_year: int = TRADING_DAYS_PER_YEAR,
) -> MultiFactorResult:
    """Joint OLS of stock excess returns on several factor series (F3).

    All series are inner-joined before fitting, so a day any one factor is
    missing drops out of the whole regression. Loadings from regressions run on
    different day-sets are not comparable to each other.

    The factor series are already spreads (SMB, HML) or excess market returns;
    a spread between two risky assets is self-financing and needs no further
    risk-free adjustment.

    Solve with a least-squares solver (np.linalg.lstsq), not the normal
    equations: these factors are correlated by construction and inverting X'X
    on correlated columns is where a naive implementation loses precision.
    """
    # Pseudocode:
    #   if no factors: raise ValueError
    #   inner-join stock + every factor on dates, drop NaN rows
    #   n = rows, k = number of factors
    #   if n < k + 2: raise ValueError  (need at least one degree of freedom)
    #   y = stock column
    #   X = [column of ones (the intercept), then one column per factor]
    #   coefs = least-squares solution of X @ coefs = y
    #   resid = y - X @ coefs
    #   r_squared = 1 - ss_res / ss_tot
    #   dof = n - k - 1; resid_var = ss_res / dof
    #   adj_r_squared = 1 - (1 - r_squared) * (n - 1) / dof
    #   standard errors = sqrt of the diagonal of resid_var * pseudo-inverse(X'X)
    #       (clip negatives to 0 before sqrt; fall back to NaNs on LinAlgError)
    #   return MultiFactorResult with alpha = coefs[0], betas = {name: coef},
    #       standard_errors = {name: se}, alpha_stderr = se[0], etc.
    raise NotImplementedError("fit_multifactor")


def multifactor_expected_return(
    betas: dict[str, float],
    factor_premia: dict[str, float],
    risk_free_rate: float,
) -> float:
    """Chapter 10, F2: the multifactor SML.

        E(r_P) = r_f + sum_k beta_Pk * [E(r_k) - r_f]

    `factor_premia` are premia -- already net of r_f. "Aggressive versus
    defensive" is a statement about the sum, not about any single beta.

    Factors present in `betas` but absent from `factor_premia` are treated as
    unpriced (zero premium) rather than raising.
    """
    # Pseudocode:
    #   premium = sum over factors of beta * premium (missing premium counts as 0)
    #   return risk_free_rate + premium
    raise NotImplementedError("multifactor_expected_return")


def replicating_weights(
    target_betas: dict[str, float],
) -> dict[str, float]:
    """Chapter 10, F4: weights of portfolio Q matching a target's factor betas.

    With one pure factor portfolio per factor, the weight on factor portfolio k
    *is* beta_k, and T-bills absorb the remainder so the weights sum to one.
    Example 10.4's 0.5 / 0.75 / -0.25 falls straight out -- the negative T-bill
    weight means borrowing at the risk-free rate.

    Returns the factor weights plus a `risk_free` entry.
    """
    # Pseudocode:
    #   weights = copy of target_betas
    #   weights["risk_free"] = 1 - sum of the betas
    #   return weights
    raise NotImplementedError("replicating_weights")


def arbitrage_profit(
    replicating_return: float, actual_return: float, dollars: float = 1.0
) -> float:
    """Chapter 10, F4: profit from long $1 of Q, short $1 of A.

        profit = dollars * [E(r_Q) - E(r_A)]

    Riskless and zero-net-investment *only* because Q was built to match A's
    factor betas exactly. Holds exactly for well-diversified portfolios and
    only approximately for individual securities.
    """
    # Pseudocode: dollars * (replicating_return - actual_return)
    raise NotImplementedError("arbitrage_profit")


def smb_proxy(small_cap_returns: pd.Series, large_cap_returns: pd.Series) -> pd.Series:
    """A Small-Minus-Big proxy: small-cap index return minus large-cap (F3).

    Built from `^RUT` minus `^GSPC`. The Russell 2000 minus the S&P 500 is a
    spread between two cap-weighted indices whose constituents differ in more
    than size (sector mix especially), so it is correlated with SMB and is not
    SMB.
    """
    # Pseudocode:
    #   inner-join the two series on dates, drop NaNs
    #   return small - big, named "smb"
    raise NotImplementedError("smb_proxy")


def hml_proxy(value_returns: pd.Series, growth_returns: pd.Series) -> pd.Series:
    """A High-Minus-Low (book-to-market) proxy: value index minus growth index.

    Built from a value ETF minus a growth ETF (IWD - IWF by default in
    `config.DEFAULT_FACTOR_TICKERS`). Inherits one vendor's definition of
    "value" rather than the academic sort.
    """
    # Pseudocode:
    #   inner-join the two series on dates, drop NaNs
    #   return value - growth, named "hml"
    raise NotImplementedError("hml_proxy")
