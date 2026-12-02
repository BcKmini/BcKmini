"""Tests for featured project cards."""

from generator.templates.featured_project import generate, slug


def test_card_uses_config_and_repo_info(sample_config):
    project = {"repo": "me/cool-tool", "arm": 1, "description": "Does cool things.", "tags": ["Python", "CLI"]}
    svg = generate(sample_config, project, {"language": "Python", "stars": 1234, "description": "", "topics": []})
    assert svg.strip().startswith("<svg") and svg.endswith("</svg>")
    assert ">cool-tool<" in svg and "Does cool things." in svg
    assert ">CLI<" in svg and "1.2k" in svg
    assert "WEB &amp; BACKEND" in svg  # arm label


def test_card_without_repo_info_falls_back(sample_config):
    svg = generate(sample_config, {"repo": "me/x", "arm": 0}, None)
    assert ">x<" in svg


def test_slug():
    assert slug("BcKmini/BcKmini.github.io") == "bckmini-github-io"
