"""Tests for storage module."""

from datetime import date
from pathlib import Path

import pytest

from habitus.model import Habit, HabitEntry, State
from habitus.storage import StateError, load_state, save_state


def test_state_roundtrip(tmp_path: Path):
    """Test that state can be saved and loaded correctly."""
    state_path = tmp_path / "state.json"

    # Create a state with some data
    state = State.default()
    habit = Habit(
        name="writing",
        created_at=date(2025, 1, 3),
        archived_at=None,
        entries={
            "2025-01-03": HabitEntry(note="20 minutes"),
            "2025-01-05": HabitEntry(note=""),
        },
    )
    state.habits["writing"] = habit

    # Save and reload
    save_state(state, state_path)
    loaded_state = load_state(state_path)

    # Verify
    assert loaded_state.version == 1
    assert "writing" in loaded_state.habits
    loaded_habit = loaded_state.habits["writing"]
    assert loaded_habit.name == "writing"
    assert loaded_habit.created_at == date(2025, 1, 3)
    assert loaded_habit.archived_at is None
    assert "2025-01-03" in loaded_habit.entries
    assert loaded_habit.entries["2025-01-03"].note == "20 minutes"
    assert "2025-01-05" in loaded_habit.entries
    assert loaded_habit.entries["2025-01-05"].note == ""


def test_default_state_created_if_missing(tmp_path: Path):
    """Test that a default state is returned if file doesn't exist."""
    state_path = tmp_path / "nonexistent.json"

    state = load_state(state_path)

    assert state.version == 1
    assert state.settings == {"default_log_days": 14}
    assert state.habits == {}


def test_malformed_json_raises_error(tmp_path: Path):
    """Test that malformed JSON raises StateError."""
    state_path = tmp_path / "bad.json"
    state_path.write_text("{ this is not valid json }")

    with pytest.raises(StateError, match="Malformed JSON"):
        load_state(state_path)


def test_invalid_version_raises_error(tmp_path: Path):
    """Test that an unsupported version raises StateError."""
    state_path = tmp_path / "bad_version.json"
    state_path.write_text('{"version": 99, "habits": {}}')

    with pytest.raises(StateError, match="Unsupported state version"):
        load_state(state_path)


def test_atomic_write(tmp_path: Path):
    """Test that writes are atomic (tmp file is cleaned up)."""
    state_path = tmp_path / "state.json"
    tmp_file = tmp_path / "state.json.tmp"

    state = State.default()
    save_state(state, state_path)

    # Verify state file exists and tmp file doesn't
    assert state_path.exists()
    assert not tmp_file.exists()


def test_save_creates_parent_directories(tmp_path: Path):
    """Test that save_state creates parent directories."""
    state_path = tmp_path / "nested" / "dirs" / "state.json"

    state = State.default()
    save_state(state, state_path)

    assert state_path.exists()
    assert state_path.parent.exists()
