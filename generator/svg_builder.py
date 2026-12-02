"""SVG Builder — orchestrator connecting config, stats, and templates."""

from generator.templates import (
    activity_graph,
    featured_project,
    oss_contributions,
    galaxy_header,
    stats_card,
    tech_stack,
    projects_constellation,
    velog_summary,
    velog_ranking,
    velog_recent,
    velog_trend,
)


class SVGBuilder:
    def __init__(self, config: dict, stats: dict, languages: dict):
        self.config = config
        self.stats = stats
        self.languages = languages

    def render_galaxy_header(self) -> str:
        return galaxy_header.generate(config=self.config, stats=self.stats)

    def render_stats_card(self) -> str:
        return stats_card.generate(config=self.config, stats=self.stats)

    def render_tech_stack(self) -> str:
        return tech_stack.generate(config=self.config, languages=self.languages)

    def render_projects_constellation(self) -> str:
        return projects_constellation.generate(config=self.config, repos=self.config.get("projects", []))

    def render_velog_summary(self, velog: dict) -> str:
        return velog_summary.generate(config=self.config, velog=velog)

    def render_velog_ranking(self, posts: list) -> str:
        return velog_ranking.generate(config=self.config, posts=posts)

    def render_velog_recent(self, posts: list) -> str:
        return velog_recent.generate(config=self.config, posts=posts)

    def render_velog_trend(self, history: list) -> str:
        return velog_trend.generate(config=self.config, history=history)

    def render_activity_graph(self, calendar: list) -> str:
        return activity_graph.generate(config=self.config, calendar=calendar)

    def render_oss_contributions(self, contributions: list) -> str:
        return oss_contributions.generate(config=self.config, contributions=contributions)

    def render_featured_project(self, project: dict, repo_info: dict | None) -> str:
        return featured_project.generate(config=self.config, project=project, repo_info=repo_info)
