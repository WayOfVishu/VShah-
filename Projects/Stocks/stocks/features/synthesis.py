"""DS3 -> feature row: the synthesised sentiment brief as numeric columns.

This module replaces what three TF-IDF blocks used to do, and the shape of the
replacement is the point.

**Before.** Three raw corpora (`text_baseline`, `text_recent`, `text_macro`)
each went through `TfidfVectorizer` -> `AdaptiveSVD`, producing 72 columns
named `svd0 .. svd23` three times over. Nobody could say what any of them
measured.

**After.** One Gemini call per (symbol, as-of) returns a fixed schema, and this
module flattens it to about fifteen `gem_*` columns with names that state what
they measure.

**The interaction features are where the value concentrates.** What a model
cannot easily discover from a couple of thousand rows is that sentiment matters
*more* when attention is high and confidence is high, and not at all when the
brief was hedged. `gem_conviction` and `gem_weighted_shift` encode those
interactions explicitly.

**Missing is a value, not an absence.** Every field can be None -- the model is
instructed to return null rather than guess -- and None becomes NaN here, never
0.0. Zero sentiment means balanced coverage, which is a real reading.
`gem_n_missing` counts the nulls so the model can learn to distrust a sparse
brief wholesale.

SCAFFOLD: every body below is pseudocode for you to implement.
"""

from __future__ import annotations

import numpy as np

from ..ingest.gemini import BRIEF_FIELDS, SentimentBrief

__all__ = ["brief_features", "GEM_PREFIX"]

GEM_PREFIX = "gem_"


def brief_features(brief: SentimentBrief | None) -> dict[str, float]:
    """Flatten a `SentimentBrief` into `gem_*` numeric features.

    Returns the full key set even when `brief` is None, because every row in
    the panel must carry identical columns -- a ragged frame makes structural
    absence indistinguishable from random missingness.
    """
    # Pseudocode:
    #   f = {gem_<name>: NaN for every name in BRIEF_FIELDS}
    #   also NaN: gem_n_documents, gem_n_themes, gem_n_missing, gem_is_synthetic,
    #             gem_conviction, gem_weighted_shift, gem_sentiment_gap,
    #             gem_macro_divergence
    #   if brief is None: return f
    #
    #   for each name in BRIEF_FIELDS: value = getattr(brief, name); NaN if None
    #   gem_n_documents  = brief.n_documents
    #   gem_n_themes     = len(brief.themes)
    #   gem_n_missing    = how many BRIEF_FIELDS were None
    #   gem_is_synthetic = 1.0 / 0.0 from brief.is_synthetic
    #
    #   only when every input is present (else leave NaN):
    #   gem_conviction       = recent_sentiment * confidence * max(0, 1 - uncertainty)
    #                          (missing uncertainty counts as 0)
    #   gem_weighted_shift   = sentiment_shift * attention_level
    #   gem_sentiment_gap    = sentiment_shift - (recent_sentiment - baseline_sentiment)
    #                          (the model's own arithmetic, checked)
    #   gem_macro_divergence = recent_sentiment - macro_sentiment
    raise NotImplementedError("brief_features")
