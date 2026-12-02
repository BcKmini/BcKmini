"""Featured project card — one clickable SVG per repository."""

from generator.utils import resolve_theme, resolve_arm_colors, format_number, esc, wrap_text, get_language_color, STAR_ICON, REPO_ICON

LIGHT_OVERRIDES = {
    "void": "#ffffff",
    "text_bright": "#1f2328",
    "text_dim": "#424a53",
    "text_faint": "#6e7781",
    "chip": "#f6f8fa",
}

FONT = "font-family=\"'JetBrains Mono', 'SFMono-Regular', Consolas, monospace\""
WIDTH = 420
HEIGHT = 168
PAD = 22


def generate(config: dict, project: dict, repo_info: dict | None = None) -> str:
    """Render one card. `project` is a config.yml `projects` entry,
    `repo_info` is the (optional) GitHub API data for that repo."""
    theme = resolve_theme(config.get("theme", {}))
    info = repo_info or {}
    arms = config.get("galaxy_arms", [])
    arm_colors = resolve_arm_colors(arms, theme) or [theme["synapse_cyan"]]
    accent = arm_colors[min(project.get("arm", 0), len(arm_colors) - 1)]

    owner, _, name = project["repo"].partition("/")
    description = project.get("description") or info.get("description") or ""
    desc_lines = wrap_text(description, 44)[:2]
    language = info.get("language") or ""
    stars = info.get("stars", 0)
    tags = (project.get("tags") or info.get("topics") or [])[:3]
    arm_name = arms[project.get("arm", 0)]["name"] if arms else ""

    style = f"""<style>
      .bg {{ fill: {theme['void']}; }}
      .name {{ fill: {theme['text_bright']}; }}
      .desc {{ fill: {theme['text_dim']}; }}
      .meta {{ fill: {theme['text_faint']}; }}
      .chip {{ fill: {theme['star_dust']}; }}
      @media (prefers-color-scheme: light) {{
        .bg {{ fill: {LIGHT_OVERRIDES['void']}; }}
        .name {{ fill: {LIGHT_OVERRIDES['text_bright']}; }}
        .desc {{ fill: {LIGHT_OVERRIDES['text_dim']}; }}
        .meta {{ fill: {LIGHT_OVERRIDES['text_faint']}; }}
        .chip {{ fill: {LIGHT_OVERRIDES['chip']}; }}
      }}
    </style>"""

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}">',
        f"<title>{esc(project['repo'])}</title>",
        style,
        f'<defs><clipPath id="clip"><rect width="{WIDTH}" height="{HEIGHT}" rx="12"/></clipPath></defs>',
        '<g clip-path="url(#clip)">',
        f'<rect class="bg" width="{WIDTH}" height="{HEIGHT}"/>',
        f'<rect width="4" height="{HEIGHT}" fill="{accent}"/>',
        "</g>",
        f'<rect x="0.5" y="0.5" width="{WIDTH-1}" height="{HEIGHT-1}" rx="11.5" fill="none" stroke="{accent}" stroke-opacity="0.3"/>',
        # header: repo icon + name, sector label on the right
        f'<g transform="translate({PAD},{PAD+2})" fill="{accent}">{REPO_ICON}</g>',
        f'<text x="{PAD+24}" y="{PAD+14}" class="name" {FONT} font-size="15" font-weight="700">{esc(name)}</text>',
        f'<text x="{WIDTH-PAD}" y="{PAD+13}" text-anchor="end" fill="{accent}" {FONT} font-size="9.5" '
        f'font-weight="600" letter-spacing="1">{esc(arm_name.upper())}</text>',
    ]

    for i, line in enumerate(desc_lines):
        parts.append(f'<text x="{PAD}" y="{PAD+46+i*18}" class="desc" {FONT} font-size="11.5">{esc(line)}</text>')

    # tag chips
    x = PAD
    chip_y = HEIGHT - 56
    for tag in tags:
        w = 14 + len(tag) * 6.6
        parts.append(f'<rect class="chip" x="{x:.1f}" y="{chip_y}" width="{w:.1f}" height="20" rx="10"/>')
        parts.append(f'<text x="{x + w/2:.1f}" y="{chip_y+13.5}" text-anchor="middle" fill="{accent}" {FONT} font-size="10.5">{esc(tag)}</text>')
        x += w + 6

    # footer: language + stars
    foot_y = HEIGHT - 18
    if language:
        parts.append(f'<circle cx="{PAD+5}" cy="{foot_y-4}" r="5" fill="{get_language_color(language)}"/>')
        parts.append(f'<text x="{PAD+16}" y="{foot_y}" class="meta" {FONT} font-size="11">{esc(language)}</text>')
    if info:
        parts.append(f'<g transform="translate({WIDTH-PAD-52},{foot_y-11}) scale(0.8)" class="meta">{STAR_ICON}</g>')
        parts.append(f'<text x="{WIDTH-PAD-36}" y="{foot_y}" class="meta" {FONT} font-size="11">{format_number(stars)}</text>')

    parts.append("</svg>")
    return "\n".join(parts)


def slug(repo: str) -> str:
    return repo.split("/")[-1].lower().replace(".", "-")
