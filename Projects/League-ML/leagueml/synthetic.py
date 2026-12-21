"""
Offline synthetic matches with a planted, known answer.

Same role as Stocks' synthetic providers: every modelling
module runs on a fresh clone with no Riot key, no network and no ingested
data. That matters more here than it did in Stocks, because real data arrives
only after #ING-1..4 and #FEAT-1..4 are done -- months in, at 3-4 hours a
week. The deep learning does not have to wait for that. Develop against this,
then point the same code at real data.

It is also the only dataset in this project where you know the right answer,
which makes it a measuring instrument rather than just a stand-in:

- `signal=0` is the canary. Outcomes are coin flips, independent of every
  feature. A model that scores meaningfully above AUC 0.5 on it has found a
  leak, not a pattern -- `py run.py demo` runs this first.
- `signal>0` makes outcomes depend on three planted effects, chosen so each
  needs a little more model to find:
    1. champion strength  -- additive. Logistic regression on a side encoding
                             recovers it exactly; nothing deep required.
    2. same-team synergy  -- specific champion *pairs* on one team. An
                             interaction, invisible to a linear model over
                             one-hot columns. The honest case for a network.
    3. champion-item fit  -- each champion has two items that suit it. What
                             the recommender (#REC-1) has to rediscover.
  Plus a gold-difference trajectory that drifts toward the side the draft
  favours, for the sequence model (#DL-7).

One more thing is planted on purpose: **how many items a player owns at the
snapshot depends on whether their team is ahead in gold.** Real players who
are winning can afford more, so "owns lots of items at minute 10" predicts a
win without causing one. That is the confounding trap #REC-1 has to handle,
reproduced where you can see it.

Synthetic scores measure plumbing and model capacity, never skill at League.
What transfers to real matches is whether your code can find a pattern that is
known to be there -- and whether it refuses to find one that is not.

SCAFFOLD: constants and dataclasses are kept; every body below is pseudocode.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from leagueml.config import FRAME_MINUTES, SNAPSHOT_MINUTE
from leagueml.features.build_feature_table import PARTICIPANT_COLUMNS

__all__ = [
    "ROLES",
    "ITEM_SLOTS",
    "SyntheticSpec",
    "SyntheticTruth",
    "generate_matches",
    "to_participant_rows",
    "side_encoding",
]

ROLES = ("TOP", "JUNGLE", "MIDDLE", "BOTTOM", "UTILITY")

# Six inventory slots. The trinket is left out: everyone has one, so it says
# nothing about who wins.
ITEM_SLOTS = 6

# Synthetic item ids start above 1000 so they look like Riot's (1055, 3031,
# ...) rather than 1..n. Real item ids are sparse, and an encoder that quietly
# assumes a dense 1..n range should break here, not on real data.
ITEM_ID_OFFSET = 1000

# Where the synthetic calendar starts (epoch millis, late August 2026). Matches
# are spaced 90 seconds apart, so id order is chronological order.
_START_TS = 1_788_000_000_000


@dataclass(frozen=True)
class SyntheticSpec:
    """Knobs for the generator. The defaults make a small, learnable world."""

    n_champions: int = 30
    n_items: int = 24
    n_minutes: int = FRAME_MINUTES
    signal: float = 1.0        # 0 -> the canary: outcomes ignore every feature
    strength: float = 0.5      # spread of additive champion strength. 0 leaves only the
                               # interactions -- a world the linear floor is nearly blind to (#EVAL-3)
    synergy: float = 1.0       # log-odds bonus per planted pair on one team
    n_synergy_pairs: int = 12
    item_fit: float = 0.4      # log-odds bonus per owned item that suits its champion
    seed: int = 0


@dataclass(frozen=True)
class SyntheticTruth:
    """The planted answer. Real data never hands you this; keep it for checks
    such as "did the embedding put synergy pairs close together?" (#DL-8)."""

    strength: np.ndarray                         # (n_champions + 1,), index 0 unused
    synergy_pairs: tuple[tuple[int, int], ...]
    fit_items: np.ndarray                        # (n_champions + 1, 2) item ids


def _plant(spec: SyntheticSpec, rng: np.random.Generator) -> SyntheticTruth:
    # Pseudocode:
    #   champions = 1..n_champions
    #   strength = [0.0] + normal(0, 1, n_champions) * spec.strength   (index 0 unused)
    #   synergy pairs: draw sorted (a, b) pairs of distinct champions into a set
    #       until it holds n_synergy_pairs
    #   item_ids = ITEM_ID_OFFSET+1 .. ITEM_ID_OFFSET+n_items  (sparse-looking, like Riot's)
    #   fit = (n_champions + 1, 2) int64 zeros; each champion gets 2 distinct random item_ids
    #   return SyntheticTruth(strength, tuple(sorted(pairs)), fit)
    raise NotImplementedError("_plant")


def _draft_edge(team: np.ndarray, truth: SyntheticTruth, spec: SyntheticSpec) -> float:
    """Additive strength plus the synergy bonus for every planted pair on the team."""
    # Pseudocode:
    #   members = set of the team's champion ids
    #   pairs_present = how many synergy pairs have BOTH champions in members
    #   return sum of truth.strength over the team + spec.synergy * pairs_present
    raise NotImplementedError("_draft_edge")


def generate_matches(
    n_matches: int, spec: SyntheticSpec | None = None
) -> tuple[pd.DataFrame, SyntheticTruth]:
    """One row per match: both teams' champions (ids 1..n_champions, ordered by
    ROLES), their items at the snapshot, the gold-difference curve, the winner.

    Returns the matches and the planted truth. Deterministic for a given spec.
    """
    # Pseudocode:
    #   spec = spec or SyntheticSpec()
    #   ValueError if n_champions < 10 or n_items < 2
    #   rng = default_rng(spec.seed); truth = _plant(spec, rng)
    #   snapshot = min(SNAPSHOT_MINUTE, n_minutes) - 1     (index into the gold curve)
    #   for m in range(n_matches):
    #       picks = 10 distinct champions; blue = first 5, red = last 5 (ordered by ROLES)
    #       edge = _draft_edge(blue) - _draft_edge(red)
    #       gold_diff = cumsum(normal(mean = signal * 300 * tanh(edge), sd = 500, n_minutes))
    #           (blue minus red gold, a random walk drifting toward the favoured draft)
    #       lead = gold_diff[snapshot]
    #       items (10, ITEM_SLOTS) zeros; fit_owned = [0, 0]
    #       for each pick p (blue if p < 5): side_lead = lead or -lead
    #           n_owned = clip(poisson(max(0.5, 2 + side_lead / 1500)), 1, ITEM_SLOTS)
    #               (THE PLANTED CONFOUNDER: richer side owns more items)
    #           draw distinct items: 50% from the champion's fit_items, 50% from all items
    #           write them sorted into items[p, :n_owned]
    #           fit_owned[team] += how many owned items are that champion's fit items
    #       logit = signal * (edge + item_fit * (fit_owned[0] - fit_owned[1]))
    #       blue_win = 1 if rng.random() < sigmoid(logit) else 0
    #       record: meta_match_id f"SYN_{m:06d}", meta_game_start_ts _START_TS + m * 90_000,
    #               blue_champions, red_champions, blue_items items[:5], red_items items[5:],
    #               gold_diff (float32), blue_win
    #   return DataFrame.from_records(records), truth
    raise NotImplementedError("generate_matches")


def _champion_name(champion_id: int) -> str:
    # Pseudocode: f"C{id:02d}"  ->  7 becomes "C07"
    raise NotImplementedError("_champion_name")


def to_participant_rows(matches: pd.DataFrame) -> pd.DataFrame:
    """Ten rows per match, each from one participant's point of view.

    Exactly build_feature_table.PARTICIPANT_COLUMNS, so #FEAT-2's encoder and
    the participant-level networks can be built here before #FEAT-3 exists.
    Champions become names ("C07") because real champions are names; items
    stay integer ids because real items are.
    """
    # Pseudocode:
    #   for each match:
    #       snapshot = min(SNAPSHOT_MINUTE, len(gold_diff)) - 1
    #       two sides: team 100 = blue (won = blue_win, sign +1),
    #                  team 200 = red  (won = 1 - blue_win, sign -1)
    #       for slot, role in enumerate(ROLES):
    #           row = meta_match_id, meta_participant_id f"{match}_{team}_{role}",
    #                 meta_game_start_ts, champion (name), role,
    #                 enemy_laner = other team's champion in the same slot,
    #                 allies = own team's names except this slot (4),
    #                 enemies = other team's names (5),
    #                 items = non-zero ids in this slot's item row (ints),
    #                 gold_diff_at_snapshot = sign * gold_diff[snapshot], win
    #   return DataFrame(rows, columns=list(PARTICIPANT_COLUMNS))
    raise NotImplementedError("to_participant_rows")


def side_encoding(matches: pd.DataFrame, n_champions: int) -> np.ndarray:
    """Demo-only features: one column per champion, +1 on blue, -1 on red.

    The classic team-composition encoding. With logistic regression on top it
    is a Bradley-Terry model -- each team's strength is the sum of its
    champions', and the log-odds of blue winning is the difference.

    It deliberately ducks everything #FEAT-2 has to decide -- roles, items,
    gold, champions the vocabulary has never seen -- and works only because
    synthetic champion ids are already 1..n. It exists so `py run.py demo`
    has something to run. It is not the encoder.
    """
    # Pseudocode:
    #   X = zeros (n_matches, n_champions + 1) float32
    #   per row: +1.0 at each blue champion id, -1.0 at each red champion id
    #       (fancy indexing with np.stack of the champion columns does it in two lines)
    #   return X without column 0 (the unused id)
    raise NotImplementedError("side_encoding")


