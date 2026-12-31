"""The limiter against a real clock, with windows short enough not to wait on."""

import time

from leagueml.ingestion.rate_limiter import RiotRateLimiter


def _send(limiter: RiotRateLimiter, n: int) -> list[float]:
    times = []
    for _ in range(n):
        limiter.wait_if_needed()
        limiter.record_request()
        times.append(time.monotonic())
    return times


def test_allows_requests_under_the_limit_without_blocking():
    times = _send(RiotRateLimiter(), 5)
    assert times[-1] - times[0] < 0.2


def test_blocks_once_short_window_limit_is_hit():
    times = _send(RiotRateLimiter(), 21)    # Riot's real limits: 20 per second
    assert 0.95 < times[20] - times[0] < 1.5


def test_no_sliding_window_ever_exceeds_either_limit():
    limits = ((4, 0.1), (10, 0.5))
    times = _send(RiotRateLimiter(limits), 24)
    for count, seconds in limits:
        assert all(times[i + count] - times[i] >= seconds for i in range(len(times) - count))


def test_adopts_riots_limits_and_usage_from_the_headers():
    limiter = RiotRateLimiter(((100, 0.3),))
    # A previous run already spent 4 of the 5 requests this key really has.
    limiter.sync({"X-App-Rate-Limit": "5:1", "X-App-Rate-Limit-Count": "4:1"})
    times = _send(limiter, 2)
    assert times[1] - times[0] > 0.9


def test_responses_without_headers_change_nothing():
    limiter = RiotRateLimiter(((2, 0.1),))
    limiter.sync({})
    times = _send(limiter, 3)
    assert times[2] - times[0] >= 0.1
