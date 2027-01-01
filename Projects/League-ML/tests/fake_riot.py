"""A stand-in for Riot's API: answers the same URLs with the same JSON shapes.

Built on the synthetic generator, so the matches that come out the far end of
the pipeline have a known answer. `FakeRiot.get` replaces `requests.get`.

The shapes follow Riot's Match-V5 and League-V4 documentation. They are not a
recording of real traffic, so these tests prove the code against the
documentation and not against Riot.
"""

from __future__ import annotations

import json
import zlib
from urllib.parse import urlparse

import numpy as np

from leagueml.synthetic import ROLES, SyntheticSpec, generate_matches

PATCH_START_MS = 1_800_000_000_000
PATCH_END_MS = PATCH_START_MS + 14 * 86_400_000
TARGET, OLDER, NEWER = "16.24", "16.23", "17.1"

LONG_SWORD, PICKAXE, POTION, TRINKET, CONTROL_WARD = 1036, 1037, 2003, 3340, 2055
SORCERERS, STEELCAPS, SPELLSLINGERS = 3020, 3047, 3175     # the last one is the upgrade of the first
BOOTS_MINUTE = 12


class Response:
    def __init__(self, status: int, body=None, headers: dict | None = None) -> None:
        self.status_code, self._body, self.headers = status, body, headers or {}
        self.text = json.dumps(body)

    def json(self):
        return self._body


def make_timeline(match_id: str, minutes: int, gold: np.ndarray, events: list[dict]) -> dict:
    """`gold` is (10, minutes + 1). Frames drift a few ms late, and a closing
    frame repeats the last minute, as in real timelines."""
    stamps = [m * 60_000 + (17 * m if m else 0) for m in range(minutes + 1)] + [minutes * 60_000 + 30_000]
    frames = []
    for i, stamp in enumerate(stamps):
        minute = min(i, minutes)
        before = stamps[i - 1] if i else -1
        frames.append({
            "timestamp": stamp,
            "participantFrames": {str(p + 1): {
                "participantId": p + 1, "totalGold": int(gold[p, minute]) + (999 if i > minutes else 0),
                "currentGold": 700, "xp": 400 * minute, "level": 1 + minute // 2, "minionsKilled": 6 * minute,
                "jungleMinionsKilled": 0} for p in range(10)},
            "events": sorted((e for e in events if before < e["timestamp"] <= stamp), key=lambda e: e["timestamp"]),
        })
    return {"metadata": {"matchId": match_id}, "info": {"frameInterval": 60_000, "frames": frames}}


class FakeRiot:
    """`n_matches` ordinary matches on the target patch, plus trouble: one
    remake, one match with an empty role, one that ends at minute 24, one that is
    404, and matches from the patches either side. Everyone buys a component
    before each item, and boots; bot laners keep theirs in the quest slot. Late
    in the game some sell an item, or their boots, for another."""

    def __init__(self, n_matches: int = 40, seed: int = 0, champions: list[str] | None = None,
                 items: list[int] | None = None) -> None:
        self.matches, self.timelines, self.calls = {}, {}, []
        self.troubles: list[Response | Exception] = []     # served before anything else
        self.key_is_valid = True
        spec = SyntheticSpec(seed=seed, n_items=len(items) if items else 24)
        synthetic, self.truth = generate_matches(n_matches, spec)
        self.champions = champions or [f"Champ{c:02d}" for c in range(1, 31)]
        self.items = items
        step = (PATCH_END_MS - PATCH_START_MS) // (n_matches + 1)
        for i, m in enumerate(synthetic.itertuples(index=False)):
            self._add(f"NA1_{1000 + i}", m, PATCH_START_MS + (i + 1) * step, TARGET)
        first = next(synthetic.itertuples(index=False))
        self._add("NA1_1", first, PATCH_START_MS - 2_000_000, OLDER)
        self._add("NA1_2", first, PATCH_START_MS - 1_000_000, OLDER)
        self._add("NA1_9001", first, PATCH_END_MS + 1_000_000, NEWER)
        self._add("NA1_9002", first, PATCH_END_MS + 2_000_000, NEWER)
        self._add("NA1_500", first, PATCH_START_MS + 5000, TARGET, remake=True)
        self._add("NA1_501", first, PATCH_START_MS + 6000, TARGET, empty_role=True)
        self._add("NA1_502", first, PATCH_START_MS + 7000, TARGET, minutes=24)
        self._add("NA1_503", first, PATCH_START_MS + 8000, TARGET)
        self.gone = {"NA1_503"}

    def _item(self, synthetic_id: int) -> int:
        return self.items[synthetic_id - 1001] if self.items else int(synthetic_id)

    def _add(self, match_id: str, m, start_ms: int, patch: str, *, remake=False, empty_role=False, minutes=46) -> None:
        people, events = [], []
        champions = [*m.blue_champions, *m.red_champions]
        inventories, finished = [*m.blue_items, *m.red_items], [*m.blue_minutes, *m.red_minutes]
        swaps = [*m.blue_swaps, *m.red_swaps]
        curve = np.concatenate([[0], m.whole_gold_diff, [m.whole_gold_diff[-1]]])[:minutes + 1]
        gold = np.array([500 + 2000 * np.arange(minutes + 1) / 5 + (curve / 10 if p < 5 else -curve / 10)
                         for p in range(10)])
        for p in range(10):
            in_quest_slot = p % 5 == 3
            owned = [self._item(i) for i in inventories[p] if i][:6 if in_quest_slot else 5]
            boots = SORCERERS if (start_ms // 1000 + p) % 3 else STEELCAPS
            plan = [(60_000 * int(minute) + 10 * p + k, item) for k, (minute, item) in enumerate(zip(finished[p], owned))]
            plan.append((60_000 * BOOTS_MINUTE + 30_000 + p, boots))

            def event(kind, item, ms):
                return {"type": f"ITEM_{kind}", "participantId": p + 1, "itemId": item, "timestamp": ms}

            events += [event("PURCHASED", TRINKET, 1000 + p), event("PURCHASED", POTION, 1100 + p),
                       event("DESTROYED", POTION, 90_000 + p)]
            bag = owned if in_quest_slot else [*owned, boots]
            for sold, bought, minute in swaps[p]:
                # The sixth item did not fit next to the boots, so they are what is sold in its place.
                old, new, ms = self._item(sold), self._item(bought), 60_000 * minute + 20_000 + p
                old = old if old in bag else boots
                if old in bag:
                    events.append(event("SOLD", old, ms - 1000))
                    plan.append((ms, new))
                    bag = [item for item in bag if item != old] + [new]
            for ms, item in plan:
                events += [event("PURCHASED", LONG_SWORD, ms - 5000), event("DESTROYED", LONG_SWORD, ms),
                           event("PURCHASED", item, ms)]
            slots = {f"item{k}": item for k, item in enumerate([*bag, 0, 0, 0, 0, 0, 0][:6])}
            slots["roleBoundItem"] = boots if in_quest_slot else 0
            slots |= {"summoner1Id": 4, "summoner2Id": 11 if p % 5 == 1 else 14}
            people.append({"participantId": p + 1, "puuid": f"player{p}", "championName": self.champions[champions[p] - 1],
                           "teamPosition": "" if empty_role and p == 3 else ROLES[p % 5],
                           "teamId": 100 if p < 5 else 200, "win": bool(m.blue_win) == (p < 5),
                           "gameEndedInEarlySurrender": remake, **slots, "item6": TRINKET})
        # Number 6 dies to number 1, helped by number 2, and then loses a turret.
        events += [{"type": "CHAMPION_KILL", "timestamp": 200_000, "killerId": 1, "victimId": 6, "assistingParticipantIds": [2]},
                   {"type": "BUILDING_KILL", "timestamp": 260_000, "teamId": 200, "buildingType": "TOWER_BUILDING", "killerId": 1}]
        self.matches[match_id] = {"metadata": {"matchId": match_id}, "info": {
            "gameVersion": f"{patch}.712.4321", "gameStartTimestamp": start_ms,
            "gameDuration": 200 if remake else minutes * 60 + 30, "queueId": 420, "participants": people}}
        self.timelines[match_id] = make_timeline(match_id, minutes, gold, events)

    def _played(self, puuid: str, match_id: str) -> bool:
        """In a big dataset each player has a quarter of the ordinary matches,
        because Riot lists at most 100 per request. The odd ones are everyone's."""
        number = int(match_id.split("_")[1])
        return len(self.matches) <= 100 or not 1000 <= number < 9000 or number % 4 == zlib.crc32(puuid.encode()) % 4

    def get(self, url: str, headers=None, params=None, timeout=None) -> Response:
        path, params = urlparse(url).path, params or {}
        self.calls.append((path, params))
        if self.troubles:
            trouble = self.troubles.pop(0)
            if isinstance(trouble, Exception):
                raise trouble
            return trouble
        if not self.key_is_valid:
            return Response(403, {"status": {"message": "Forbidden"}})
        parts = path.strip("/").split("/")
        if "entries" in parts:
            page = params.get("page", 1)
            players = [{"puuid": f"{parts[-2]}-{parts[-1]}-{i}", "inactive": False} for i in range(3)]
            return Response(200, players if page == 1 else [])
        if parts[-1] == "ids":
            since, until = params.get("startTime", 0) * 1000, params.get("endTime", 10**11) * 1000
            found = [(m["info"]["gameStartTimestamp"], match_id) for match_id, m in self.matches.items()
                     if self._played(parts[-2], match_id) and since <= m["info"]["gameStartTimestamp"] <= until]
            return Response(200, [match_id for _, match_id in sorted(found, reverse=True)][:params["count"]])
        match_id = parts[-2] if parts[-1] == "timeline" else parts[-1]
        if match_id in self.gone or match_id not in self.matches:
            return Response(404, {})
        return Response(200, (self.timelines if parts[-1] == "timeline" else self.matches)[match_id])
