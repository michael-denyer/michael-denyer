from datetime import date, timedelta
from unittest.mock import patch

from hypothesis import given, settings
from hypothesis import strategies as st

import commit_cafe.collect as collect
from commit_cafe.collect import _fetch_streak, _streak
from commit_cafe.state import AWAKE_MAX_HOURS, CHASE_MAX_HOURS, Pose, RepoCat, assign_poses

TODAY = date(2026, 6, 9)
# _fetch_streak reads at most this many days, so a streak must end inside it.
COVERED_DAYS = collect.CALENDAR_WINDOWS * collect.CALENDAR_WINDOW_DAYS

positive = st.integers(min_value=1, max_value=50)
any_count = st.integers(min_value=0, max_value=50)


@st.composite
def calendars(draw) -> tuple[dict[str, int], int, int]:
    """Build a calendar whose streak is known by construction.

    Returns the per-day counts plus the expected (streak, commits_today).
    """
    today_count = draw(any_count)
    first = 0 if today_count > 0 else 1
    # A commit today is itself day one of the streak.
    streak = draw(st.integers(min_value=1 - first, max_value=COVERED_DAYS - 10))
    counts = {offset: draw(positive) for offset in range(first, first + streak)}
    counts[0] = today_count
    counts[first + streak] = 0
    older = draw(st.lists(any_count, max_size=60))
    for i, count in enumerate(older, start=first + streak + 1):
        counts[i] = count
    by_date = {(TODAY - timedelta(days=k)).isoformat(): v for k, v in counts.items()}
    return by_date, streak, today_count


def as_days(by_date: dict[str, int]) -> list[dict]:
    return [{"date": d, "contributionCount": c} for d, c in by_date.items()]


@settings(max_examples=200, deadline=None)
@given(calendars(), st.randoms())
def test_streak_matches_constructed_calendar(calendar, rng):
    by_date, streak, today_count = calendar
    days = as_days(by_date)
    rng.shuffle(days)
    assert _streak(days, TODAY) == (streak, today_count)


@settings(max_examples=200, deadline=None)
@given(calendars())
def test_windowed_fetch_agrees_with_full_calendar(calendar):
    """Stopping early on a zero-opening window must not cut a streak short."""
    by_date, streak, today_count = calendar

    def fake_window(_user, _token, start: date, end: date) -> list[dict]:
        dates = [(start + timedelta(days=i)).isoformat() for i in range((end - start).days + 1)]
        return [{"date": d, "contributionCount": by_date.get(d, 0)} for d in dates]

    with patch.object(collect, "_calendar_window", fake_window):
        assert _fetch_streak("u", "tok", TODAY) == (streak, today_count)


ages = st.floats(min_value=0, max_value=3 * AWAKE_MAX_HOURS, allow_nan=False)
names = st.text(min_size=1, max_size=20)


@settings(max_examples=200, deadline=None)
@given(st.lists(st.tuples(names, ages), max_size=12))
def test_pose_rules_hold_for_any_scene(scene):
    scene.sort(key=lambda pair: pair[1])
    cats = [
        RepoCat(name=n, stars=0, last_commit_hash="0", last_commit_age_hours=a) for n, a in scene
    ]
    poses = assign_poses(cats)

    assert len(poses) == len(cats)
    recent = [c.last_commit_age_hours < CHASE_MAX_HOURS for c in cats]
    assert poses.count(Pose.CHASE) == (1 if any(recent) else 0)
    if any(recent):
        assert poses[0] is Pose.CHASE
    for c, pose, is_recent in zip(cats, poses, recent, strict=True):
        if is_recent:
            assert pose in (Pose.CHASE, Pose.ALERT)
        elif c.last_commit_age_hours < AWAKE_MAX_HOURS:
            # Sit or loaf depends on the name alone, never on the rest of the scene.
            assert pose is assign_poses([c])[0]
            assert pose in (Pose.SIT, Pose.LOAF)
        else:
            assert pose is Pose.SLEEP
