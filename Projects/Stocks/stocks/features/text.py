"""Lexicon text features over the three retrieved corpora -- DS3's control group.

These are the *baseline* the Gemini synthesis in `ingest/gemini.py` has to beat:
same documents, scored by a word list instead of a language model, at
essentially zero cost. `docs/TODO.md` #ML-0 is the experiment that decides
whether the API bill is being earned.

Two kinds of output, and the split is the important design decision in this
module.

**Dense scalar features** (`text_stats_features`) -- volume, sentiment, source
mix, and above all the *deltas between the baseline and recent windows*.
Computed here, eagerly, into plain floats.

**Sparse vectorised features** (`corpus_for_vectorizer`) -- raw text handed to a
`TfidfVectorizer` inside the sklearn Pipeline, never fitted here. Fitting a
TF-IDF vocabulary is a learned transformation; fit it on the whole corpus and
the vocabulary is built partly from documents in your validation folds. This
module hands out strings; the pipeline learns from them, inside the fold.

**The baseline/recent comparison is the point.** A stock with steadily negative
coverage all year is priced for it. A stock whose coverage turned negative in
the last two months against a positive baseline is a different situation, and
only the delta distinguishes them.

**On the sentiment model.** The default is VADER (via nltk): lexicon-based, no
training, no leakage risk. FinBERT is wired behind `sentiment_backend="finbert"`
at the cost of a ~400MB download and ~100x the compute.

SCAFFOLD: every body below is pseudocode for you to implement.
"""

from __future__ import annotations

import logging
import re
from collections import Counter
from dataclasses import dataclass
from functools import lru_cache

import numpy as np

from ..ingest.base import Document

log = logging.getLogger(__name__)

__all__ = [
    "text_stats_features",
    "sentiment_shift_features",
    "corpus_for_vectorizer",
    "score_sentiment",
    "SentimentSummary",
]

# Hand-built finance lexicon, used by the "lexicon" backend and as the fallback
# when nltk is absent. Loughran-McDonald is the standard academic finance
# sentiment dictionary and would be better -- this is a small stand-in that
# needs no download.
POSITIVE_TERMS = frozenset("""
beat beats exceeded outperform upgrade upgraded raised surge surged rally
rallied gain gains profit profitable growth expanding strong record high
bullish optimistic momentum breakthrough approval partnership acquisition
buyback dividend guidance-raise recovery rebound
""".split())

NEGATIVE_TERMS = frozenset("""
miss missed misses downgrade downgraded cut cuts slash slashed plunge plunged
fell decline declined loss losses unprofitable shrinking weak bearish
pessimistic lawsuit investigation probe recall bankruptcy default layoffs
restructuring warning writedown impairment delisting fraud
""".split())

UNCERTAINTY_TERMS = frozenset("""
uncertain uncertainty may might could possibly potential risk risks volatile
volatility unclear pending awaiting depends contingent speculative
""".split())

# Terms that mark a claim about the future rather than a report of the past.
FORWARD_LOOKING_TERMS = frozenset("""
will expects expected expect forecast forecasts forecasting guidance outlook
projected projects projecting upcoming plans planned anticipate anticipated
anticipates ahead future next upgrade target targets estimate estimates
""".split())


@dataclass(frozen=True, slots=True)
class SentimentSummary:
    """Aggregate sentiment over one document window."""

    mean: float
    std: float
    positive_share: float
    negative_share: float
    n_docs: int

    @property
    def net(self) -> float:
        # Pseudocode: positive_share - negative_share
        raise NotImplementedError("SentimentSummary.net")


def text_stats_features(docs: list[Document], prefix: str,
                        window_days: int, sentiment_backend: str = "vader") -> dict[str, float]:
    """Dense scalar features for one text window.

    `window_days` is needed because the windows have different lengths, so raw
    document counts are not comparable. Every volume measure here is per-day.
    """
    # Pseudocode:
    #   n = len(docs)
    #   f = {prefix_n_docs: n, prefix_docs_per_day: n / max(1, window_days)}
    #   if n == 0: fill these keys with NaN and return
    #       (every row must have the same columns, or the panel goes ragged):
    #       _sentiment_mean, _sentiment_std, _sentiment_positive_share,
    #       _sentiment_negative_share, _sentiment_net, _uncertainty_rate,
    #       _mean_word_count, _source_diversity, _community_share,
    #       _burst_ratio, _provider_tone_mean
    #   summary = score_sentiment(docs, backend)
    #   the five _sentiment_* keys come from summary
    #   tokenize each doc's combined_text() (lowercase words)
    #   _uncertainty_rate  = share of docs containing ANY uncertainty term
    #   _mean_word_count   = average doc.word_count
    #   _source_diversity  = distinct sources / n
    #   _community_share   = share of docs with kind == "community"
    #   _burst_ratio       = _burst_ratio(docs, window_days)
    #   _provider_tone_mean = mean of doc.score where not None (GDELT tone), else NaN
    raise NotImplementedError("text_stats_features")


def sentiment_shift_features(
    baseline: list[Document], recent: list[Document],
    baseline_days: int, recent_days: int, sentiment_backend: str = "vader",
) -> dict[str, float]:
    """Baseline versus recent -- the comparison the window split exists to enable.

    Everything here is a difference or a ratio. Coverage that has been mildly
    negative for a year is priced in. Coverage that flipped negative six weeks
    ago is not.

    `attention_ratio` is often more predictive than the sentiment delta: volume
    tends to lead volatility more reliably than sentiment leads direction.
    """
    # Pseudocode:
    #   b = score_sentiment(baseline) if any; r = score_sentiment(recent) if any
    #   if both exist:
    #       shift_sentiment_delta      = r.mean - b.mean
    #       shift_sentiment_net_delta  = r.net - b.net
    #       shift_negative_share_delta = r.negative_share - b.negative_share
    #       shift_sentiment_zscore     = (r.mean - b.mean) / b.std  (NaN if b.std is 0)
    #   else: those four keys are NaN
    #   per-day doc rates for each window (counts / days)
    #   shift_attention_ratio = recent rate / baseline rate  (NaN if baseline rate is 0)
    #   shift_attention_delta = recent rate - baseline rate
    #   shift_vocab_novelty   = _vocab_novelty(baseline, recent)
    raise NotImplementedError("sentiment_shift_features")


def corpus_for_vectorizer(docs: list[Document], max_docs: int = 2000) -> str:
    """Concatenate a window's documents into one string for TF-IDF.

    One row of the panel is one as-of date, so a window's documents collapse
    into a single "document" from the vectoriser's point of view. Truncation is
    by recency when a window is very large.
    """
    # Pseudocode:
    #   if no docs: return ""
    #   sort docs by published date, keep the newest max_docs
    #   join their combined_text() with blank lines between
    raise NotImplementedError("corpus_for_vectorizer")


@lru_cache(maxsize=1)
def _vader():
    """Load VADER once, or return None if nltk is unavailable.

    Cached because `SentimentIntensityAnalyzer()` loads a lexicon file, and the
    walk-forward sweep calls `score_sentiment` a few hundred times.
    """
    # Pseudocode:
    #   try to import nltk's SentimentIntensityAnalyzer and construct one
    #   if the lexicon is missing (LookupError): nltk.download("vader_lexicon"), retry
    #   on any other failure: log a warning and return None
    raise NotImplementedError("_vader")


def score_sentiment(docs: list[Document], backend: str = "vader") -> SentimentSummary:
    """Aggregate sentiment over a document list, in [-1, 1] per document.

    Backends:
        vader     nltk's VADER. No fitting, so no leakage. The default.
        lexicon   the module's own finance word lists. No dependencies.
        finbert   ProsusAI/finbert via transformers. Best on news copy,
                  slowest, and needs a ~400MB download on first use.
    """
    # Pseudocode:
    #   if no docs: return SentimentSummary(NaN, NaN, NaN, NaN, 0)
    #   texts = combined_text() of each doc
    #   scores per doc:
    #       finbert -> _finbert_scores(texts)
    #       vader (and _vader() loaded) -> analyzer.polarity_scores(t)["compound"]
    #       otherwise -> _lexicon_score(t)
    #   return SentimentSummary(mean, std (NaN-safe),
    #       positive_share = share of scores > 0.05,   (VADER's neutral band,
    #       negative_share = share of scores < -0.05,   reused for all backends)
    #       n_docs)
    raise NotImplementedError("score_sentiment")


def _lexicon_score(text: str) -> float:
    """Normalised (positive - negative) term count, in [-1, 1]."""
    # Pseudocode:
    #   tokenize lowercase words; if none: 0.0
    #   pos = count in POSITIVE_TERMS, neg = count in NEGATIVE_TERMS
    #   return (pos - neg) / (pos + neg), or 0.0 if neither appears
    raise NotImplementedError("_lexicon_score")


def _finbert_scores(texts: list[str]) -> np.ndarray:
    """FinBERT sentiment, mapped from {positive, negative, neutral} to [-1, 1].

    Falls back to the lexicon on any failure -- a missing model download should
    degrade the feature, not abort a training sweep.
    """
    # Pseudocode:
    #   try:
    #       classifier = _load_finbert(transformers.pipeline)
    #       run it on each text (first ~2000 chars, max 512 tokens)
    #       map label -> +1 / -1 / 0, multiply by the model's confidence score
    #   except anything: log a warning, return lexicon scores instead
    raise NotImplementedError("_finbert_scores")


@lru_cache(maxsize=1)
def _load_finbert(hf_pipeline):
    # Pseudocode: return hf_pipeline("sentiment-analysis", model="ProsusAI/finbert")
    raise NotImplementedError("_load_finbert")


def _burst_ratio(docs: list[Document], window_days: int) -> float:
    """Busiest 7-day stretch against the window's daily average."""
    # Pseudocode:
    #   if no docs or window_days < 14: NaN
    #   count docs per published day; if fewer than 2 distinct days: NaN
    #   best = max over each day of (docs published in the 7 days starting that day)
    #   baseline = docs per day over the window * 7
    #   return best / baseline
    raise NotImplementedError("_burst_ratio")


def _vocab_novelty(baseline: list[Document], recent: list[Document], top_n: int = 100) -> float:
    """Share of the recent window's top terms absent from the baseline's top terms.

    A crude topic-shift detector: near 0 means the same story continued, near 1
    means the narrative changed. Frequency-ranked rather than TF-IDF weighted
    because this is computed outside the fold.
    """
    # Pseudocode:
    #   if either list is empty: NaN
    #   stopwords = a small set of common words (the, a, and, of, said, ...)
    #   top_terms(docs) = the top_n most frequent words (3+ letters, not stopwords)
    #   b, r = top_terms(baseline), top_terms(recent)
    #   return |r - b| / |r|
    raise NotImplementedError("_vocab_novelty")
