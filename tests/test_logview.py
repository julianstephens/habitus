"""Tests for logview module."""

from datetime import date, timedelta

from habitus.logview import render_log, render_today
from habitus.model import Habit, HabitEntry, State


def test_render_today_with_entries():
    """Test rendering today's status with some entries."""
    state = State.default()

    # Add habits
    habit1 = Habit(
        name="writing",
        created_at=date(2025, 1, 1),
        archived_at=None,
        entries={
            "2025-01-05": HabitEntry(note="20 minutes"),
        },
    )
    habit2 = Habit(
        name="meditation",
        created_at=date(2025, 1, 1),
        archived_at=None,
        entries={},
    )
    state.habits["writing"] = habit1
    state.habits["meditation"] = habit2

    output = render_today(state, date(2025, 1, 5))

    assert "Date: 2025-01-05" in output
    assert "writing" in output
    assert "did" in output
    assert "20 minutes" in output
    assert "meditation" in output
    assert "not recorded" in output


def test_render_today_no_habits():
    """Test rendering today when there are no active habits."""
    state = State.default()

    output = render_today(state, date(2025, 1, 5))

    assert "Date: 2025-01-05" in output
    assert "No active habits" in output


def test_render_today_skips_archived():
    """Test that archived habits are not shown."""
    state = State.default()

    habit1 = Habit(
        name="writing",
        created_at=date(2025, 1, 1),
        archived_at=None,
        entries={},
    )
    habit2 = Habit(
        name="gym",
        created_at=date(2025, 1, 1),
        archived_at=date(2025, 1, 3),
        entries={},
    )
    state.habits["writing"] = habit1
    state.habits["gym"] = habit2

    output = render_today(state, date(2025, 1, 5))

    assert "writing" in output
    assert "gym" not in output


def test_render_log_basic():
    """Test rendering a basic log with entries."""
    state = State.default()

    # Use dates relative to today
    today = date.today()
    two_days_ago = today - timedelta(days=2)
    four_days_ago = today - timedelta(days=4)

    habit = Habit(
        name="writing",
        created_at=date(2025, 1, 1),
        archived_at=None,
        entries={
            two_days_ago.isoformat(): HabitEntry(note=""),
            four_days_ago.isoformat(): HabitEntry(note=""),
        },
    )
    state.habits["writing"] = habit

    output = render_log(state, days=7)

    assert "Range:" in output
    assert "writing" in output
    # Should have 7 characters (one per day)
    # Extract the log line for writing
    lines = output.split("\n")
    writing_line = [line for line in lines if "writing" in line][0]
    # Should contain a pattern like "..x.x.."
    assert "x" in writing_line
    assert "." in writing_line


def test_render_log_habit_filter():
    """Test filtering log to a specific habit."""
    state = State.default()

    habit1 = Habit(
        name="writing",
        created_at=date(2025, 1, 1),
        archived_at=None,
        entries={},
    )
    habit2 = Habit(
        name="meditation",
        created_at=date(2025, 1, 1),
        archived_at=None,
        entries={},
    )
    state.habits["writing"] = habit1
    state.habits["meditation"] = habit2

    output = render_log(state, days=7, habit_filter="writing")

    assert "writing" in output
    assert "meditation" not in output


def test_render_log_include_archived():
    """Test that archived habits can be included."""
    state = State.default()

    habit1 = Habit(
        name="writing",
        created_at=date(2025, 1, 1),
        archived_at=None,
        entries={},
    )
    habit2 = Habit(
        name="gym",
        created_at=date(2025, 1, 1),
        archived_at=date(2025, 1, 3),
        entries={},
    )
    state.habits["writing"] = habit1
    state.habits["gym"] = habit2

    # Without --all
    output_without = render_log(state, days=7, include_archived=False)
    assert "writing" in output_without
    assert "gym" not in output_without

    # With --all
    output_with = render_log(state, days=7, include_archived=True)
    assert "writing" in output_with
    assert "gym" in output_with


def test_render_log_no_habits():
    """Test rendering log when no habits exist."""
    state = State.default()

    output = render_log(state, days=7)

    assert "No habits to display" in output


def test_render_log_habit_not_found():
    """Test filtering to a non-existent habit."""
    state = State.default()

    output = render_log(state, days=7, habit_filter="nonexistent")

    assert "not found" in output
