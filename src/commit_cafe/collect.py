"""Fetch GitHub activity and normalize it into a CafeState."""

import time
from datetime import UTC, date, datetime, timedelta
from typing import Any
from urllib.parse import quote

import httpx
from loguru import logger

from commit_cafe.state import CafeState, PrInfo, RepoCat

API = "https://api.github.com"
ROSTER_SIZE = 5

GATEWAY_ERROR = "GATEWAY_ERROR"
GATEWAY_STATUSES = {502, 503, 504}
TRANSIENT_GRAPHQL_ERRORS = {"RESOURCE_LIMITS_EXCEEDED", GATEWAY_ERROR}
GRAPHQL_ATTEMPTS = 3
GRAPHQL_BACKOFF_SECONDS = 2.0

# Query per-repository commit contributions so we can count only repositories
# with confirmed PUBLIC visibility (avoiding private/internal contribution leaks
# when rendered locally with a PAT that has read:user). Ask for a short window
# and walk further back only while the streak is still running so we stay under
# GitHub's GraphQL resource limits and the 100-node connection cap.
CALENDAR_WINDOW_DAYS = 90
CALENDAR_WINDOWS = 5

CONTRIB_QUERY = """
query($login: String!, $from: DateTime!, $to: DateTime!) {
  user(login: $login) {
    contributionsCollection(from: $from, to: $to) {
      commitContributionsByRepository(maxRepositories: 100) {
        repository {
          isPrivate
          visibility
        }
        contributions(first: 100) {
          nodes {
            occurredAt
            commitCount
          }
        }
      }
    }
  }
}
"""


def _headers(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"}


def _get(path: str, token: str, params: dict[str, Any] | None = None) -> Any:
    response = httpx.get(f"{API}{path}", headers=_headers(token), params=params, timeout=30)
    response.raise_for_status()
    return response.json()


def _post_graphql(query: str, variables: dict[str, Any], token: str) -> dict[str, Any]:
    response = httpx.post(
        f"{API}/graphql",
        headers=_headers(token),
        json={"query": query, "variables": variables},
        timeout=30,
    )
    # A gateway error carries no usable GraphQL payload (GitHub sends a 504 when
    # a query overruns its server-side timeout); surface it as one to retry.
    if response.status_code in GATEWAY_STATUSES:
        return {"errors": [{"type": GATEWAY_ERROR, "message": f"HTTP {response.status_code}"}]}
    response.raise_for_status()
    return response.json()


def _is_transient(errors: list[dict[str, Any]] | None) -> bool:
    return bool(errors) and all(e.get("type") in TRANSIENT_GRAPHQL_ERRORS for e in errors)


def _graphql(query: str, variables: dict[str, Any], token: str) -> dict[str, Any]:
    """POST a GraphQL query, retrying GitHub's resource-limit and gateway errors.

    Args:
        query: GraphQL document.
        variables: Query variables.
        token: GitHub token.

    Returns:
        The decoded response payload.

    Raises:
        RuntimeError: The response still carries errors after the last attempt.
    """
    payload = _post_graphql(query, variables, token)
    for attempt in range(1, GRAPHQL_ATTEMPTS):
        if not _is_transient(payload.get("errors")):
            break
        logger.warning(
            "transient GraphQL error on attempt {}/{}, retrying: {}",
            attempt,
            GRAPHQL_ATTEMPTS,
            payload["errors"],
        )
        time.sleep(GRAPHQL_BACKOFF_SECONDS * attempt)
        payload = _post_graphql(query, variables, token)
    if "errors" in payload:
        raise RuntimeError(f"GraphQL errors: {payload['errors']}")
    return payload


def _streak(days: list[dict[str, Any]], today: date) -> tuple[int, int]:
    """Compute current streak and today's commit count.

    A zero today doesn't break the streak yet — there's still time to commit.

    Args:
        days: List of dicts with "date" (ISO) and "contributionCount" keys.
        today: The reference date for "today".

    Returns:
        Tuple of (streak_days, commits_today).
    """
    by_date = {d["date"]: d["contributionCount"] for d in days}
    today_count = by_date.get(today.isoformat(), 0)
    streak = 0
    cursor = today if today_count > 0 else today.fromordinal(today.toordinal() - 1)
    while by_date.get(cursor.isoformat(), 0) > 0:
        streak += 1
        cursor = cursor.fromordinal(cursor.toordinal() - 1)
    return streak, today_count


def _calendar_window(username: str, token: str, start: date, end: date) -> list[dict[str, Any]]:
    payload = _graphql(
        CONTRIB_QUERY,
        {
            "login": username,
            "from": f"{start.isoformat()}T00:00:00Z",
            "to": f"{end.isoformat()}T23:59:59Z",
        },
        token,
    )
    repos = payload["data"]["user"]["contributionsCollection"]["commitContributionsByRepository"]
    counts: dict[str, int] = {}
    for entry in repos:
        repo = entry.get("repository") or {}
        if repo.get("isPrivate", True) or repo.get("visibility") != "PUBLIC":
            continue
        for node in (entry.get("contributions") or {}).get("nodes") or []:
            day = (
                datetime.fromisoformat(node["occurredAt"].replace("Z", "+00:00"))
                .astimezone(UTC)
                .date()
                .isoformat()
            )
            counts[day] = counts.get(day, 0) + node["commitCount"]
    span = (end - start).days + 1
    return [
        {
            "date": (iso_date := (start + timedelta(days=i)).isoformat()),
            "contributionCount": counts.get(iso_date, 0),
        }
        for i in range(span)
    ]


def _fetch_streak(username: str, token: str, today: date) -> tuple[int, int]:
    """Compute the contribution streak, reading the calendar a window at a time.

    Stops as soon as a fetched window opens on a day with no contributions: that
    zero proves the streak ended inside the days already in hand.

    Args:
        username: GitHub username.
        token: GitHub personal access token or OAuth token.
        today: The reference date for "today".

    Returns:
        Tuple of (streak_days, commits_today).
    """
    days: list[dict[str, Any]] = []
    end = today
    for _ in range(CALENDAR_WINDOWS):
        start = end - timedelta(days=CALENDAR_WINDOW_DAYS - 1)
        window = _calendar_window(username, token, start, end)
        days.extend(window)
        if min(window, key=lambda day: day["date"])["contributionCount"] == 0:
            break
        end = start - timedelta(days=1)
    return _streak(days, today)


def fetch_state(username: str, token: str) -> CafeState:
    """Fetch GitHub activity for a user and return a CafeState.

    Args:
        username: GitHub username.
        token: GitHub personal access token or OAuth token.

    Returns:
        Populated CafeState ready for rendering.
    """
    now = datetime.now(UTC)
    quoted_user = quote(username, safe="")
    repos = _get(f"/users/{quoted_user}/repos", token, params={"sort": "pushed", "per_page": 100})
    public = [
        r
        for r in repos
        if not r["fork"] and not r.get("private", False) and r.get("visibility") in (None, "public")
    ]
    roster = public[:ROSTER_SIZE]

    cats: list[RepoCat] = []
    lang_totals: dict[str, int] = {}
    for repo in roster:
        quoted_repo = quote(repo["name"], safe="")
        commits = _get(f"/repos/{quoted_user}/{quoted_repo}/commits", token, params={"per_page": 1})
        if not commits:
            raise RuntimeError(f"repo {repo['name']} has no commits; cannot place it in the cafe")
        committed = datetime.fromisoformat(
            commits[0]["commit"]["committer"]["date"].replace("Z", "+00:00")
        )
        cats.append(
            RepoCat(
                name=repo["name"],
                stars=repo["stargazers_count"],
                last_commit_hash=commits[0]["sha"][:7],
                last_commit_age_hours=(now - committed).total_seconds() / 3600,
            )
        )
        for lang, size in _get(f"/repos/{quoted_user}/{quoted_repo}/languages", token).items():
            lang_totals[lang] = lang_totals.get(lang, 0) + size

    total = sum(lang_totals.values()) or 1
    top_languages = sorted(
        ((lang, size / total) for lang, size in lang_totals.items()),
        key=lambda pair: -pair[1],
    )[:5]

    search = _get(
        "/search/issues",
        token,
        params={"q": f"is:pr is:open is:public user:{username}", "per_page": 30},
    )
    open_prs = [
        PrInfo(number=item["number"], repo=item["repository_url"].rsplit("/", 1)[-1])
        for item in sorted(search["items"], key=lambda item: item["created_at"])
    ]

    streak_days, commits_today = _fetch_streak(username, token, now.date())

    user = _get(f"/users/{quoted_user}", token)
    state = CafeState(
        username=username,
        cats=cats,
        open_prs=open_prs,
        streak_days=streak_days,
        commits_today=commits_today,
        total_stars=sum(r["stargazers_count"] for r in public),
        est_year=int(user["created_at"][:4]),
        top_languages=top_languages,
        rendered_at=now,
    )
    logger.info(
        "fetched cafe state: {} cats, {} open PRs, streak {}", len(cats), len(open_prs), streak_days
    )
    return state
