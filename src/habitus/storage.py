"""State persistence with atomic writes."""

import json
import os
from pathlib import Path

from habitus.config import default_state_path
from habitus.model import State


class StateError(Exception):
    """Error loading or saving state."""

    pass


def load_state(state_path: Path | None = None) -> State:
    """
    Load the state from disk.

    Args:
        state_path: Optional path override. Uses default_state_path() if None.

    Returns:
        The loaded State object, or a default State if file doesn't exist.

    Raises:
        StateError: If the file exists but is malformed.
    """
    if state_path is None:
        state_path = default_state_path()

    if not state_path.exists():
        return State.default()

    try:
        with open(state_path, "r") as f:
            data = json.load(f)

        # Validate version
        if data.get("version") != 1:
            raise StateError(f"Unsupported state version: {data.get('version')}")

        return State.from_dict(data)
    except json.JSONDecodeError as e:
        raise StateError(f"Malformed JSON in state file: {e}") from e
    except Exception as e:
        raise StateError(f"Error loading state: {e}") from e


def save_state(state: State, state_path: Path | None = None) -> None:
    """
    Save the state to disk atomically.

    Args:
        state: The State object to save.
        state_path: Optional path override. Uses default_state_path() if None.

    Raises:
        StateError: If saving fails.
    """
    if state_path is None:
        state_path = default_state_path()

    # Ensure parent directory exists
    state_path.parent.mkdir(parents=True, exist_ok=True)

    # Write to temporary file
    tmp_path = state_path.parent / f"{state_path.name}.tmp"

    try:
        with open(tmp_path, "w") as f:
            json.dump(state.to_dict(), f, indent=2)
            f.flush()
            os.fsync(f.fileno())

        # Atomic replace
        os.replace(tmp_path, state_path)
    except Exception as e:
        # Clean up temporary file if it exists
        if tmp_path.exists():
            tmp_path.unlink()
        raise StateError(f"Error saving state: {e}") from e
