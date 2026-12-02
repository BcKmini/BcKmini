"""Config validation and defaults for the Galaxy Profile generator."""

import yaml

from generator.utils import resolve_theme, HEX_COLOR_RE


class ConfigError(ValueError):
    """Raised when config.yml has invalid or missing data."""


def load_config(path: str) -> dict:
    """Read and validate a config.yml file, applying defaults."""
    try:
        with open(path, "r", encoding="utf-8") as f:
            config = yaml.safe_load(f)
    except FileNotFoundError:
        raise ConfigError(f"Config file not found: {path}")
    return validate_config(config)


def validate_config(config: dict) -> dict:
    if not isinstance(config, dict):
        raise ConfigError("Config must be a YAML mapping (dict).")

    username = config.get("username")
    if not username or not isinstance(username, str) or not username.strip():
        raise ConfigError("'username' is required and must be a non-empty string.")

    profile = config.get("profile", {})
    if not isinstance(profile, dict):
        raise ConfigError("'profile' must be a mapping.")
    if not profile.get("name"):
        raise ConfigError("'profile.name' is required.")

    galaxy_arms = config.get("galaxy_arms", [])
    if not isinstance(galaxy_arms, list) or not galaxy_arms:
        raise ConfigError("'galaxy_arms' must be a non-empty list.")
    for i, arm in enumerate(galaxy_arms):
        if not isinstance(arm, dict):
            raise ConfigError(f"galaxy_arms[{i}] must be a mapping.")
        if not arm.get("name"):
            raise ConfigError(f"galaxy_arms[{i}].name is required.")
        if not arm.get("color"):
            raise ConfigError(f"galaxy_arms[{i}].color is required.")
        if not isinstance(arm.get("items", []), list):
            raise ConfigError(f"galaxy_arms[{i}].items must be a list.")

    projects = config.get("projects", [])
    if not isinstance(projects, list):
        raise ConfigError("'projects' must be a list.")
    for i, proj in enumerate(projects):
        if not isinstance(proj, dict):
            raise ConfigError(f"projects[{i}] must be a mapping.")
        if not proj.get("repo"):
            raise ConfigError(f"projects[{i}].repo is required.")
        arm_idx = proj.get("arm", 0)
        if not isinstance(arm_idx, int) or arm_idx < 0 or arm_idx >= len(galaxy_arms):
            raise ConfigError(
                f"projects[{i}].arm must be an integer from 0 to {len(galaxy_arms) - 1}."
            )

    user_theme = config.get("theme", {})
    if not isinstance(user_theme, dict):
        raise ConfigError("'theme' must be a mapping.")
    for key, value in user_theme.items():
        if not isinstance(value, str) or not HEX_COLOR_RE.match(value):
            raise ConfigError(
                f"theme.{key} must be a valid hex color (e.g. #00d4ff), got '{value}'."
            )

    velog_cfg = config.get("velog")
    if velog_cfg is not None:
        if not isinstance(velog_cfg, dict):
            raise ConfigError("'velog' must be a mapping.")
        if not velog_cfg.get("username"):
            raise ConfigError("'velog.username' is required when the 'velog' section is present.")

    oss_cfg = config.get("oss_contributions")
    if oss_cfg is not None:
        if not isinstance(oss_cfg, dict):
            raise ConfigError("'oss_contributions' must be a mapping.")
        oss_repos = oss_cfg.get("repos", [])
        if not isinstance(oss_repos, list) or not oss_repos:
            raise ConfigError("'oss_contributions.repos' must be a non-empty list.")
        for i, entry in enumerate(oss_repos):
            if isinstance(entry, str):
                oss_repos[i] = entry = {"repo": entry}
            if not isinstance(entry, dict) or "/" not in str(entry.get("repo", "")):
                raise ConfigError(f"oss_contributions.repos[{i}].repo must look like 'owner/name'.")

    config["theme"] = resolve_theme(user_theme)

    config["profile"].setdefault("tagline", "")
    config["profile"].setdefault("philosophy", "")
    config.setdefault("social", {})
    config.setdefault("projects", [])
    config.setdefault("stats", {}).setdefault(
        "metrics", ["commits", "stars", "prs", "issues", "repos"]
    )
    lang_cfg = config.setdefault("languages", {})
    lang_cfg.setdefault("exclude", [])
    lang_cfg.setdefault("max_display", 8)

    return config
