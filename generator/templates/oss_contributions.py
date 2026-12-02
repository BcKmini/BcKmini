"""Open-source contributions card (merged PRs per upstream repository)."""

from generator.utils import resolve_theme, format_number, esc, PR_ICON, STAR_ICON

LIGHT_OVERRIDES = {
    "void": "#ffffff",
    "text_bright": "#1f2328",
    "text_faint": "#6e7781",
    "track": "#eaeef2",
}

FONT = "font-family=\"'JetBrains Mono', monospace\""
ROW_H = 52
HEADER_H = 76
PAD = 24
WIDTH = 860


def generate(config: dict, contributions: list) -> str:
    theme = resolve_theme(config.get("theme", {}))
    oss_cfg = config.get("oss_contributions") or {}
    title = oss_cfg.get("title", "Open Source Contributions")
    rows = [c for c in contributions if c.get("prs", 0) > 0][: oss_cfg.get("max_display", 6)]
    height = HEADER_H + max(len(rows), 1) * ROW_H + 18

    total_prs = sum(c["prs"] for c in rows)
    max_prs = max((c["prs"] for c in rows), default=1)
    orgs = len({c["repo"].split("/")[0].lower() for c in rows})

    accent = theme["synapse_cyan"]
    accent2 = theme["dendrite_violet"]

    style = f"""<style>
      .bg {{ fill: {theme['void']}; }}
      .border {{ stroke: {accent}; }}
      .title {{ fill: {theme['text_bright']}; }}
      .sub {{ fill: {theme['text_faint']}; }}
      .repo {{ fill: {theme['text_bright']}; }}
      .owner {{ fill: {theme['text_faint']}; }}
      .track {{ fill: {theme['star_dust']}; }}
      .icon {{ fill: {theme['text_faint']}; }}
      @media (prefers-color-scheme: light) {{
        .bg {{ fill: {LIGHT_OVERRIDES['void']}; }}
        .title, .repo {{ fill: {LIGHT_OVERRIDES['text_bright']}; }}
        .sub, .owner, .icon {{ fill: {LIGHT_OVERRIDES['text_faint']}; }}
        .track {{ fill: {LIGHT_OVERRIDES['track']}; }}
      }}
    </style>"""

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{height}" viewBox="0 0 {WIDTH} {height}">',
        style,
        '<defs><linearGradient id="oss-bar" x1="0" x2="1" y1="0" y2="0">'
        f'<stop offset="0" stop-color="{accent}"/><stop offset="1" stop-color="{accent2}"/></linearGradient></defs>',
        f'<rect class="bg" width="{WIDTH}" height="{height}" rx="12"/>',
        f'<rect x="1" y="1" width="{WIDTH-2}" height="{height-2}" fill="none" class="border" stroke-width="1" stroke-opacity="0.25" rx="12"/>',
        f'<text x="{PAD}" y="34" class="title" {FONT} font-size="15" font-weight="700">{esc(title)}</text>',
        f'<text x="{PAD}" y="54" class="sub" {FONT} font-size="11">'
        f'{format_number(total_prs)} merged PRs · {len(rows)} repos · {orgs} orgs</text>',
        f'<line x1="0" y1="{HEADER_H-10}" x2="{WIDTH}" y2="{HEADER_H-10}" class="border" stroke-width="1" stroke-opacity="0.15"/>',
    ]

    if not rows:
        parts.append(
            f'<text x="{WIDTH/2}" y="{HEADER_H+30}" text-anchor="middle" class="sub" {FONT} font-size="12">'
            "아직 머지된 PR이 없습니다.</text>"
        )

    bar_x = 430
    bar_w = 230
    for i, c in enumerate(rows):
        y = HEADER_H + i * ROW_H
        owner, _, name = c["repo"].partition("/")
        initial = owner[:1].upper()
        cy = y + ROW_H / 2

        # owner initial badge
        parts.append(f'<circle cx="{PAD+14}" cy="{cy:.1f}" r="14" fill="{accent}" fill-opacity="0.15" stroke="{accent}" stroke-opacity="0.5"/>')
        parts.append(f'<text x="{PAD+14}" y="{cy+4.5:.1f}" text-anchor="middle" fill="{accent}" {FONT} font-size="13" font-weight="700">{esc(initial)}</text>')

        # repo name + label
        label = c.get("label") or ""
        name_y = cy - 3 if label else cy + 4
        parts.append(
            f'<text x="{PAD+40}" y="{name_y:.1f}" {FONT} font-size="13">'
            f'<tspan class="owner">{esc(owner)}/</tspan><tspan class="repo" font-weight="700">{esc(name)}</tspan></text>'
        )
        if label:
            parts.append(f'<text x="{PAD+40}" y="{cy+13:.1f}" class="sub" {FONT} font-size="10.5">{esc(label)}</text>')

        # merged-PR bar
        fill_w = max(bar_w * c["prs"] / max_prs, 6)
        parts.append(f'<rect class="track" x="{bar_x}" y="{cy-4:.1f}" width="{bar_w}" height="8" rx="4"/>')
        parts.append(f'<rect x="{bar_x}" y="{cy-4:.1f}" width="{fill_w:.1f}" height="8" rx="4" fill="url(#oss-bar)"/>')

        # PR count + stars
        parts.append(f'<g transform="translate({bar_x+bar_w+14},{cy-7:.1f}) scale(0.85)" class="icon">{PR_ICON}</g>')
        parts.append(f'<text x="{bar_x+bar_w+30}" y="{cy+4:.1f}" class="repo" {FONT} font-size="12" font-weight="700">{format_number(c["prs"])}</text>')
        if c.get("stars"):
            parts.append(f'<g transform="translate({WIDTH-PAD-62},{cy-7:.1f}) scale(0.85)" fill="{accent2}">{STAR_ICON}</g>')
            parts.append(f'<text x="{WIDTH-PAD}" y="{cy+4:.1f}" text-anchor="end" class="sub" {FONT} font-size="11">{format_number(c["stars"])}</text>')

    parts.append("</svg>")
    return "\n".join(parts)
