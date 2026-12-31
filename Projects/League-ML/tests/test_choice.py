"""What players finish next, in a made-up world where the answer is planted."""

import numpy as np
import pandas as pd
import pytest
import torch

from leagueml import recommend
from leagueml.features.encode import SOLD_SLOTS, build_vocabularies, encode_ids, encode_items
from leagueml.models.choice import REASONS, champion_traits, train_choice
from leagueml.recommend import recommend_plan, why_the_pick

# Ann opens with 11 (AP) or 21 (crit) and stays with it: 12, 13 or 22, 23. Against healers everyone
# prefers 30 to 31 as the last item, and AP is the more popular way into tanks.
AP, CRIT, ANTI_HEAL, PLAIN = (11, 12, 13), (21, 22, 23), 30, 31
INFO = {**{i: {"name": f"AP {i}", "gold": 3000, "style": "AP", "kinds": ["ability power"]} for i in AP},
        **{i: {"name": f"Crit {i}", "gold": 3000, "style": "crit", "kinds": ["crit"]} for i in CRIT},
        **{i: {"name": f"Thing {i}", "gold": 3000, "style": None, "kinds": []} for i in (ANTI_HEAL, PLAIN)}}
#          physical, magic, toughness, healing, shielding, crowd control
COMBAT = {"Healer": [1, 1, 1, 9, 1, 1], "Tank": [1, 1, 9, 1, 1, 1], "Mage": [1, 9, 1, 1, 1, 1], "Ann": [9, 1, 1, 1, 1, 1]}
NEUTRAL = [f"N{i}" for i in range(12)]


def _world(n: int = 1500) -> pd.DataFrame:
    rng = np.random.default_rng(0)
    rows = []
    for g in range(n):
        special = [name for name in ("Healer", "Tank", "Mage") if rng.random() < 0.4]
        others = rng.permutation(NEUTRAL)
        enemies = rng.permutation([*special, *others[:5 - len(special)]]).tolist()
        ap = rng.random() < (0.75 if "Tank" in special else 0.35)
        last = ANTI_HEAL if rng.random() < (0.85 if "Healer" in special else 0.15) else PLAIN
        build = [*(AP if ap else CRIT), last]
        for team, (focal, foes) in enumerate((("Ann", enemies), *((enemy, ["Ann", *others[5:9]]) for enemy in enemies))):
            held = build if focal == "Ann" else [int(rng.choice([ANTI_HEAL, PLAIN]))]
            for k in range(1, len(held) + 1):
                rows.append({"meta_match_id": g, "meta_participant_id": f"{g}_{team}", "meta_combat": COMBAT.get(focal, [1] * 6),
                             "champion": focal, "role": "MIDDLE", "enemy_laner": foes[0], "allies": others[8:12].tolist(),
                             "enemies": foes, "items": held[:k], "enemy_items": [], "sold": [], "minute": 5 + 6 * k,
                             "enemy_gold": [5000.0] * 5, "gold_diff": float(rng.normal(0, 3000)), "win": int(rng.random() < 0.5)})
    return pd.DataFrame(rows)


@pytest.fixture(scope="module")
def world():
    table = _world()
    vocabs = build_vocabularies(table, {item: about["kinds"] for item, about in INFO.items()})
    encoded, sold = encode_ids(table, vocabs), encode_items(table["sold"], vocabs, SOLD_SLOTS)
    test = np.flatnonzero(table["meta_match_id"] >= 1200)
    choice = train_choice(table, encoded, sold, vocabs, np.flatnonzero(table["meta_match_id"] < 1200), test, item_info=INFO)
    background = {**{name: encoded[name] for name in ("champion", "role", "enemy_laner", "allies", "enemies", "items")},
                  "sold": sold, "enemy_kinds": encoded["enemy_kinds"], "minute": table["minute"].to_numpy(),
                  "whole_build": ~table["meta_participant_id"].duplicated(keep="last").to_numpy()}
    return table, vocabs, choice, background


class Indifferent(torch.nn.Module):
    """Every build is as good as any other, so only what players choose is left to go by."""

    def forward(self, batch):
        return torch.zeros(len(batch["champion"]))


def _plan(world, others=(), model=None, **kwargs):
    _, vocabs, choice, background = world
    return recommend_plan("Ann", "N0", "MIDDLE", model or Indifferent(), vocabs, background=background, item_info=INFO,
                          choice=choice.model, others=others, **kwargs)


def test_a_champion_is_described_by_what_it_does(world):
    table, vocabs, *_ = world
    traits = champion_traits(table, vocabs["champion"])
    for name, column in (("Ann", 0), ("Mage", 1), ("Tank", 2), ("Healer", 3)):
        assert traits[vocabs["champion"][name]].argmax() == column and traits[:, column].argmax() == vocabs["champion"][name]
    assert (traits[:2] == 0).all()      # nothing is known about nobody


def test_looking_at_the_enemies_predicts_better(world):
    scores = world[2].scores
    assert scores["log_loss"] < scores["log_loss_enemy_hidden"] - 0.02 and "purchases" in world[2].summary()


def test_what_is_held_is_never_bought_again(world):
    _, vocabs, choice, background = world
    batch = {name: torch.from_numpy(np.asarray(background[name][:200]).astype(np.int64))
             for name in ("champion", "role", "enemy_laner", "enemies", "items")}
    batch |= {"ahead": torch.zeros(200, 5), "enemy_kinds": torch.zeros(200, 10), "minute": torch.full((200,), 0.5), "gold_diff": torch.zeros(200)}
    p = torch.softmax(choice.model(batch), dim=1)
    assert p.gather(1, batch["items"]).max() < 1e-6 and p[:, :2].max() < 1e-6


def test_every_common_way_to_build_is_shown_and_hangs_together(world):
    plan = _plan(world)
    assert {(path.first, path.style) for path in plan.paths} == {("AP 11", "AP"), ("Crit 21", "crit")}
    for path in plan.paths:
        assert {step.options[0].item.split()[0] for step in path.steps[:3]} == {"AP" if path.style == "AP" else "Crit"}
    assert sum(path.share for path in plan.paths) == pytest.approx(1, abs=0.02)
    assert plan.steps is plan.paths[0].steps
    assert plan.paths[0].share >= plan.paths[1].share and sum(path.favorite for path in plan.paths) == 1


class Fond(torch.nn.Module):
    """Whoever holds this item wins more."""

    def __init__(self, item: int) -> None:
        super().__init__()
        self.item = item

    def forward(self, batch):
        return (batch["items"] == self.item).any(dim=1).float()


def test_the_models_pick_is_shown_but_the_common_way_comes_first(world, monkeypatch):
    squishy = ["N1", "N2", "N3", "N4"]
    common, rare = _plan(world, squishy).paths
    assert (common.first, rare.first) == ("Crit 21", "AP 11") and common.share > rare.share + 0.1
    agreed = _plan(world, squishy)
    assert common.favorite and not rare.favorite and "the same as most players" in why_the_pick(agreed)
    model = Fond(world[1]["item"][11])
    for least in (recommend.MIN_PATH_SHARE, rare.share + 0.05):     # even when it is too rare to be shown otherwise
        monkeypatch.setattr(recommend, "MIN_PATH_SHARE", least)
        plan = _plan(world, squishy, model=model)
        assert [(path.first, path.favorite) for path in plan.paths] == [("Crit 21", False), ("AP 11", True)]
        assert (plan.pick.item.item, plan.pick.rival.item) == ("AP 11", "Crit 21") and not plan.pick.close
        why = why_the_pick(plan)
        assert "AP 11 first" in why and "higher than with Crit 21" in why and "fewer players start with it" in why
    assert why_the_pick(_plan(world, owned=AP)) == ""       # one way to go: nothing to explain


def test_the_enemy_team_changes_which_way_comes_first(world):
    squishy, tanky = _plan(world, ["N1", "N2", "N3", "N4"]), _plan(world, ["Tank", "N2", "N3", "N4"])
    assert squishy.paths[0].style == "crit" and tanky.paths[0].style == "AP"
    assert tanky.paths[0].share > tanky.paths[0].usual_share + 0.1


def test_the_enemy_team_changes_the_items_and_says_why(world):
    last = {}
    for name in ("Healer", "Mage"):
        plan = _plan(world, [name, "N2", "N3", "N4"], owned=AP)
        last[name] = plan.steps[0].options[0]
        assert len(plan.paths) == 1     # one item to go: the options say it all
    assert last["Healer"].item == f"Thing {ANTI_HEAL}" and last["Mage"].item == f"Thing {PLAIN}"
    assert last["Healer"].fit > 1.5 and last["Healer"].why == "their healing"


def test_a_build_goes_on_from_what_is_held(world):
    for owned, style in (([21], "crit"), ([11], "AP")):
        plan = _plan(world, owned=owned)
        assert plan.paths[0].style == style and plan.steps[0].options[0].item_id == owned[0] + 1


def test_rare_ways_are_left_out(world, monkeypatch):
    monkeypatch.setattr(recommend, "MIN_PATH_SHARE", 0.99)
    assert len(_plan(world).paths) == 1


def _guards(world):
    """The same world, where the last item is either armor or magic resist."""
    table, vocabs, choice, background = world
    info = {**INFO, 30: {**INFO[30], "kinds": ["armor"]}, 31: {**INFO[31], "kinds": ["magic resist"]}}

    def ask(**more):
        return recommend_plan("Ann", "N0", "MIDDLE", Indifferent(), vocabs, background=background, item_info=info, owned=AP, minute=20,
                              choice=choice.model, others=["Mage", "N2", "N3", "N4"], allies=["N5", "N6", "N7", "N8"], **more)
    return ask


def test_a_fed_enemy_counts_for_more(world, monkeypatch):
    monkeypatch.setattr(recommend, "MOST_THREAT", 99)       # one mage among nobodies is off the scale already
    ask = _guards(world)
    even, fed, behind = (next(option for option in ask(ahead=ahead).steps[0].options if option.item_id == 31)
                         for ahead in ({}, {"Mage": 0.4}, {"Mage": -0.4}))
    assert fed.answers > even.answers > behind.answers
    assert fed.why == "a fed Mage (magic damage)" and fed.because.endswith(fed.why) and even.why != fed.why


def test_being_ahead_is_part_of_what_the_model_sees(world):
    model, vocabs = world[2].model, world[1]["champion"]
    batch = {"enemies": torch.tensor([[vocabs[c] for c in ("Mage", "N1", "N2", "N3", "N4")]]), "enemy_laner": torch.tensor([vocabs["Mage"]]),
             "role": torch.tensor([2]), "minute": torch.tensor([0.5]), "enemy_kinds": torch.zeros(1, 10)}
    with torch.no_grad():
        counts = model.counts.clone()
        model.counts.fill_(1.0)
        even, fed = (model.enemy_view({**batch, "ahead": torch.tensor([[ahead, 0, 0, 0, 0]])})[0] for ahead in (0.0, 0.5))
        model.counts.copy_(counts)
        assert fed[1] > even[1] and fed[7] > even[7]        # its magic damage, in the team and in lane
        assert (fed[-2:] == 0.5).all() and (even[-2:] == 0).all()
        assert (model.enemy_view({**batch, "ahead": torch.ones(1, 5)}, typical=True)[0, [*range(12), -2, -1]] == 0).all()


def test_there_is_a_reason_for_every_enemy_input(world):
    assert len(REASONS) == world[2].model.enemy.in_features and all(len(pair) == 2 for pair in REASONS)
