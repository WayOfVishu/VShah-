"""The Riot client's handling of each status, and whole ingestion runs."""

from collections import Counter

import pytest
import requests

from leagueml import config
from leagueml.ingestion import checkpoint, fetch_matches, riot_client
from leagueml.ingestion.riot_client import AuthError, NotFoundError, RiotClient, RiotError, ServerError
from leagueml.storage.db import fetch_all, get_connection, init_db
from tests.fake_riot import PATCH_END_MS, Response

# 40 ordinary matches + the empty-role one.
ALL_STORABLE = 41


def _statuses() -> dict[str, tuple[str, str | None]]:
    with get_connection() as conn:
        return {m: (s, r) for m, s, r in fetch_all(conn, "SELECT match_id, status, reason FROM ingestion_checkpoints")}


def _stored() -> int:
    with get_connection() as conn:
        return fetch_all(conn, "SELECT COUNT(*) FROM matches")[0][0]


# --- the client ---


def test_429_waits_as_long_as_riot_says(riot):
    riot.troubles = [Response(429, {}, {"Retry-After": "7"})]
    assert RiotClient().get_match("NA1_1000")["metadata"]["matchId"] == "NA1_1000"
    assert riot.slept == [7.0]


def test_server_and_network_errors_back_off_exponentially(riot):
    riot.troubles = [Response(503, {}), requests.ConnectionError("reset"), Response(429, {})]
    RiotClient().get_match("NA1_1000")
    assert len(riot.slept) == 3
    assert all(2**i <= wait <= 1.5 * 2**i for i, wait in enumerate(riot.slept))


def test_gives_up_in_the_end(riot):
    riot.troubles = [Response(500, {})] * riot_client.MAX_ATTEMPTS
    with pytest.raises(ServerError, match="HTTP 500"):
        RiotClient().get_match("NA1_1000")


def test_errors_a_retry_cannot_fix_are_not_retried(riot):
    with pytest.raises(NotFoundError):
        RiotClient().get_match("NA1_404")
    riot.key_is_valid = False
    with pytest.raises(AuthError, match="developer.riotgames.com"):
        RiotClient().get_match("NA1_1000")
    assert riot.slept == [] and len(riot.calls) == 2


# --- checkpoints ---


def test_only_unfinished_matches_are_pending_and_order_is_kept(project):
    init_db()
    checkpoint.mark_done("b")
    checkpoint.mark_skipped("c", "remake")
    checkpoint.mark_failed("d", "broken")
    checkpoint.mark_pending("e")
    assert checkpoint.get_pending_match_ids(["f", "e", "d", "c", "b", "a"]) == ["f", "e", "a"]
    assert checkpoint.get_pending_match_ids(["f", "e", "d", "c", "b", "a"], retry_failed=True) == ["f", "e", "d", "a"]


# --- whole runs ---


def test_a_full_run_keeps_the_right_matches(riot):
    fetch_matches.run(max_matches=1000)
    statuses = _statuses()
    assert _stored() == ALL_STORABLE
    assert statuses["NA1_500"] == ("skipped", "remake")
    assert statuses["NA1_502"] == ("skipped", "under 25 minutes")
    assert statuses["NA1_503"][0] == "failed"       # 404
    assert statuses["NA1_9002"] == ("skipped", "patch 17.1")
    with get_connection() as conn:
        assert fetch_all(conn, "SELECT DISTINCT patch FROM matches") == [("16.24",)]
        assert fetch_all(conn, "SELECT COUNT(*) FROM participants")[0][0] == 10 * ALL_STORABLE


def test_the_patch_boundary_is_found_once_not_once_per_player(riot):
    fetch_matches.run(max_matches=1000)
    details = [path.split("/")[-1] for path, _ in riot.calls]
    # Of the two older matches only the newest is ever looked at.
    assert details.count("NA1_2") == 1 and details.count("NA1_1") == 0
    # And a skipped match costs its detail but never its timeline.
    assert not any(f"{skipped}/timeline" in path for path, _ in riot.calls
                   for skipped in ("NA1_500", "NA1_502", "NA1_9001"))


def test_max_matches_is_the_size_of_the_dataset(riot):
    fetch_matches.run(max_matches=12)
    assert _stored() == 12
    calls = len(riot.calls)
    fetch_matches.run(max_matches=12)
    assert _stored() == 12 and len(riot.calls) == calls
    fetch_matches.run(max_matches=20)
    assert _stored() == 20


def test_an_expired_key_stops_the_run_and_loses_nothing(riot, monkeypatch):
    real_get, asked = riot.get, []

    def expires_after_30(*args, **kwargs):
        asked.append(1)
        riot.key_is_valid = len(asked) <= 30
        return real_get(*args, **kwargs)

    monkeypatch.setattr(riot_client.requests, "get", expires_after_30)
    with pytest.raises(AuthError):
        fetch_matches.run(max_matches=1000)
    before = _stored()
    assert 0 < before < ALL_STORABLE
    assert [s for s, _ in _statuses().values()].count("pending") == 1   # the one it was in the middle of

    monkeypatch.setattr(riot_client.requests, "get", real_get)
    riot.key_is_valid = True
    fetch_matches.run(max_matches=1000)
    assert _stored() == ALL_STORABLE
    assert "pending" not in {s for s, _ in _statuses().values()}


def test_an_outage_leaves_matches_pending_and_stops(riot, monkeypatch):
    fetch_matches.run(max_matches=5)
    real_get = riot.get
    monkeypatch.setattr(riot_client.requests, "get", lambda url, **kw: (
        Response(503, {}) if "/matches/NA1" in url else real_get(url, **kw)))
    with pytest.raises(RiotError, match="in a row"):
        fetch_matches.run(max_matches=1000)
    assert "failed" not in {s for s, _ in _statuses().values()}
    assert _stored() == 5


def test_one_malformed_match_does_not_end_the_run(riot):
    del riot.matches["NA1_1005"]["info"]["participants"][4]["championName"]
    fetch_matches.run(max_matches=1000)
    assert _statuses()["NA1_1005"][0] == "failed"
    assert _stored() == ALL_STORABLE - 1


def test_fetching_a_match_again_replaces_it(riot):
    from leagueml.features.build_feature_table import materialise

    fetch_matches.run(max_matches=5)
    materialise()   # now other tables point at these participants
    with get_connection() as conn:
        match_id = fetch_all(conn, "SELECT match_id FROM matches")[0][0]
    fetch_matches.store_match(match_id, riot.matches[match_id], riot.timelines[match_id])
    assert _stored() == 5


def test_tiers_and_weights_are_read_or_refused():
    assert fetch_matches.parse_tiers("bronze:3, Iron") == {"BRONZE": 3, "IRON": 1}
    for wrong in ("WOOD", "GOLD:0", "GOLD:x", ""):
        with pytest.raises(ValueError):
            fetch_matches.parse_tiers(wrong)


def test_players_arrive_in_proportion_to_the_weights(riot):
    players = list(fetch_matches.seed_players(RiotClient(), {"BRONZE": 3, "IRON": 1}))
    assert [sum(tier == "BRONZE" for tier, _ in players[i:i + 4]) for i in (0, 4, 8, 12)] == [3] * 4
    # Bronze runs out first; then Iron goes on alone. Everyone is visited once.
    assert len(players) == len(set(players)) == 24 and {tier for tier, _ in players[-6:]} == {"IRON"}
    # Each round of divisions is finished before one gets a second turn.
    assert {puuid.split("-")[1] for tier, puuid in players[:6] if tier == "BRONZE"} == {"I", "II", "III", "IV"}


def test_a_tier_with_few_games_per_player_still_reaches_its_share(riot):
    """Bronze players here have one usable game each and Iron players five. Balance is about games."""
    found, visited = Counter({"IRON": 5}), []       # a resumed pull, ahead on Iron
    for tier, _ in fetch_matches.seed_players(RiotClient(), {"BRONZE": 1, "IRON": 1}, found):
        visited.append(tier)
        found[tier] += {"BRONZE": 1, "IRON": 5}[tier]
        if found.total() >= 20:
            break
    assert visited[:5] == ["BRONZE"] * 5 and found["BRONZE"] == found["IRON"] == 10


def test_by_default_low_ranks_get_priority_and_the_mix_is_reported(riot, capsys):
    tiers = fetch_matches.DEFAULT_TIERS
    assert {t for t, w in tiers.items() if w == 3} == {"BRONZE", "SILVER", "GOLD"}
    assert {t for t, w in tiers.items() if w == 1} == {"IRON", "PLATINUM", "EMERALD", "DIAMOND"}
    fetch_matches.run(max_matches=1000)
    with get_connection() as conn:
        found = {tier for tier, in fetch_all(conn, "SELECT DISTINCT seed_tier FROM matches")}
    assert found <= set(tiers) and "found through players in: " in capsys.readouterr().out


# --- the daily update ---


def test_only_recent_games_are_asked_for(riot, monkeypatch):
    monkeypatch.setattr(fetch_matches.time, "time", lambda: PATCH_END_MS / 1000)
    fetch_matches.run(max_matches=1000, days=3, give_up_after=5)
    with get_connection() as conn:
        starts = [ms for (ms,) in fetch_all(conn, "SELECT game_start_ts FROM matches")]
    assert 0 < len(starts) < ALL_STORABLE and min(starts) >= PATCH_END_MS - 3 * 86_400_000


def test_it_gives_up_when_nobody_has_new_games(riot, capsys):
    fetch_matches.run(max_matches=1000, give_up_after=4)
    calls = len(riot.calls)
    assert "stopping" in capsys.readouterr().out
    assert fetch_matches.run(max_matches=1000, give_up_after=4)["stored"] == 0
    assert len(riot.calls) - calls < 20


def test_a_placeholder_key_is_not_a_key(project, monkeypatch):
    monkeypatch.setattr(config, "RIOT_API_KEY", "RGAPI-your-key-here")
    with pytest.raises(RuntimeError, match="RIOT_API_KEY is not set"):
        config.require_api_key()
