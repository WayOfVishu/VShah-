"""The commands a person types, from an API key to a recommendation, and what they say when something is off."""

import pytest
import torch

from leagueml import config
from leagueml.cli import main
from leagueml.recommend import OutdatedCheckpoint, Recommender, UnknownChampion, UnknownItem

ASK = {"champion": "C07", "enemy": "C03", "role": "MIDDLE"}


def _train_synthetic(model: str = "embedding") -> Recommender:
    assert main(["train", "--model", model, "--participant", "--n-matches", "400", "--epochs", "2",
                 "--save", str(config.SYNTHETIC_CHECKPOINT)]) == 0
    return Recommender.load(config.SYNTHETIC_CHECKPOINT)


@pytest.mark.parametrize("command", [["recommend", "--champion", "Ahri", "--enemy", "Zed", "--role", "middle"], ["overlay"], ["evidence"]])
def test_without_a_model_it_says_what_to_do(project, capsys, command):
    assert main(command) == 1
    assert "py run.py pipeline" in capsys.readouterr().out


@pytest.mark.parametrize("model", ["embedding", "composition", "mlp"])
def test_every_participant_model_can_recommend(project, model):
    recommender = _train_synthetic(model)
    plan = recommender.recommend(**ASK, top_k=2)
    assert 0 < sum(path.share for path in plan.paths) <= 1.001
    assert len({(path.first, path.style) for path in plan.paths}) == len(plan.paths)
    assert [path.share for path in plan.paths] == sorted((path.share for path in plan.paths), reverse=True)
    assert [step.slot for step in plan.steps] == [1, 2, 3, 4, 5, 6] and plan.full == 6
    assert all(1 <= len(step.options) <= 2 for step in plan.steps)
    picks = [step.options[0].item_id for step in plan.steps]
    assert len(set(picks)) == len(picks)
    assert recommender.synthetic and recommender.model_name == model and len(recommender.champions) == 30


def test_a_live_game_and_a_whole_team(project):
    recommender = _train_synthetic()
    items = recommender.items
    live = {**ASK, "minute": 24, "gold_lead": -3000, "enemy_items": items[5:9] * 3}
    path = recommender.recommend(**live, owned=[items[0], "Item 1002"]).paths[0]
    assert [step.slot for step in path.steps] == [3, 4, 5, 6] and path.steps[0].minute >= 24
    assert not {items[0], 1002} & {option.item_id for step in path.steps for option in step.options}
    full = recommender.recommend(**{**live, "minute": 38}, owned=items[:6]).paths[0]
    assert full.steps == [] and all(swap.sell_id in items[:6] and swap.buy.lift > 0 for swap in full.swaps)

    alone, team = (recommender.recommend(**ASK, others=others) for others in ([], ["C11", "C12", "C13", "C14"]))
    assert alone != team
    everyone = {"others": ["C11", "C12", "C13", "C14"], "allies": ["C21", "C22", "C23", "C24"]}
    assert recommender.recommend(**ASK, **everyone).paths[0].steps
    assert recommender.recommend("C07", None, "MIDDLE").paths[0].steps      # nobody knows who is in lane yet
    assert recommender.recommend("C07", None, "MIDDLE", others=["C11", "C12"], allies=["C21"]).paths[0].steps


def test_bad_questions_get_an_answer_in_words(project):
    recommender = _train_synthetic()
    with pytest.raises(UnknownChampion):
        recommender.recommend(**{**ASK, "champion": "Nobody"})
    with pytest.raises(UnknownItem, match="Long Sword"):
        recommender.recommend(**ASK, owned=["Long Sword"])
    for wrong in ({"others": ["C11", "C12", "C13", "C14", "C15"]}, {"owned": recommender.items[:8]}, {"role": "MID"}):
        with pytest.raises(ValueError):
            recommender.recommend(**{**ASK, **wrong})
    # The same champion on both teams is odd, not wrong: outside ranked it happens.
    for odd in ({"enemy": "C07"}, {"others": ["C07"]}, {"allies": ["C03"]}):
        assert recommender.recommend(**{**ASK, **odd}).paths[0].steps


def test_a_checkpoint_from_older_code_asks_to_be_retrained(project):
    _train_synthetic()
    checkpoint = torch.load(config.SYNTHETIC_CHECKPOINT, weights_only=True)
    before_enemy_items = {**checkpoint, "background": {k: v for k, v in checkpoint["background"].items() if k != "enemy_kinds"}}
    before_enemy_teams = {k: v for k, v in checkpoint.items() if k != "choice"}
    other_network = {**checkpoint, "state_dict": dict(list(checkpoint["state_dict"].items())[:-1])}
    for old in (before_enemy_items, before_enemy_teams, other_network):
        with pytest.raises(OutdatedCheckpoint, match="train it again"):
            Recommender(old)


def test_from_api_key_to_recommendation(riot, capsys):
    """The whole real-data path."""
    riot.__init__(n_matches=300)
    assert main(["init-db"]) == 0
    assert main(["check-key"]) == 0
    assert main(["ingest", "--max-matches", "1000"]) == 0
    assert main(["build-dataset"]) == 0
    processed = config.PROCESSED_DIR
    assert main(["train", "--model", "embedding", "--data", str(processed / "participants.parquet"), "--epochs", "3",
                 "--split", "chronological", "--save", str(config.DEFAULT_CHECKPOINT)]) == 0
    assert main(["train", "--model", "timeline", "--data", str(processed / "timelines.parquet"), "--epochs", "2"]) == 0
    capsys.readouterr()
    ask = ["recommend", "--champion", "kai'sa", "--enemy", "champ 3", "--role"]
    assert main([*ask, "middle"]) == 0
    out = capsys.readouterr().out
    assert "Full build for Kai'Sa (MIDDLE) vs. Champ 3" in out and "Thing" in out and "SYNTHETIC" not in out
    assert "gold in all" in out and "  6. " in out and "  7. " not in out
    assert out.count("g, in ") == 6 and ("Sorcerer's Shoes" in out or "Plated Steelcaps" in out)
    assert main([*ask, "bottom"]) == 0
    assert "  7. " in capsys.readouterr().out       # bot lane has a slot more

    assert main([*ask, "middle", "--enemies", "champ 4", "champ 5"]) == 0
    assert "vs. Champ 3 with Champ 4, Champ 5" in capsys.readouterr().out

    live = [*ask, "middle", "--minute", "36"]
    owned = ["spellslingers shoes", "thing 1", "Thing 2", "Thing 3", "Thing 4"]
    assert main([*live, "--owned", *owned, "--gold-lead", "-2500", "--enemy-items", "Thing 9", "Thing 9"]) == 0
    out = capsys.readouterr().out
    assert "Rest of the build" in out and "  6. " in out and "  5. " not in out
    assert main([*live, "--owned", *owned, "Thing 5"]) == 0
    out = capsys.readouterr().out
    assert "  sell " in out or "Nothing is clearly better than keeping" in out
    assert main([*live, "--owned", "Thing 1", "Pickaxe"]) == 1

    recommender = Recommender.load(config.DEFAULT_CHECKPOINT)
    assert not recommender.synthetic and recommender.patch == "16.24" and recommender.n_matches > 200
    assert recommender.resolve_champion("Kai'Sa") == "Champ07"
    assert main(["log"]) == 0
    assert "timeline" in capsys.readouterr().out
    assert main(["explore"]) == 0
    assert "REAL matches" in capsys.readouterr().out and (config.FIGURES_DIR / "explore-lead.png").exists()


def test_wrong_table_for_the_model_is_explained(riot, caplog):
    main(["ingest", "--max-matches", "40"])
    main(["build-dataset"])
    assert main(["train", "--model", "timeline", "--data", str(config.PROCESSED_DIR / "participants.parquet")]) == 1
    assert "timelines.parquet" in caplog.text
