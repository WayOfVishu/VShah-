"""DS3: the synthesised sentiment dataset. Gemini reads the corpora, not the web.

**What changed and why.** Three raw text windows (12-month baseline, 2-month
recent, 6-month macro) used to be TF-IDF'd and crushed to 72 opaque SVD
components. They now go to Gemini, which returns a small fixed schema of named
scores. Roughly a dozen dense, interpretable numbers replace 72 opaque ones.

**Gemini synthesises. It does not retrieve.**

    GDELT   -> retrieval. Point-in-time: returns what was published in a window.
    Gemini  -> synthesis. Reads what GDELT returned. Never searches.

Google Search grounding is deliberately **not** enabled. Grounding searches
today's index, so asking about April 2023 returns articles written after the
fact -- every panel row would be scored with knowledge of its own label.

**The leakage that remains.** Even reading correctly-dated documents, the model
*recognises* them. `_sanitize` is the (imperfect) defence:

    - the ticker and every company name variant become "the company"
    - publication dates are stripped from the rendered prompt
    - document order is shuffled, so recency cannot be read off position
    - the system instruction forbids outside knowledge and requires `null`
      rather than a guess

`GEMINI_STRICT_GROUNDING=0` disables all of that. Richer briefs, inflated
backtest. Defaults to on, and `build_row` records which mode produced each row.

**Cost.** ~10k input tokens per call; a ten-symbol three-year weekly sweep is
on the order of $5 on flash, and $0 on a re-run thanks to `DiskCache`.

SCAFFOLD: constants, the dataclass and the prompt text are kept. `__init__` and
`available()` are wired. Every other body is pseudocode for you.
"""

from __future__ import annotations

import json
import logging
import random
import re
import time
import numpy as np

from dataclasses import asdict, dataclass, field
from datetime import date
from typing import Any

from ..windows import DateWindow
from .base import BaseProvider, DiskCache, Document, ProviderError, RateLimiter

log = logging.getLogger(__name__)

__all__ = ["SentimentBrief", "GeminiProvider", "SyntheticBriefProvider", "BRIEF_FIELDS"]

# Free-tier Gemini returns 429 with no Retry-After. Two seconds survives a
# sustained sweep on the free tier.
MIN_INTERVAL = 2.0

# Transient failures get retried; setup failures do not. A 503 passes on its
# own; a disabled API fails identically forever.
MAX_ATTEMPTS = 4
BACKOFF_BASE_SECONDS = 2.0

# The numeric fields the model must return. Three things must agree on it: the
# JSON schema sent to the API, the fallback record, and the feature names in
# `features/synthesis.py`.
BRIEF_FIELDS: tuple[str, ...] = (
    "baseline_sentiment",
    "recent_sentiment",
    "sentiment_shift",
    "community_sentiment",
    "macro_sentiment",
    "narrative_change",
    "attention_level",
    "controversy",
    "uncertainty",
    "forward_looking_tone",
    "confidence",
)


@dataclass(slots=True)
class SentimentBrief:
    """One synthesised read of everything textual known about a stock on a date.

    Every score is on [-1, 1] except `attention_level`, `controversy`,
    `uncertainty` and `confidence`, which are on [0, 1]. Sentiment has a natural
    sign and zero; "how much coverage" does not.

    `None` means the documents did not support a judgement, and it survives to
    the panel as NaN. Zero is a real reading -- balanced coverage.
    """

    symbol: str
    as_of: date

    baseline_sentiment: float | None = None      # tone of the 12-2 month window
    recent_sentiment: float | None = None        # tone of the last 2 months
    sentiment_shift: float | None = None         # recent minus baseline, as the model reads it
    community_sentiment: float | None = None     # retail/forum tone specifically
    macro_sentiment: float | None = None         # political and economic backdrop
    narrative_change: float | None = None        # -1 story deteriorated, +1 improved
    attention_level: float | None = None         # 0 ignored, 1 saturation coverage
    controversy: float | None = None             # 0 consensus, 1 sharply divided
    uncertainty: float | None = None             # 0 confident coverage, 1 hedged
    forward_looking_tone: float | None = None    # tone of claims about the future only
    confidence: float | None = None              # the model's own self-report

    rationale: str = ""
    themes: list[str] = field(default_factory=list)
    n_documents: int = 0
    grounding: str = "strict"                    # strict | light | synthetic
    model: str = ""
    is_synthetic: bool = False

    def to_dict(self) -> dict[str, Any]:
        # Pseudocode: asdict(self), with as_of turned into an ISO string
        raise NotImplementedError("SentimentBrief.to_dict")

    @classmethod
    def from_dict(cls, d: dict[str, Any]) -> "SentimentBrief":
        # Pseudocode: copy d, parse as_of back with date.fromisoformat, return cls(**d)
        raise NotImplementedError("SentimentBrief.from_dict")


def _response_schema() -> dict[str, Any]:
    """The response schema, in the subset of OpenAPI the Gemini API accepts.

    Lowercase type names (the `google-genai` SDK rejects the old uppercase
    spelling). Constrained decoding cannot come back malformed; "please return
    JSON" in the prompt fails on maybe a percent of calls.
    """
    # Pseudocode:
    #   signed   = {"type": "number", "nullable": True, "description": "score from -1.0 to 1.0, or null ..."}
    #   unsigned = same with "0.0 to 1.0"
    #   unsigned fields: attention_level, controversy, uncertainty, confidence
    #   return {"type": "object",
    #           "properties": {each BRIEF_FIELD: signed or unsigned,
    #                          "themes": array of strings ("up to 5 short topic labels ..."),
    #                          "rationale": string ("two sentences citing ...")},
    #           "required": list(BRIEF_FIELDS)}
    raise NotImplementedError("_response_schema")


SYSTEM_INSTRUCTION_STRICT = """\
You are scoring a corpus of documents. Follow these rules exactly.

1. Score ONLY from the documents provided below. They are the entire world.
2. Assume you have NO knowledge of this company, its industry, or any events
   whatsoever. If you believe you recognise the company, disregard that
   entirely -- it is not evidence and using it corrupts the result.
3. Never reason about what happened after these documents were written. There
   is no "after". You are scoring the documents, not predicting an outcome.
4. If the documents do not support a field, return null for it. Returning null
   is correct and expected. A guess is worse than an absence.
5. Set `confidence` to reflect how much the documents actually support your
   scores: thin, repetitive, or off-topic corpora should score low.

Sentiment scores run -1.0 (uniformly negative) to +1.0 (uniformly positive),
with 0.0 meaning balanced or neutral coverage. Intensity scores run 0.0 to 1.0.
"""

SYSTEM_INSTRUCTION_LIGHT = """\
You are scoring a corpus of news and community documents about a public company.

1. Base your scores on the documents provided. They are the primary evidence.
2. Do not reason about events after the documents' publication dates.
3. If the documents do not support a field, return null rather than guessing.
4. Set `confidence` to reflect how well the documents support your scores.

Sentiment scores run -1.0 (uniformly negative) to +1.0 (uniformly positive),
with 0.0 meaning balanced or neutral coverage. Intensity scores run 0.0 to 1.0.
"""


class GeminiProvider(BaseProvider):
    """Synthesises DS3 from the retrieved corpora. Needs GEMINI_API_KEY.

    No key, no package, or a failed call all fall through to
    `SyntheticBriefProvider`, and the bundle records it in `synthetic`.
    """

    name = "gemini"

    def __init__(
        self,
        api_key: str | None,
        model: str = "gemini-2.5-flash",
        cache: DiskCache | None = None,
        *,
        strict_grounding: bool = True,
    ) -> None:
        super().__init__(cache)
        self.api_key = api_key
        self.model = model
        self.strict_grounding = strict_grounding
        self._limiter = RateLimiter(MIN_INTERVAL)

    def available(self) -> bool:
        if not self.api_key:
            return False
        try:
            from google import genai  # noqa: F401
        except ImportError:
            log.debug("google-genai not installed; gemini provider unavailable")
            return False
        return True

    # --- prompt construction ---------------------------------------------

    @staticmethod
    def _name_variants(symbol: str, docs: list[Document]) -> list[str]:
        """Strings to redact: the ticker, plus company names inferred from titles.

        Headlines say "Apple", not "AAPL", and nothing in the pipeline supplies
        a company name. So infer candidates from capitalised phrases that recur
        across many titles. Imperfect on purpose: it raises the cost of
        recognition, it does not make recognition impossible.
        """
        # Pseudocode:
        #   variants = {SYMBOL, symbol, Symbol}
        #   count, per title, each distinct capitalised run
        #       (regex: capital letter then 2+ of [A-Za-z&.'-], optionally repeated with spaces)
        #   threshold = max(3, len(docs) // 10)
        #   every run at or above threshold -> add it, plus each of its words longer than 3 chars
        #   drop 1-char variants, sort LONGEST FIRST ("Apple Inc" before "Apple")
        raise NotImplementedError("GeminiProvider._name_variants")

    def _sanitize(self, text: str, variants: list[str]) -> str:
        # Pseudocode:
        #   if not strict_grounding: return text unchanged
        #   replace each variant (whole word, regex-escaped) with "the company"
        #   replace bare years 19xx / 20xx with "[year]"
        raise NotImplementedError("GeminiProvider._sanitize")

    def _render_docs(self, docs: list[Document], variants: list[str], label: str) -> str:
        # Pseudocode:
        #   no docs -> f"-- {label}: no documents --"
        #   strict: shuffle a copy with random.Random(label)  (seeded, so the prompt
        #       -- and the cache key -- is identical every run)
        #   header line f"-- {label} ({n} documents) --"
        #   each doc: body = _sanitize(combined_text()[:600])
        #       strict -> f"[{i}] ({doc.kind}) {body}"
        #       light  -> f"[{i}] ({published ISO}, {source}) {body}"
        #   join with newlines
        raise NotImplementedError("GeminiProvider._render_docs")

    def build_prompt(
        self,
        symbol: str,
        baseline: list[Document],
        recent: list[Document],
        macro: list[Document],
    ) -> str:
        """Assemble the user-turn prompt from the three corpora.

        Windows are labelled EARLIER and LATER rather than by date: keeps the
        baseline-versus-recent comparison, gives the model no calendar. Macro is
        a separate BACKDROP section marked as not about the company, scored only
        into `macro_sentiment`.
        """
        # Pseudocode:
        #   variants = _name_variants(symbol, baseline + recent)
        #   subject = "the company" if strict else SYMBOL
        #   join with blank lines:
        #       f"Score the coverage of {subject} across the document sets below."
        #       _render_docs(baseline, variants, "EARLIER WINDOW (company coverage)")
        #       _render_docs(recent,   variants, "LATER WINDOW (company coverage)")
        #       _render_docs(macro,    variants, "BACKDROP (general political and economic
        #           news, NOT about this company -- score only into macro_sentiment)")
        #       instructions: EARLIER -> baseline_sentiment, LATER -> recent_sentiment,
        #           sentiment_shift = EARLIER to LATER, community_sentiment only from
        #           (community) docs (else null), narrative_change = subject changed, not tone
        raise NotImplementedError("GeminiProvider.build_prompt")

    # --- the call ---------------------------------------------------------

    def fetch_brief(
        self,
        symbol: str,
        as_of: date,
        baseline: list[Document],
        recent: list[Document],
        macro: list[Document],
        window: DateWindow,
    ) -> SentimentBrief:
        """One synthesised brief. Cached on (symbol, as_of, grounding mode).

        The cache key includes the grounding mode so flipping
        `GEMINI_STRICT_GROUNDING` never serves briefs from the other regime.
        """
        # Pseudocode:
        #   not available() -> ProviderError
        #   mode = "strict" / "light"; subject = f"{SYMBOL}:{as_of ISO}:{mode}:{model}"
        #   cache: get_documents(name, "brief", subject, window); if found,
        #       return SentimentBrief.from_dict(json.loads(first doc's text))
        #       (unreadable -> log.debug and carry on)
        #   all three corpora empty -> ProviderError("no documents to synthesise ...")
        #   brief = _call(...)
        #   cache it as ONE Document(doc_id=f"brief-{symbol}-{as_of}", published=as_of,
        #       title, text=json.dumps(brief.to_dict()), source=name, kind="brief")
        #   return brief
        raise NotImplementedError("GeminiProvider.fetch_brief")

    def _call(
        self,
        symbol: str,
        as_of: date,
        baseline: list[Document],
        recent: list[Document],
        macro: list[Document],
    ) -> SentimentBrief:
        # Pseudocode:
        #   from google import genai; from google.genai import types
        #   client = genai.Client(api_key=api_key)
        #   config = types.GenerateContentConfig(
        #       system_instruction = STRICT or LIGHT,
        #       temperature = 0.0              (measurement, not writing: reproducible)
        #       response_mime_type = "application/json",
        #       response_schema = _response_schema(),
        #       tools = None                   (NEVER add Google Search: see module docstring)
        #       automatic_function_calling = AutomaticFunctionCallingConfig(disable=True,
        #                                    maximum_remote_calls=None)  (silences SDK warnings))
        #   prompt = build_prompt(...)
        #   for attempt in range(MAX_ATTEMPTS):
        #       limiter.wait()
        #       try: payload = json.loads(client.models.generate_content(model, prompt, config).text); break
        #       except e:
        #           if not _is_transient(e) or last attempt: raise ProviderError(_explain(...)) from e
        #           sleep BACKOFF_BASE_SECONDS * 2**attempt (log a warning first)
        #   return _parse(symbol, as_of, payload, total doc count)
        raise NotImplementedError("GeminiProvider._call")

    def _parse(self, symbol: str, as_of: date, payload: dict,
               n_documents: int) -> SentimentBrief:
        """Payload -> brief, clamping every score into its declared range.

        Constrained decoding guarantees a number, not a number in [-1, 1].
        """
        # Pseudocode:
        #   score(field): None if missing or not float-able,
        #       else clamp to [0, 1] for unsigned fields, [-1, 1] for the rest
        #   return SentimentBrief(symbol=SYMBOL, as_of, every BRIEF_FIELD via score(),
        #       rationale = payload rationale[:1000],
        #       themes = up to 5 themes, each cut to 60 chars,
        #       n_documents, grounding="strict"/"light", model=self.model)
        raise NotImplementedError("GeminiProvider._parse")


def _is_transient(exc: Exception) -> bool:
    """Would retrying this exact call plausibly succeed?

    503, 429 and 500 pass on their own. A disabled API, a bad key, or a
    retired model do not -- and retrying them makes a broken sweep 4x slower.
    """
    # Pseudocode:
    #   text = str(exc)
    #   permanent markers first: SERVICE_DISABLED, API_KEY_INVALID, PERMISSION_DENIED,
    #       "no longer available", "not found"  -> False
    #   transient markers: 503, UNAVAILABLE, 429, RESOURCE_EXHAUSTED, 500, INTERNAL,
    #       504, DEADLINE_EXCEEDED -> True
    #   anything else -> False
    raise NotImplementedError("_is_transient")


def _explain(exc: Exception, symbol: str, as_of: date, model: str) -> str:
    """Turn a provider exception into something that names the fix.

    A sweep swallows failures per row, so a misconfiguration produces thousands
    of identical log lines. Naming the fix precisely saves reading a stack
    trace at row 900.
    """
    # Pseudocode: match on str(exc), return one human sentence per case:
    #   SERVICE_DISABLED / "has not been used in project" -> API not enabled for
    #       project <id> (regex "project (\d+)"), give the console enable URL
    #   "no longer available" or (404 and "models/") -> model not available to this key,
    #       include Google's suggested "use models/..." if present; mention GEMINI_MODEL
    #       and `py run.py models`
    #   API_KEY_INVALID / "API key not valid" -> key rejected, check aistudio.google.com/apikey
    #   503 / UNAVAILABLE -> overloaded after MAX_ATTEMPTS, re-run resumes from cache
    #   429 / RESOURCE_EXHAUSTED -> rate limited, raise MIN_INTERVAL or use a paid key
    #   otherwise -> f"gemini call failed for {symbol} @ {as_of}: {exc}"
    raise NotImplementedError("_explain")


class SyntheticBriefProvider(BaseProvider):
    """The offline fallback: a deterministic brief derived from the documents.

    Not a language model. It scores the corpus with the lexicon from
    `features/text.py`, so the schema is populated and the pipeline runs with
    no key. `is_synthetic` is set on every brief.
    """

    name = "synthetic"

    def available(self) -> bool:
        return True

    def fetch_brief(
        self,
        symbol: str,
        as_of: date,
        baseline: list[Document],
        recent: list[Document],
        macro: list[Document],
        window: DateWindow,
    ) -> SentimentBrief:
        """Fill the **whole** schema from the lexicon, not just the easy half.

        Leaving four fields None made them all-NaN in every synthetic run, so
        `py run.py demo` exercised only two-thirds of the schema. `confidence`
        stays pinned at 0.0: that is how a consumer tells a lexicon brief from
        a real one.
        """
        # Pseudocode:
        #   import FORWARD_LOOKING_TERMS, UNCERTAINTY_TERMS, _vocab_novelty, score_sentiment
        #       from ..features.text
        #   tone(docs) = None if empty, else score_sentiment(docs).mean clamped to [-1, 1]
        #   base, rec, mac = tone of each corpus
        #   community_sentiment = tone(recent docs with kind == "community")
        #   attention = min(1, (len(recent) / 60) / 5) if recent else None
        #   controversy = min(1, score_sentiment(recent).std * 2) if recent and std is finite
        #       (use `is not None`, never truthiness: std 0.0 is perfect consensus, a real reading)
        #   uncertainty = share of recent docs containing any UNCERTAINTY_TERMS word
        #   narrative_change = _vocab_novelty(baseline, recent) signed +1 if rec >= base else -1,
        #       clamped, only when both windows have docs
        #   forward_looking_tone = tone(recent docs containing any FORWARD_LOOKING_TERMS word)
        #   sentiment_shift = rec - base when both exist
        #   return SentimentBrief(..., confidence=0.0,
        #       rationale="Synthetic brief: VADER sentiment and term-overlap proxies. No language model was called.",
        #       themes=[], n_documents=total, grounding="synthetic", model="synthetic",
        #       is_synthetic=True)
        raise NotImplementedError("SyntheticBriefProvider.fetch_brief")
