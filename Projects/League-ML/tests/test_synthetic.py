"""The synthetic generator is the measuring instrument for every model here, so
it gets real tests: if it quietly leaked or quietly lost its signal, every
comparison built on it would be wrong in a way nothing downstream could see."""

import numpy as np

from leagueml.evaluate import classification_report, match_grouped_split
from leagueml.features.build_feature_table import PARTICIPANT_COLUMNS
from leagueml.models.baselines import train_logistic_regression
from leagueml.synthetic import (SyntheticSpec, generate_matches, side_encoding, synthetic_items,
                                to_participant_rows)


def test_teams_are_five_distinct_champions_and_share_none():
    matches, _ = generate_matches(200, SyntheticSpec(seed=1))
    for blue, red in zip(matches["blue_champions"], matches["red_champions"]):
        assert len(set(blue)) == 5 and len(set(red)) == 5
        assert not set(blue) & set(red)


def test_same_seed_same_matches():
    a, _ = generate_matches(50, SyntheticSpec(seed=7))
    b, _ = generate_matches(50, SyntheticSpec(seed=7))
    assert a["blue_win"].tolist() == b["blue_win"].tolist()
    assert np.array_equal(np.stack(a["gold_diff"].to_list()), np.stack(b["gold_diff"].to_list()))


def _floor_auc(signal: float) -> float:
    matches, _ = generate_matches(3000, SyntheticSpec(signal=signal, seed=0))
    x = side_encoding(matches, 30)
    y = matches["blue_win"].to_numpy()
    s = match_grouped_split(matches["meta_match_id"].to_numpy(), seed=0)
    lr = train_logistic_regression(x[s.train], y[s.train])
    return classification_report(y[s.test], lr.predict_proba(x[s.test])[:, 1])["roc_auc"]


def test_the_canary_has_nothing_to_find():
    # 450 test matches -> AUC standard error ~0.027 under the null; 0.08 is ~3 SE.
    assert abs(_floor_auc(signal=0.0) - 0.5) < 0.08


def test_planted_signal_is_findable():
    assert _floor_auc(signal=1.0) > 0.6


def test_participant_rows_honour_the_real_table_contract():
    matches, _ = generate_matches(20, SyntheticSpec(seed=2))
    rows = to_participant_rows(matches)
    assert list(rows.columns) == list(PARTICIPANT_COLUMNS)
    for _, match in rows.groupby("meta_match_id"):
        # Five winners and five losers: the dependence #EVAL-2 is about.
        assert sorted(match.groupby("meta_participant_id")["win"].first()) == [0] * 5 + [1] * 5
        assert all(len(a) == 4 for a in match["allies"])
        assert all(len(e) == 5 for e in match["enemies"])
    for _, build in rows.groupby("meta_participant_id"):
        before = []
        for items, sold in zip(build["items"], build["sold"]):
            assert 0 < len(items) <= 6 and len(set(items)) == len(items)
            assert items[:-1] == [i for i in before if i not in sold] and set(sold) <= set(before)
            assert not sold or len(before) == 6     # only a full inventory is worth selling from
            before = items
        assert build["minute"].is_monotonic_increasing and build["minute"].between(5, 45).all()
    assert (rows["sold"].map(len) > 0).any()


def test_enemy_items_are_what_the_other_team_holds_at_that_minute():
    rows = to_participant_rows(generate_matches(5, SyntheticSpec(seed=2))[0])
    for _, match in rows.groupby("meta_match_id"):
        blue = match["meta_participant_id"].str.contains("_100_")
        for (_, row), is_blue in zip(match.iterrows(), blue):
            earlier = match[(blue != is_blue) & (match["minute"] <= row["minute"])]
            held = earlier.drop_duplicates("meta_participant_id", keep="last")["items"]
            assert sorted(row["enemy_items"]) == sorted(i for items in held for i in items)


def test_counters_are_planted_for_every_kind():
    spec = SyntheticSpec(seed=6)
    truth = generate_matches(1, spec)[1]
    kinds = {about["kinds"][0] for about in synthetic_items(spec).values()}
    assert set(truth.counters.values()) == kinds and len(truth.counters) == spec.n_items // 2


def test_popularity_alone_cannot_tell_the_good_items_apart():
    """Each champion's two good items and two useless ones are picked equally often."""
    matches, truth = generate_matches(2000, SyntheticSpec(seed=4))
    whole = to_participant_rows(matches).drop_duplicates("meta_participant_id", keep="last")
    share = {"fit": [], "habit": [], "other": []}
    for champion, builds in whole.groupby("champion")["items"]:
        fit, habit = (set(items[int(champion[1:])].tolist()) for items in (truth.fit_items, truth.habit_items))
        assert len(fit | habit) == 4
        for item in range(1001, 1025):
            kind = "fit" if item in fit else "habit" if item in habit else "other"
            share[kind].append(np.mean([item in build for build in builds]))
    assert abs(np.mean(share["fit"]) - np.mean(share["habit"])) < 0.02
    assert np.mean(share["fit"]) > 3 * np.mean(share["other"])


def test_being_ahead_wins_games_and_buys_items():
    """The trap #REC-1 has to handle, and the right way round: an earlier version made leads lose."""
    matches, _ = generate_matches(1500, SyntheticSpec(seed=5))
    last = to_participant_rows(matches).drop_duplicates("meta_participant_id", keep="last")
    items, ahead = last["items"].map(len), last["gold_diff"] > 0
    assert last["win"][ahead].mean() > 0.6 and items[ahead].mean() > items[~ahead].mean() + 0.5
    assert last["win"][items == 6].mean() > last["win"][items <= 2].mean() + 0.2
