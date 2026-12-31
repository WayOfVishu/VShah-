"""The recommender on hand-made models whose right answer is obvious."""

import numpy as np
import pytest
import torch
from torch import nn

from leagueml import recommend
from leagueml.features.encode import ITEM_SLOTS, KIND_SCALE, UNK_ID
from leagueml.recommend import (Recommender, UnknownChampion, UnknownItem, _contexts, _go_together, _held_together,
                                 recommend_plan)
from leagueml.static.items import KINDS

CHAMPIONS = {"<pad>": 0, "<unk>": 1, "Ahri": 2, "Zed": 3, "MonkeyKing": 4, **{f"X{i}": i for i in range(5, 14)}}
# Riot id -> vocabulary id. 10 and 20 are cheap, 30 and 40 dear, 50 and 60 boots.
ITEMS = {10: 2, 20: 3, 30: 4, 40: 5, 50: 6, 60: 7}
VOCABS = {"champion": CHAMPIONS, "role": {"<pad>": 0, "<unk>": 1, "MIDDLE": 2},
          "item": {"<pad>": 0, "<unk>": 1, **ITEMS}, "scale": {"gold_diff": 1000.0},
          "item_kinds": {30: ["armor"], 40: ["magic resist"]}}
ARMOR = list(KINDS).index("armor")
INFO = {10: {"name": "Cheap good", "gold": 2000}, 20: {"name": "Cheap bad", "gold": 2000},
        30: {"name": "Dear good", "gold": 3500}, 40: {"name": "Dear bad", "gold": 3500},
        50: {"name": "Fast boots", "gold": 1000, "boots": True}, 60: {"name": "Slow boots", "gold": 1000, "boots": True}}


class ItemModel(nn.Module):
    """logit = the value of each item held, plus gold. `early` adds value to items in the first slot,
    `into_armor` for every armor item the enemies hold."""

    def __init__(self, values: dict[int, float], early: dict[int, float] | None = None,
                 into_armor: dict[int, float] | None = None):
        super().__init__()
        self.values, self.early, self.into_armor = tables = [torch.zeros(8) for _ in range(3)]
        for table, given in zip(tables, (values, early or {}, into_armor or {})):
            for riot_id, value in given.items():
                table[ITEMS[riot_id]] = value
        self.seen = []

    def forward(self, batch):
        self.seen.append(batch)
        items, armor = batch["items"], batch["enemy_kinds"][:, ARMOR] * KIND_SCALE
        return (self.values[items].sum(dim=1) + self.early[items[:, 0]] + batch["gold_diff"]
                + self.into_armor[items].sum(dim=1) * armor)


def _background(builds: list[list], repeat: int = 60, champion: str = "Ahri") -> dict[str, np.ndarray]:
    """Everyone plays `champion` mid. Each build (Riot ids, in order) is played `repeat` times, and step k
    happens at minute 5 + 5k. A step written (old, new) is a swap. Enemies hold one armor item per step."""
    rng = np.random.default_rng(0)
    rows = []
    for build in builds:
        held, steps = [], []
        for k, step in enumerate(build, start=1):
            old, new = step if isinstance(step, tuple) else (None, step)
            held = [i for i in held if i != old] + [new]
            steps.append(([ITEMS[i] for i in held], [ITEMS[old]] if old else [], 5 + 5 * k, k, k == len(build)))
        rows += steps * repeat
    others = np.stack([rng.permutation(np.arange(5, 14))[:8] for _ in rows])
    n = len(rows)

    def pad(lists, width):
        return np.array([[*items, *[0] * (width - len(items))] for items in lists])

    items, sold, minutes, armor, last = zip(*rows)
    return {"champion": np.full(n, CHAMPIONS[champion]), "role": np.full(n, 2), "enemy_laner": others[:, 0],
            "allies": others[:, 4:], "enemies": np.column_stack([others[:, :4], np.full(n, 4)]),
            "items": pad(items, ITEM_SLOTS), "sold": pad(sold, 2), "minute": np.array(minutes),
            "enemy_kinds": np.eye(len(KINDS), dtype=int)[[ARMOR] * n] * np.array(armor)[:, None],
            "whole_build": np.array(last)}


def _together(*backgrounds: dict) -> dict[str, np.ndarray]:
    return {name: np.concatenate([b[name] for b in backgrounds]) for name in backgrounds[0]}


ANY_ORDER = [[10, 50, 30], [20, 60, 40], [30, 50, 20], [40, 60, 10], [10, 60, 40], [20, 50, 30], [30, 60, 10],
             [40, 50, 20], [10, 50, 20], [20, 60, 10], [30, 50, 40], [40, 60, 30]]


def _plan(values, builds=ANY_ORDER, early=None, into_armor=None, repeat=60, champion="Ahri", **kwargs):
    model = ItemModel(values, early, into_armor)
    kwargs = {"background": _background(builds, repeat), "item_info": INFO, "top_k": 10, **kwargs}
    return recommend_plan(champion, "MonkeyKing", "MIDDLE", model, VOCABS, **kwargs), model


def _ask(*args, **kwargs):
    plan, model = _plan(*args, **kwargs)
    return plan.steps, model


def _names(build):
    return [step.options[0].item for step in build]


def test_a_build_fills_every_slot_with_the_best_item_left():
    build, _ = _ask({10: 1.0, 30: 1.0, 50: 0.5})
    assert [step.slot for step in build] == [1, 2, 3] and [step.minute for step in build] == [10, 15, 20]
    assert sorted(_names(build)) == ["Cheap good", "Dear good", "Fast boots"]
    assert all(step.options[0].lift > 0 for step in build[:2])
    assert all([o.lift for o in step.options] == sorted((o.lift for o in step.options), reverse=True) for step in build)


def test_boots_come_when_people_buy_them_and_compete_with_boots_only():
    build, _ = _ask({10: 1.0, 30: 1.0, 20: 1.0, 40: 1.0, 60: 0.5})      # every other item is worth far more
    assert [{o.item for o in step.options} & {"Fast boots", "Slow boots"} for step in build] \
        == [set(), {"Fast boots", "Slow boots"}, set()]
    assert build[1].options[0].item == "Slow boots" and len(build[1].options) == 2


def test_a_champion_who_skips_boots_is_not_told_to_buy_them():
    build, _ = _ask({50: 9.0}, builds=[[10, 20, 30], [20, 30, 40], [30, 40, 10], [40, 10, 20]])
    assert len(build) == 3 and not {"Fast boots", "Slow boots"} & set(_names(build))


def test_when_an_item_is_good_matters():
    """Cheap bad is the best first item and worthless afterwards; Cheap good is good at any time."""
    build, _ = _ask({10: 0.5}, early={20: 2.0})
    assert _names(build)[0] == "Cheap bad" and _names(build)[2] == "Cheap good"


def test_timing_is_per_champion():
    """Ahri finishes 10 and 20 first, Zed 30 and 40, so that is what each is offered first,
    even though 30 is the best item for both."""
    first, last = [[10, 20], [20, 10]], [[30, 40], [40, 30]]
    background = _together(_background([a + b for a in first for b in last]),
                           _background([b + a for a in first for b in last], champion="Zed"))
    for champion, expected in (("Ahri", {10, 20}), ("Zed", {30, 40})):
        build, _ = _ask({10: 0.5, 30: 1.0}, background=background, champion=champion)
        assert len(build) == 4
        assert {o.item_id for o in build[0].options} == expected


# 10 is nearly always first, as The Collector is for Samira.
CORE_FIRST = [[10, 50, 30], [10, 50, 40], [10, 60, 20], [10, 50, 20], [10, 60, 30], [10, 60, 40], [10, 20, 50], [30, 50, 10]]


def test_the_usual_item_wins_a_close_call_and_keeps_its_place():
    build, _ = _ask({30: 0.1, 40: 0.1, 20: 0.1}, builds=CORE_FIRST)
    assert _names(build)[0] == "Cheap good"
    build, _ = _ask({20: 3.0}, builds=[*CORE_FIRST, [20, 50, 10], [20, 60, 10]])     # not a close call
    assert _names(build)[0] == "Cheap bad"


def test_a_core_item_that_was_skipped_comes_next():
    """Nobody here finishes 10 third, but someone who still lacks it should."""
    builds = [[10, 50, 30, 40], [10, 50, 30, 20], [10, 60, 40, 20], [10, 60, 20, 30], [10, 50, 20, 40]]
    build, _ = _ask({}, builds=builds, owned=[50, 30])
    assert _names(build)[0] == "Cheap good"


def test_a_plan_says_whose_games_it_comes_from():
    background = _together(_background(ANY_ORDER, repeat=1), _background(ANY_ORDER, champion="Zed"))
    assert _plan({}, background=background, champion="Zed")[0].based_on == "champion and role"
    assert _plan({}, background=background)[0].based_on == "role"


def test_an_item_is_judged_against_its_price_not_for_it():
    """Dear items win more here, as they do in real data because richer players own them."""
    values = {10: 0.3, 20: 0.0, 30: 2.3, 40: 2.0}
    lift = {o.item: o.lift for o in _ask(values)[0][0].options}
    assert lift["Cheap good"] > 0 > lift["Dear bad"]
    # Without prices everything competes with everything, and expensive wins.
    unpriced = _ask(values, item_info=None)[0][0].options
    assert [o.item_id for o in unpriced[:2]] == [30, 40]


def test_items_nobody_holds_together_are_not_suggested_together():
    """30 and 40 are both popular and both great, but the shop only allows one of them."""
    exclusive = [[30, 50, 10], [30, 60, 20], [40, 50, 10], [40, 60, 20], [10, 50, 30], [20, 60, 40]]
    build, _ = _ask({30: 2.0, 40: 1.9}, builds=exclusive)
    assert _names(build)[0] == "Dear good" and "Dear bad" not in _names(build)
    assert all("Dear bad" not in {o.item for o in step.options} for step in build[1:])


def test_go_together_allows_the_odd_pair_when_little_is_known():
    few = np.array([[2, 3], [2, 0], [3, 0], [4, 0]])
    builds = _held_together(few, 5), len(few)
    assert _go_together(*builds, [2], 3) and not _go_together(*builds, [2], 4) and _go_together(*builds, [], 4)
    # Someone who already holds the odd item still gets an answer, unless the shop surely forbids it.
    assert _go_together(*builds, [2], 4, lenient=True) and _go_together(*builds, [UNK_ID], 4)
    assert not _go_together(_held_together(np.array([[2, 0], [3, 0]] * 50), 5), 100, [2], 3, lenient=True)


def test_rare_items_are_not_suggested_and_get_little_credit():
    common = [b for b in ANY_ORDER if 40 not in b] * 3
    build, _ = _ask({40: 9.0}, builds=[*common, [40, 50, 10]], repeat=10)      # 10 games of 190
    assert "Dear bad" not in {o.item for step in build for o in step.options}
    # The same advantage counts for more with more games behind it.
    few, many = (_ask({10: 1.0}, repeat=r)[0][0].options[0] for r in (6, 100))
    assert few.item == many.item == "Cheap good" and 0 < few.lift < many.lift / 2


def test_gold_is_even_and_everyone_has_the_same_number_of_items_at_the_same_time():
    _, model = _ask({10: 1.0})
    assert len(model.seen) == 3
    for slot, batch in enumerate(model.seen, start=1):
        assert (batch["gold_diff"] == 0).all() and ((batch["items"] != 0).sum(dim=1) == slot).all()
        assert (batch["minute"] == (5 + 5 * slot) / 30).all()
    # And later slots build on the earlier picks.
    assert (model.seen[2]["items"][:, :2] == model.seen[2]["items"][0, :2]).all()


def test_the_build_ends_where_real_builds_end():
    background = _background([*ANY_ORDER, [10, 50, 30, 20]], repeat=5)     # only 5 games got to a fourth item
    assert len(_ask({10: 1.0}, background=background)[0]) == 3
    background = _background([*ANY_ORDER, [10, 50, 30, 20]], repeat=20)
    assert len(_ask({10: 1.0}, background=background)[0]) == 4


def test_contexts_put_the_enemy_in_lane_exactly_once():
    background = _background(ANY_ORDER)
    context = _contexts(background, np.flatnonzero(background["whole_build"]), champion=2, enemy=4, role=2,
                        rng=np.random.default_rng(0))
    assert (context["enemy_laner"] == 4).all()
    assert ((context["enemies"] == 4).sum(axis=1) == 1).all()
    everyone = np.column_stack([context["champion"], context["allies"], context["enemies"]])
    assert all(len(set(row)) == 10 for row in everyone)


def test_contexts_seat_the_whole_enemy_team():
    background = _background(ANY_ORDER)
    context = _contexts(background, np.flatnonzero(background["whole_build"]), champion=2, enemy=4, role=2,
                        rng=np.random.default_rng(0), others=[5, 6, 7])
    assert all({4, 5, 6, 7} < set(row) and len(set(row)) == 5 and 2 not in row for row in context["enemies"].tolist())
    assert not np.isin(context["allies"], [4, 5, 6, 7]).any()


def test_an_enemy_team_has_five_different_players():
    with pytest.raises(ValueError, match="at most four"):
        _plan({}, others=["Zed", "X5", "X6", "X7", "X8"])
    assert _plan({}, others=["MonkeyKing", "Zed", "Zed", "Brand New"])[0].steps     # repeats and strangers are fine


def test_a_champion_can_be_on_both_teams():
    """Not in ranked, but in Swiftplay, custom games and the practice tool."""
    for enemy, others, allies in (("Ahri", [], []), ("Zed", ["Ahri"], []), ("Zed", ["MonkeyKing"], ["MonkeyKing"]),
                                  (None, ["Ahri"], ["Zed"]), ("Ahri", ["Zed", "MonkeyKing"], ["Zed", "MonkeyKing"])):
        model = ItemModel({10: 1.0})
        plan = recommend_plan("Ahri", enemy, "MIDDLE", model, VOCABS, background=_background(ANY_ORDER), item_info=INFO,
                              others=others, allies=allies)
        assert "Cheap good" in _names(plan.steps)[:2], (enemy, others, allies)
        seen = model.seen[0]
        for name in filter(None, [enemy, *others]):
            assert (seen["enemies"] == VOCABS["champion"][name]).any(axis=1).all()
        for name in allies:
            assert (seen["allies"] == VOCABS["champion"][name]).any(axis=1).all()


def test_odd_pairs_are_fine_for_the_champion_who_holds_them():
    """Everyone else holds 10 and 40 apart; Zed's players do not."""
    apart = [[10, 50, 30], [10, 60, 20], [40, 50, 30], [40, 60, 20], [20, 50, 30]]
    background = _together(_background(apart, repeat=400),
                           _background([[10, 50, 40], [10, 60, 40], [10, 50, 20]], repeat=20, champion="Zed"))
    third = {name: {o.item_id for o in _ask({}, background=background, champion=name, owned=[10, 50])[0][0].options}
             for name in ("Ahri", "Zed")}
    assert 40 in third["Zed"] and 40 not in third["Ahri"]


def test_the_same_question_gets_the_same_answer():
    assert _ask({10: 1.0, 30: 2.0}, item_info=None)[0] == _ask({10: 1.0, 30: 2.0}, item_info=None)[0]


def test_questions_with_no_good_answer():
    background, model = _background(ANY_ORDER), ItemModel({10: 1.0})
    with pytest.raises(UnknownChampion):
        recommend_plan("Nobody", "Zed", "MIDDLE", model, VOCABS, background=background)
    with pytest.raises(ValueError, match="no vocabularies"):
        recommend_plan("Ahri", "Zed", "MIDDLE", model, None, background={})
    with pytest.raises(ValueError, match="nobody can hold 8"):
        recommend_plan("Ahri", "Zed", "MIDDLE", model, VOCABS, background=background, owned=[10] * 8)
    # An enemy the model has never met is fine: that is what <unk> is for.
    assert recommend_plan("Ahri", "Brand New", "MIDDLE", model, VOCABS, background=background, item_info=INFO).steps


# --- in a live game ---


def test_a_live_build_carries_on_from_what_is_owned():
    plan, model = _plan({10: 1.0, 30: 2.0}, owned=[20], minute=22, gold_lead=-4000)
    assert [step.slot for step in plan.steps] == [2, 3] and "Cheap bad" not in _names(plan.steps)
    # The second item usually comes at 15. Whoever still has one at 22 is seven minutes late, and stays it.
    assert [step.minute for step in plan.steps] == [22, 27]
    batch = model.seen[0]
    assert (batch["items"][:, 0] == ITEMS[20]).all() and (batch["gold_diff"] == -4).all()


def test_working_toward_an_item_is_not_being_ahead():
    # Items usually come at 10, 15 and 20.
    for owned, minute, expected, late in (([], 1, [10, 15, 20], 0), ([], 9, [10, 15, 20], 0), ([], 13, [13, 18, 23], 3),
                                          ([20], 12, [15, 20], 0), ([20], 6, [11, 16], -4), ([20], 15, [15, 20], 0)):
        plan, _ = _plan({10: 1.0}, owned=owned, minute=minute)
        assert ([step.minute for step in plan.steps], plan.late_by) == (expected, late), (owned, minute)


def test_what_the_enemies_have_decides():
    """Cheap good is the better item, until the enemies stack armor."""
    question = {"values": {10: 0.5}, "into_armor": {20: 0.1}, "owned": [30, 50]}
    assert _names(_ask(**question, enemy_items=[40])[0]) == ["Cheap good"]
    assert _names(_ask(**question, enemy_items=[30] * 8)[0]) == ["Cheap bad"]


def test_enemies_keep_buying():
    """They hold eight armor items now; usually they add one more per item of yours."""
    _, model = _ask({10: 1.0}, enemy_items=[30] * 8)
    assert [round(batch["enemy_kinds"][0, ARMOR].item() * KIND_SCALE) for batch in model.seen[:3]] == [8, 9, 10]
    _, model = _ask({10: 1.0})      # nothing known: what they usually hold by then
    assert [round(batch["enemy_kinds"][0, ARMOR].item() * KIND_SCALE) for batch in model.seen[:3]] == [1, 2, 3]


def test_an_item_too_rare_to_know_still_fills_a_slot():
    plan, model = _plan({10: 1.0}, owned=[424242, 50])
    assert [step.slot for step in plan.steps] == [3] and (model.seen[0]["items"][:, 0] == UNK_ID).all()
    assert _plan({10: 1.0}, builds=SWAPS, owned=[424242, 50, 30])[0].swaps      # and is never the one to sell
    assert all(swap.sell_id != 424242 for swap in _plan({}, builds=SWAPS, owned=[424242, 50, 30])[0].swaps)


def test_boots_the_model_never_learned_are_still_boots():
    info = {**INFO, 70: {"name": "Odd boots", "gold": 1000, "boots": True}}
    plan, _ = _plan({}, owned=[70, 10], item_info=info)
    assert len(plan.steps) == 1 and not {50, 60} & {o.item_id for o in plan.steps[0].options}


def test_late_items_are_judged_by_everyone_in_the_role(monkeypatch):
    """Thirty Zed games say as much about a late item as thirty Ahri games; about an early one they say nothing."""
    alone = _background(ANY_ORDER, repeat=5)
    background = _together(alone, _background(ANY_ORDER, repeat=50, champion="Zed"))

    def lift(background):
        return _ask({10: 1.0}, background=background, owned=[20, 50])[0][0].options[0].lift

    assert lift(background) == pytest.approx(lift(alone), rel=0.05)
    monkeypatch.setattr(recommend, "SITUATIONAL_FROM", 3)
    assert lift(background) > 1.5 * lift(alone)


# --- swaps ---

# Three items is a full build. Then people sell boots for a fourth item, or one item for another.
SWAPS = [[10, 50, 30, (50, 20)], [30, 50, 10, (50, 20)], [20, 60, 30, (60, 10)], [10, 60, 30, (10, 40)],
         [30, 50, 20, (30, 10)], [20, 50, 40, (20, 10)], [40, 60, 10, (60, 30)], [10, 50, 40], [30, 60, 10]]


@pytest.fixture(autouse=True)
def every_gain_counts(monkeypatch):
    """The effects here are small, and most of these tests are about which swap it is."""
    monkeypatch.setattr(recommend, "MIN_SWAP_LIFT", 1e-9)


def test_a_swap_has_to_be_clearly_better(monkeypatch):
    question = {"values": {10: 1.0, 30: 0.5, 20: 2.0}, "builds": SWAPS, "owned": [10, 50, 30], "minute": 38}
    lift = _plan(**question)[0].swaps[0].buy.lift
    for least, kept in ((lift - 1e-6, True), (lift + 1e-6, False)):
        monkeypatch.setattr(recommend, "MIN_SWAP_LIFT", least)
        assert bool(_plan(**question)[0].swaps) == kept


def test_a_full_inventory_gets_swaps_and_no_steps():
    plan, _ = _plan({10: 1.0, 30: 1.0, 20: 2.0}, builds=SWAPS, owned=[10, 50, 30], minute=38)
    assert plan.steps == [] and plan.full == 3
    best = plan.swaps[0]
    assert (best.sell, best.buy.item, best.minute) == ("Fast boots", "Cheap bad", 38) and best.buy.lift > 0


def test_swaps_do_not_make_the_last_item_look_late():
    """The third item is finished at minute 20 and most people swap at 25."""
    build, _ = _ask({10: 1.0}, builds=SWAPS[:6])
    assert [step.minute for step in build] == [10, 15, 20]


def test_boots_stay_when_they_are_worth_more():
    plan, _ = _plan({10: 1.0, 30: 0.1, 20: 1.0, 50: 3.0}, builds=SWAPS, owned=[10, 50, 30], minute=38)
    assert plan.swaps and all(swap.sell != "Fast boots" for swap in plan.swaps)
    assert _plan({10: 3.0, 30: 3.0, 50: 3.0}, builds=SWAPS, owned=[10, 50, 30], minute=38)[0].swaps == []


def test_the_state_of_the_game_can_change_the_swap():
    question = {"values": {10: 1.0, 30: 1.0, 50: 1.0, 20: 0.5}, "into_armor": {20: 0.25}, "builds": SWAPS,
                "owned": [10, 50, 30], "minute": 38}
    assert _plan(**question, enemy_items=[40])[0].swaps == []
    assert _plan(**question, enemy_items=[30] * 6)[0].swaps[0].buy.item == "Cheap bad"


def test_boots_in_the_quest_slot_are_not_for_sale(monkeypatch):
    question = {"values": {10: 1.0, 30: 0.5, 20: 2.0}, "builds": SWAPS, "owned": [10, 50, 30], "minute": 38}
    assert _plan(**question)[0].swaps[0].sell == "Fast boots"
    monkeypatch.setattr(recommend, "ITEM_SLOTS", 3)     # now three items need the quest slot
    assert {swap.sell for swap in _plan(**question)[0].swaps} == {"Dear good"}


def test_only_what_people_sell_is_suggested_for_sale():
    only_boots = [build for build in SWAPS if not (isinstance(build[-1], tuple) and build[-1][0] < 50)]
    plan, _ = _plan({30: -5.0, 20: 1.0}, builds=only_boots, owned=[10, 50, 30], minute=38)
    assert plan.swaps and {swap.sell for swap in plan.swaps} == {"Fast boots"}


def test_nobody_gives_up_an_item_for_boots():
    plan, _ = _plan({60: 9.0, 50: -1.0}, builds=[*SWAPS, [10, 50, 30, (50, 60)]], owned=[10, 50, 30], minute=38)
    assert ("Fast boots", "Slow boots") == (plan.swaps[0].sell, plan.swaps[0].buy.item)
    plan, _ = _plan({60: 9.0}, builds=[*SWAPS, [10, 50, 30, (50, 60)]], owned=[10, 20, 30], minute=38)
    assert all(swap.buy.item != "Slow boots" for swap in plan.swaps)


def test_a_plan_never_sells_the_late_items_it_just_suggested(monkeypatch):
    """Cheap bad is the best value for money, Dear bad the best item outright."""
    monkeypatch.setattr(recommend, "USUAL_WEIGHT", 0)
    question = {"values": {20: 1.2, 30: 1.9, 40: 2.0, 50: 3.0}, "builds": SWAPS, "owned": [50, 30], "minute": 38}
    plan, _ = _plan(**question)
    assert _names(plan.steps) == ["Cheap bad"] == [plan.swaps[0].sell]      # what this is here to prevent
    monkeypatch.setattr(recommend, "SITUATIONAL_FROM", 3)
    plan, _ = _plan(**question)
    assert _names(plan.steps) == ["Cheap bad"] and "Cheap bad" not in {swap.sell for swap in plan.swaps}


def test_a_new_build_ends_with_the_swaps_that_come_after_it():
    plan, _ = _plan({10: 1.0, 30: 1.0, 20: 0.9, 50: -1.0}, builds=SWAPS)
    assert len(plan.steps) == 3 and plan.swaps[0].minute >= plan.steps[-1].minute
    assert plan.swaps[0].sell_id in {step.options[0].item_id for step in plan.steps}


def test_names_people_type():
    r = Recommender.__new__(Recommender)
    r._display = {"MonkeyKing": "Wukong", "Ahri": "Ahri", "KSante": "K'Sante"}
    r._champion_of = {"monkeyking": "MonkeyKing", "wukong": "MonkeyKing", "ahri": "Ahri", "ksante": "KSante"}
    assert r.resolve_champion("wukong") == "MonkeyKing" and r.resolve_champion("k'sante") == "KSante"
    with pytest.raises(UnknownChampion, match="did you mean Ahri"):
        r.resolve_champion("Arhi")


def test_item_names_people_type():
    r = Recommender.__new__(Recommender)
    r.item_info = {3004: {"name": "Manamune", "other_names": ["Muramana"]}, 3020: {"name": "Sorcerer's Shoes"}}
    r.items = [3004, 3020]
    r._item_of = {recommend._key(name): item for name, item in r.item_names()}
    assert r.item_names() == [("Manamune", 3004), ("Sorcerer's Shoes", 3020), ("Muramana", 3004)]
    assert [r.resolve_item(name) for name in ("sorcerers shoes", "MURAMANA", 3020, "3004")] == [3020, 3004, 3020, 3004]
    with pytest.raises(UnknownItem, match="did you mean Manamune"):
        r.resolve_item("manamun")
    with pytest.raises(UnknownItem, match="components"):
        r.resolve_item(1036)
