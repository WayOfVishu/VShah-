"""
Honest evaluation: splits that respect matches, metrics that respect
probabilities. Same idea as Stocks' evaluate.py: left alone, a model
evaluation lies to you.

**Split by match, never by row.** Participant rows are not independent. A
match contributes ten of them, the five teammates share one label, and the
five opponents have exactly the opposite one. Split those rows at random and
the near-twin of almost every test row sits in training: the same ten
champions, from a different seat, with a label you can read straight off it.
The model gets credit for looking up the answer. This is Stocks' overlapping-
labels problem in a different costume -- there, neighbouring weeks shared a
label window; here, neighbouring rows share a match -- and the fix has the same
shape: move whole groups, never pieces of one. `match_grouped_split` does it.
`naive_row_split` exists only so #EVAL-2 can measure what skipping it costs.

**Three splits, not two.** train fits the weights; val decides when to stop
and which settings win (#DL-3, #DL-4); test is looked at once per experiment,
for the number you report. Tune against test and the reported number is
optimistic in a way you cannot defend -- the draft's Section 9 rule.

**Chronological, when it matters.** Within one patch, "train on earlier
matches, test on later ones" costs little and is the honest simulation of
using the model tomorrow. Across a patch boundary it stops being optional.

**The metrics.** `classification_report` leads with ROC-AUC but prints four
numbers, because each one answers a different question:

    roc_auc     ranking: does a higher predicted probability mean a win more
                often? 0.5 is a coin flip. Blind to calibration.
    log_loss    the quantity the networks are trained to minimise. ln(2) =
                0.693 is what a 50/50 guess scores; lower is better.
    brier       mean squared error of the probability. 0.25 for a 50/50 guess.
    accuracy    at a 0.5 threshold. Reported because people ask for it; the
                least informative of the four.

The recommender (#REC-1) ranks items by *differences* in predicted
probability, so calibration matters here more than it would for a plain
classifier -- see #DL-6.

**The canary.** On data where the labels are independent of every feature
(`SyntheticSpec(signal=0)`), any model scoring far from AUC 0.5 has found a
leak. How far is "far" depends on the test size, so the tolerance is computed
from it: three standard errors of AUC under the null hypothesis (the Mann-
Whitney variance, (n0 + n1 + 1) / (12 n0 n1)).

SCAFFOLD: constants and dataclass fields are kept; every body is pseudocode.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd
from sklearn.metrics import log_loss, roc_auc_score

from leagueml.config import SEED

__all__ = [
    "Splits",
    "match_grouped_split",
    "chronological_split",
    "naive_row_split",
    "classification_report",
    "auc_null_se",
    "EvaluationResult",
    "compare",
]

FLOOR = "logistic_regression"
MAJORITY = "majority"


@dataclass(frozen=True)
class Splits:
    """Row indices for train / val / test."""

    train: np.ndarray
    val: np.ndarray
    test: np.ndarray
    kind: str

    def n_matches(self, match_ids) -> dict[str, int]:
        # Pseudocode: {"train": distinct match ids among train rows, "val": ..., "test": ...}
        raise NotImplementedError("Splits.n_matches")


def _allocate(ordered_matches: np.ndarray, match_ids: np.ndarray, val_size: float,
              test_size: float, kind: str) -> Splits:
    """Cut an ordered list of matches into train | val | test and map back to rows."""
    # Pseudocode:
    #   n = number of matches; n_test = max(1, round(n * test_size)); n_val likewise
    #   train would be empty -> ValueError
    #   test matches = the LAST n_test in order; val = the n_val before them
    #   map back to rows with np.isin(match_ids, ...)
    #   return Splits(train rows, val rows, test rows, kind)
    raise NotImplementedError("_allocate")


def match_grouped_split(match_ids, *, val_size: float = 0.15, test_size: float = 0.15,
                        seed: int = SEED) -> Splits:
    """Random split over *matches*: every row of a match lands on the same side."""
    # Pseudocode: unique match ids, shuffled with default_rng(seed),
    #   then _allocate(..., "match-grouped")
    raise NotImplementedError("match_grouped_split")


def chronological_split(match_ids, start_ts, *, val_size: float = 0.15,
                        test_size: float = 0.15) -> Splits:
    """Train on the earliest matches, validate on the next, test on the latest.

    Grouped by construction: the cut is between matches, and every row of a
    match carries that match's start time.
    """
    # Pseudocode:
    #   earliest start_ts per match id (pandas groupby(ids).min()), stable sort by time
    #   _allocate(those match ids in time order, ..., "chronological")
    raise NotImplementedError("chronological_split")


def naive_row_split(n_rows: int, *, val_size: float = 0.15, test_size: float = 0.15,
                    seed: int = SEED) -> Splits:
    """**Wrong on purpose** for participant rows -- it splits matches in pieces.

    Exists for #EVAL-2 only: run the same model under this and under
    match_grouped_split, and the difference in test score is the leak, measured.
    Harmless on match-level rows (one row per match), which is also worth
    noticing.
    """
    # Pseudocode: treat each row as its own "match" (that IS the mistake):
    #   rows = arange(n_rows); order = default_rng(seed).permutation(n_rows)
    #   _allocate(order, rows, ..., "naive-row")
    raise NotImplementedError("naive_row_split")


def auc_null_se(y_true) -> float:
    """Standard error of ROC-AUC when predictions carry no information."""
    # Pseudocode: n1 = count of 1s, n0 = count of 0s; NaN if either is 0
    #   return sqrt((n0 + n1 + 1) / (12 * n0 * n1))
    raise NotImplementedError("auc_null_se")


def classification_report(y_true, p_win) -> dict[str, float]:
    """ROC-AUC, log-loss, Brier and accuracy for one model's predicted probabilities."""
    # Pseudocode:
    #   y float; p clipped to [1e-7, 1 - 1e-7] (log_loss of exactly 0 or 1 is infinite)
    #   roc_auc  = roc_auc_score, or NaN if y has only one class
    #   log_loss = log_loss(y, p, labels=[0, 1])
    #   brier    = mean((p - y)^2)
    #   accuracy = mean((p >= 0.5) == (y == 1))
    #   n        = float(len(y))
    raise NotImplementedError("classification_report")


@dataclass
class EvaluationResult:
    """Scores for several models on one test set, plus what to make of them."""

    scores: dict[str, dict[str, float]]
    split: str
    n_matches: dict[str, int] = field(default_factory=dict)
    notes: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    leak_detected: bool = False

    def to_frame(self) -> pd.DataFrame:
        # Pseudocode: DataFrame(scores) transposed (one row per model),
        #   columns roc_auc, log_loss, brier, accuracy, n
        raise NotImplementedError("EvaluationResult.to_frame")

    def summary(self) -> str:
        # Pseudocode:
        #   header f"{split} split -- matches: train N, val N, test N"
        #   to_frame() with n as int, rounded to 4 places
        #   each note indented, each warning prefixed "!!"
        #   join with newlines
        raise NotImplementedError("EvaluationResult.summary")


def compare(predictions: dict[str, np.ndarray], y_test, *, split: str,
            n_matches: dict[str, int] | None = None, canary: bool = False,
            synthetic: bool = False) -> EvaluationResult:
    """Score every model on the same test labels and write down the comparisons
    that stop a table from being over-read -- printed with the numbers rather
    than left to memory, same as Stocks' EvaluationResult.summary()."""
    # Pseudocode:
    #   scores = {name: classification_report(y_test, p)}; result = EvaluationResult(...)
    #   se = auc_null_se(y_test)
    #   if canary: tolerance = 3 * se; for every model except MAJORITY:
    #       |AUC - 0.5| > tolerance -> leak_detected = True + warning ("That is a leak, not a pattern")
    #       else a note "canary clean for {name} ..."
    #   if FLOOR scored and not canary: for every other non-majority model, a note with
    #       AUC and log-loss differences vs the floor, and "a gap inside +/- se is noise
    #       until #EVAL-3 repeats it"
    #   if MAJORITY scored: any model with log_loss > 1.05 * majority's -> warning
    #       ("confident and wrong. Overfit (#DL-3) or miscalibrated (#DL-6)")
    #   if synthetic: note that numbers measure plumbing, not skill at League
    #   return result
    raise NotImplementedError("compare")


