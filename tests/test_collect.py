from datetime import UTC, date, datetime, timedelta

import httpx
import pytest

import commit_cafe.collect as collect
from commit_cafe.collect import _fetch_streak, _graphql, _streak, fetch_state

NOW = datetime(2026, 6, 9, 14, 0, tzinfo=UTC)

LIMIT_ERROR = {"errors": [{"type": "RESOURCE_LIMITS_EXCEEDED", "message": "limits exceeded"}]}
FATAL_ERROR = {"errors": [{"type": "NOT_FOUND", "message": "no such user"}]}


def iso(offset: int) -> str:
    return (NOW.date() - timedelta(days=offset)).isoformat()


def day(offset: int, count: int) -> dict:
    return {"date": iso(offset), "contributionCount": count}


def test_streak_counts_consecutive_days():
    days = [day(3, 1), day(2, 2), day(1, 1), day(0, 4)]
    assert _streak(days, NOW.date()) == (4, 4)


def test_streak_zero_today_does_not_break_yesterdays_run():
    days = [day(2, 1), day(1, 1), day(0, 0)]
    assert _streak(days, NOW.date()) == (2, 0)


def test_streak_gap_resets():
    days = [day(3, 5), day(2, 0), day(1, 1), day(0, 1)]
    assert _streak(days, NOW.date()) == (2, 1)


@pytest.fixture
def graphql_responses(monkeypatch):
    """Queue GraphQL payloads for _graphql to consume, with sleeping stubbed out."""

    def queue(*payloads):
        calls = list(payloads)
        monkeypatch.setattr(collect, "_post_graphql", lambda *_: calls.pop(0))
        return calls

    monkeypatch.setattr(collect.time, "sleep", lambda _: None)
    return queue


def test_graphql_retries_transient_resource_limit(graphql_responses):
    remaining = graphql_responses(LIMIT_ERROR, {"data": {"ok": True}})
    assert _graphql("q", {}, "tok") == {"data": {"ok": True}}
    assert remaining == []  # took the retry, not the first response


def test_graphql_gives_up_after_repeated_transient_errors(graphql_responses):
    graphql_responses(*[LIMIT_ERROR] * collect.GRAPHQL_ATTEMPTS)
    with pytest.raises(RuntimeError, match="RESOURCE_LIMITS_EXCEEDED"):
        _graphql("q", {}, "tok")


def test_graphql_does_not_retry_other_errors(graphql_responses):
    graphql_responses(FATAL_ERROR)  # a second response would raise IndexError
    with pytest.raises(RuntimeError, match="NOT_FOUND"):
        _graphql("q", {}, "tok")


@pytest.fixture
def http_responses(monkeypatch):
    """Queue raw HTTP responses for the GraphQL POST, with sleeping stubbed out."""

    def queue(*responses):
        calls = [
            httpx.Response(status, json=body, request=httpx.Request("POST", "https://x"))
            for status, body in responses
        ]
        monkeypatch.setattr(collect.httpx, "post", lambda *_, **__: calls.pop(0))
        return calls

    monkeypatch.setattr(collect.time, "sleep", lambda _: None)
    return queue


@pytest.mark.parametrize("status", [502, 503, 504])
def test_graphql_retries_gateway_errors(http_responses, status):
    remaining = http_responses((status, {}), (200, {"data": {"ok": True}}))
    assert _graphql("q", {}, "tok") == {"data": {"ok": True}}
    assert remaining == []


def test_graphql_gives_up_after_repeated_gateway_errors(http_responses):
    http_responses(*[(504, {})] * collect.GRAPHQL_ATTEMPTS)
    with pytest.raises(RuntimeError, match="504"):
        _graphql("q", {}, "tok")


def test_graphql_does_not_retry_client_errors(http_responses):
    http_responses((401, {}))  # a second response would raise IndexError
    with pytest.raises(httpx.HTTPStatusError, match="401"):
        _graphql("q", {}, "tok")


@pytest.fixture
def calendar(monkeypatch):
    """Serve any requested calendar window from a {date: count} map, recording calls."""

    def serve(counts: dict[str, int]):
        windows = []

        def fake_graphql(query, variables, token):
            start = date.fromisoformat(variables["from"][:10])
            end = date.fromisoformat(variables["to"][:10])
            windows.append((start, end))
            span = (end - start).days + 1
            nodes = [
                {"occurredAt": f"{iso_date}T12:00:00Z", "commitCount": count}
                for iso_date in ((start + timedelta(days=i)).isoformat() for i in range(span))
                if (count := counts.get(iso_date, 0)) > 0
            ]
            return {
                "data": {
                    "user": {
                        "contributionsCollection": {
                            "commitContributionsByRepository": [
                                {
                                    "repository": {"isPrivate": False, "visibility": "PUBLIC"},
                                    "contributions": {"nodes": nodes},
                                }
                            ]
                        }
                    }
                }
            }

        monkeypatch.setattr(collect, "_graphql", fake_graphql)
        return windows

    return serve


def test_fetch_streak_counts_only_confirmed_public_repos(monkeypatch):
    assert "commitContributionsByRepository" in collect.CONTRIB_QUERY
    assert "visibility" in collect.CONTRIB_QUERY
    assert "isPrivate" in collect.CONTRIB_QUERY
    assert "contributionCalendar" not in collect.CONTRIB_QUERY

    def fake_graphql(query, variables, token):
        return {
            "data": {
                "user": {
                    "contributionsCollection": {
                        "commitContributionsByRepository": [
                            {
                                "repository": {"isPrivate": False, "visibility": "PUBLIC"},
                                "contributions": {
                                    "nodes": [
                                        {"occurredAt": f"{iso(0)}T10:00:00Z", "commitCount": 2},
                                        {"occurredAt": f"{iso(1)}T10:00:00Z", "commitCount": 1},
                                    ]
                                },
                            },
                            {
                                "repository": {"isPrivate": False, "visibility": "PUBLIC"},
                                "contributions": {
                                    "nodes": [
                                        {"occurredAt": f"{iso(0)}T18:00:00Z", "commitCount": 3},
                                    ]
                                },
                            },
                            {
                                "repository": {"isPrivate": True, "visibility": "PRIVATE"},
                                "contributions": {
                                    "nodes": [
                                        {"occurredAt": f"{iso(0)}T12:00:00Z", "commitCount": 50},
                                        {"occurredAt": f"{iso(2)}T12:00:00Z", "commitCount": 50},
                                    ]
                                },
                            },
                            {
                                "repository": {"isPrivate": False, "visibility": "INTERNAL"},
                                "contributions": {
                                    "nodes": [
                                        {"occurredAt": f"{iso(0)}T12:00:00Z", "commitCount": 40},
                                        {"occurredAt": f"{iso(2)}T12:00:00Z", "commitCount": 40},
                                    ]
                                },
                            },
                            {
                                "repository": {"isPrivate": True, "visibility": "PUBLIC"},
                                "contributions": {
                                    "nodes": [
                                        {"occurredAt": f"{iso(0)}T12:00:00Z", "commitCount": 30},
                                    ]
                                },
                            },
                            {
                                "repository": {"isPrivate": False},
                                "contributions": {
                                    "nodes": [
                                        {"occurredAt": f"{iso(0)}T12:00:00Z", "commitCount": 20},
                                    ]
                                },
                            },
                        ]
                    }
                }
            }
        }

    monkeypatch.setattr(collect, "_graphql", fake_graphql)
    assert _fetch_streak("u", "tok", NOW.date()) == (2, 5)


def test_fetch_streak_reads_one_window_when_the_streak_is_short(calendar):
    windows = calendar({iso(0): 3, iso(1): 2})
    assert _fetch_streak("u", "tok", NOW.date()) == (2, 3)
    assert len(windows) == 1  # a zero at the window's oldest day ends the walk


def test_fetch_streak_walks_back_past_the_window_edge(calendar):
    span = collect.CALENDAR_WINDOW_DAYS + 10
    windows = calendar({iso(offset): 1 for offset in range(span)})
    assert _fetch_streak("u", "tok", NOW.date()) == (span, 1)
    assert len(windows) == 2
    assert windows[1][1] == windows[0][0] - timedelta(days=1)  # contiguous, no skipped day


def test_fetch_streak_stops_at_the_window_budget(calendar):
    windows = calendar({iso(offset): 1 for offset in range(10_000)})
    streak, _ = _fetch_streak("u", "tok", NOW.date())
    assert len(windows) == collect.CALENDAR_WINDOWS
    assert streak == collect.CALENDAR_WINDOWS * collect.CALENDAR_WINDOW_DAYS


@pytest.fixture
def fake_api(monkeypatch):
    def fake_get(path, token, params=None):
        if path == "/users/u/repos":
            return [
                {"name": "active", "fork": False, "private": False, "stargazers_count": 10},
                {"name": "a-fork", "fork": True, "private": False, "stargazers_count": 99},
                {"name": "old", "fork": False, "private": False, "stargazers_count": 5},
            ]
        if path.startswith("/repos/u/") and path.endswith("/commits"):
            return [
                {
                    "sha": "a3f9c21deadbeef",
                    "commit": {"committer": {"date": "2026-06-09T12:00:00Z"}},
                }
            ]
        if path.startswith("/repos/u/") and path.endswith("/languages"):
            return {"Python": 800, "R": 200}
        if path == "/search/issues":
            return {
                "items": [
                    {
                        "number": 87,
                        "repository_url": "https://api.github.com/repos/u/maid",
                        "created_at": "2026-06-01T00:00:00Z",
                    }
                ]
            }
        if path == "/users/u":
            return {"created_at": "2015-03-01T00:00:00Z"}
        raise AssertionError(f"unexpected path {path}")

    def fake_graphql(query, variables, token):
        # fetch_state computes the streak against the real clock, so these
        # calendar days must be anchored to the real today, not the fixed NOW
        real_today = datetime.now(UTC).date()

        def real_node(offset: int, count: int) -> dict:
            return {
                "occurredAt": f"{(real_today - timedelta(days=offset)).isoformat()}T12:00:00Z",
                "commitCount": count,
            }

        return {
            "data": {
                "user": {
                    "contributionsCollection": {
                        "commitContributionsByRepository": [
                            {
                                "repository": {"isPrivate": False, "visibility": "PUBLIC"},
                                "contributions": {
                                    "nodes": [
                                        real_node(1, 2),
                                        real_node(0, 3),
                                    ]
                                },
                            },
                            {
                                "repository": {"isPrivate": True, "visibility": "PRIVATE"},
                                "contributions": {
                                    "nodes": [
                                        real_node(2, 9),
                                        real_node(0, 9),
                                    ]
                                },
                            },
                        ]
                    }
                }
            }
        }

    monkeypatch.setattr(collect, "_get", fake_get)
    monkeypatch.setattr(collect, "_graphql", fake_graphql)


def test_fetch_state_assembles_cafe_state(fake_api):
    state = fetch_state("u", "tok")
    assert [c.name for c in state.cats] == ["active", "old"]  # fork excluded
    assert state.cats[0].last_commit_hash == "a3f9c21"
    assert state.open_prs[0].number == 87
    assert state.open_prs[0].repo == "maid"
    assert state.total_stars == 15  # forks excluded from star count too
    assert state.est_year == 2015
    assert state.top_languages[0][0] == "Python"
    assert 0.79 < state.top_languages[0][1] < 0.81
    assert state.streak_days == 2
    assert state.commits_today == 3


def test_fetch_state_restricts_to_public_prs_and_repos_and_encodes_paths(monkeypatch):
    recorded: list[tuple[str, dict | None]] = []

    def fake_get(path, token, params=None):
        recorded.append((path, params))
        if path == "/users/user%2F..%2Fevil/repos":
            return [
                {
                    "name": "repo/with spaces?x=1#frag",
                    "fork": False,
                    "private": False,
                    "visibility": "public",
                    "stargazers_count": 7,
                },
                {
                    "name": "secret-private-flag",
                    "fork": False,
                    "private": True,
                    "visibility": "public",
                    "stargazers_count": 100,
                },
                {
                    "name": "secret-internal-visibility",
                    "fork": False,
                    "private": False,
                    "visibility": "internal",
                    "stargazers_count": 200,
                },
                {
                    "name": "secret-private-visibility",
                    "fork": False,
                    "private": False,
                    "visibility": "private",
                    "stargazers_count": 300,
                },
            ]
        if path == "/repos/user%2F..%2Fevil/repo%2Fwith%20spaces%3Fx%3D1%23frag/commits":
            return [
                {
                    "sha": "1234567deadbeef",
                    "commit": {"committer": {"date": "2026-06-09T12:00:00Z"}},
                }
            ]
        if path == "/repos/user%2F..%2Fevil/repo%2Fwith%20spaces%3Fx%3D1%23frag/languages":
            return {"Python": 100}
        if path == "/search/issues":
            return {"items": []}
        if path == "/users/user%2F..%2Fevil":
            return {"created_at": "2020-01-01T00:00:00Z"}
        raise AssertionError(f"unexpected path {path}")

    monkeypatch.setattr(collect, "_get", fake_get)
    monkeypatch.setattr(collect, "_fetch_streak", lambda *_args: (1, 1))

    state = fetch_state("user/../evil", "tok")

    assert [c.name for c in state.cats] == ["repo/with spaces?x=1#frag"]
    assert state.total_stars == 7

    search_calls = [params for path, params in recorded if path == "/search/issues"]
    assert len(search_calls) == 1
    assert search_calls[0] == {
        "q": "is:pr is:open is:public user:user/../evil",
        "per_page": 30,
    }
