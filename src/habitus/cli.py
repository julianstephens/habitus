"""Typer CLI application for habitus."""

from datetime import date

import typer

from habitus.config import default_state_path
from habitus.logview import render_log, render_today
from habitus.model import Habit, HabitEntry, State
from habitus.storage import StateError, load_state, save_state

app = typer.Typer(
    help="A minimal, non-gamified habit tracker focused on showing up, not streaks."
)


@app.command()
def init(force: bool = typer.Option(False, "--force", help="Overwrite existing state")):
    """Initialize the state file."""
    state_path = default_state_path()

    if state_path.exists() and not force:
        typer.echo(
            f"State file already exists at {state_path}. Use --force to reinitialize."
        )
        raise typer.Exit(1)

    # Create default state
    state = State.default()

    try:
        save_state(state, state_path)
        typer.echo(f"Initialized state file at {state_path}")
    except StateError as e:
        typer.echo(f"Error: {e}", err=True)
        raise typer.Exit(1) from e


@app.command()
def add(
    name: str = typer.Argument(..., help="Name of the habit to add"),
    # Reserved for future use; accepted but not yet stored
    description: str = typer.Option(None, "--description", help="Habit description"),
):
    """Add a new habit."""
    try:
        state = load_state()
    except StateError as e:
        typer.echo(f"Error loading state: {e}", err=True)
        raise typer.Exit(1) from e

    # Check if habit already exists and is not archived
    if name in state.habits and state.habits[name].archived_at is None:
        typer.echo(f"Habit '{name}' already exists.")
        raise typer.Exit(1)

    # Create new habit
    habit = Habit(
        name=name,
        created_at=date.today(),
        archived_at=None,
        entries={},
    )

    state.habits[name] = habit

    try:
        save_state(state)
        typer.echo(f"Added habit '{name}'.")
    except StateError as e:
        typer.echo(f"Error saving state: {e}", err=True)
        raise typer.Exit(1) from e


@app.command()
def list(
    show_all: bool = typer.Option(False, "--all", help="Include archived habits"),
):
    """List known habits."""
    try:
        state = load_state()
    except StateError as e:
        typer.echo(f"Error loading state: {e}", err=True)
        raise typer.Exit(1) from e

    # Separate active and archived habits
    active = [
        (name, habit)
        for name, habit in state.habits.items()
        if habit.archived_at is None
    ]
    archived = [
        (name, habit)
        for name, habit in state.habits.items()
        if habit.archived_at is not None
    ]

    if not active and not archived:
        typer.echo("No habits defined.")
        return

    if active:
        typer.echo("Active habits:")
        for name, habit in active:
            typer.echo(f"  - {name} (since {habit.created_at.isoformat()})")

    if show_all and archived:
        typer.echo("\nArchived habits:")
        for name, habit in archived:
            archived_date = (
                habit.archived_at.isoformat() if habit.archived_at else "unknown"
            )
            typer.echo(
                f"  - {name} (since {habit.created_at.isoformat()}, "
                f"archived {archived_date})"
            )


@app.command()
def archive(
    name: str = typer.Argument(..., help="Name of the habit to archive"),
):
    """Archive a habit."""
    try:
        state = load_state()
    except StateError as e:
        typer.echo(f"Error loading state: {e}", err=True)
        raise typer.Exit(1) from e

    if name not in state.habits:
        typer.echo(f"Habit '{name}' not found.")
        raise typer.Exit(1)

    habit = state.habits[name]
    if habit.archived_at is not None:
        typer.echo(f"Habit '{name}' is already archived.")
        raise typer.Exit(1)

    habit.archived_at = date.today()

    try:
        save_state(state)
        typer.echo(f"Archived habit '{name}'.")
    except StateError as e:
        typer.echo(f"Error saving state: {e}", err=True)
        raise typer.Exit(1) from e


@app.command()
def do(
    name: str = typer.Argument(..., help="Name of the habit to mark as done"),
    date_str: str = typer.Option(
        None, "--date", help="Date in YYYY-MM-DD format (default: today)"
    ),
    note: str = typer.Option("", "--note", help="Optional note for this entry"),
):
    """Mark a habit as done for a date."""
    try:
        state = load_state()
    except StateError as e:
        typer.echo(f"Error loading state: {e}", err=True)
        raise typer.Exit(1) from e

    if name not in state.habits:
        typer.echo(f"Habit '{name}' not found.")
        raise typer.Exit(1)

    habit = state.habits[name]
    if habit.archived_at is not None:
        typer.echo(
            f"Habit '{name}' is archived; unarchive or create a new one.", err=True
        )
        raise typer.Exit(1)

    # Parse date
    if date_str:
        try:
            target_date = date.fromisoformat(date_str)
        except ValueError as e:
            typer.echo(f"Invalid date format: {date_str}. Use YYYY-MM-DD.", err=True)
            raise typer.Exit(1) from e
    else:
        target_date = date.today()

    # Add entry
    habit.entries[target_date.isoformat()] = HabitEntry(note=note)

    try:
        save_state(state)
        typer.echo(f"Marked '{name}' as done for {target_date.isoformat()}.")
    except StateError as e:
        typer.echo(f"Error saving state: {e}", err=True)
        raise typer.Exit(1) from e


@app.command()
def today(
    date_str: str = typer.Option(
        None, "--date", help="Date in YYYY-MM-DD format (default: today)"
    ),
):
    """Show today's status for all active habits."""
    try:
        state = load_state()
    except StateError as e:
        typer.echo(f"Error loading state: {e}", err=True)
        raise typer.Exit(1) from e

    # Parse date if provided
    if date_str:
        try:
            target_date = date.fromisoformat(date_str)
        except ValueError as e:
            typer.echo(f"Invalid date format: {date_str}. Use YYYY-MM-DD.", err=True)
            raise typer.Exit(1) from e
    else:
        target_date = None

    output = render_today(state, target_date)
    typer.echo(output)


@app.command()
def log(
    days: int = typer.Option(
        None, "--days", help="Number of days to show (default from settings)"
    ),
    habit: str = typer.Option(None, "--habit", help="Filter to a specific habit"),
    show_all: bool = typer.Option(False, "--all", help="Include archived habits"),
):
    """Show recent history in a compact view."""
    try:
        state = load_state()
    except StateError as e:
        typer.echo(f"Error loading state: {e}", err=True)
        raise typer.Exit(1) from e

    # Determine number of days
    if days is None:
        days = state.settings.get("default_log_days", 14)

    output = render_log(state, days, habit_filter=habit, include_archived=show_all)
    typer.echo(output)


if __name__ == "__main__":
    app()
