"""The machine learning pipeline. **This is the file you own.**

Everything else in this project exists to put a clean DataFrame in front of
this module. The structure follows the Group20 final-project notebook on
purpose: `ColumnTransformer` -> `Pipeline` -> `cross_validate` baseline ->
`GridSearchCV` over a multi-model `param_grid`.

**The one thing that is different, and why.** Every split in that notebook used
`train_test_split(..., random_state=0)` and `StratifiedKFold`. Both shuffle.
Shuffling is correct for independent rows and *catastrophic* here, where rows
are dated and overlapping:

1. **Lookahead.** A shuffled fold trains on August and validates on May.
2. **Overlapping labels.** Weekly as-of dates with a 21-day horizon means
   consecutive rows share three of four weeks of forward return.

So this project uses `TimeSeriesSplit` with a purge gap (`evaluate.py`). Your
scores will look *worse* than the notebook's, and that is the point.

**Calibrate your expectations before you start tuning.** A 30-day equity return
is close to unpredictable. Out-of-sample R-squared of 0.01 is a genuine result.
R-squared 0.4 means something leaked. Directional accuracy of 52-55% is good;
above 60% sustained is a bug until proven otherwise.

SCAFFOLD: every body below is pseudocode for you to implement.
"""

from __future__ import annotations

import logging

import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.compose import ColumnTransformer
from sklearn.decomposition import TruncatedSVD
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Ridge
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from .features.assemble import META_PREFIX, TEXT_PREFIX

log = logging.getLogger(__name__)

__all__ = [
    "split_columns",
    "build_preprocessor",
    "build_pipeline",
    "baseline_models",
    "param_grid",
    "AdaptiveSVD",
    "TEXT_SVD_COMPONENTS",
]

# TF-IDF on a concatenated news corpus produces tens of thousands of columns
# against a panel of a couple of thousand rows. TruncatedSVD compresses each
# text block to this many dense components. TruncatedSVD rather than PCA
# because it accepts sparse input without densifying.
TEXT_SVD_COMPONENTS = 24


class AdaptiveSVD(BaseEstimator, TransformerMixin):
    """TruncatedSVD that clamps `n_components` to what the data can support.

    Plain `TruncatedSVD` raises when `n_components` exceeds the number of
    features. A thin corpus can leave a TF-IDF vocabulary of fewer than 24
    terms, and the vocabulary size is not knowable until the vectoriser has
    been fitted inside the fold. Clamping beats crashing on `py run.py demo`.
    """

    def __init__(self, n_components: int = TEXT_SVD_COMPONENTS, random_state: int = 0) -> None:
        # Pseudocode: store both arguments unchanged (sklearn's get_params needs this)
        raise NotImplementedError("AdaptiveSVD.__init__")

    def fit(self, X, y=None):
        # Pseudocode:
        #   n_features = X.shape[1]
        #   self.n_components_ = max(1, min(self.n_components, n_features - 1))
        #       (TruncatedSVD needs n_components strictly below n_features)
        #   log.debug if it had to clamp
        #   self.svd_ = TruncatedSVD(self.n_components_, random_state).fit(X)
        #   return self
        raise NotImplementedError("AdaptiveSVD.fit")

    def transform(self, X):
        # Pseudocode: return self.svd_.transform(X)
        raise NotImplementedError("AdaptiveSVD.transform")

    def get_feature_names_out(self, input_features=None):
        # Pseudocode: np.array of "svd0", "svd1", ... up to n_components_
        raise NotImplementedError("AdaptiveSVD.get_feature_names_out")

    @property
    def explained_variance_ratio_(self):
        """Forwarded so the #ML-2 knee plot works without unwrapping."""
        # Pseudocode: return self.svd_.explained_variance_ratio_
        raise NotImplementedError("AdaptiveSVD.explained_variance_ratio_")


def split_columns(panel: pd.DataFrame) -> tuple[list[str], list[str]]:
    """Partition panel columns into (numeric features, text features).

    `meta_*` and `target` are excluded from both -- feeding `meta_symbol` to
    the model would let it learn per-ticker biases that will not generalise.
    """
    # Pseudocode:
    #   text    = columns starting with TEXT_PREFIX
    #   numeric = columns NOT starting with META_PREFIX or TEXT_PREFIX,
    #             not "target", and with a numeric dtype
    #   return numeric, text
    raise NotImplementedError("split_columns")


def build_preprocessor(
    numeric_cols: list[str],
    text_cols: list[str],
    *,
    max_features: int = 20_000,
    svd_components: int = TEXT_SVD_COMPONENTS,
    ngram_range: tuple[int, int] = (1, 2),
) -> ColumnTransformer:
    """The ColumnTransformer: numeric on one branch, each text block on its own.

    Numeric branch -- median imputation (financial features have heavy tails;
    a mean is dragged by outliers) then StandardScaler.

    Text branches -- one TfidfVectorizer + AdaptiveSVD **per block**, so
    "what the baseline said" and "what the recent window said" stay distinct
    feature groups. Usually zero text branches on the default panel.

    Every fitted transformation lives inside the returned object, so
    `cross_validate` and `GridSearchCV` refit it per fold.

    #ML-1  Try `sublinear_tf=True` on the vectorizers.
    #ML-2  `svd_components=24` is a guess. Plot
           `explained_variance_ratio_.cumsum()` and pick the knee.
    """
    # Pseudocode:
    #   numeric branch = Pipeline(SimpleImputer(median) -> StandardScaler)
    #   transformers = [("numeric", numeric branch, numeric_cols)]
    #   for each text col:
    #       append (f"text_{col}",
    #               Pipeline(TfidfVectorizer(max_features, ngram_range, min_df=2,
    #                        max_df=0.85, stop_words="english",
    #                        strip_accents="unicode", lowercase=True)
    #                        -> AdaptiveSVD(svd_components, random_state=0)),
    #               col)   <- bare string, NOT [col]: a list hands the
    #                         vectorizer a DataFrame and it raises a shape error
    #   return ColumnTransformer(transformers, remainder="drop",
    #                            verbose_feature_names_out=True)
    raise NotImplementedError("build_preprocessor")


def build_pipeline(
    panel: pd.DataFrame,
    model=None,
    **preprocessor_kwargs,
) -> Pipeline:
    """Preprocessor plus estimator, ready for `.fit`, `cross_validate`, or a grid.

        pipe = build_pipeline(panel, Ridge(alpha=10))
        pipe.fit(X_train, y_train)

    Defaults to Ridge: fast, stable under collinearity, readable coefficients.
    """
    # Pseudocode:
    #   numeric, text = split_columns(panel)
    #   if both empty: ValueError("panel has no usable feature columns")
    #   return Pipeline([("preprocessor", build_preprocessor(numeric, text, **kwargs)),
    #                    ("model", model or Ridge(alpha=1.0, random_state=0))])
    #   (the step names "preprocessor" and "model" matter: param_grid uses them)
    raise NotImplementedError("build_pipeline")


def baseline_models() -> dict[str, object]:
    """Three models for the first `cross_validate` pass, before any tuning.

    Linear, bagged trees, boosted trees -- in their regression forms.

    #ML-3  Add a persistence baseline: predict zero, or the trailing 21-day
           return. If none of these beat "predict zero", tuning will not help.
    """
    # Pseudocode: return a dict of
    #   "Ridge":             Ridge(alpha=1.0, random_state=0)
    #   "Random Forest":     RandomForestRegressor(n_estimators=200, max_depth=6,
    #                        min_samples_leaf=20, random_state=0, n_jobs=-1)
    #                        (shallow on purpose, or it memorises the panel)
    #   "Gradient Boosting": GradientBoostingRegressor(n_estimators=200,
    #                        learning_rate=0.05, max_depth=3, subsample=0.8, random_state=0)
    raise NotImplementedError("baseline_models")


def param_grid(panel: pd.DataFrame | None = None) -> list[dict]:
    """A multi-model grid for GridSearchCV, in the notebook's shape.

    All three estimators in one grid so the search picks model family and
    hyperparameters in one pass, on the same folds. Sized to run in minutes on
    the synthetic panel.

    #ML-4  Alternatives to TruncatedSVD for the text block.
    #ML-5  Sample weights decaying with `as_of`.
    """
    # Pseudocode: a list of three dicts, each with "model": [estimator] plus
    #   Ridge:  model__alpha in [0.1, 1, 10, 100]
    #   RF:     model__n_estimators [200, 400], model__max_depth [4, 6, 10],
    #           model__min_samples_leaf [10, 20]
    #   GB:     model__n_estimators [100, 200], model__learning_rate [0.02, 0.05, 0.1],
    #           model__max_depth [2, 3, 4]
    #   ONLY if panel is given and has text columns:
    #       add "preprocessor__text_text_recent__svd__n_components": [12, 24, 48]
    #       to the Ridge grid (naming a missing step makes GridSearchCV.fit raise)
    raise NotImplementedError("param_grid")


# --- what is left for you ------------------------------------------------
#
# #ML-6   Ablation. Numeric-only, then text-only, then both.
# #ML-7   `target_kind="direction"` (classification), calibrated.
# #ML-8   Predict the Chapter 8 *residual* (`finance.index_model.residual_series`)
#         instead of the raw return, then add the market back via beta.
# #ML-9   Multi-horizon output (1, 5, 10, 21 days) for the app's 30-day path.
# #ML-10  Quantile regression (0.1, 0.5, 0.9) for an honest fan chart.
# #ML-11  A sequence model over raw daily bars, after the tabular baseline.
