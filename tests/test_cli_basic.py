"""Basic CLI tests using Typer's CliRunner."""

from pathlib import Path

from typer.testing import CliRunner

from habitus.cli import app

runner = CliRunner()


def test_init_creates_state_file(tmp_path: Path, monkeypatch):
    """Test that init creates a state file."""
    state_path = tmp_path / "state.json"
    monkeypatch.setenv("HABITUS_STATE_PATH", str(state_path))

    result = runner.invoke(app, ["init"])

    assert result.exit_code == 0
    assert "Initialized state file" in result.stdout
    assert state_path.exists()


def test_init_refuses_overwrite_without_force(tmp_path: Path, monkeypatch):
    """Test that init refuses to overwrite existing file without --force."""
    state_path = tmp_path / "state.json"
    monkeypatch.setenv("HABITUS_STATE_PATH", str(state_path))

    # Create initial state
    runner.invoke(app, ["init"])

    # Try to init again without --force
    result = runner.invoke(app, ["init"])

    assert result.exit_code == 1
    assert "already exists" in result.stdout
    assert "--force" in result.stdout


def test_init_with_force_overwrites(tmp_path: Path, monkeypatch):
    """Test that init with --force overwrites existing file."""
    state_path = tmp_path / "state.json"
    monkeypatch.setenv("HABITUS_STATE_PATH", str(state_path))

    # Create initial state
    runner.invoke(app, ["init"])

    # Overwrite with --force
    result = runner.invoke(app, ["init", "--force"])

    assert result.exit_code == 0
    assert "Initialized state file" in result.stdout


def test_add_habit(tmp_path: Path, monkeypatch):
    """Test adding a habit."""
    state_path = tmp_path / "state.json"
    monkeypatch.setenv("HABITUS_STATE_PATH", str(state_path))

    runner.invoke(app, ["init"])
    result = runner.invoke(app, ["add", "writing"])

    assert result.exit_code == 0
    assert "Added habit 'writing'" in result.stdout


def test_add_duplicate_habit_fails(tmp_path: Path, monkeypatch):
    """Test that adding a duplicate habit fails."""
    state_path = tmp_path / "state.json"
    monkeypatch.setenv("HABITUS_STATE_PATH", str(state_path))

    runner.invoke(app, ["init"])
    runner.invoke(app, ["add", "writing"])

    result = runner.invoke(app, ["add", "writing"])

    assert result.exit_code == 1
    assert "already exists" in result.stdout


def test_list_habits(tmp_path: Path, monkeypatch):
    """Test listing habits."""
    state_path = tmp_path / "state.json"
    monkeypatch.setenv("HABITUS_STATE_PATH", str(state_path))

    runner.invoke(app, ["init"])
    runner.invoke(app, ["add", "writing"])
    runner.invoke(app, ["add", "meditation"])

    result = runner.invoke(app, ["list"])

    assert result.exit_code == 0
    assert "Active habits:" in result.stdout
    assert "writing" in result.stdout
    assert "meditation" in result.stdout


def test_archive_habit(tmp_path: Path, monkeypatch):
    """Test archiving a habit."""
    state_path = tmp_path / "state.json"
    monkeypatch.setenv("HABITUS_STATE_PATH", str(state_path))

    runner.invoke(app, ["init"])
    runner.invoke(app, ["add", "writing"])

    result = runner.invoke(app, ["archive", "writing"])

    assert result.exit_code == 0
    assert "Archived habit 'writing'" in result.stdout


def test_do_marks_habit(tmp_path: Path, monkeypatch):
    """Test marking a habit as done."""
    state_path = tmp_path / "state.json"
    monkeypatch.setenv("HABITUS_STATE_PATH", str(state_path))

    runner.invoke(app, ["init"])
    runner.invoke(app, ["add", "writing"])

    result = runner.invoke(app, ["do", "writing", "--note", "Good session"])

    assert result.exit_code == 0
    assert "Marked 'writing' as done" in result.stdout


def test_do_archived_habit_fails(tmp_path: Path, monkeypatch):
    """Test that marking an archived habit fails."""
    state_path = tmp_path / "state.json"
    monkeypatch.setenv("HABITUS_STATE_PATH", str(state_path))

    runner.invoke(app, ["init"])
    runner.invoke(app, ["add", "writing"])
    runner.invoke(app, ["archive", "writing"])

    result = runner.invoke(app, ["do", "writing"])

    assert result.exit_code == 1
    assert "archived" in result.stdout or "archived" in result.stderr


def test_today_shows_status(tmp_path: Path, monkeypatch):
    """Test that today shows habit status."""
    state_path = tmp_path / "state.json"
    monkeypatch.setenv("HABITUS_STATE_PATH", str(state_path))

    runner.invoke(app, ["init"])
    runner.invoke(app, ["add", "writing"])
    runner.invoke(app, ["do", "writing"])

    result = runner.invoke(app, ["today"])

    assert result.exit_code == 0
    assert "Date:" in result.stdout
    assert "writing" in result.stdout
    assert "did" in result.stdout


def test_log_output(tmp_path: Path, monkeypatch):
    """Test that log produces output."""
    state_path = tmp_path / "state.json"
    monkeypatch.setenv("HABITUS_STATE_PATH", str(state_path))

    runner.invoke(app, ["init"])
    runner.invoke(app, ["add", "writing"])
    runner.invoke(app, ["do", "writing"])

    result = runner.invoke(app, ["log"])

    assert result.exit_code == 0
    assert "Range:" in result.stdout
    assert "writing" in result.stdout
    assert "x" in result.stdout or "." in result.stdout
