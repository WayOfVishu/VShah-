"""Tabular features from DS1 (equity prices) and DS2 (index and factor prices).

Everything here reduces a window of price history to a **single row** of
numbers describing the state of the stock as of that window's end. One as-of
date, one row. The walk-forward sweep calls this once per as-of and stacks the
results into the training panel.

Two rules run through the whole module.

**Only backward-looking windows.** Every rolling statistic is computed with
`.rolling(...)` and read at the last row. Nothing centred, nothing
interpolated, no `.shift(-n)` anywhere except in the target. A centred moving
average is invisible in a feature table and inflates backtest scores by a lot.

**Returns come from `adj_close`.** Split- and dividend-adjusted, so a 3-for-1
split is not read as a -67% day. See `ingest/prices.py`.

The features are grouped by prefix, and `pipeline.py` can select on the prefix
-- letting you ask "do the text features add anything over the price features
alone?", which is the first question worth answering about this project.

    ret_*     returns over various lookbacks
    vol_*     realised volatility, at several horizons
    risk_*    Chapter 5/6 risk measures: Sharpe, VaR, drawdown, moments
    scl_*     Chapter 8 single-index regression against each index
    capm_*    Chapter 9 SML fair return and the gap to realised return
    ff_*      Chapter 10 joint multifactor loadings against market/SMB/HML
    evt_*     Chapter 11 abnormal returns, CAR, momentum and reversal
    tech_*    Chapter 12 technicals: RSI, MA distance, crossovers, relative strength
    vol_liq_* volume and liquidity

**On the Chapter 11 features.** `evt_momentum_12_1` and `evt_reversal_24_36m`
are not redundant with `ret_252d` / `ret_504d`: the anomaly features are the
*published specifications*, which exclude the most recent month.

SCAFFOLD: every body below is pseudocode for you to implement. Every feature
is a call into `stocks.finance`, so implement the finance module first.
"""

from __future__ import annotations

import logging

import numpy as np
import pandas as pd

from ..config import DEFAULT_FACTOR_TICKERS, DEFAULT_MARKET_RISK_PREMIUM
from ..finance import (
    capm,
    event_study,
    index_model,
    multifactor,
    returns as ret,
    risk,
    technical,
)
from ..finance.returns import TRADING_DAYS_PER_YEAR

log = logging.getLogger(__name__)

__all__ = ["price_features", "index_features", "relative_features", "LOOKBACKS"]

# Lookbacks in trading days: ~1w, ~1m, ~3m, ~6m, ~1y, ~2y.
# Deliberately spaced roughly geometrically. Adjacent lookbacks are highly
# correlated, so 5/10/15/20 would add columns without adding information and
# would make any linear model's coefficients unstable.
LOOKBACKS = (5, 21, 63, 126, 252, 504)


def _last(series: pd.Series) -> float:
    """Last finite value, or NaN. Used to read a rolling series at the as-of edge."""
    # Pseudocode: drop NaNs; return the last value as float, or NaN if empty
    raise NotImplementedError("_last")


def price_features(prices: pd.DataFrame, risk_free: pd.Series | None = None,
                   prefix: str = "eq", *, anomalies: bool = True) -> dict[str, float]:
    """Reduce one equity price window (DS1) to a feature row.

    `risk_free` is an annual decimal rate indexed by date, from FRED. When it
    is absent the Sharpe ratios come back computed against zero, which
    overstates them by roughly the T-bill rate.

    Every key is `{prefix}_<group>_<name>`.
    """
    # Pseudocode:
    #   if prices is empty or has no "adj_close": return {}
    #   px = adj_close without NaNs; if fewer than 2: return {}
    #   daily  = log returns of px;  simple = simple returns of px
    #   rf_annual = last value of risk_free if given, else 0 (log a debug note)
    #
    #   returns: for each lookback lb in LOOKBACKS:
    #       {prefix}_ret_{lb}d = log(last price / price lb bars ago), NaN if too short
    #
    #   volatility: for each lb:
    #       {prefix}_vol_{lb}d = annualized vol of the last lb daily returns
    #                            (NaN unless at least max(5, lb // 4) points)
    #   {prefix}_vol_ratio_21_252 = vol_21d / vol_252d   (stress regime when > 1)
    #
    #   risk (on the last 252 daily returns unless noted):
    #       {prefix}_risk_sharpe_252d, {prefix}_risk_sharpe_63d (last 63)
    #       {prefix}_risk_var_normal_1pct, {prefix}_risk_var_hist_1pct
    #       {prefix}_risk_var_gap = hist VaR - normal VaR   (tail fatness)
    #       {prefix}_risk_expected_shortfall
    #       {prefix}_risk_max_drawdown_252d (last 252 prices), _full (all prices)
    #       {prefix}_risk_skew_252d, {prefix}_risk_kurtosis_252d
    #       {prefix}_risk_arith_geo_gap = arithmetic - geometric mean of simple returns
    #
    #   technicals:
    #       for lb in (21, 63, 126, 252):
    #           {prefix}_tech_sma_dist_{lb}d = last price / last SMA(lb) - 1
    #               (a distance, not the SMA itself -- price levels don't compare
    #                across tickers)
    #       {prefix}_tech_rsi_14d           = _rsi(px, 14)
    #       {prefix}_tech_pct_from_52w_high = _pct_from_extreme(px, 252, high=True)
    #       {prefix}_tech_pct_from_52w_low  = _pct_from_extreme(px, 252, high=False)
    #       {prefix}_tech_ma_cross_50d / _200d = technical.ma_crossover_state
    #       {prefix}_tech_ma_cross_age_50d     = technical.ma_crossover_age
    #
    #   if anomalies (stocks only -- index frames are too short and these are
    #   stock-level effects):
    #       {prefix}_evt_momentum_12_1   = event_study.momentum_12_1(px)
    #       {prefix}_evt_reversal_24_36m = event_study.long_horizon_reversal(px)
    #
    #   if a "volume" column has data:
    #       {prefix}_vol_liq_rel_volume_21d   = mean volume last 21 / mean last 252
    #       {prefix}_vol_liq_log_dollar_volume = log1p(recent mean volume * last price)
    #
    #   return the dict
    raise NotImplementedError("price_features")


def index_features(indices: dict[str, pd.DataFrame], risk_free: pd.Series | None = None) -> dict[str, float]:
    """Reduce DS2 to a feature row: one block per index.

    The same `price_features` treatment applied to each index, prefixed by a
    cleaned ticker. `^VIX` is kept: its *level* is a direct measure of expected
    market volatility over the next 30 days -- this project's forecast horizon.
    """
    # Pseudocode:
    #   out = {}
    #   for each (ticker, frame):
    #       key = ticker without the leading "^", lowercased  ("^GSPC" -> "gspc")
    #       merge price_features(frame, risk_free, prefix=f"idx_{key}",
    #                            anomalies=False) into out
    #   return out
    raise NotImplementedError("index_features")


def relative_features(
    equity: pd.DataFrame,
    indices: dict[str, pd.DataFrame],
    risk_free: pd.Series | None = None,
    *,
    benchmark: str = "^GSPC",
    factor_tickers: tuple[str, ...] = DEFAULT_FACTOR_TICKERS,
) -> dict[str, float]:
    """Chapters 8-12: the stock measured against the indices. The core of DS1 x DS2.

    R-square says what fraction of the stock's variance the market explains,
    and 1 - R-square is the share left for firm-specific news. Handing the
    model that ratio explicitly means it can learn to weight the text block
    differently by regime.

        Ch 8   `scl_*`     one univariate SCL per index
        Ch 9   `capm_*`    the SML fair return implied by the fitted beta, and
                           the gap between it and what the stock actually did
        Ch 10  `ff_*`      one *joint* regression on market + SMB + HML proxies
        Ch 11  `evt_*`     abnormal returns and CAR against the market model
        Ch 12  `tech_rs_*` relative strength against the benchmark

    `capm_alpha_realised` is not the same object as `scl_gspc_alpha`: the SCL
    alpha is a regression intercept over five years; `capm_alpha_realised`
    compares the trailing annual return against the SML's fair return.
    """
    # Pseudocode:
    #   out = {}
    #   if equity empty or no adj_close: return out
    #   stock_ret = log returns of equity adj_close; if fewer than 30: return out
    #   stock_excess = stock_ret - _daily_risk_free(risk_free, stock_ret.index)
    #   index_returns = {ticker: log returns of that index}   (computed ONCE)
    #
    #   for each (ticker, frame) in indices:
    #       skip empty frames, "^VIX" (not an asset), and factor_tickers
    #           (those go in the joint regression below)
    #       key = cleaned ticker
    #       mkt_excess = index log returns - daily risk-free
    #       scl = index_model.fit_scl(stock_excess, mkt_excess)  (skip on ValueError)
    #       emit scl_{key}_alpha, _alpha_annual, _alpha_tstat, _beta, _beta_tstat,
    #            _r_squared, _correlation, _residual_std, _information_ratio,
    #            _firm_specific_share
    #       rolling beta (126 bars): if more than 126 values:
    #            scl_{key}_beta_now = last; scl_{key}_beta_delta = last - 126 bars ago
    #       merge _capm_features(equity, frame, scl.beta, risk_free, key)
    #       merge _event_features(stock_ret, index log returns, key)
    #       if ticker == benchmark:
    #            tech_rs_63d, tech_rs_252d  = technical.relative_strength
    #            tech_rs_trend_63d          = technical.relative_strength_trend
    #
    #   merge _multifactor_features(stock_excess, index_returns, risk_free,
    #                               benchmark, factor_tickers)
    #   return out
    raise NotImplementedError("relative_features")


def _capm_features(
    equity: pd.DataFrame,
    index_frame: pd.DataFrame,
    beta: float,
    risk_free: pd.Series | None,
    key: str,
) -> dict[str, float]:
    """Chapter 9: the SML fair return, and how far the stock sat from it.

    Every rate here is annual, which is the trap this function exists to close.
    `capm.sml_alpha` cannot detect a caller mixing an annualised return with a
    daily risk-free rate. Doing the annualisation in one place means no other
    call site has to get it right.
    """
    # Pseudocode:
    #   if beta not finite: return {}
    #   need at least 253 prices for both stock and index, else {}
    #   rf_annual = last risk-free value / 100, default 0.04 if missing/not finite
    #   mrp = capm.realised_market_risk_premium(index log returns, rf_annual)
    #       (full history, shrunk -- see that docstring)
    #   if mrp not finite: use DEFAULT_MARKET_RISK_PREMIUM and remember you did
    #   fair = capm.sml_expected_return(beta, rf_annual, mrp)
    #   realised = simple annual return over the last 252 bars
    #       (expm1 of the log return between iloc[-253] and iloc[-1])
    #   return {
    #     capm_{key}_fair_return, capm_{key}_market_risk_premium,
    #     capm_{key}_alpha_realised = capm.sml_alpha(realised, beta, rf, mrp),
    #     capm_{key}_mrp_is_default = 1.0 or 0.0 }
    raise NotImplementedError("_capm_features")


def _event_features(stock_ret: pd.Series, mkt_ret: pd.Series, key: str) -> dict[str, float]:
    """Chapter 11: cumulative abnormal return over the most recent month.

    The market model's alpha and beta are fitted on an **estimation window that
    ends before the event window begins**. Fitting on the whole series and then
    measuring its tail biases every CAR toward zero.

    Fits on **total** returns, not excess (Chapter 11's market model).
    """
    # Pseudocode:
    #   inner-join stock and market returns, drop NaNs
    #   event_days = 21, estimation_days = 252
    #   if fewer than estimation + event + 10 rows: return {}
    #   estimation = the 252 rows just BEFORE the last 21
    #   event      = the last 21 rows
    #   market_model = index_model.fit_scl(estimation stock, estimation market)
    #       (return {} on ValueError)
    #   window = event_study.cumulative_abnormal_return(event stock, event market,
    #                                                   model alpha, model beta)
    #   return { evt_{key}_car_21d: window.car, evt_{key}_car_tstat: window.tstat,
    #            evt_{key}_abnormal_std: window.std_abnormal }
    raise NotImplementedError("_event_features")


def _multifactor_features(
    stock_excess: pd.Series,
    index_returns: dict[str, pd.Series],
    risk_free: pd.Series | None,
    benchmark: str,
    factor_tickers: tuple[str, ...],
) -> dict[str, float]:
    """Chapter 10: one joint regression on market, SMB proxy, and HML proxy.

    Emitted only when every factor is available. A loading from a two-factor
    model is not comparable to the same-named loading from a three-factor one.
    """
    # Pseudocode:
    #   market = index_returns[benchmark]; small = index_returns["^RUT"]
    #   value, growth = index_returns for the first two factor_tickers
    #   if any of the four is missing: return {}
    #   factors = {
    #     "market": market - daily risk-free,
    #     "smb":    multifactor.smb_proxy(small, market),   # NO risk-free here:
    #     "hml":    multifactor.hml_proxy(value, growth),   # spreads are self-financing
    #   }
    #   fit = multifactor.fit_multifactor(stock_excess, factors)
    #       (return {} on ValueError / LinAlgError)
    #   for each factor name: ff_beta_{name}, ff_tstat_{name}
    #   plus ff_alpha, ff_alpha_annual, ff_r_squared, ff_adj_r_squared,
    #        ff_residual_std, ff_firm_specific_share
    raise NotImplementedError("_multifactor_features")


# --- helpers -------------------------------------------------------------


def _daily_risk_free(risk_free: pd.Series | None, index: pd.Index) -> pd.Series:
    """De-annualize the risk-free rate and align it to a return index.

    The conversion is geometric ((1+r)^(1/252) - 1), not r/252, to stay
    consistent with `finance.risk.sharpe_ratio`. Reindexed with forward-fill:
    the rate is quoted on business days and the return index may include days
    FRED does not cover.
    """
    # Pseudocode:
    #   if no risk_free: return a Series of 0.0 on `index`
    #   annual = risk_free reindexed onto `index` with forward-fill, NaN -> 0
    #   return (1 + annual) ^ (1/252) - 1
    raise NotImplementedError("_daily_risk_free")


def _rsi(prices: pd.Series, period: int = 14) -> float:
    """Wilder's Relative Strength Index, read at the last bar.

    Bounded in [0, 100] and mean-reverting -- a genuinely different kind of
    feature from the unbounded return and volatility columns around it.
    """
    # Pseudocode:
    #   if fewer than period + 1 prices: return NaN
    #   delta = day-to-day price change
    #   gain = positive deltas (negatives -> 0), Wilder-smoothed
    #          (exponential mean with alpha = 1/period, adjust=False)
    #   loss = magnitude of negative deltas, smoothed the same way
    #   if last loss == 0: return 100
    #   rs = last gain / last loss
    #   return 100 - 100 / (1 + rs)
    raise NotImplementedError("_rsi")


def _pct_from_extreme(prices: pd.Series, lookback: int, high: bool) -> float:
    """Distance from the rolling high or low, as a fraction.

    Scale-free, so it is comparable across a $12 stock and a $900 one.
    """
    # Pseudocode:
    #   window = last `lookback` prices; if fewer than 2: NaN
    #   extreme = max of window if high else min
    #   return last price / extreme - 1   (NaN if extreme <= 0)
    raise NotImplementedError("_pct_from_extreme")
