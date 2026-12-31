"""Timelines -> inventories, frames, tables, encodings."""

import numpy as np
import pandas as pd
import pytest

from leagueml import config
from leagueml.features.build_feature_table import (PARTICIPANT_COLUMNS, TIMELINE_FEATURES, build_feature_table,
                                                   build_timeline_table, held_at, materialise)
from leagueml.features.encode import (ITEM_SLOTS, PAD_ID, UNK_ID, build_vocabularies, count_kinds, encode_ids,
                                      encode_multi_hot)
from leagueml.features.frames import extract_participant_frames
from leagueml.features.item_timing import extract_build_steps, replay
from leagueml.ingestion import fetch_matches
from leagueml.static.items import KINDS, ItemCatalog, load_item_catalog
from leagueml.storage.db import fetch_all, get_connection
from leagueml.synthetic import SyntheticSpec, generate_matches, synthetic_items, to_participant_rows
from tests.fake_riot import LONG_SWORD, PICKAXE, POTION, SORCERERS, SPELLSLINGERS, STEELCAPS, make_timeline

THING, OTHER, THIRD = 1005, 1006, 1007     # finished items in the test catalog


def _timeline(*events: tuple, minutes: int = 45) -> dict:
    """events: (seconds, type, item) for participant 1, or a dict of extra fields instead of an item."""
    rows = [{"timestamp": int(s * 1000), "type": f"ITEM_{kind}", "participantId": 1,
             **(item if isinstance(item, dict) else {"itemId": item})} for s, kind, item in events]
    return make_timeline("X", minutes, np.zeros((10, minutes + 1)), rows)


def _owned(*events) -> list[int]:
    return sorted(replay(_timeline(*events), 1, load_item_catalog())[0])


def _steps(*events) -> list[tuple[int, list[int]]]:
    return [(s["minute"], s["items"]) for s in extract_build_steps(_timeline(*events), 1, load_item_catalog())]


# --- #FEAT-1: the replay ---


def test_replay_follows_purchases_sales_and_used_items(project):
    assert _owned((5, "PURCHASED", 1055), (5, "PURCHASED", POTION), (90, "DESTROYED", POTION),
                  (300, "PURCHASED", LONG_SWORD), (310, "PURCHASED", LONG_SWORD), (400, "SOLD", 1055)) \
        == [LONG_SWORD, LONG_SWORD]


def test_replay_ignores_other_players_and_other_events(project):
    timeline = _timeline((300, "PURCHASED", LONG_SWORD))
    timeline["info"]["frames"][5]["events"] += [
        {"timestamp": 299_000, "type": "ITEM_PURCHASED", "participantId": 2, "itemId": 1055},
        {"timestamp": 299_500, "type": "CHAMPION_KILL", "killerId": 1}]
    assert replay(timeline, 1, load_item_catalog())[0] == [LONG_SWORD]
    assert replay(timeline, 2, load_item_catalog())[0] == [1055]


UPGRADE = ((100, "PURCHASED", LONG_SWORD), (300, "DESTROYED", LONG_SWORD), (300, "PURCHASED", PICKAXE))


def test_an_upgrade_replaces_its_component(project):
    assert _owned(*UPGRADE) == [PICKAXE]
    assert _owned(UPGRADE[0], UPGRADE[2], UPGRADE[1]) == [PICKAXE]  # either order of events


def test_undoing_an_upgrade_gives_the_component_back(project):
    assert _owned(*UPGRADE, (305, "UNDO", {"beforeId": PICKAXE, "afterId": 0})) == [LONG_SWORD]


def test_undoing_a_sale_gives_the_item_back(project):
    assert _owned((100, "PURCHASED", LONG_SWORD), (200, "SOLD", LONG_SWORD),
                  (201, "UNDO", {"beforeId": 0, "afterId": LONG_SWORD})) == [LONG_SWORD]


def test_a_finished_item_riot_calls_destroyed_is_still_there(project):
    """Free boots upgrades, boots moving to the quest slot, Manamune transforming, Viego's possessions."""
    assert _owned((700, "PURCHASED", SORCERERS), (800, "DESTROYED", SORCERERS)) == [SORCERERS]
    assert _owned((700, "PURCHASED", THING), (800, "DESTROYED", THING), (900, "DESTROYED", THING)) == [THING]
    assert _steps((700, "PURCHASED", 3004), (800, "DESTROYED", 3004), (900, "PURCHASED", THING)) \
        == [(11, [3004]), (15, [3004, THING])]
    # Even at the moment something unrelated is bought. Bought from it is another matter.
    assert _owned((700, "PURCHASED", SORCERERS), (800, "DESTROYED", SORCERERS), (800, "PURCHASED", THING)) \
        == [THING, SORCERERS]
    assert _owned((700, "PURCHASED", SORCERERS), (800, "DESTROYED", SORCERERS), (800, "PURCHASED", SPELLSLINGERS)) \
        == [SPELLSLINGERS]


def test_selling_an_item_under_its_later_name(project):
    assert _owned((700, "PURCHASED", SORCERERS), (800, "DESTROYED", SORCERERS), (2000, "SOLD", SPELLSLINGERS)) == []
    assert _owned((700, "PURCHASED", 3004), (800, "DESTROYED", 3004), (2000, "SOLD", 3042)) == []


# --- #FEAT-1: build steps ---


def test_a_build_is_its_finished_items_in_order(project):
    assert _steps((60, "PURCHASED", LONG_SWORD), (700, "DESTROYED", LONG_SWORD), (700, "PURCHASED", OTHER),
                  (800, "PURCHASED", SORCERERS), (900, "PURCHASED", PICKAXE), (1500, "PURCHASED", THING)) \
        == [(11, [OTHER]), (13, [OTHER, SORCERERS]), (25, [OTHER, SORCERERS, THING])]


def test_an_undone_purchase_is_not_a_step(project):
    assert _steps((700, "PURCHASED", OTHER), (705, "UNDO", {"beforeId": OTHER, "afterId": 0}),
                  (710, "PURCHASED", THING)) == [(11, [THING])]


def test_upgrading_boots_is_not_a_new_item(project):
    assert _steps((700, "PURCHASED", SORCERERS), (900, "DESTROYED", SORCERERS), (900, "PURCHASED", SPELLSLINGERS),
                  (1200, "PURCHASED", THING)) == [(11, [SORCERERS]), (20, [SORCERERS, THING])]


def test_selling_and_buying_the_same_item_back_is_not_a_step(project):
    assert _steps((700, "PURCHASED", THING), (900, "PURCHASED", OTHER), (1000, "SOLD", OTHER),
                  (1100, "PURCHASED", OTHER)) == [(11, [THING]), (15, [THING, OTHER])]


def test_a_sold_item_leaves_the_build(project):
    assert _steps((700, "PURCHASED", SORCERERS), (900, "PURCHASED", OTHER), (2000, "SOLD", SORCERERS),
                  (2000, "PURCHASED", THIRD))[-1] == (33, [OTHER, THIRD])


# --- #FEAT-4 ---


def test_frames_stop_where_the_game_stops():
    rows = extract_participant_frames(_timeline(minutes=5))
    assert {r["minute"] for r in rows} == set(range(6)) and len(rows) == 60


def test_the_closing_frame_does_not_overwrite_its_minute():
    rows = extract_participant_frames(_timeline(minutes=5))
    assert {r["total_gold"] for r in rows if r["minute"] == 5} == {0}   # the fake's closing frame says 999


# --- #FEAT-3 ---


@pytest.fixture
def ingested(riot):
    fetch_matches.run(max_matches=1000)
    materialise()
    return riot


def test_champions_are_spelled_as_data_dragon_does(ingested):
    """Riot's match data says FiddleSticks, everything else Fiddlesticks."""
    with get_connection() as conn:
        conn.execute("UPDATE participants SET champion = 'CHAMP03' WHERE champion = 'Champ03'")
    table = build_feature_table()
    named = set(table["champion"]) | set(table["enemy_laner"]) | {c for row in table["enemies"] for c in row}
    assert "Champ03" in named and "CHAMP03" not in named


def test_participant_table_matches_what_was_played(ingested):
    table = build_feature_table()
    assert list(table.columns) == list(PARTICIPANT_COLUMNS)
    assert table["meta_match_id"].nunique() == 40   # without the empty-role and the 24-minute match
    for match_id, rows in table.groupby("meta_match_id"):
        info = ingested.matches[match_id]["info"]
        frames = ingested.timelines[match_id]["info"]["frames"]
        assert rows["meta_participant_id"].nunique() == 10
        for participant, steps in rows.groupby("meta_participant_id", sort=False):
            person = next(p for p in info["participants"] if participant.endswith(p["puuid"]))
            mine = [p["championName"] for p in info["participants"] if p["teamId"] == person["teamId"]]
            theirs = [p["championName"] for p in info["participants"] if p["teamId"] != person["teamId"]]
            assert steps["minute"].is_monotonic_increasing
            before = []
            for items, sold in zip(steps["items"], steps["sold"]):
                assert items[:-1] == [i for i in before if i not in sold] and set(sold) <= set(before)
                before = items
            final = {person[f"item{k}"] for k in range(6)} | {person["roleBoundItem"]}
            assert set(steps["items"].iloc[-1]) == final - {0}
            for _, row in steps.iterrows():
                assert row["champion"] == person["championName"] and row["win"] == person["win"]
                assert sorted([row["champion"], *row["allies"]]) == sorted(mine) and row["enemies"] == theirs
                assert row["enemy_laner"] == next(p["championName"] for p in info["participants"] if
                                                  p["teamId"] != person["teamId"] and p["teamPosition"] == row["role"])
                gold = frames[row["minute"]]["participantFrames"]
                sign = 1 if person["teamId"] == 100 else -1
                blue_minus_red = sum(g["totalGold"] * (1 if int(n) <= 5 else -1) for n, g in gold.items())
                assert row["gold_diff"] == sign * blue_minus_red
                held = [set(rows.loc[(rows["meta_participant_id"] == f"{match_id}_{p['puuid']}")
                                     & (rows["minute"] <= row["minute"]), "items"].iloc[-1:].explode().dropna())
                        for p in info["participants"] if p["teamId"] != person["teamId"]]
                assert sorted(row["enemy_items"]) == sorted(i for items in held for i in items)


def test_selling_shows_up_as_a_swap(ingested):
    """Including boots sold for a sixth item, which is what people do late in a game."""
    table = build_feature_table()
    swaps = table[table["sold"].map(len) > 0]
    assert len(swaps) > 40 and (swaps["sold"].map(len) == 1).all() and (swaps["minute"] >= 20).all()
    boots = {SORCERERS, STEELCAPS}
    sold_boots = swaps[swaps["sold"].map(lambda sold: bool(boots & set(sold)))]
    assert len(sold_boots) and not any(boots & set(items) for items in sold_boots["items"])


def test_held_at_is_the_last_step_so_far():
    steps = [(10, [1]), (15, [1, 2]), (30, [2, 3])]
    assert [held_at(steps, minute) for minute in (9, 10, 14, 15, 40)] == [[], [1], [1], [1, 2], [2, 3]]


def test_bot_lane_can_hold_seven(ingested):
    table = build_feature_table()
    longest = table.groupby("role")["items"].agg(lambda builds: max(map(len, builds)))
    assert longest["BOTTOM"] == ITEM_SLOTS == 7 and longest["TOP"] == 6


def test_the_minimum_length_applies_to_stored_matches_too(ingested, monkeypatch):
    with get_connection() as conn:
        conn.execute("UPDATE matches SET duration_s = 1600 WHERE match_id < 'NA1_1010'")
    monkeypatch.setattr(config, "MIN_GAME_MINUTES", 30)
    assert build_feature_table()["meta_match_id"].nunique() == 30
    assert build_timeline_table()["meta_match_id"].nunique() == 31      # with the empty-role match
    monkeypatch.setattr(config, "MIN_GAME_MINUTES", 60)
    with pytest.raises(RuntimeError, match="lasted 60 minutes"):
        build_feature_table()


def test_materialising_twice_changes_nothing(ingested):
    def counts():
        with get_connection() as conn:
            return [fetch_all(conn, f"SELECT COUNT(*) FROM {t}")[0][0] for t in ("build_steps", "participant_frames", "participant_combat")]
    before = counts()
    materialise()
    assert counts() == before and min(before) > 0


def test_what_a_player_did_is_per_minute_and_filled_in_for_older_matches(ingested):
    from leagueml.storage.raw import load_raw, save_raw

    detail = load_raw("NA1_1000", "match")
    minutes = detail["info"]["gameDuration"] / 60
    detail["info"]["participants"][2] |= {"magicDamageDealtToChampions": 500 * minutes, "totalDamageTaken": 300 * minutes,
                                          "damageSelfMitigated": 200 * minutes, "totalHeal": 40 * minutes,
                                          "totalHealsOnTeammates": 10 * minutes}
    save_raw("NA1_1000", "match", detail)
    with get_connection() as conn:      # as in a database from before this was kept
        conn.execute("DELETE FROM participant_combat")
    materialise(only_new=True)
    table = build_feature_table()
    row = table[(table["meta_match_id"] == "NA1_1000") & table["meta_participant_id"].str.endswith("player2")].iloc[0]
    assert row["meta_combat"] == pytest.approx([0, 500, 500, 50, 0, 0])


def test_what_tab_shows_is_kept_and_filled_in_for_older_matches(ingested):
    from leagueml.features.fed import ROLE_ORDER, seen_gold
    from leagueml.storage.db import init_db

    with get_connection() as conn:      # as in a database from before this was kept
        for column in ("kills", "deaths", "assists", "items_worth"):
            conn.execute(f"ALTER TABLE participant_frames DROP COLUMN {column}")
    init_db()
    materialise(only_new=True)
    timeline = ingested.timelines["NA1_1000"]["info"]["frames"]
    kills = [event for frame in timeline for event in frame["events"] if event["type"] == "CHAMPION_KILL"]
    with get_connection() as conn:
        last = {num: row for num, *row in fetch_all(conn, "SELECT riot_participant_num, kills, deaths, assists, MAX(minute) FROM participants "
                                                          "JOIN participant_frames USING (participant_id) WHERE match_id = 'NA1_1000' GROUP BY 1")}
        assert fetch_all(conn, "SELECT COUNT(*) FROM participant_frames WHERE items_worth IS NULL") == [(0,)]
    assert kills and all(last[num][:2] == [sum(k[who] == num for k in kills) for who in ("killerId", "victimId")] for num in last)
    table = build_feature_table()
    row = table[table["meta_match_id"] == "NA1_1000"].iloc[-1]
    people = [p for p in ingested.matches["NA1_1000"]["info"]["participants"]]
    top = next(p for p in people if p["championName"] == row["enemies"][0])
    assert top["teamPosition"] == ROLE_ORDER[0] and len(row["enemy_gold"]) == 5
    with get_connection() as conn:
        worth, minions, jungle, *rest = fetch_all(conn, "SELECT items_worth, minions_killed, jungle_minions_killed, kills, assists, deaths, level "
            "FROM participant_frames JOIN participants USING (participant_id) WHERE match_id = 'NA1_1000' AND riot_participant_num = ? AND minute <= ? "
            "ORDER BY minute DESC LIMIT 1", (top["participantId"], int(row["minute"])))[0]
    assert row["enemy_gold"][0] == pytest.approx(seen_gold(worth, minions + jungle, *rest))


def test_ahead_is_measured_against_the_same_role_at_the_same_minute():
    from leagueml.features.fed import how_far_ahead, usual_at, usual_gold

    rows = pd.DataFrame({"minute": [10, 20, 20, 30] * 50, "enemy_gold": [[3000] * 4 + [1500], [7000] * 4 + [4000], [5000] * 4 + [4000], [9000] * 4 + [6000]] * 50})
    usual = usual_gold(rows)
    assert usual["TOP"][20] == pytest.approx(6000, abs=5) and usual["UTILITY"][20] == pytest.approx(4000, abs=5)
    assert usual["TOP"][0] < 100 and usual["TOP"][5] == pytest.approx(1543, abs=20)     # a straight line until people finish items
    assert how_far_ahead([7800, 4000], [6000, 4000]).tolist() == pytest.approx([0.3, 0])
    assert how_far_ahead(700, usual_at(usual["TOP"], 0.5)) < 0.2       # one trip to the shop is not a lead
    assert how_far_ahead([500], [0]) == 0


def test_replay_check_reports_agreement(ingested, capsys):
    materialise()
    out = capsys.readouterr().out
    assert "100.0% of the finished items" in out and "plus 0.0%" in out


def test_replay_check_notices_what_is_missing_and_what_is_extra(ingested, capsys, caplog):
    from leagueml.storage.raw import load_raw, save_raw

    detail = load_raw("NA1_1000", "match")
    detail["info"]["participants"][0]["item0"] = 1024 if detail["info"]["participants"][0]["item0"] != 1024 else 1023
    save_raw("NA1_1000", "match", detail)
    materialise()
    out = capsys.readouterr().out
    assert "100.0%" not in out and "plus 0.0%" not in out


def test_timeline_table_has_full_curves_only(ingested):
    table = build_timeline_table()
    assert "NA1_502" not in set(table["meta_match_id"])     # ended at minute 24
    assert len(table) == 41                                 # the empty-role match has gold like any other
    assert all(len(curve) == 15 for feature in TIMELINE_FEATURES for curve in table[feature])


def test_transformed_items_count_as_their_base(project):
    catalog = load_item_catalog()
    assert catalog.base(3042) == 3004 and catalog.base(3004) == 3004
    assert catalog.base(SPELLSLINGERS) == SORCERERS and catalog.base(SORCERERS) == SORCERERS
    assert catalog.other_names(3004) == ["Muramana"] and catalog.other_names(SORCERERS) == ["Spellslinger's Shoes"]
    assert catalog.other_names(THING) == []


def test_items_belong_to_a_style():
    def style(*tags, **extra):
        return ItemCatalog({1: {"name": "x", "tags": list(tags), **extra}}).style(1)

    assert style("Damage", "CriticalStrike", "ArmorPenetration") == "crit"              # The Collector
    assert style("Damage", "ArmorPenetration", "AbilityHaste") == "lethality"           # Hubris
    assert style("Health", "Damage", "ArmorPenetration", "AbilityHaste") == "fighter"   # Black Cleaver
    assert style("SpellDamage", "Mana", "AbilityHaste") == "AP"                         # Malignance
    assert style("SpellDamage", "ManaRegen") == "enchanter"                             # Dawncore
    assert style("Damage", "AttackSpeed", "SpellDamage", "OnHit") == "on-hit"           # Guinsoo's Rageblade
    assert style("Armor", "Health") == "tank" and style("Damage", "LifeSteal") is None and style("Boots", "Armor") is None


def test_what_counts_as_a_finished_item(project):
    catalog = load_item_catalog()
    assert all(catalog.is_finished(item) for item in (THING, SORCERERS, STEELCAPS))
    # Components, potions, support quest rewards, upgraded boots, and ids nobody knows are not.
    assert not any(catalog.is_finished(item) for item in (LONG_SWORD, PICKAXE, POTION, 3869, SPELLSLINGERS, 424242))
    # Nor are other modes' copies of a finished item.
    catalog.items[320_000 + THING] = catalog.items[THING]
    assert not catalog.is_finished(320_000 + THING)


# --- #FEAT-2 ---


@pytest.fixture(scope="module")
def rows() -> pd.DataFrame:
    return to_participant_rows(generate_matches(100, SyntheticSpec(seed=3))[0])


ITEM_KINDS = {item: about["kinds"] for item, about in synthetic_items(SyntheticSpec()).items()}


def test_enemy_items_are_counted_by_kind(rows):
    vocabs = build_vocabularies(rows, {1: ["armor", "health"], 2: ["armor"], 3: []})
    counts = count_kinds([[1, 2, 2, 3, 99], []], vocabs)
    assert dict(zip(KINDS, counts[0])) == {**dict.fromkeys(KINDS, 0), "armor": 3, "health": 1}
    assert counts[1].sum() == 0


def test_a_champion_unseen_in_training_encodes_as_unk(rows):
    vocabs = build_vocabularies(rows)
    new = rows.head(1).assign(champion="Brand New", role="COACH", items=[[999_999]])
    ids = encode_ids(new, vocabs)
    assert ids["champion"][0] == ids["role"][0] == ids["items"][0, 0] == UNK_ID


def test_encode_ids_pads_items_with_pad_id(rows):
    vocabs = build_vocabularies(rows)
    known = [k for k in vocabs["item"] if isinstance(k, int)]
    ids = encode_ids(rows.head(3).assign(items=[[], known[:1], known[:6]]), vocabs)["items"]
    assert ids.shape == (3, ITEM_SLOTS)
    assert [(row != PAD_ID).sum() for row in ids] == [0, 1, 6]
    assert PAD_ID not in {vocabs["item"][k] for k in known}


def test_rare_items_are_left_out_of_the_vocabulary(rows):
    table = rows.copy()
    table.at[0, "items"] = [777]
    assert 777 not in build_vocabularies(table)["item"]


def test_multi_hot_puts_everything_in_the_right_column(rows):
    vocabs = build_vocabularies(rows, ITEM_KINDS)
    at = int(rows["enemy_items"].map(len).to_numpy().argmax())
    row, x = rows.iloc[at], encode_multi_hot(rows, vocabs)[at]
    c, r, i = (len(vocabs[k]) for k in ("champion", "role", "item"))
    focal, laner, team, role, items, held, kinds, minute, gold = np.split(
        x, np.cumsum([c, c, c, r, i, ITEM_SLOTS + 1, len(KINDS), 1]))
    assert focal.argmax() == vocabs["champion"][row["champion"]] and focal.sum() == 1
    assert laner.argmax() == vocabs["champion"][row["enemy_laner"]] and laner.sum() == 1
    assert set(np.flatnonzero(team == 1)) == {vocabs["champion"][n] for n in [row["champion"], *row["allies"]]}
    assert set(np.flatnonzero(team == -1)) == {vocabs["champion"][n] for n in row["enemies"]}
    assert role.argmax() == vocabs["role"][row["role"]]
    assert set(np.flatnonzero(items)) == {vocabs["item"][n] for n in row["items"]}
    assert held.argmax() == len(row["items"]) and held.sum() == 1
    assert kinds.sum() == pytest.approx(len(row["enemy_items"]) / 5) and len(row["enemy_items"]) > 15
    assert minute[0] == pytest.approx(row["minute"] / 30)
    assert gold[0] == pytest.approx(row["gold_diff"] / vocabs["scale"]["gold_diff"], rel=1e-5)


def test_tables_survive_parquet(rows, tmp_path):
    rows.to_parquet(tmp_path / "t.parquet")
    back = pd.read_parquet(tmp_path / "t.parquet")
    vocabs = build_vocabularies(rows, ITEM_KINDS)
    assert build_vocabularies(back, ITEM_KINDS) == vocabs
    for name, values in encode_ids(rows, vocabs).items():
        assert np.array_equal(values, encode_ids(back, vocabs)[name])
