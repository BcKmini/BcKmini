"""Tests for the open-source contributions card."""

import pytest

from generator.config import ConfigError, validate_config
from generator.templates.oss_contributions import generate

SAMPLE = [
    {"repo": "kubernetes/website", "label": "Korean localization", "prs": 8, "last_merged": "2026-10-05", "stars": 4800},
    {"repo": "PyTorchKR/tutorials-kr", "label": "", "prs": 1, "last_merged": "2026-07-01", "stars": 0},
    {"repo": "foo/bar", "label": "", "prs": 0, "last_merged": "", "stars": 0},
]


def test_card_renders_repos_and_totals(sample_config):
    svg = generate(sample_config, SAMPLE)
    assert svg.strip().startswith("<svg") and svg.endswith("</svg>")
    assert ">website<" in svg and ">tutorials-kr<" in svg
    assert "9 merged PRs · 2 repos · 2 orgs" in svg
    assert ">bar<" not in svg  # repos with no merged PRs are hidden


def test_card_empty(sample_config):
    assert "아직 머지된 PR이 없습니다" in generate(sample_config, [])


def test_config_accepts_string_entries(sample_config):
    cfg = validate_config({**sample_config, "oss_contributions": {"repos": ["kubernetes/website"]}})
    assert cfg["oss_contributions"]["repos"][0] == {"repo": "kubernetes/website"}


def test_config_rejects_bad_repo(sample_config):
    with pytest.raises(ConfigError):
        validate_config({**sample_config, "oss_contributions": {"repos": [{"repo": "nope"}]}})
