"""Shared fixtures. Every test that touches disk gets its own empty project."""

import json
import sys
from pathlib import Path

import pytest
import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from leagueml import config  # noqa: E402
from tests.fake_riot import (CONTROL_WARD, LONG_SWORD, PICKAXE, POTION, SORCERERS, SPELLSLINGERS,  # noqa: E402
                             STEELCAPS, TARGET, TRINKET, FakeRiot)

torch.set_num_threads(2)


def _item(name, gold, tags=("Damage",), **extra) -> dict:
    return {"name": name, "gold": {"total": gold, "purchasable": True}, "tags": list(tags), "maps": {"11": True}, **extra}


@pytest.fixture
def project(tmp_path, monkeypatch):
    """config pointed at an empty directory, with a small item catalog in place."""
    data = tmp_path / "data"
    for name, value in {
        "BASE_DIR": tmp_path, "DATA_DIR": data, "RAW_DIR": data / "raw", "PROCESSED_DIR": data / "processed",
        "STATIC_DIR": data / "static", "CHECKPOINT_DIR": data / "checkpoints",
        "DB_PATH": data / "processed" / "league.db", "EXPERIMENT_LOG": tmp_path / "experiments.jsonl",
        "FIGURES_DIR": tmp_path / "figures",
        "DEFAULT_CHECKPOINT": data / "checkpoints" / "embedding.pt",
        "SYNTHETIC_CHECKPOINT": data / "checkpoints" / "synthetic.pt",
        "TARGET_PATCH": TARGET, "DDRAGON_VERSION": f"{TARGET}.1", "PATCH_LABEL": "26.24",
        "RIOT_API_KEY": "RGAPI-test",
    }.items():
        monkeypatch.setattr(config, name, value)
    config.ensure_data_dirs()
    items = {
        LONG_SWORD: _item("Long Sword", 350, into=["1037"]), PICKAXE: _item("Pickaxe", 875, **{"from": ["1036"]}),
        POTION: _item("Health Potion", 50, ["Consumable"], consumed=True),
        TRINKET: _item("Stealth Ward", 0, ["Trinket"]), CONTROL_WARD: _item("Control Ward", 75, ["Consumable"]),
        3004: _item("Manamune", 2900, **{"from": ["1036"]}), 3042: _item("Muramana", 2900, specialRecipe=3004),
        SORCERERS: _item("Sorcerer's Shoes", 1100, ["Boots"], depth=2, into=[str(SPELLSLINGERS)]),
        STEELCAPS: _item("Plated Steelcaps", 1200, ["Boots"], depth=2),
        # Like Riot's Gunmetal Greaves, without the tag.
        SPELLSLINGERS: _item("Spellslinger's Shoes", 1100, depth=3, **{"from": [str(SORCERERS)]}),
        3869: _item("Celestial Opposition", 400, depth=2, **{"from": ["3867"]}),
        **{1000 + i: _item(f"Thing {i}", 2200 + 50 * i, depth=3, **{"from": ["1036"]}) for i in range(1, 25)},
    }
    (config.STATIC_DIR / f"items_{TARGET}.1.json").write_text(json.dumps({"data": items}), encoding="utf-8")
    names = {f"Champ{c:02d}": {"name": f"Champ {c}"} for c in range(1, 31)}
    names["Champ07"] = {"name": "Kai'Sa"}
    (config.STATIC_DIR / f"champions_{TARGET}.1.json").write_text(json.dumps({"data": names}), encoding="utf-8")
    return tmp_path


@pytest.fixture
def riot(project, monkeypatch):
    """The fake API in place of the real one, and no real waiting."""
    from leagueml.ingestion import riot_client

    fake = FakeRiot()
    monkeypatch.setattr(riot_client.requests, "get", fake.get)
    monkeypatch.setattr(riot_client, "require_api_key", lambda: "RGAPI-test")
    monkeypatch.setattr(riot_client.RiotRateLimiter, "wait_if_needed", lambda self: None)
    fake.slept = []
    monkeypatch.setattr(riot_client.time, "sleep", fake.slept.append)
    return fake
