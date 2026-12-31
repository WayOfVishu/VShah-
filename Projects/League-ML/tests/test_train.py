"""The training loop, early stopping, calibration, checkpoints and the log."""

import numpy as np
import pytest
import torch

from leagueml import experiment_log
from leagueml.calibration import expected_calibration_error, fit_temperature, reliability_table
from leagueml.datasets import DictDataset
from leagueml.evaluate import auc_null_se, compare, match_grouped_split
from leagueml.models import build_model
from leagueml.models.baselines import train_logistic_regression
from leagueml.runs import fit, prepare_match_level, prepare_timeline
from leagueml.synthetic import SyntheticSpec, generate_matches, side_encoding
from leagueml.train import TrainConfig, load_checkpoint, predict_proba, save_checkpoint, set_seed, train_model


def _noise(n: int = 200, d: int = 20, seed: int = 0) -> DictDataset:
    rng = np.random.default_rng(seed)
    return DictDataset(x=rng.normal(size=(n, d)), y=rng.integers(0, 2, n))


def test_a_linear_layer_through_the_loop_is_logistic_regression():
    """The cleanest test of the loop there is (#DL-1)."""
    matches, _ = generate_matches(1500, SyntheticSpec(seed=0))
    x, y = side_encoding(matches, 30), matches["blue_win"].to_numpy()
    C = 0.1
    theirs = train_logistic_regression(x, y, C=C)
    set_seed(0)
    ours = build_model("linear", n_features=30)
    data = DictDataset(x=x, y=y)
    train_model(ours, data, data, TrainConfig(epochs=600, lr=0.05, batch_size=len(y), weight_decay=1 / (C * len(y)),
                                              # Best-by-val_loss would hand back an epoch from before the penalty bit.
                                              patience=None, keep_best=False), log=None)
    assert np.allclose(ours.linear.weight.detach().numpy(), theirs.coef_, atol=0.01)
    assert np.allclose(predict_proba(ours, data), theirs.predict_proba(x)[:, 1], atol=0.01)


def test_early_stopping_returns_the_best_epoch_not_the_last():
    train, val = _noise(seed=0), _noise(seed=1)     # nothing to learn, so val_loss must turn
    model = build_model("mlp", n_features=20, hidden_dim=64)
    history = train_model(model, train, val, TrainConfig(epochs=60, lr=1e-2, patience=4), log=None)
    assert history.stopped_early and len(history.val_loss) == history.best_epoch + 4
    p, y = predict_proba(model, val), val.tensors["y"].numpy()
    loss = -np.mean(y * np.log(p) + (1 - y) * np.log(1 - p))
    assert loss == pytest.approx(min(history.val_loss), abs=1e-4)
    assert history.val_loss[-1] > min(history.val_loss) + 1e-3


def test_same_seed_same_model():
    def once():
        set_seed(3)
        model = build_model("mlp", n_features=20, dropout=0.2)
        train_model(model, _noise(), _noise(seed=1), TrainConfig(epochs=3, seed=3), log=None)
        return predict_proba(model, _noise(seed=2))
    assert np.array_equal(once(), once())


def test_dataset_rejects_missing_labels_and_ragged_columns():
    with pytest.raises(ValueError, match="'y'"):
        DictDataset(x=np.zeros((3, 2)))
    with pytest.raises(ValueError, match="same number of rows"):
        DictDataset(x=np.zeros((3, 2)), y=np.zeros(4))


def test_temperature_undoes_overconfidence_and_keeps_the_order():
    rng = np.random.default_rng(0)
    honest = rng.normal(0, 1.5, 20_000)
    y = (rng.random(20_000) < 1 / (1 + np.exp(-honest))).astype(float)
    shouted = honest * 3
    t = fit_temperature(shouted, y)
    assert t == pytest.approx(3, rel=0.05)
    loud, calm = (1 / (1 + np.exp(-z)) for z in (shouted, shouted / t))
    assert expected_calibration_error(calm, y) < 0.02 < expected_calibration_error(loud, y)
    assert np.array_equal(np.argsort(shouted), np.argsort(shouted / t))


def test_reliability_table_by_hand():
    rows = reliability_table(np.array([0.1, 0.1, 0.9, 1.0]), np.array([0, 1, 1, 1]), n_bins=2)
    assert [(r["predicted"], r["observed"], r["n"]) for r in rows] == [(0.1, 0.5, 2), (0.95, 1.0, 2)]


def test_null_standard_error_counts_matches_when_told_about_them():
    """Simulated: ten rows per match, all sharing one coin flip and one useless score."""
    rng = np.random.default_rng(0)
    from sklearn.metrics import roc_auc_score
    ids = np.repeat(np.arange(100), 10)
    side = np.tile([1] * 5 + [-1] * 5, 100)
    aucs = []
    for _ in range(300):
        y = (np.repeat(rng.choice([-1, 1], 100), 10) * side) > 0
        aucs.append(roc_auc_score(y, np.repeat(rng.normal(size=100), 10) * side))
    assert auc_null_se(y, ids) == pytest.approx(np.std(aucs), rel=0.2)
    assert auc_null_se(y) < 0.5 * np.std(aucs)  # what counting rows would have claimed


def test_checkpoint_round_trip_refuses_pickles(tmp_path):
    model = build_model("mlp", n_features=4)
    save_checkpoint(tmp_path / "a" / "m.pt", model, model_name="mlp", dims={"n_features": 4}, vocabs={"item": {1055: 2}})
    loaded = load_checkpoint(tmp_path / "a" / "m.pt")
    assert loaded["vocabs"] == {"item": {1055: 2}}
    build_model("mlp", **loaded["dims"]).load_state_dict(loaded["state_dict"])
    torch.save({"state_dict": {}, "extra": SyntheticSpec()}, tmp_path / "bad.pt")
    with pytest.raises(Exception, match="[Ww]eights.only"):
        load_checkpoint(tmp_path / "bad.pt")


def test_a_run_logs_enough_to_tell_data_from_model(project):
    spec = SyntheticSpec(seed=0)
    matches, _ = generate_matches(200, spec)
    cfg = TrainConfig(epochs=2)
    fit(prepare_match_level(matches, spec, split="match-grouped", seed=0), "mlp", cfg, verbose=False)
    fit(prepare_match_level(matches, spec, split="match-grouped", seed=0), "mlp", cfg, verbose=False,
        dims={"hidden_dim": 8})
    fit(prepare_match_level(matches.head(150), spec, split="match-grouped", seed=0), "mlp", cfg, verbose=False)
    log = experiment_log.read()
    same_data = log["data.fingerprint"].eq(log["data.fingerprint"][0]).tolist()
    assert len(log) == 3 and same_data == [True, True, False]
    assert {"code", "train.seed", "train.lr", "split.kind", "best_epoch", "scores.logistic_regression.roc_auc"} <= set(log)


def test_timeline_scale_comes_from_training_matches_only():
    spec = SyntheticSpec(seed=0)
    matches, _ = generate_matches(200, spec)
    test_rows = match_grouped_split(matches["meta_match_id"], seed=0).test
    matches["gold_diff"] = [g * 1000 if i in set(test_rows) else g for i, g in enumerate(matches["gold_diff"])]
    prepared = prepare_timeline(matches, split="match-grouped", seed=0, spec=spec)
    assert prepared.dims["frame_scale"][0] < 10_000


def test_compare_warns_about_a_confident_and_wrong_model():
    y = np.array([0, 1] * 50)
    result = compare({"majority": np.full(100, 0.5), "bluff": np.where(y == 1, 0.02, 0.98)}, y, split="test")
    assert any("bluff" in w and "constant guess" in w for w in result.warnings)
