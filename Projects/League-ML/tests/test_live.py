"""The desktop app: reading a running game, following it, what goes on screen, and what is written down."""

import gzip
import json
import shutil
import sys
import time
from dataclasses import replace

import numpy as np
import pytest
import requests

from leagueml import config
from leagueml.cli import main
from leagueml.live import board, evidence
from leagueml.live.advisor import Advisor, make_view, role_habits, settle, what_changed
from leagueml.live.draw import draw_overlay
from leagueml.live.game import LiveClient, Player, read, without_names
from leagueml.live.gold import estimate_lead, standing, standings_by_minute
from leagueml.live.icons import Icons
from leagueml.live.replay import RecordedMatch, ReplayServer, StoredMatch
from leagueml.live.session import Session
from leagueml.live.settings import PLACES, Settings
from leagueml.live.shopping import shop_for
from leagueml.live.tracker import BORROWED_FOR, GONE_FOR, Inventory, State, guess_roles
from leagueml.recommend import BuildStep, ItemRecommendation, Path, Recommender
from leagueml.static.items import ItemCatalog, load_item_catalog
from tests.fake_riot import LONG_SWORD, PICKAXE, POTION, SORCERERS, STEELCAPS, TRINKET, FakeRiot


@pytest.fixture(scope="module")
def trained(tmp_path_factory):
    """One small model for the whole file."""
    path = tmp_path_factory.mktemp("model") / "synthetic.pt"
    assert main(["train", "--model", "embedding", "--participant", "--n-matches", "400", "--epochs", "2", "--no-log",
                 "--save", str(path)]) == 0
    return path


@pytest.fixture(autouse=True)
def not_over_a_real_game(monkeypatch):
    """The tests may run while someone is playing."""
    if sys.platform == "win32":
        from leagueml.live import overlay
        monkeypatch.setattr(overlay, "GAME_CLASS", "NoSuchGame")
        monkeypatch.setattr(overlay, "GAME_TITLE", "NoSuchGame")


@pytest.fixture
def app(project, trained):
    """A model, its catalog, and a stored match of champions it knows, seen by the first player."""
    shutil.copy(trained, config.SYNTHETIC_CHECKPOINT)
    recommender, catalog = Recommender.load(trained), load_item_catalog()
    riot = FakeRiot(n_matches=2, champions=[f"C{c:02d}" for c in range(1, 31)])
    match = StoredMatch(riot.matches["NA1_1000"], riot.timelines["NA1_1000"], catalog)
    return recommender, catalog, match


def _session(app, **more) -> Session:
    recommender, catalog, _ = app
    return Session(Advisor(recommender), catalog, role_habits(recommender), **more)


def _answer(**changes) -> dict:
    """What a real game says, cut down to what is read, with the names Riot uses."""
    def player(n: int, raw: str, name: str, team: str, position: str, items=()) -> dict:
        return {"championName": name, "rawChampionName": f"game_character_displayname_{raw}", "riotId": f"Someone{n}#NA1",
                "riotIdGameName": f"Someone{n}", "summonerName": f"Someone{n}#NA1", "team": team, "position": position, "level": 7,
                "scores": {"creepScore": 57, "kills": 2, "deaths": 1, "assists": 3, "wardScore": 4.2},
                "summonerSpells": {"summonerSpellOne": {"displayName": "Flash", "rawDisplayName": "GeneratedTip_SummonerSpell_SummonerFlash"}},
                "items": [{"itemID": i, "slot": slot, "count": count, "displayName": "x"} for i, slot, count in items]}
    return {
        "activePlayer": {"riotId": "Someone2#NA1", "currentGold": 812.4, "level": 7},
        "allPlayers": [player(1, "MonkeyKing", "Wukong", "ORDER", "TOP"),
                       player(2, "Kaisa", "Kai'Sa", "ORDER", "BOTTOM", [(TRINKET, 6, 1), (LONG_SWORD, 1, 1), (POTION, 0, 3)]),
                       player(3, "Jinx", "Jinx", "CHAOS", "BOTTOM")],
        "events": {"Events": [{"EventID": 0, "EventName": "GameStart", "EventTime": 0.03},
                              {"EventID": 1, "EventName": "ChampionKill", "EventTime": 90, "KillerName": "Someone2#NA1",
                               "VictimName": "Someone3#NA1", "Assisters": ["Someone1"]},
                              {"EventID": 2, "EventName": "TurretKilled", "EventTime": 500, "TurretKilled": "Turret_T2_R_03_A",
                               "KillerName": "Minion_T100L1S1N1", "Assisters": []},
                              {"EventID": 3, "EventName": "TurretKilled", "EventTime": 600, "TurretKilled": "Turret_TOrder_L0_P3_1", "KillerName": "Someone3"}]},
        "gameData": {"gameMode": "CLASSIC", "gameTime": 754.2, "mapName": "Map11", "mapNumber": 11, "mapTerrain": "Default"},
        **changes}


# --- reading the game ---


def test_a_game_is_read():
    game = read(_answer())
    me = game.players[game.me]
    assert (me.champion, me.name, me.team, me.role, me.cs, game.gold, game.minute) == ("Kaisa", "Kai'Sa", "ORDER", "BOTTOM", 57, 812.4, 12)
    assert me.items == (POTION, POTION, POTION, LONG_SWORD, TRINKET)
    assert game.players[0].champion == "MonkeyKing" and game.won is None
    assert game.turrets == {"ORDER": 1, "CHAOS": 1}      # in both ways Riot has spelled turrets
    over = _answer()
    over["events"]["Events"].append({"EventID": 9, "EventName": "GameEnd", "EventTime": 1800, "Result": "Lose"})
    assert read(over).won is False
    spectator = read(_answer(activePlayer={"error": "Spectator mode doesn't currently support this feature"}))
    assert spectator.me is None and spectator.gold is None


def test_no_names_are_written_down():
    clean = without_names(_answer())
    assert "Someone" not in json.dumps(clean) and "Minion" in json.dumps(clean)
    before, after = (replace(game, players=tuple(replace(p, who="") for p in game.players)) for game in (read(_answer()), read(clean)))
    assert before == after
    turned = _answer()
    turned["allPlayers"].reverse()      # a player keeps the number, wherever the game lists them
    assert {p.champion: p.who for p in read(without_names(turned)).players} == {p.champion: p.who for p in read(clean).players}


def test_only_this_pc_is_asked(monkeypatch):
    for elsewhere in ("https://example.com", "https://127.0.0.1.example.com:2999", "https://127.0.0.1:2999@example.com"):
        with pytest.raises(ValueError):
            LiveClient(elsewhere)
    client = LiveClient("http://127.0.0.1:9")
    for trouble in (requests.ConnectionError(), requests.Timeout()):
        monkeypatch.setattr(client.session, "get", lambda *_, trouble=trouble, **__: (_ for _ in ()).throw(trouble))
        assert client.answer() is None


# --- shopping and gold ---


def test_parts_come_off_the_bill():
    def item(gold: int, *parts: int) -> dict:
        return {"name": "x", "gold": {"total": gold}, "from": [str(p) for p in parts]}
    # 5 = (3 + 4) + 600, where 3 = (1 + 1) + 300 and 4 = 2 + 100.
    catalog = ItemCatalog({1: item(350), 2: item(400), 3: item(1000, 1, 1), 4: item(500, 2), 5: item(2100, 3, 4)})
    assert shop_for(catalog, 5, []).missing == 2100
    assert shop_for(catalog, 5, [1]).missing == 1750 and shop_for(catalog, 5, [1, 1, 1]).missing == 1400
    assert shop_for(catalog, 5, [3, 2]).missing == 700 and shop_for(catalog, 5, [3, 2]).invested == pytest.approx(2 / 3)
    assert shop_for(catalog, 5, [3, 4], 600).buy == (5,)         # enough for the whole thing
    assert shop_for(catalog, 5, [], 1500).buy == (3, 4)
    assert shop_for(catalog, 5, [], 1400).buy == (3, 2)
    assert shop_for(catalog, 5, [], 720).buy == (1, 1)            # half of each does not help, two swords do
    assert shop_for(catalog, 5, [5], 0).missing == 0 and shop_for(catalog, 5, [], 100).buy == ()
    assert shop_for(catalog, 99, [], 100).price == 0             # an item from a newer patch


def test_the_lead_follows_what_the_scoreboard_shows(app):
    even = [standing(3000, 57, 1, 1, 8)] * 5
    assert estimate_lead(even, even) == 0 and estimate_lead(even, even, turrets=2) > 500
    assert estimate_lead([standing(5000, 90, 3, 1, 10), *even[1:]], even) > 800
    assert standing(0, 59, 0, 0, 1) == standing(0, 50, 0, 0, 1)      # the game counts creeps in tens
    riot = FakeRiot(n_matches=1)
    rows = standings_by_minute(riot.matches["NA1_1000"], riot.timelines["NA1_1000"], app[1])
    minute, difference, lead = rows[20]
    kills, assists, level, turrets = difference[2:]
    assert minute == 20 and (kills, assists, level, turrets) == (1, 1, 0, 1)


# --- following it ---


def test_items_are_sold_only_once_they_stay_away():
    inventory = Inventory(patient=False)
    inventory.update([7], 100)
    inventory.update([7, 5], 200)
    assert inventory.items == [7, 5]        # in the order they showed up, not by slot
    inventory.update([5], 300)
    inventory.update([7, 5], 302)
    inventory.update([5], 304)
    assert inventory.items == [7, 5]
    inventory.update([5], 304 + GONE_FOR)
    assert inventory.items == [5]


def test_viego_keeps_his_own_items():
    viego = Inventory(patient=True)
    viego.update([1], 0, first=True)
    for second in range(100, 100 + BORROWED_FOR - 1, 2):
        viego.update([8, 9], second)
    viego.update([1], 100 + BORROWED_FOR)
    assert viego.items == [1]
    for second in range(200, 202 + BORROWED_FOR, 2):
        viego.update([1, 2], second)
    assert viego.items == [1, 2]


def test_boots_in_the_quest_slot_are_still_there():
    carry = Inventory(patient=False, keeps=frozenset({SORCERERS, STEELCAPS}))
    carry.update([SORCERERS], 0)
    carry.update([1001], 500)
    carry.update([1001], 600)
    assert carry.items == [SORCERERS, 1001]
    carry.update([1001, STEELCAPS], 700)
    carry.update([1001, STEELCAPS], 700 + GONE_FOR)
    assert carry.items == [1001, STEELCAPS]


def test_roles_are_worked_out_when_the_game_does_not_say():
    def player(champion: str, role=None, smite=False) -> Player:
        return Player(champion, champion, "ORDER", role, smite, 1, 0, 0, 0, 0, ())
    habits = {"Garen": np.array([50, 0, 5, 0, 0]), "Ahri": np.array([1, 0, 80, 0, 2]), "Jinx": np.array([0, 0, 0, 90, 0]),
              "Pantheon": np.array([20, 9, 20, 0, 30])}
    team = [player("Jinx"), player("Pantheon", smite=True), player("Ahri"), player("Garen"), player("Brand New")]
    assert guess_roles(team, habits) == ["BOTTOM", "JUNGLE", "MIDDLE", "TOP", "UTILITY"]
    assert guess_roles([player("Jinx", "MIDDLE"), player("Ahri", "BOTTOM")], habits) == ["MIDDLE", "BOTTOM"]
    assert guess_roles([player("Pantheon")], habits) == ["UTILITY"]


def test_when_to_ask_again():
    state = State("A", "TOP", "B", ("C", "D"), (), (1,), 10, 0, (5, 5))
    assert what_changed(None, state) == "new game" and what_changed(state, replace(state, gold=900, minute=12, lead=700)) == ""
    assert what_changed(state, replace(state, others=("D", "C"))) == ""
    assert "you finished 2" == what_changed(state, replace(state, owned=(1, 2)))
    assert "enemy finished 5" in what_changed(state, replace(state, enemy_items=(5, 5, 5)))
    assert "ahead" in what_changed(state, replace(state, lead=2000)) and what_changed(state, replace(state, minute=15))
    assert what_changed(state, replace(state, laner="C", others=("B", "D")))
    ahead = replace(state, ahead=(("B", 0.0), ("C", 0.1)))
    assert what_changed(ahead, replace(ahead, ahead=(("B", 0.1), ("C", 0.0)))) == ""        # not a real swing
    assert what_changed(ahead, replace(ahead, ahead=(("B", 0.3), ("C", 0.1)))) == "B got stronger"
    assert what_changed(ahead, replace(ahead, ahead=(("B", 0.0), ("C", -0.2)))) == "C fell behind"


# --- what goes on screen ---


def _pick(item: int, lift: float = 0.01) -> ItemRecommendation:
    return ItemRecommendation(f"Thing {item}", lift, item, 3000, 50, 100)


def test_an_item_that_is_under_way_stays_first(project):
    catalog = load_item_catalog()
    path = Path(None, None, 1, 1, [BuildStep(1, 10, [_pick(1001), _pick(1002), _pick(1003)]), BuildStep(2, 15, [_pick(1002), _pick(1004)])], [])
    assert settle(path, (), catalog, None) == path                       # nothing paid, nothing shown before: follow the model
    catalog.items[1002]["from"] = [str(PICKAXE)]                        # 875 of 2300
    settled = settle(path, (PICKAXE,), catalog, 1001)
    assert [o.item_id for o in settled.steps[0].options] == [1002, 1001, 1003]
    assert [o.item_id for o in settled.steps[1].options] == [1001, 1004]      # and what it displaced comes after it
    catalog.items[1003]["from"] = [str(PICKAXE)]                        # the part fits both: stay with what was shown
    assert settle(path, (PICKAXE,), catalog, 1003).steps[0].options[0].item_id == 1003


def test_the_suggestion_holds_until_something_is_finished(project):
    path = Path(None, None, 1.0, 1.0, [BuildStep(1, 10, [_pick(5), _pick(4)]), BuildStep(2, 20, [_pick(3)])], [])
    catalog = load_item_catalog()
    assert settle(path, (), catalog, before=4).steps[0].options[0].item_id == 4         # still an option: stays
    assert settle(path, (), catalog, before=9).steps[0].options[0].item_id == 5         # no longer one
    assert settle(path, (), catalog, before=None).steps[0].options[0].item_id == 5      # a new question


def test_a_disguised_neeko_is_still_the_same_game(app):
    from leagueml.live.tracker import Tracker

    def look(answer: dict, who: int, champion: str) -> dict:
        answer = json.loads(json.dumps(answer))
        answer["allPlayers"][who] |= {"championName": champion, "rawChampionName": f"game_character_displayname_{champion}"}
        return answer

    plain = look(_answer(), 2, "Neeko")
    habits = {champion: np.ones(5) for champion in ("MonkeyKing", "Kaisa", "Neeko", "Jinx")}
    tracker = Tracker(app[1], habits)
    tracker.update(read(plain))
    for disguise in ("Basic", "Kaisa", "MonkeyKing"):       # a minion, an ally, anyone
        answer = look(plain, 2, disguise)
        answer["allPlayers"].reverse()
        answer["gameData"]["gameTime"] += 1
        game = read(answer)
        assert not tracker.is_new(game)
        state = tracker.update(game)
        assert state.champion == "Kaisa" and state.laner == "Neeko" and state.allies == ("MonkeyKing",)
    late = Tracker(app[1], habits)                          # the app starts while she is disguised
    assert late.update(read(look(plain, 2, "Basic"))).laner == "Basic" and late.update(read(plain)).laner == "Neeko"
    other = _answer(gameData={"gameMode": "CLASSIC", "gameTime": 3.0, "mapNumber": 11})
    assert tracker.is_new(read(other))                      # the clock went back


def test_pieces_of_one_game_are_reported_as_one(app, monkeypatch):
    def diary(at: int, clock: str, champion: str = "C01", **end) -> None:
        name = f"2026-12-29_{clock.replace(':', '')}_{champion}"
        lines = [{"at": at, "kind": "start", "started": f"2026-12-29T{clock}", "source": "live", "champion": champion, "role": "TOP",
                  "laner": None, "others": [], "allies": [], "model": {}},
                 {"at": at + 60, "kind": "end", "won": None, "note": "", "minute": 1, "owned": [], **end}]
        (evidence.folder() / f"{name}.jsonl").write_text("\n".join(map(json.dumps, lines)), encoding="utf-8")
    diary(0, "20:00:00")
    diary(70, "20:01:10")
    diary(200, "20:03:22", won=True, note="good")
    diary(0, "20:40:00")                    # the next game
    diary(300, "20:45:00", champion="C02")  # someone else's
    found = [(len(paths), evidence.summarise(lines)) for paths, lines in evidence.games()]
    assert [n for n, _ in found] == [3, 1, 1] and found[0][1]["won"] is True and found[0][1]["note"] == "good"
    assert evidence.report(str, str)[0].startswith("3 games")


def test_a_whole_game(app, monkeypatch):
    """From the first second to the result, with everything that is written down on the way."""
    recommender, catalog, match = app
    session = _session(app)
    seen = []
    for second in range(0, match.length + 10, 4):
        session.hear(match.answer(second))
        if session.view and session.view.options:
            assert len(session.view.options) >= 2 or len(session.state.owned) >= 5      # always a choice
            assert len({o.pick.item_id for o in session.view.options}) == len(session.view.options)
            assert not {o.pick.item_id for o in session.view.options} & set(session.state.owned)
        if second == 600:
            assert session.state.minute == 10 and session.state.champion == match.people[0]["championName"]
            assert session.state.laner == match.people[5]["championName"] and len(session.state.allies) == 4
            assert session.mark_wrong() and session.view.note == "Marked as wrong"
            ways = session.view.ways
            session.next_way()
            assert ways == 0 or session.view.way_number == 1 + 1 % ways
        if session.playing:
            seen.append(session.state)
    assert not session.playing and len(seen) > 100          # the end was noticed, and what followed it ignored
    [(path, lines)] = evidence.diaries()
    kinds = [line["kind"] for line in lines]
    assert kinds[0] == "start" and kinds[-1] == "end" and lines[-1]["won"] is bool(match.people[0]["win"])
    built = [line["item"] for line in lines if line["kind"] == "built"]
    assert len(built) >= 5 and tuple(built[:3]) == seen[-1].owned[:3]
    game = evidence.summarise(lines)
    assert game["minutes"] == match.length // 60 and len(game["wrong"]) == 1 and game["model"]["id"] == recommender.fingerprint
    assert "Player" not in path.read_text(encoding="utf-8")

    report = "\n".join(evidence.report(recommender.item_name, recommender.display_name))
    assert "1 game" in report and "Marked as wrong" in report and "Too few games" in report
    # The recorded game can be asked again, and played back.
    [again] = evidence.ask_again(recommender, catalog)
    assert again["now"] == again["then"] or len(again["now"]) == len(again["then"])
    recording = RecordedMatch(path.with_suffix(".game.gz"))
    assert read(recording.answer(1200)).minute == 20 or abs(read(recording.answer(1200)).time - 1200) <= 12


def test_practice_is_not_evidence(app):
    session, match = _session(app), app[2]
    alone = match.answer(1500)
    alone["allPlayers"] = [{**alone["allPlayers"][0], "position": ""}]
    alone["gameData"]["gameMode"] = "PRACTICETOOL"
    session.hear(alone)
    assert session.state.laner is None and session.state.owned and len(session.view.options) >= 2
    alone["allPlayers"][0]["items"], alone["gameData"]["gameTime"] = [], 20      # restarted
    session.hear(alone)
    assert session.state.owned == () and session.diary.source == "practice"
    session.finish()
    [line] = evidence.report(str, str)
    assert "2 in the Practice Tool" in line


def test_a_crash_costs_little(app):
    session, match = _session(app), app[2]
    for second in range(0, 900, 5):
        session.hear(match.answer(second))
    [path] = evidence.folder().glob("*.game.gz")        # no finish(), as after a power cut
    with gzip.open(path, "rt", encoding="utf-8") as f:
        assert len(f.readlines()) >= 30
    [(_, lines)] = evidence.diaries()
    assert evidence.summarise(lines)["won"] is None


def test_the_next_game_starts_over(app):
    recommender, catalog, match = app
    session = _session(app)
    session.hear(match.answer(900))
    first = session.diary
    session.wanted = ("x", "y")
    other = StoredMatch.__new__(StoredMatch)
    other.__dict__.update(match.__dict__)
    other.me = 7
    other.people = match.people[::-1]
    session.hear(other.answer(30))
    assert session.diary is not first and session.wanted is None and session.state.minute == 0
    lines = dict(evidence.diaries())[first.path]
    assert lines[-1]["kind"] == "end" and lines[-1]["won"] is None and lines[0]["champion"] == match.people[0]["championName"]


def test_the_player_knows_better(app):
    session, match = _session(app, record=False), app[2]
    session.hear(match.answer(600))
    laner, others, lead = session.state.laner, session.state.others, session.state.lead
    session.typed = {"laner": others[0], "lead": 5000}
    session.hear(match.answer(601))
    assert session.state.laner == others[0] and laner in session.state.others and session.state.lead == 5000
    session.typed = {"laner": None, "lead": None}
    session.hear(match.answer(602))
    assert session.state.laner == laner and abs(session.state.lead - lead) < 1000


def test_what_it_cannot_help_with_is_said(app):
    match = app[2]
    aram, watching, stranger = match.answer(600), match.answer(600), match.answer(600)
    aram["gameData"]["mapNumber"] = 12
    watching["activePlayer"] = {"error": "Spectator mode doesn't currently support this feature"}
    stranger["allPlayers"][0].update(championName="Nobody", rawChampionName="game_character_displayname_Nobody")
    for answer, words in ((aram, "Summoner's Rift"), (watching, "choose your champion"), (stranger, "Nobody")):
        session = _session(app, record=False)
        session.hear(answer)
        assert words in session.problem and session.view is None
        assert draw_overlay(session.view, Icons(), message=session.problem).height > 30
    session = _session(app, record=False)
    session.follow = match.people[3]["championName"]
    session.hear(watching)
    assert session.state.champion == session.follow and session.view.options
    # Neither is a champion on both teams, as in Swiftplay and the practice tool: a friend's, or yours in your own lane.
    for mine in (0, 1):
        shared = match.answer(600)
        champion = {key: shared["allPlayers"][mine][key] for key in ("championName", "rawChampionName")}
        shared["gameData"]["gameMode"] = "SWIFTPLAY"
        shared["allPlayers"][5 + mine].update(champion)
        session = _session(app, record=False)
        session.hear(shared)
        assert session.view.options and not session.problem and champion["championName"] in (session.state.laner, *session.state.others)
    # An enemy the model does not know is no reason to give up.
    foe = match.answer(600)
    foe["allPlayers"][5].update(championName="Nobody", rawChampionName="game_character_displayname_Nobody")
    session = _session(app, record=False)
    session.hear(foe)
    assert session.view.options and not session.problem


def test_the_overlay_is_drawn(app, monkeypatch):
    monkeypatch.setattr(Icons, "want", lambda self, items: None)      # no network
    recommender, catalog, match = app
    session, icons = _session(app, record=False), Icons()
    session.hear(match.answer(700))
    small, large = (draw_overlay(session.view, icons, names=catalog.name, scale=scale, keys={"way": "F9"}) for scale in (1, 2))
    assert small.mode == "RGBA" and large.width == 2 * small.width and abs(large.height - 2 * small.height) <= 4
    assert small.getpixel((2, 2))[3] == round(255 * 0.9) and small.height < 400
    session.hear(match.answer(match.length - 60))
    assert draw_overlay(session.view, icons).height > 40
    view = make_view(session.advice, session.state, catalog)
    assert view.full == (not view.options)


def test_the_window_is_drawn_at_any_width(app, monkeypatch):
    monkeypatch.setattr(Icons, "want", lambda self, items: None)
    recommender, catalog, match = app
    session, icons = _session(app, record=False), Icons()
    session.hear(match.answer(700))
    plan, owned = session.advice.plan, [(item, catalog.name(item)) for item in session.state.owned]
    for width in (300, 430, 760, 1500):
        for scale in (1, 1.5):
            whole = round(width * scale)
            for path in plan.paths:
                assert board.way_row(path, width, scale, icons, chosen=True).width == whole
                assert board.timeline(path, owned, 11, width, scale, icons).width == whole
                assert board.table(plan, path, "From these games.", width, scale, icons, [("Ahri", "Less of it")]).width == whole
            assert board.banner(width, scale, "Aurelion Sol", "Middle against Nunu & Willump", None, "Minute 3").size == (whole, round(board.BANNER * scale))
            assert board.about_the_pick(plan, width, scale, icons).width == board.now(session.view, width, scale, icons).width == whole
    everything = board.table(plan, plan.paths[0], "", 500, 1, icons).height
    assert board.table(plan, plan.paths[0], "", 300, 1, icons).height >= everything > 100
    assert (board.amount(0.04), board.amount(-0.04), board.amount(0.31), board.amount(-0.31)) == ("even", "even", "+0.3", board.MINUS + "0.3")
    # Close together, squeezed, and pushed back from the edge.
    assert board._spread([0, 5, 90], 20, 0, 100) == [0, 20, 90] and board._spread([0, 95, 99], 20, 0, 100) == [0, 80, 100]
    assert board._spread([1, 2, 3], 80, 0, 100) == [0, 50, 100]


def test_no_text_is_cut_short_or_on_top_of_other_text(monkeypatch):
    from leagueml.live import draw
    from leagueml.recommend import Pick, Plan, Swap

    monkeypatch.setattr(Icons, "want", lambda self, items: None)
    written, real = [], draw.Sheet.text

    def text(self, x, y, words, size, colour=draw.INK, weight="Regular", anchor="ls", room=None):
        fits = self.fit(words, size, room if room is not None else x - draw.PAD if anchor[0] == "r" else self.width - draw.PAD - x, weight)
        left, top, right, bottom = draw.font(self.px(size), weight).getbbox(words, anchor=anchor)
        assert fits == words, f"{words!r} is cut short at width {self.width}"
        assert self.px(x) + left >= -1 and self.px(x) + right <= self.image.width + 1, f"{words!r} leaves the picture at width {self.width}"
        written.append((self.px(x) + left, self.px(y) + top, self.px(x) + right, self.px(y) + bottom, words))
        return real(self, x, y, words, size, colour, weight, anchor, room)

    def nothing_overlaps() -> None:
        for n, (left, top, right, bottom, words) in enumerate(written):
            for l2, t2, r2, b2, others in written[n + 1:]:
                assert min(right, r2) - max(left, l2) <= 1 or min(bottom, b2) - max(top, t2) <= 1, (words, others)
        written.clear()

    monkeypatch.setattr(draw.Sheet, "text", text)

    def item(name: str, why: str = "") -> ItemRecommendation:
        return ItemRecommendation(name, -0.013, 1, 3300, 1234, 12345, 1.9, why)

    names = ["Lord Dominik's Regards", "Boots of Swiftness", "Archangel's Staff", "Rylai's Crystal Scepter", "Liandry's Torment",
             "Bloodletter's Curse"]
    long = "your opponent's low physical damage"
    steps = [BuildStep(n + 1, minute, [item(name, long), item("Jak'Sho, The Protean", long), item("Blade of The Ruined King")])
             for n, (name, minute) in enumerate(zip(names, (10, 14, 20, 26, 31, 35)))]
    swaps = [Swap(38, "Guinsoo's Rageblade", 2, item("Mercurial Scimitar"))]
    paths = [Path(names[0], "ability haste", 0.79, 0.6, steps, swaps, True), Path(names[3], "lethality", 0.18, 0.2, steps[1:], swaps)]
    icons = Icons()
    for based_on in ("champion and role", "champion", "role"):
        plan = Plan(paths, 6, based_on, Pick(item(names[0], long), item(names[3]), 0.001))
        for width in (386, 414, 479, 480, 764, 1200):       # the first is what the smallest window leaves
            for scale in (1, 1.25):
                for draw_it in (lambda: board.table(plan, paths[0], "From 12,345 games.", width, scale, icons, [("Ahri", "Less of it")]),
                                lambda: board.timeline(paths[0], [], None, width, scale, icons),
                                lambda: board.timeline(paths[1], [(1, names[0])], 12, width, scale, icons),
                                lambda: board.way_row(paths[0], width, scale, icons, chosen=True),
                                lambda: board.about_the_pick(plan, width, scale, icons)):
                    draw_it()
                    assert written
                    nothing_overlaps()


def test_the_window_takes_its_colour_from_the_art():
    from PIL import Image

    red, blue = (board.tint(Image.new("RGB", (100, 60), colour)) for colour in ("#aa1010", "#1020aa"))
    assert int(red[1:3], 16) > int(red[5:7], 16) + 50 and int(blue[5:7], 16) > int(blue[1:3], 16) + 50
    assert board.tint(None) == board.OWN and min(int(red[n:n + 2], 16) for n in (1, 3, 5)) > 90      # light enough to see


def test_pictures_are_found_by_how_match_data_spells_names(project, monkeypatch):
    (config.STATIC_DIR / f"champions_{config.DDRAGON_VERSION}.json").write_text(
        json.dumps({"data": {"Fiddlesticks": {"name": "Fiddlesticks"}}}), encoding="utf-8")
    icons = Icons()
    file, address = icons._where("FiddleSticks")
    assert file.name == "Fiddlesticks.png" and address.endswith("champion/Fiddlesticks.png")
    assert icons._where("art/FiddleSticks")[0].name == "Fiddlesticks.jpg" and icons._where(3157)[0].name == "3157.png"
    assert icons._where("../../secrets") is None and icons.get("../../secrets", 20) is None and icons.wanted.empty()


# --- around it ---


def test_the_replay_server_answers_like_the_game(app):
    server = ReplayServer(app[2], speed=1, start=600)
    try:
        client = LiveClient(server.address)
        game = read(client.answer())
        assert 600 <= game.time < 605 and game.me == 0 and len(game.players) == 10
        assert game.players[1].smite and game.players[0].kills == 1 and game.turrets["ORDER"] == 1
        assert requests.get(server.address + "/anything", timeout=5).status_code == 404
    finally:
        server.close()
    assert client.answer() is None


def test_settings_survive_nonsense(project):
    assert Settings.load() == Settings()
    Settings(size=1.3, screen="other", places={"game": (0.5, 0.1), "other": (0, 0)},
             keys={"toggle": "F6", "way": "F9", "wrong": "F10", "move": "F7"}).save()
    saved = Settings.load()
    assert saved.size == 1.3 and saved.keys["toggle"] == "F6" and saved.places["game"] == (0.5, 0.1) and saved.screen == "other"
    file = evidence.folder() / "settings.json"
    for nonsense in ("{", "[]", '{"screen": "moon", "places": {"game": "left", "other": [1, "x"]}}', '{"size": 99, "places": 3, "keys": {"way": "Banana"}, "opacity": -3}'):
        file.write_text(nonsense, encoding="utf-8")
        loaded = Settings.load()
        assert 0.6 <= loaded.size <= 2 and loaded.keys == Settings().keys and loaded.opacity >= 0.3
        assert loaded.places == Settings().places and loaded.screen == "auto"


windows = pytest.mark.skipif(sys.platform != "win32", reason="an overlay is a Windows thing")


@windows
def test_the_overlay_stays_away_without_a_game():
    from PIL import Image

    from leagueml.live.overlay import Overlay, premultiplied

    overlay = Overlay(keys={"way": "F9"}, pressed=print, places=dict(PLACES), moved=print)
    overlay.start()
    assert overlay.ready.wait(10) and overlay.window
    overlay.show(Image.new("RGBA", (40, 20), "red"))
    time.sleep(0.6)
    assert not overlay.visible and not overlay.listening      # and it leaves the player's keys alone
    overlay.close()
    overlay.join(5)
    assert not overlay.is_alive() and not overlay.covered
    assert premultiplied(Image.new("RGBA", (1, 1), (200, 100, 50, 128))) == bytes([25, 50, 100, 128])


GAME, BESIDE = (0, 0, 2560, 1440), (2560, 0, 1920, 1080)


def _overlay(monkeypatch, screens, places=None, screen="auto"):
    """An overlay on made-up screens, and a switch for whether the game is in Fullscreen."""
    from types import SimpleNamespace

    from leagueml.live import overlay as module

    fullscreen = {"on": False}

    def ask_windows(state) -> None:
        state._obj.value = 3 if fullscreen["on"] else 5

    monkeypatch.setattr(module.ctypes, "WinDLL", lambda *_, **__: SimpleNamespace(SHQueryUserNotificationState=ask_windows))
    overlay = module.Overlay(keys={}, pressed=print, places=places or dict(PLACES), moved=lambda: None, screen=screen)
    overlay.game, overlay._screens = GAME, lambda: screens
    return overlay, fullscreen


@windows
def test_fullscreen_sends_the_overlay_to_the_other_screen(monkeypatch):
    from leagueml.live.overlay import ELSEWHERE_SCALE

    overlay, fullscreen = _overlay(monkeypatch, [GAME, BESIDE])
    assert overlay._choose_area(True) and overlay.area == GAME and not overlay.elsewhere
    fullscreen["on"] = True
    assert overlay._choose_area(True) and overlay.area == BESIDE and overlay.elsewhere and overlay.scale == ELSEWHERE_SCALE
    assert not overlay._choose_area(True)               # nothing new, nothing to redraw
    overlay._screens = lambda: [GAME]                   # only one screen: stay, and let the window explain
    assert overlay._choose_area(True) and overlay.area == GAME and overlay.covered and not overlay.elsewhere
    overlay._screens, overlay.screen = lambda: [GAME, BESIDE], "game"
    assert not overlay._choose_area(True) and overlay.area == GAME
    fullscreen["on"], overlay.screen = False, "other"
    assert overlay._choose_area(True) and overlay.area == BESIDE


@windows
def test_the_overlay_can_be_put_anywhere(monkeypatch):
    from PIL import Image

    left_of = (-1920, 0, 1920, 1080)
    overlay, _ = _overlay(monkeypatch, [GAME, BESIDE, left_of])
    overlay._choose_area(True)
    panel = Image.new("RGBA", (300, 200))
    for spot in ((0, 0), (2260, 1240), (1111, 333), (2600, 500), (4180, 880), (-1500, 700)):
        overlay._put(*spot, *panel.size)
        assert overlay._corner(panel) == pytest.approx(spot, abs=1)
        assert overlay.elsewhere == (not 0 <= spot[0] < 2560)
        assert overlay.screen == ("other" if overlay.elsewhere else "auto" if spot[0] in (0, 2260, 1111) else "game")
    overlay._put(2500, 1400, *panel.size)               # half off the screen: all of it comes back on
    assert overlay._corner(panel) == (2260, 1240) or overlay._corner(panel) == (2560, 880)
    # In a small window the panel may also go next to the game.
    overlay, _ = _overlay(monkeypatch, [GAME])
    overlay.game = overlay.area = (900, 300, 800, 600)
    overlay._put(100, 1000, *panel.size)
    assert overlay._corner(panel) == pytest.approx((100, 1000), abs=1) and overlay.screen == "auto"


@windows
def test_the_arrow_keys_move_it_and_cross_to_the_next_screen(monkeypatch):
    from PIL import Image

    overlay, _ = _overlay(monkeypatch, [GAME, BESIDE])
    overlay._choose_area(True)
    overlay.image = panel = Image.new("RGBA", (300, 200))
    overlay._panel = lambda: (*overlay._corner(panel), *panel.size)
    overlay._paint = lambda image: None
    overlay._put(2200, 400, *panel.size)
    seen = []
    for _ in range(12):
        overlay._nudge(1, 0)
        seen.append(overlay._panel()[0])
    assert 2260 in seen and seen[seen.index(2260) + 1] == 2560       # first to the edge, then across
    assert overlay.elsewhere and overlay.screen == "other"
    overlay._nudge(0, 1)
    assert overlay._panel()[1] > 400
    for _ in range(40):
        overlay._nudge(-1, 0)
    assert not overlay.elsewhere and overlay.screen == "game"
    for _ in range(200):
        overlay._nudge(0, -1)
    assert overlay._panel()[1] == 0                                  # nothing up there


@windows
def test_a_key_press_counts_once(monkeypatch):
    from types import SimpleNamespace

    from leagueml.live.overlay import FUNCTION_KEYS

    overlay, _ = _overlay(monkeypatch, [GAME])
    pressed, held = [], {FUNCTION_KEYS["F8"]: -32768}       # as Windows says "down" in a signed number
    overlay.keys, overlay.pressed = {"way": "F6", "toggle": "F8"}, pressed.append
    overlay.user = SimpleNamespace(GetAsyncKeyState=lambda key: held.get(key, 0), SetTimer=lambda *_: 1, KillTimer=lambda *_: 1)
    overlay._listen(True)
    overlay._look_at_keys()
    assert pressed == []                                    # it was held before the game came to the front
    held.clear()
    overlay._look_at_keys()
    for state in (-32767, -32768, -32767, 0, 0):            # held for a while, with the keyboard repeating it
        held[FUNCTION_KEYS["F6"]] = state
        overlay._look_at_keys()
    assert pressed == ["way"]
    held[FUNCTION_KEYS["F8"]] = 1                           # tapped so briefly that it is already up again
    overlay._look_at_keys()
    held.clear()
    overlay._look_at_keys()
    assert pressed == ["way", "toggle"]


@windows
def test_moving_works_without_a_game():
    from PIL import Image

    from leagueml.live.overlay import Overlay

    saved, places = [], {"game": (0.1, 0.1), "other": (0.1, 0.1)}
    overlay = Overlay(keys={"move": "F7"}, pressed=print, places=places, moved=lambda: saved.append(dict(places)), screen="game")
    overlay.start()
    assert overlay.ready.wait(10) and overlay.window
    held = set()        # a real window, but not the real keyboard
    overlay.user.GetAsyncKeyState = lambda key: -32768 if key in held else 0

    def until(done) -> None:
        end = time.time() + 5
        while not done():
            assert time.time() < end
            time.sleep(0.02)

    overlay.show(Image.new("RGBA", (60, 40), (0, 0, 0, 0)))     # nothing to see
    assert not overlay.listening
    overlay.toggle_moving()
    until(lambda: overlay.visible and overlay.listening)
    left = overlay._panel()[0]
    held.add(0x27)
    until(lambda: overlay._panel()[0] > left + 20)
    held.clear()
    overlay.toggle_moving()
    until(lambda: not overlay.visible and not overlay.listening)
    assert saved[-1]["game"][0] > 0.1
    overlay.close()
    overlay.join(5)


@windows
def test_the_window_plans_a_build(app, monkeypatch):
    from leagueml.live.app import App
    from leagueml.live.engine import Engine

    monkeypatch.setattr(Icons, "want", lambda self, items: None)
    engine = Engine(config.SYNTHETIC_CHECKPOINT, Settings(), client=LiveClient("http://127.0.0.1:9"), record=False)
    window = App(engine)
    window.root.withdraw()
    engine.start()

    def until(done) -> None:
        end = time.time() + 30
        while not done():
            assert time.time() < end, (window.title, window.line, window.notice_text, window.looks)
            window.root.update()
            time.sleep(0.02)

    until(lambda: window.champion_ids)
    assert window.title == "Plan a build" and not window.plan.winfo_manager()
    window.champion.put("C07")
    window.role.set("MIDDLE")
    window.laner.put("C03")
    window._open_midgame()
    window.owned._add("Item 1002")
    window.changed()
    until(lambda: engine.news.advice and engine.news.state.owned == (1002,) and window.looks.get("plan"))
    assert engine.news.state.laner == "C03" and not engine.news.playing and window.plan.winfo_manager()
    assert (window.title, window.line) == ("C07", "Mid against C03. Waiting for a game")
    # A game in exclusive Fullscreen hides the overlay, so the window has to say so.
    engine.overlay.covered = True
    engine.client.answer = lambda: app[2].answer(600)
    until(lambda: "Borderless" in window.notice["text"])
    until(lambda: "Minute 10" in window.line)
    assert str(window.champion["state"]) == "disabled" and not window.midgame.winfo_manager() and window.shelves[0].winfo_exists()
    engine.settings.screen = "other"        # as when it was dragged there
    until(lambda: window.screen is None or window.screen.get() == "other")
    # When it is over, the champion stays, and so does a build for the next game.
    mine = window.champion.last
    monkeypatch.setattr("leagueml.live.engine.GONE_AFTER", 0.1)
    engine.client.answer = lambda: None
    until(lambda: not engine.news.playing and engine.news.advice and window.looks.get("plan") and "Waiting" in window.line)
    assert window.champion.last == mine and engine.news.state.owned == () and engine.news.state.minute is None
    assert not window.now.winfo_manager() and str(window.champion["state"]) == "normal"
    window.close()
    assert not engine.is_alive()


@windows
def test_the_page_scrolls_only_when_it_has_to():
    import tkinter as tk
    from types import SimpleNamespace

    from leagueml.live.app import Scroller

    root = tk.Tk()
    root.attributes("-alpha", 0.0)
    root.geometry("300x200+0+0")
    scroller = Scroller(root)
    scroller.pack(fill="both", expand=True)
    content = tk.Frame(scroller.inside, height=100, width=50)
    content.pack()
    wheel = SimpleNamespace(delta=-120, widget=scroller)
    for height, needed in ((100, False), (900, True), (100, False)):
        content.configure(height=height)
        root.update()
        scroller.wheel(wheel)
        root.update()
        assert (scroller.needed, bool(scroller.bar.winfo_ismapped()), scroller.paper.canvasy(0)) == (needed, needed, 90 * needed)
    root.destroy()


@windows
def test_the_app_is_an_app_to_windows(monkeypatch, tmp_path):
    from leagueml.live import taskbar

    assert taskbar.draw_icon(32).size == (32, 32)
    monkeypatch.setattr(taskbar, "ICON", tmp_path / "app.ico")
    monkeypatch.setattr(taskbar, "PROGRAM", tmp_path / "League-ML.exe")
    assert taskbar.make_app().read_bytes()[:2] == b"MZ" and (tmp_path / "app.ico").stat().st_size > 1000


def test_the_window_comes_back_where_it_was(project):
    for saved, loaded in (("1120x820+-900+40", "1120x820+-900+40"), ("maximised", ""), ("1x1+0+0; exit", "")):
        Settings(window=saved).save()
        assert Settings.load().window == loaded
