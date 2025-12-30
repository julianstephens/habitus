"""Rendering logic for habit logs and today view."""

from datetime import date, timedelta

from habitus.model import State


def render_today(state: State, target_date: date | None = None) -> str:
    """
    Render today's status for all active habits.

    Args:
        state: The application state.
        target_date: Optional date to render. Defaults to today.

    Returns:
        A formatted string showing today's habit status.
    """
    if target_date is None:
        target_date = date.today()

    date_str = target_date.isoformat()

    lines = [f"Date: {date_str}", ""]

    # Get active habits
    active_habits = [
        (name, habit)
        for name, habit in state.habits.items()
        if habit.archived_at is None
    ]

    if not active_habits:
        lines.append("No active habits.")
        return "\n".join(lines)

    # Find longest habit name for alignment
    max_name_len = max(len(name) for name, _ in active_habits)

    for name, habit in active_habits:
        entry = habit.entries.get(date_str)
        if entry:
            status = "did"
            note_text = f" (note: {entry.note})" if entry.note else ""
            lines.append(f"{name:<{max_name_len}}  {status:<13}{note_text}")
        else:
            status = "not recorded"
            lines.append(f"{name:<{max_name_len}}  {status}")

    return "\n".join(lines)


def render_log(
    state: State,
    days: int,
    habit_filter: str | None = None,
    include_archived: bool = False,
) -> str:
    """
    Render recent history in a compact view.

    Args:
        state: The application state.
        days: Number of days to show.
        habit_filter: Optional habit name to filter to.
        include_archived: Whether to include archived habits.

    Returns:
        A formatted string showing the habit log.
    """
    today = date.today()
    start_date = today - timedelta(days=days - 1)

    # Filter habits
    if habit_filter:
        habits_to_show = [
            (name, habit)
            for name, habit in state.habits.items()
            if name == habit_filter
        ]
    elif include_archived:
        habits_to_show = list(state.habits.items())
    else:
        habits_to_show = [
            (name, habit)
            for name, habit in state.habits.items()
            if habit.archived_at is None
        ]

    if not habits_to_show:
        if habit_filter:
            return f"Habit '{habit_filter}' not found."
        else:
            return "No habits to display."

    lines = [f"Range: {start_date.isoformat()} – {today.isoformat()}", ""]

    # Find longest habit name for alignment
    max_name_len = max(len(name) for name, _ in habits_to_show)

    for name, habit in habits_to_show:
        # Build the character string for this habit
        chars = []
        current_date = start_date
        for _ in range(days):
            date_str = current_date.isoformat()
            if date_str in habit.entries:
                chars.append("x")
            else:
                chars.append(".")
            current_date += timedelta(days=1)

        log_line = "".join(chars)
        lines.append(f"{name:<{max_name_len}}  {log_line}")

    return "\n".join(lines)
