"""Waiting for Spotify: read how long it asks, wait a little longer, stop when cancelled, carry on by itself."""

from datetime import UTC, datetime, timedelta

import pytest

from djtoolkit.spotify.client import Cancelled, RateLimitError, SpotifyClient, parse_retry_after


class FakeResponse:
    def __init__(self, status, headers=None, body=None):
        self.status_code = status
        self.headers = headers or {}
        self._body = body or {}
        self.ok = status < 400
        self.text = ""

    def json(self):
        return self._body


class FakeSession:
    def __init__(self, *responses):
        self.responses = list(responses)

    def request(self, *args, **kwargs):
        return self.responses.pop(0)


def make_client(tmp_path, *responses, cancelled=lambda: False):
    slept: list[float] = []
    said: list[str] = []
    client = SpotifyClient(
        "token",
        request_interval_ms=0,
        cache_file=tmp_path / "cache.json",
        notify=said.append,
        sleep=slept.append,
        cancelled=cancelled,
    )
    client._session = FakeSession(*responses)
    return client, slept, said


def test_retry_after_is_seconds_a_date_or_missing():
    now = datetime(2026, 11, 29, 12, 0, 0, tzinfo=UTC)
    assert parse_retry_after("5") == 5
    assert parse_retry_after(" 7.0 ") == 7
    assert parse_retry_after("-4") == 0
    assert parse_retry_after(None) == 2
    assert parse_retry_after("soon") == 2
    in_90s = (now + timedelta(seconds=90)).strftime("%a, %d %b %Y %H:%M:%S GMT")
    assert parse_retry_after(in_90s, now) == 90
    assert parse_retry_after("Sun, 29 Nov 2026 11:00:00 GMT", now) == 0  # a date in the past: no wait


def test_a_429_waits_what_spotify_asks_plus_three_seconds(tmp_path):
    client, slept, said = make_client(
        tmp_path, FakeResponse(429, {"Retry-After": "5"}), FakeResponse(200, body={"id": "me"})
    )
    assert client.me() == {"id": "me"}
    assert sum(slept) == pytest.approx(8)
    assert any("5 seconds" in m and "8" in m for m in said)


def test_a_429_without_a_header_still_waits(tmp_path):
    client, slept, _ = make_client(tmp_path, FakeResponse(429), FakeResponse(200, body={"id": "me"}))
    client.me()
    assert sum(slept) == pytest.approx(5)  # the 2 second default, plus 3


def test_a_long_pause_stops_the_run_and_says_how_long(tmp_path):
    client, slept, _ = make_client(tmp_path, FakeResponse(429, {"Retry-After": "7200"}))
    with pytest.raises(RateLimitError) as err:
        client.me()
    assert err.value.retry_after_s == 7203
    assert slept == []  # it doesn't sit there for two hours


def test_cancel_works_while_waiting_for_spotify(tmp_path):
    calls = []

    def cancelled():
        calls.append(1)
        return len(calls) > 3

    client, slept, _ = make_client(tmp_path, FakeResponse(429, {"Retry-After": "60"}), cancelled=cancelled)
    with pytest.raises(Cancelled):
        client.me()
    assert sum(slept) < 5


def test_fresh_searches_go_out_one_every_five_seconds_and_cached_ones_are_free(tmp_path):
    slept: list[float] = []
    client = SpotifyClient(
        "token", request_interval_ms=0, search_interval_ms=5000, cache_file=tmp_path / "c.json", sleep=slept.append
    )
    body = {"tracks": {"items": []}}
    client._session = FakeSession(*[FakeResponse(200, body=body) for _ in range(3)])
    client.search_track("one")
    assert sum(slept) == 0  # the first goes straight away
    client.search_track("two")
    client.search_track("two")  # remembered: no wait, no request
    client.search_track("three")
    assert sum(slept) > 8  # two more fresh searches, about 5 seconds apart (real time barely moved)
