"""Data models for habitus state."""

from dataclasses import dataclass
from datetime import date
from typing import Any


@dataclass
class HabitEntry:
    """An entry for a single day in a habit's history."""

    note: str = ""


@dataclass
class Habit:
    """A habit tracked by the user."""

    name: str
    created_at: date
    archived_at: date | None
    entries: dict[str, HabitEntry]


@dataclass
class State:
    """The complete application state."""

    version: int
    settings: dict[str, Any]
    habits: dict[str, Habit]

    @staticmethod
    def default() -> "State":
        """Return a new empty state with default values."""
        return State(
            version=1,
            settings={"default_log_days": 14},
            habits={},
        )

    @staticmethod
    def from_dict(d: dict) -> "State":
        """Load a State from a dictionary."""
        habits_dict = {}
        for name, habit_data in d.get("habits", {}).items():
            entries_dict = {}
            for date_str, entry_data in habit_data.get("entries", {}).items():
                entries_dict[date_str] = HabitEntry(note=entry_data.get("note", ""))

            created_at_str = habit_data["created_at"]
            created_at = date.fromisoformat(created_at_str)

            archived_at = None
            if habit_data.get("archived_at"):
                archived_at = date.fromisoformat(habit_data["archived_at"])

            habits_dict[name] = Habit(
                name=name,
                created_at=created_at,
                archived_at=archived_at,
                entries=entries_dict,
            )

        return State(
            version=d.get("version", 1),
            settings=d.get("settings", {"default_log_days": 14}),
            habits=habits_dict,
        )

    def to_dict(self) -> dict:
        """Convert the State to a dictionary for JSON serialization."""
        habits_dict = {}
        for name, habit in self.habits.items():
            entries_dict = {}
            for date_str, entry in habit.entries.items():
                entries_dict[date_str] = {"note": entry.note}

            habits_dict[name] = {
                "name": habit.name,
                "created_at": habit.created_at.isoformat(),
                "archived_at": habit.archived_at.isoformat()
                if habit.archived_at
                else None,
                "entries": entries_dict,
            }

        return {
            "version": self.version,
            "settings": self.settings,
            "habits": habits_dict,
        }
