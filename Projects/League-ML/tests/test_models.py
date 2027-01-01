"""Shape and sanity tests for the networks.

The overfit-a-tiny-batch test is the first thing to write for any new model. A
network with far more parameters than examples should memorise 32 random labels
almost perfectly. If it cannot, the bug is in the model or the loop -- a
detached tensor, a missing zero_grad, a wrong loss -- and no amount of data or
tuning will help.
"""

import pytest
import torch
from torch import nn

from leagueml.features.encode import PAD_ID, UNK_ID
from leagueml.models import MODELS, build_model

DIMS = {"n_champions": 32, "n_roles": 7, "n_items": 26}
NO_NOISE = {"dropout": 0.0, "token_dropout": 0.0}


def _ids(n: int = 32) -> dict[str, torch.Tensor]:
    """A batch shaped like encode_ids(): ten distinct champions a row, items padded on the right."""
    torch.manual_seed(1)
    champions = torch.stack([torch.randperm(30)[:10] + 2 for _ in range(n)])
    items = torch.randint(2, 26, (n, 7)).masked_fill(torch.arange(7) >= torch.randint(1, 8, (n, 1)), PAD_ID)
    return {"champion": champions[:, 0], "allies": champions[:, 1:5], "enemies": champions[:, 5:],
            "enemy_laner": champions[:, 7], "role": torch.randint(2, 7, (n,)), "items": items,
            "enemy_kinds": torch.rand(n, 10), "minute": torch.rand(n), "gold_diff": torch.randn(n), "y": (torch.rand(n) > 0.5).float()}


def _overfit(model: nn.Module, batch: dict, steps: int = 300) -> float:
    torch.manual_seed(0)
    optimizer = torch.optim.Adam(model.parameters(), lr=1e-2)
    loss_fn = nn.BCEWithLogitsLoss()
    for _ in range(steps):
        optimizer.zero_grad()
        loss = loss_fn(model(batch), batch["y"])
        loss.backward()
        optimizer.step()
    return loss.item()


def test_mlp_returns_one_logit_per_row():
    model = build_model("mlp", n_features=12)
    assert model({"x": torch.zeros(7, 12)}).shape == (7,)


def test_mlp_can_overfit_a_tiny_batch():
    torch.manual_seed(0)
    batch = {"x": torch.randn(32, 12), "y": (torch.rand(32) > 0.5).float()}
    assert _overfit(build_model("mlp", n_features=12), batch) < 0.05


@pytest.mark.parametrize("name", ["embedding", "composition"])
def test_id_models_can_overfit_a_tiny_batch(name):
    torch.manual_seed(0)
    batch = _ids()
    model = build_model(name, **DIMS, **NO_NOISE)
    assert model(batch).shape == (32,)
    assert _overfit(model, batch) < 0.05


@pytest.mark.parametrize("name", ["embedding", "composition"])
def test_order_within_a_set_does_not_move_the_prediction(name):
    batch, model = _ids(), build_model(name, **DIMS).eval()
    _overfit(model, batch, steps=20)
    shuffled = {**batch, "allies": batch["allies"][:, [2, 0, 3, 1]], "enemies": batch["enemies"][:, [4, 2, 0, 1, 3]]}
    assert torch.allclose(model(batch), model(shuffled), atol=1e-5)


def test_the_order_items_were_finished_in_does_move_the_embedding_model():
    batch, model = _ids(), build_model("embedding", **DIMS).eval()
    _overfit(model, batch, steps=20)
    full = {**batch, "items": torch.randint(2, 26, (32, 7))}
    assert not torch.allclose(model(full), model({**full, "items": full["items"].flip(1)}), atol=1e-2)


@pytest.mark.parametrize("name", ["embedding", "composition"])
def test_who_is_on_which_side_does_move_the_prediction(name):
    batch, model = _ids(), build_model(name, **DIMS).eval()
    _overfit(model, batch, steps=20)
    traded = {**batch, "allies": batch["enemies"][:, [0, 1, 3, 4]],
              "enemies": torch.cat([batch["allies"], batch["enemy_laner"].unsqueeze(1)], dim=1)}
    assert not torch.allclose(model(batch), model(traded), atol=1e-2)


def test_swapping_the_teams_flips_the_probability():
    batch, model = _ids(), build_model("composition", **DIMS).eval()
    # A row knows the focal player's items and the enemies', so with items there is no exact mirror image.
    batch["items"], batch["enemy_kinds"] = torch.zeros_like(batch["items"]), torch.zeros_like(batch["enemy_kinds"])
    _overfit(model, batch, steps=20)
    laner = batch["enemy_laner"].unsqueeze(1)
    swapped = {**batch, "champion": batch["enemy_laner"], "enemy_laner": batch["champion"],
               "allies": batch["enemies"][batch["enemies"] != laner].view(-1, 4),
               "enemies": torch.cat([batch["champion"].unsqueeze(1), batch["allies"]], dim=1),
               "gold_diff": -batch["gold_diff"]}
    total = torch.sigmoid(model(batch)) + torch.sigmoid(model(swapped))
    assert torch.allclose(total, torch.ones(32), atol=1e-5)
    assert model(batch).abs().max() > 0.1   # not trivially true because everything is 0.5


def test_enemy_items_can_change_which_item_is_better():
    """Item 5 wins into armor, item 6 without it: an effect that is about the pair, not about either."""
    torch.manual_seed(0)
    batch = {name: column[:1].expand(256, *column.shape[1:]) for name, column in _ids().items()}   # one draft
    armor = (torch.rand(256) > 0.5).float()
    has_five = torch.rand(256) > 0.5
    batch["items"] = torch.where(has_five, 5, 6).unsqueeze(1) * (torch.arange(7) == 0)
    batch["enemy_kinds"] = torch.zeros(256, 10).index_fill(1, torch.tensor([0]), 1.0) * armor.unsqueeze(1)
    batch["y"] = (has_five == (armor == 1)).float()
    model = build_model("embedding", **DIMS, **NO_NOISE)
    _overfit(model, batch, steps=200)
    model.eval()

    def gap(kinds: float) -> float:
        five, six = (model({**batch, "items": torch.full((256, 1), item) * (torch.arange(7) == 0),
                            "enemy_kinds": torch.zeros(256, 10).index_fill(1, torch.tensor([0]), kinds)}).mean()
                     for item in (5, 6))
        return (five - six).item()

    assert gap(1.0) > 0.5 and gap(0.0) < -0.5


def test_the_unknown_champion_vector_is_trained():
    model = build_model("embedding", **{**DIMS, "token_dropout": 0.2})
    before = model.champ.weight[UNK_ID].clone()
    _overfit(model.train(), _ids(), steps=20)
    assert not torch.allclose(model.champ.weight[UNK_ID], before)
    assert model.champ.weight[PAD_ID].abs().sum() == 0  # padding stays silent


def test_timeline_model_returns_one_logit_per_match_and_overfits():
    torch.manual_seed(0)
    batch = {"frames": torch.randn(32, 15, 2) * 3000, "y": (torch.rand(32) > 0.5).float()}
    model = build_model("timeline", n_frame_features=2, frame_scale=[3000.0, 3000.0])
    assert model(batch).shape == (32,)
    assert _overfit(model, batch) < 0.05


def test_timeline_curve_never_looks_ahead():
    model = build_model("timeline", n_frame_features=1).eval()
    frames = torch.randn(4, 15, 1)
    later = frames.clone()
    later[:, 10:] += 5
    a, b = model.predict_curve(frames), model.predict_curve(later)
    assert a.shape == (4, 15)
    assert torch.equal(a[:, :10], b[:, :10]) and not torch.allclose(a[:, 10:], b[:, 10:])


def test_unknown_model_name_lists_the_real_ones():
    with pytest.raises(ValueError, match=", ".join(MODELS)):
        build_model("resnet")
