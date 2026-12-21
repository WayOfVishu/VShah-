"""Assemble the datasets into one training row, and rows into a panel.

    build_row(bundle)          one DatasetBundle -> one feature row
    build_panel(symbols, ...)  a walk-forward sweep -> the training DataFrame
    compute_target(...)        the forward return label

The output frame has three kinds of column, distinguished by prefix, and
`pipeline.py` routes them to different transformers on that basis:

    meta_*   symbol, as_of, provenance. Never features. Dropped before fitting.
    text_*   raw strings, for TfidfVectorizer. **Empty by default** -- see below.
    <rest>   numeric features -- eq_, idx_, scl_, capm_, ff_, evt_, tech_, gem_.
    target   the label.

**Why `text_*` is empty by default.** Three raw corpora TF-IDF'd into 24 SVD
components each was 72 unnamed columns against ~150 named ones. Those corpora
now go to `ingest/gemini.py`, and `features/synthesis.py` flattens the result
into ~15 `gem_*` columns. Pass `include_raw_text=True` to restore the old
blocks for #ML-6's ablation.

**The lexicon features stayed.** `ds2_*`, `ds3_*`, `ds5_*` and `shift_*` come
from `features/text.py` -- the control group the `gem_*` block has to beat.

**Why the whole design turns on this file.** The spec produces one labelled row
per ticker, and one row cannot train anything. `build_panel` sweeps `as_of`
backwards through history and calls `build_datasets` at each stop, so a single
prediction becomes a panel of thousands of rows.

SCAFFOLD: every body below is pseudocode for you to implement.
"""

from __future__ import annotations

import logging
from datetime import date, timedelta

import numpy as np
import pandas as pd

from ..finance import returns as ret
from ..ingest.registry import DatasetBundle, Registry, build_datasets
from ..windows import DEFAULT_HORIZON_DAYS, WindowSpec, as_of_grid
from . import synthesis, tabular, text

log = logging.getLogger(__name__)

__all__ = ["build_row", "build_panel", "compute_target", "META_PREFIX", "TEXT_PREFIX"]

META_PREFIX = "meta_"
TEXT_PREFIX = "text_"


def build_row(
    bundle: DatasetBundle,
    sentiment_backend: str = "vader",
    *,
    include_raw_text: bool = False,
) -> dict[str, object]:
    """One DatasetBundle -> one flat row.

    The cross-dataset features are the ones most likely to carry signal:

        scl_*, capm_*, ff_*, evt_*   DS1 x DS2 (stock against the indices)
        gem_macro_divergence         company tone against the macro backdrop
        shift_*                      the lexicon control's own baseline-vs-recent
    """
    # Pseudocode:
    #   spec = bundle.spec
    #   row = meta columns:
    #       meta_symbol, meta_as_of (pd.Timestamp), meta_synthetic (sorted, comma-joined),
    #       meta_n_synthetic, meta_grounding (brief.grounding, or "none" if no brief)
    #   row += tabular.price_features(prices_equity, risk_free, prefix="eq")      # DS1
    #   row += tabular.index_features(prices_index, risk_free)                    # DS2
    #   row += tabular.relative_features(prices_equity, prices_index, risk_free)  # DS1 x DS2
    #   row += synthesis.brief_features(bundle.sentiment_brief)                   # DS3
    #   lexicon control group:
    #       text_stats_features(news_baseline, "ds2", spec.news_baseline.days, backend)
    #       text_stats_features(news_recent,   "ds3", spec.news_recent.days, backend)
    #       text_stats_features(macro_text,    "ds5", spec.macro.days, backend)
    #       sentiment_shift_features(news_baseline, news_recent, both day counts, backend)
    #   if include_raw_text: text_baseline / text_recent / text_macro
    #       = text.corpus_for_vectorizer(each corpus)
    #   macro panel (if not empty): forward-fill, then for each column:
    #       macro_<col>_level     = last value
    #       macro_<col>_delta_21d = last - value 21 rows earlier (only if > 21 rows)
    #   return row
    raise NotImplementedError("build_row")


def compute_target(
    prices: pd.DataFrame,
    as_of: date,
    horizon_days: int = DEFAULT_HORIZON_DAYS,
    kind: str = "log_return",
) -> float:
    """The label: what the stock did over the `horizon_days` after `as_of`.

    `prices` here must extend **past** `as_of` -- it is deliberately not the
    DS1 frame, which stops at `as_of` by the leakage rule.

    Kinds:
        log_return   cumulative log return over the horizon. The default.
        direction    1 if the return is positive, else 0.
        volatility   realised annualised volatility over the horizon.
    """
    # Pseudocode:
    #   if prices empty or no "adj_close": NaN
    #   px = adj_close without NaN
    #   start = position of the last row dated on or before as_of (none -> NaN)
    #   end = start + horizon_days   (trading rows, not calendar days)
    #   if end is past the data: NaN  (forward window not elapsed yet)
    #   log_return -> log(px[end] / px[start])
    #   direction  -> 1.0 if px[end] > px[start] else 0.0
    #   volatility -> std (ddof=1) of ret.log_returns(px[start..end]) * sqrt(252),
    #                 NaN if fewer than 2 returns
    #   any other kind -> ValueError(f"unknown target kind {kind!r}")
    raise NotImplementedError("compute_target")


def build_panel(
    symbols: list[str],
    start: date,
    end: date,
    *,
    step_days: int = 7,
    horizon_days: int = DEFAULT_HORIZON_DAYS,
    target_kind: str = "log_return",
    registry: Registry | None = None,
    sentiment_backend: str = "vader",
    include_raw_text: bool = False,
    progress: bool = True,
) -> pd.DataFrame:
    """The walk-forward sweep: build the training panel.

    For each symbol and each as-of date on the grid, build every dataset as
    they looked on that date, reduce them to a row, and label it with the
    realised forward return.

    Cost: with the cache cold every (symbol, as_of) is ~20 GDELT calls plus one
    Gemini call. Start with `py run.py build-panel --symbols AAPL --synthetic`.

    The returned frame is sorted by as-of date. Do not shuffle it -- see
    `evaluate.py` on why the split has to respect time.
    """
    # Pseudocode:
    #   registry = registry or Registry()
    #   grid = as_of_grid(start, end, step_days, horizon_days)
    #   if grid empty: ValueError explaining the last ~horizon days are unlabellable
    #   rows = []
    #   for symbol in symbols:
    #       label_prices = _fetch_label_prices(registry, symbol, grid[0], grid[-1], horizon_days)
    #           (ONE fetch per symbol, reused for every as-of)
    #       for as_of in grid:
    #           log progress every 25 bundles if progress
    #           try:
    #               bundle = build_datasets(symbol, as_of, registry=registry,
    #                                       spec=WindowSpec.for_as_of(as_of))
    #               row = build_row(bundle, sentiment_backend, include_raw_text=...)
    #               row["target"] = compute_target(label_prices, as_of, horizon_days, target_kind)
    #               rows.append(row)
    #           except Exception: log a warning and skip (one bad as-of must not kill the sweep)
    #   if no rows: RuntimeError("panel is empty ...")
    #   panel = DataFrame(rows), drop rows whose target is NaN, sort by meta_as_of, reset index
    #   _warn_on_leakage(panel)
    #   return panel
    raise NotImplementedError("build_panel")


def _fetch_label_prices(registry: Registry, symbol: str, first_as_of: date,
                        last_as_of: date, horizon_days: int) -> pd.DataFrame:
    """Prices spanning the whole grid plus the forward horizon, for labelling only.

    Kept strictly separate from the DS1 frames that produce features. DS1 stops
    at its as-of date; this one deliberately runs past it.
    """
    # Pseudocode:
    #   from ..windows import DateWindow
    #   pad = int(horizon_days * 7 / 5) + 10        (trading days -> calendar days, plus slack)
    #   window = DateWindow(first_as_of - 10 days, last_as_of + pad days)
    #   try: return registry.prices.fetch_prices(symbol, window)
    #   except: log a warning, return registry._synthetic_prices.fetch_prices(symbol, window)
    raise NotImplementedError("_fetch_label_prices")


def _warn_on_leakage(panel: pd.DataFrame) -> None:
    """Cheap sanity checks that catch the mistakes that matter.

    A feature correlating with the target at 0.9 is not a discovery, it is a
    bug, and it is much better to hear about it here.
    """
    # Pseudocode:
    #   if no target column or all NaN: return
    #   numeric = numeric columns minus target and meta_*, minus zero-variance columns
    #   corr = |numeric.corrwith(target)|, sorted descending
    #   if any > 0.8: log.warning naming up to 5 of them ("possible leakage ...")
    #   count rows with meta_n_synthetic > 0; if any: log.warning that scores
    #       measure plumbing, not predictive power
    raise NotImplementedError("_warn_on_leakage")
