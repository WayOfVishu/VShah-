"""What patches change, how much older games count, and the daily update that keeps the dataset rolling."""

import json

import numpy as np
import pandas as pd
import pytest
import torch

from leagueml import config
from leagueml.cli import main
from leagueml.ingestion import fetch_matches
from leagueml.runs import _epoch_sampler
from leagueml.static import data_dragon, patch_changes
from leagueml.static.items import ItemCatalog
from leagueml.static.patch_changes import CHANGED_DECAY, PATCH_DECAY, compare_items, read_notes, relevance
from leagueml.storage.db import fetch_all, get_connection
from leagueml.storage.prune import keep_newest
from leagueml.storage.raw import load_raw
from leagueml.train import load_checkpoint
from tests.fake_riot import NEWER, OLDER, PATCH_END_MS, TARGET, Response

CHAMPIONS = {"kaisa": "Kaisa", "darius": "Darius"}
ITEMS = {"iceborngauntlet": 6662, "unendingdespair": 2502}

# The two layouts Riot uses, cut down from the pages for 26.24 and 26.1.
USUAL = """<h2 id="patch-champions">Champions</h2>
<h3 class="change-title"><a href="#">Kai&#39;Sa</a></h3><blockquote><p>Too strong.</p></blockquote>
<h4 class="ability-title"><img src="q.png">Q - Icathian Rain</h4><ul><li><strong>Damage</strong>: 40 ⇒ <strong>35</strong></li></ul>
<h3 class="change-title"><a href="#">Darius</a></h3><h4>Base Stats</h4><ul><li>Armor: 39 ⇒ 37</li></ul>
<h2 id="patch-items">Items</h2>
<h3 class="change-title"><a href="#">Iceborn Gauntlet</a></h3><ul><li><strong>Ability Haste</strong>: 15 ⇒ 20</li></ul>
<h3 class="change-title">Some Arena Item</h3><ul><li>Not ours</li></ul>
<h2 id="patch-aram">ARAM</h2><h3>Darius</h3><ul><li>Damage dealt: 100% ⇒ 95%</li></ul>"""
SEASON_START = """<h2>Mid-Patch Updates</h2><h4>1/9/2026 Mid-Patch Updates</h4>
<h3><img src="d.png">Darius</h3><h4>Passive - Hemorrhage</h4><ul><li>Bleed: 5 ⇒ 4</li></ul><h4>Unending Despair</h4><ul><li>Armor: 25 ⇒ 50</li></ul>
<h2>New Items</h2><h4>Iceborn Gauntlet</h4><ul><li>Total Gold Cost: 2900g</li></ul>"""


def test_patch_notes_are_read_in_both_layouts():
    assert read_notes(USUAL, CHAMPIONS, ITEMS) == {
        "champions": {"Kaisa": ["Q - Icathian Rain: Damage: 40 ⇒ 35"], "Darius": ["Base Stats: Armor: 39 ⇒ 37"]},
        "items": {"6662": ["Ability Haste: 15 ⇒ 20"]}}
    assert read_notes(SEASON_START, CHAMPIONS, ITEMS) == {
        "champions": {"Darius": ["Passive - Hemorrhage: Bleed: 5 ⇒ 4"]},
        "items": {"2502": ["Armor: 25 ⇒ 50"], "6662": ["Total Gold Cost: 2900g"]}}


def _item(gold: int, **stats) -> dict:
    return {"name": "Thing", "gold": {"total": gold, "purchasable": True}, "tags": [], "maps": {"11": True}, "stats": stats}


def test_data_dragon_shows_what_is_new_gone_or_repriced():
    old = ItemCatalog({1: _item(3000), 2: _item(3000), 3: _item(3000, FlatArmorMod=40), 4: _item(3000)})
    new = ItemCatalog({2: _item(3100), 3: _item(3000, FlatArmorMod=45), 4: _item(3000), 5: _item(2800)})
    assert compare_items(old, new) == {"1": ["No longer in the shop"], "2": ["Price: 3,000 ⇒ 3,100 gold"],
                                       "3": ["FlatArmorMod: 40 ⇒ 45"], "5": ["New: 2,800 gold"]}


def test_notes_that_cannot_be_read_do_not_erase_what_they_said(project, monkeypatch):
    for patch in (OLDER, NEWER):
        for kind in ("items", "champions"):
            text = (config.STATIC_DIR / f"{kind}_{TARGET}.1.json").read_text(encoding="utf-8")
            (config.STATIC_DIR / f"{kind}_{patch}.1.json").write_text(text, encoding="utf-8")
    page = USUAL.replace("Kai&#39;Sa", "Champ 3")
    answers = [Response(404), Response(200, page)]
    answers[1].text = page
    monkeypatch.setattr(patch_changes.requests, "get", lambda *a, **k: answers.pop(0) if answers else Response(404))
    assert list(patch_changes.save_changes(TARGET, OLDER)["champions"]) == ["Champ03"]     # found under the second address
    assert list(patch_changes.save_changes(TARGET, OLDER)["champions"]) == ["Champ03"]     # now there is no page
    assert patch_changes.save_changes(NEWER, TARGET) == {
        "patch": NEWER, "from_notes": False, "champions": {}, "items": {}, "names": {}}


def test_games_count_less_after_a_patch_and_least_for_what_it_changed(project):
    changes = {"patch": TARGET, "from_notes": True, "champions": {"Darius": ["x"]}, "items": {"6662": ["x"]}, "names": {}}
    (config.STATIC_DIR / f"changes_{TARGET}.json").write_text(json.dumps(changes), encoding="utf-8")
    table = pd.DataFrame([(OLDER, "Ahri", [1001]), (OLDER, "Darius", [1001]), (OLDER, "Ahri", [1001, 6662]),
                          (OLDER, "Ahri", [6662, 1001]), (TARGET, "Darius", [6662])],
                         columns=["meta_patch", "champion", "items"])
    marked_down = PATCH_DECAY * CHANGED_DECAY
    assert relevance(table, TARGET) == pytest.approx([PATCH_DECAY, marked_down, marked_down, PATCH_DECAY, 1])
    assert relevance(table[table["meta_patch"] == TARGET], TARGET) == pytest.approx([1])


def test_training_looks_at_older_games_less_often():
    weight = np.where(np.arange(4000) < 2000, 0.25, 1.0)
    rows = _epoch_sampler(np.arange(4000) % 2 == 0, weight)(torch.Generator().manual_seed(0)).numpy()
    assert len(rows) == len(set(rows.tolist())) == 2000
    assert 0.2 < (rows < 2000).sum() / (rows >= 2000).sum() < 0.45


def _starts() -> list[int]:
    with get_connection() as conn:
        return sorted(ms for (ms,) in fetch_all(conn, "SELECT game_start_ts FROM matches"))


def test_the_newest_games_push_the_oldest_out(riot):
    fetch_matches.run(max_matches=1000)
    before = _starts()
    with get_connection() as conn:
        oldest = fetch_all(conn, "SELECT match_id FROM matches ORDER BY game_start_ts LIMIT 1")[0][0]
    assert keep_newest(30) == len(before) - 30 and _starts() == before[-30:]
    with pytest.raises(FileNotFoundError):
        load_raw(oldest, "timeline")
    with get_connection() as conn:
        assert fetch_all(conn, "SELECT COUNT(*) FROM participants")[0][0] == 300
    assert keep_newest(30) == 0
    fetch_matches.run(max_matches=1000)
    assert _starts() == before[-30:]        # not fetched again


def test_a_daily_update_across_a_patch(riot, monkeypatch, capsys):
    """A new patch drops an item from the shop. Older games stay, and the item is no longer suggested."""
    live, gone = [TARGET, OLDER], 1001

    def save(version):
        for kind in ("items", "champions"):
            data = json.loads((config.STATIC_DIR / f"{kind}_{TARGET}.1.json").read_text(encoding="utf-8"))
            if version == f"{NEWER}.1" and kind == "items":
                data["data"][str(gone)]["gold"]["purchasable"] = False
            (config.STATIC_DIR / f"{kind}_{version}.json").write_text(json.dumps(data), encoding="utf-8")

    monkeypatch.setattr(data_dragon, "get_patches", lambda: [*live, "16.1"])
    monkeypatch.setattr(data_dragon, "save_static_data", save)
    monkeypatch.setattr(patch_changes, "_fetch_notes", lambda patch: None)
    monkeypatch.setattr(config, "TARGET_PATCH", "16.1")     # .env is out of date
    monkeypatch.setattr(fetch_matches.time, "time", lambda: PATCH_END_MS / 1000 + 86_400)
    daily = ["daily", "--days", "30", "--epochs", "1"]

    assert main(daily) == 0
    first = load_checkpoint(config.DEFAULT_CHECKPOINT)
    n = len(_starts())
    assert first["patch"] == TARGET and gone in first["item_info"] and (first["background"]["weight"] > 0).all()
    assert first["n_train_matches"] >= n - 1       # nothing held back, except the match with an empty role
    assert main(daily) == 0 and "Nothing new" in capsys.readouterr().out

    live[:] = [NEWER, TARGET]
    assert main([*daily, "--keep", str(n)]) == 0
    second = load_checkpoint(config.DEFAULT_CHECKPOINT)
    out = capsys.readouterr().out
    assert "made room" in out and len(_starts()) == n
    assert second["patch"] == NEWER and gone not in second["item_info"] and str(gone) in second["changes"]["items"]
    assert set(second["background"]["weight"].unique().tolist()) == {100, 80, 40}
    assert main(["recommend", "--champion", "Champ 1", "--enemy", "Champ 2", "--role", "MIDDLE"]) in (0, 1)
    assert "Thing 1 " not in capsys.readouterr().out
    assert main(["changes"]) == 0 and "No longer in the shop" in capsys.readouterr().out
