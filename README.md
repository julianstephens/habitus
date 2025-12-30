# habitus

A minimal, non-gamified habit tracker focused on showing up, not streaks.

## Philosophy

`habitus` helps you track whether you returned to a small number of practices each day, without streaks, scores, or gamification. It's about presence, not performance.

Principles:
- No streaks, no success rates, no "don't break the chain"
- Absence is implicit (no entry), presence is explicit (a single "did" entry)
- Output is neutral, descriptive, and compact

## Installation

Using `uv`:

```bash
uv pip install habitus
```

Or install from source:

```bash
git clone https://github.com/julianstephens/habitus.git
cd habitus
uv sync
```

## Quick Start

Initialize the state file:

```bash
habitus init
```

Add your first habit:

```bash
habitus add writing
habitus add "morning prayer"
```

Mark a habit as done:

```bash
habitus do writing
habitus do writing --note "20 minutes, focused"
habitus do writing --date 2025-01-05 --note "Short session"
```

Check today's status:

```bash
habitus today
```

View your history:

```bash
habitus log
habitus log --days 7
habitus log --habit writing
```

List all habits:

```bash
habitus list
habitus list --all  # include archived habits
```

Archive a habit:

```bash
habitus archive writing
```

## Commands

### `habitus init`

Initialize the state file. Use `--force` to overwrite an existing state file.

### `habitus add <name>`

Add a new habit.

### `habitus list`

List known habits. Use `--all` to include archived habits.

### `habitus archive <name>`

Archive a habit (hide it from `today` and main log).

### `habitus do <name>`

Mark a habit as done for a date.

Options:
- `--date YYYY-MM-DD`: Specify a date (default: today)
- `--note TEXT`: Add an optional note

### `habitus today`

Show today's status for all active habits.

### `habitus log`

Show recent history in a compact view.

Options:
- `--days N`: Number of days to show (default: 14)
- `--habit NAME`: Filter to a specific habit
- `--all`: Include archived habits

## Configuration

State is stored in a single JSON file:
- Default: `~/.config/habitus/state.json`
- Override with: `HABITUS_STATE_PATH` environment variable

## Development

Install development dependencies:

```bash
uv sync --all-extras --dev
```

Run tests:

```bash
uv run pytest
```

Run linting:

```bash
uv run ruff check src tests
uv run ruff format src tests
```

## License

MIT