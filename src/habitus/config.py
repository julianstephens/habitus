"""Configuration and path management for habitus."""

import os
from pathlib import Path


def default_state_path() -> Path:
    """
    Return the default state file path.

    Uses XDG_CONFIG_HOME if set, otherwise ~/.config.
    Can be overridden with HABITUS_STATE_PATH environment variable.
    """
    # Check for explicit override
    env_path = os.getenv("HABITUS_STATE_PATH")
    if env_path:
        return Path(env_path)

    # Use XDG_CONFIG_HOME if set, else ~/.config
    config_home = os.getenv("XDG_CONFIG_HOME")
    if config_home:
        config_dir = Path(config_home)
    else:
        config_dir = Path.home() / ".config"

    return config_dir / "habitus" / "state.json"
