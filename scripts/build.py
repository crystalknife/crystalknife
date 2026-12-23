"""Builds the GitHub profile: every SVG in svg/ and README.md.

Reads profile.json (the words), assets/phoenix.txt (the ASCII phoenix), assets/icons.json
(Simple Icons paths, CC0) and data/contributions.json (written by scripts/fetch_stats.py).
Standard library only. Run: python3 scripts/build.py
"""

from __future__ import annotations

import datetime as dt
import json
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SVG = ROOT / 'svg'

# Palette, shared with the portfolio's Film page: deep green-black, amber, yellow, sage.
BG = '#0a0a0a'
PANEL = '#141414'
LINE = '#2a2a2a'
INK = '#f5f5f5'
MUTED = '#a3a3a3'
AMBER = '#22c55e'   # green: titles, borders, accents (palette: black, white, green; no red)
YELLOW = '#4ade80'   # lighter green: highlights
SAGE = '#86efac'
# Every card's text is set in JetBrains Mono (SIL OFL, assets/fonts). SVGs shown as images can't load
# web fonts, so small subsets of the regular and bold weights are embedded in each SVG by with_font().
DISPLAY = "'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"
MONO = DISPLAY
SANS = DISPLAY
FONT_FILES = {400: ROOT / 'assets/fonts/JetBrainsMono-400.subset.woff2',
              700: ROOT / 'assets/fonts/JetBrainsMono-700.subset.woff2'}


def with_font(svg: str) -> str:
    """Embed JetBrains Mono (regular and bold) in an SVG, right after its opening tag."""
    import base64
    faces = ''.join(
        f"@font-face {{ font-family: 'JetBrains Mono'; font-weight: {wt}; "
        f"src: url(data:font/woff2;base64,{base64.b64encode(f.read_bytes()).decode()}) format('woff2'); }}"
        for wt, f in FONT_FILES.items())
    end = svg.index('>', svg.index('<svg')) + 1
    return svg[:end] + f'<style>{faces}</style>' + svg[end:]

REDUCED = '@media (prefers-reduced-motion: reduce) { * { animation: none !important; } }'


def x(s: str) -> str:
    return escape(str(s), quote=True)


def frame(w: int, h: int, body: str, title: str, style: str = '') -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        f'role="img" aria-label="{x(title)}">\n<title>{x(title)}</title>\n'
        f'<style>{style} {REDUCED}</style>\n'
        f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="14" fill="{BG}" stroke="{LINE}"/>\n'
        f'{body}\n</svg>\n'
    )


# ---------------------------------------------------------------- work map

PROJECT_COLORS = [AMBER, INK, SAGE, '#a3a3a3', YELLOW, '#d4d4d4']


def workmap(p: dict) -> tuple[str, str]:
    m = p['map']
    projects = m['projects']
    skills: dict[str, int] = {}
    for pr in projects:
        for u in pr['uses']:
            skills[u] = skills.get(u, 0) + 1
    order = sorted(skills, key=lambda k: (-skills[k], k))
    w = 860
    row_h = 25
    top = 74
    span = len(order) * row_h
    p_gap = (span - 38) / max(1, len(projects) - 1)
    h = top + span + 24
    # project nodes on the left
    pnodes = {}
    out = []
    for i, pr in enumerate(projects):
        y = top + i * p_gap
        c = PROJECT_COLORS[i % len(PROJECT_COLORS)]
        pnodes[pr['name']] = (262, y + 19, c)
        out.append(
            f'<g class="pn" style="animation-delay:{i * 80}ms">'
            f'<rect x="24" y="{y:.1f}" width="238" height="38" rx="10" fill="{PANEL}" stroke="{c}" stroke-opacity=".55"/>'
            f'<circle cx="40" cy="{y + 19:.1f}" r="5" fill="{c}"/>'
            f'<text x="54" y="{y + 16:.1f}" class="pt">{x(pr["name"])}</text>'
            f'<text x="54" y="{y + 30:.1f}" class="ps">{x(pr["tag"])}</text></g>'
        )
    # skill nodes on the right, two columns
    snodes = {}
    for j, sk in enumerate(order):
        sx = 640
        sy = top + 12 + j * row_h
        snodes[sk] = (sx, sy)
        r = 4 + skills[sk] * 1.3
        out.append(
            f'<g class="sn" style="animation-delay:{300 + j * 40}ms">'
            f'<circle cx="{sx}" cy="{sy}" r="{r:.1f}" fill="{PANEL}" stroke="{AMBER}" stroke-width="1.4"/>'
            f'<text x="{sx + r + 8:.1f}" y="{sy + 4}" class="st">{x(sk)}</text>'
            f'<text x="{sx}" y="{sy + 3.5}" text-anchor="middle" class="sc">{skills[sk]}</text></g>'
        )
    # links
    links = []
    k = 0
    for pr in projects:
        px, py, c = pnodes[pr['name']]
        for u in pr['uses']:
            sx, sy = snodes[u]
            r = 4 + skills[u] * 1.3
            ex = sx - r - 2
            mid = (px + ex) / 2
            links.append(
                f'<path class="ln" style="animation-delay:{200 + k * 25}ms" d="M{px} {py:.1f} C {mid:.0f} {py:.1f}, {mid:.0f} {sy}, {ex:.1f} {sy}" '
                f'fill="none" stroke="{c}" stroke-width="1.3" stroke-opacity=".5" pathLength="1"/>'
            )
            k += 1
    style = (
        f'.pt {{ font: 700 12px {SANS}; fill: {INK}; }} .ps {{ font: 10px {MONO}; fill: {MUTED}; }}'
        f'.st {{ font: 11.5px {SANS}; fill: {INK}; }} .sc {{ font: 700 8px {SANS}; fill: {AMBER}; }}'
        '.pn, .sn { opacity: 0; animation: in .45s ease forwards; }'
        '.ln { stroke-dasharray: 1; stroke-dashoffset: 1; animation: draw 1.2s ease forwards; }'
        '@keyframes in { to { opacity: 1; } } @keyframes draw { to { stroke-dashoffset: 0; } }'
    )
    body = (
        f'<text x="24" y="34" font-family="{MONO}" font-size="13" font-weight="700" fill="{AMBER}">{x(m["title"])}</text>'
        f'<text x="24" y="54" font-family="{SANS}" font-size="11" fill="{MUTED}">Each line joins a project to a tool it uses. '
        'The number in a circle counts the projects that use it.</text>'
        + ''.join(links) + ''.join(out)
    )
    alt = m['title'] + '. ' + '; '.join(f'{pr["name"]}: ' + ', '.join(pr['uses']) for pr in projects)
    return frame(w, h, body, alt, style), alt


# ---------------------------------------------------------------- heatmap


def heatmap(p: dict) -> tuple[str, str]:
    path = ROOT / 'data/contributions.json'
    data = json.loads(path.read_text()) if path.exists() else None
    w, h = 860, 172
    cell, gap = 12, 3
    left, top = 44, 46
    levels = {'NONE': '#1a1a1a', 'FIRST_QUARTILE': '#14532d', 'SECOND_QUARTILE': '#15803d',
              'THIRD_QUARTILE': AMBER, 'FOURTH_QUARTILE': SAGE}   # busiest days in the brightest green, as in the banner city
    cells, months = [], []
    if data:
        weeks = data['weeks'][-53:]
        last_month = None
        for wi, week in enumerate(weeks):
            for day in week:
                d = dt.date.fromisoformat(day['date'])
                wd = (d.weekday() + 1) % 7  # Sunday first, like GitHub
                c = levels.get(day['level'], levels['NONE'])
                n = day['count']
                tip = f'{n} contribution{"" if n == 1 else "s"} on {d:%a %d %b %Y}' if n else f'No contributions on {d:%a %d %b %Y}'
                cells.append(
                    f'<rect class="c" style="animation-delay:{wi * 14}ms" x="{left + wi * (cell + gap)}" '
                    f'y="{top + wd * (cell + gap)}" width="{cell}" height="{cell}" rx="2.5" fill="{c}"><title>{tip}</title></rect>'
                )
                if wd == 0 and d.month != last_month and d.day <= 7:
                    months.append(f'<text x="{left + wi * (cell + gap)}" y="{top - 8}" class="m">{d:%b}</text>')
                    last_month = d.month
        total = data['total']
        headline = f'Activity map · {total:,} contributions in the last year'
    else:
        for wi in range(53):
            for wd in range(7):
                cells.append(
                    f'<rect x="{left + wi * (cell + gap)}" y="{top + wd * (cell + gap)}" width="{cell}" height="{cell}" rx="2.5" fill="{levels["NONE"]}"/>'
                )
        headline = 'Activity map · updated every day'
    days = ''.join(
        f'<text x="{left - 10}" y="{top + i * (cell + gap) + 10}" class="m" text-anchor="end">{d}</text>'
        for i, d in [(1, 'Mon'), (3, 'Wed'), (5, 'Fri')]
    )
    legend_x = w - 24 - 5 * (cell + gap) - 70
    legend = (
        f'<text x="{legend_x}" y="{h - 14}" class="m">Less</text>'
        + ''.join(
            f'<rect x="{legend_x + 30 + i * (cell + gap)}" y="{h - 24}" width="{cell}" height="{cell}" rx="2.5" fill="{c}"/>'
            for i, c in enumerate(levels.values())
        )
        + f'<text x="{legend_x + 34 + 5 * (cell + gap)}" y="{h - 14}" class="m">More</text>'
    )
    style = (
        f'.m {{ font: 10px {SANS}; fill: {MUTED}; }}'
        '.c { opacity: 0; animation: in .4s ease forwards; } @keyframes in { to { opacity: 1; } }'
    )
    body = (
        f'<text x="24" y="26" font-family="{SANS}" font-size="13" font-weight="700" fill="{INK}">{x(headline)}</text>'
        f'<text x="{w - 24}" y="26" text-anchor="end" font-family="{MONO}" font-size="11" fill="{MUTED}">github.com/{x(p["handle"])}</text>'
        + ''.join(months) + days + ''.join(cells) + legend
    )
    return frame(w, h, body, headline, style), headline


# ---------------------------------------------------------------- toolbox


def luminance(hexcolor: str) -> float:
    r, g, b = (int(hexcolor[i:i + 2], 16) / 255 for i in (0, 2, 4))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def toolbox(p: dict) -> tuple[str, str]:
    icons = json.loads((ROOT / 'assets/icons.json').read_text())
    slugs = p['toolbox']
    per_row = 8
    w = 860
    tile_w, tile_h = 96, 72
    gap = (w - 48 - per_row * tile_w) / (per_row - 1)
    rows = (len(slugs) + per_row - 1) // per_row
    h = 56 + rows * (tile_h + 12) + 10
    tiles = []
    for i, slug in enumerate(slugs):
        ic = icons[slug]
        col, row = i % per_row, i // per_row
        tx = 24 + col * (tile_w + gap)
        ty = 50 + row * (tile_h + 12)
        color = '#' + ic['hex'] if luminance(ic['hex']) > 0.28 else INK
        tiles.append(
            f'<g class="t" style="animation-delay:{i * 40}ms" transform="translate({tx:.1f},{ty})">'
            f'<rect width="{tile_w}" height="{tile_h}" rx="10" fill="{PANEL}" stroke="{LINE}"/>'
            f'<g transform="translate({tile_w / 2 - 13:.1f},12) scale(1.0833)"><path d="{ic["path"]}" fill="{color}"/></g>'
            f'<text x="{tile_w / 2}" y="{tile_h - 12}" text-anchor="middle" class="l">{x(ic["title"])}</text></g>'
        )
    style = (
        f'.l {{ font: 9px {SANS}; fill: {MUTED}; }}'
        '.t { opacity: 0; animation: in .45s ease forwards; } @keyframes in { to { opacity: 1; } }'
    )
    body = (
        f'<text x="24" y="30" font-family="{MONO}" font-size="13" font-weight="700" fill="{AMBER}">{x(p["toolbox_title"])}</text>'
        + ''.join(tiles)
    )
    alt = p['toolbox_title'] + ': ' + ', '.join(icons[s]['title'] for s in slugs)
    return frame(w, h, body, alt, style), alt


# ---------------------------------------------------------------- buttons

GLYPHS = {
    'globe': '<circle cx="0" cy="0" r="7" fill="none" stroke="currentColor" stroke-width="1.5"/>'
             '<ellipse cx="0" cy="0" rx="3" ry="7" fill="none" stroke="currentColor" stroke-width="1.5"/>'
             '<line x1="-7" y1="0" x2="7" y2="0" stroke="currentColor" stroke-width="1.5"/>',
    'in': '<rect x="-7" y="-7" width="14" height="14" rx="3" fill="currentColor"/>'
          f'<text x="0" y="4" text-anchor="middle" font-family="{SANS}" font-size="8" font-weight="700" fill="{BG}">in</text>',
    'mail': '<rect x="-7.5" y="-5.5" width="15" height="11" rx="2" fill="none" stroke="currentColor" stroke-width="1.5"/>'
            '<path d="M-7 -4.5 L0 1 L7 -4.5" fill="none" stroke="currentColor" stroke-width="1.5"/>',
    'chart': '<rect x="-6" y="0" width="3" height="6" fill="currentColor"/><rect x="-1.5" y="-4" width="3" height="10" fill="currentColor"/>'
             '<rect x="3" y="-7" width="3" height="13" fill="currentColor"/>',
}


def button(b: dict) -> str:
    w = int(70 + len(b['label']) * 8.1)
    h = 40
    stub = 42
    shape = (
        f'M8 0.5 H{w - 8} A7.5 7.5 0 0 1 {w - 0.5} 8 V14 A6 6 0 0 0 {w - 0.5} 26 V32 A7.5 7.5 0 0 1 {w - 8} 39.5 '
        f'H8 A7.5 7.5 0 0 1 0.5 32 V26 A6 6 0 0 0 0.5 14 V8 A7.5 7.5 0 0 1 8 0.5 Z'
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{x(b["label"])}">'
        f'<title>{x(b["label"])}</title>'
        f'<path d="{shape}" fill="{BG}" stroke="{AMBER}" stroke-opacity=".55"/>'
        f'<line x1="{stub}" y1="7" x2="{stub}" y2="33" stroke="{AMBER}" stroke-opacity=".5" stroke-dasharray="2 3"/>'
        f'<g transform="translate({stub / 2 + 1},20)" color="{YELLOW}" style="color:{YELLOW}">{GLYPHS[b["icon"]]}</g>'
        f'<text x="{stub + 12}" y="25" font-family="{SANS}" font-size="13" fill="{INK}">{x(b["label"])}</text></svg>\n'
    )


# ---------------------------------------------------------------- README


def readme(p: dict, alts: dict) -> str:
    buttons = '\n'.join(
        f'<a href="{x(b["url"])}"><img src="./svg/button-{i}.svg" height="40" alt="{x(b["label"])}" /></a>'
        for i, b in enumerate(p['buttons'])
    )
    plaque = ('<p align="center">\n  <img src="./svg/plaque.svg" width="860" alt="' + x(alts['plaque']) + '" />\n</p>\n\n'
              if alts.get('plaque') else '')
    return f'''<!-- Generated by scripts/build.py from profile.json. Edit those, not this file; it is rewritten on every build. -->
<p align="center">
  <a href="https://{x(p["website"])}/"><img src="./svg/banner.svg" width="860" alt="{x(alts["banner"])}" /></a>
</p>

{plaque}<p align="center">
  <img src="./svg/workmap.svg" width="860" alt="{x(alts["map"])}" />
</p>

<p align="center">
  <img src="./svg/toolbox.svg" width="860" alt="{x(alts["toolbox"])}" />
</p>

<p align="center">
  <img src="./svg/heatmap.svg" width="860" alt="{x(alts["heatmap"])}" />
</p>

<p align="center">
{buttons}
</p>

<p align="center"><sub>Built by <code>scripts/build.py</code>; the activity map refreshes every day through GitHub Actions. Logos from <a href="https://simpleicons.org/">Simple Icons</a> (CC0).</sub></p>
'''


def main() -> None:
    p = json.loads((ROOT / 'profile.json').read_text())
    SVG.mkdir(exist_ok=True)
    for old in SVG.glob('*.svg'):
        old.unlink()
    alts = {}
    for name, fn, key in [('workmap', workmap, 'map'), ('heatmap', heatmap, 'heatmap'), ('toolbox', toolbox, 'toolbox')]:
        svg, alt = fn(p)
        (SVG / f'{name}.svg').write_text(svg)
        alts[key] = alt
    for i, b in enumerate(p['buttons']):
        (SVG / f'button-{i}.svg').write_text(button(b))
    import banner  # noqa: E402  (same folder)
    pl, pl_alt = banner.plaque(p)
    alts['plaque'] = pl_alt
    style = p.get('banner_style', 'painting')
    if style == 'core':
        # Name, roles, a terminal of real facts and the last year of contributions as a 3D city.
        svg, alts['banner'] = banner.core(p)
        (SVG / 'banner.svg').write_text(svg)
        alts['plaque'] = None
    elif style == 'hero':
        # Name, target roles and an animated agent run; the plate is part of it.
        svg, alts['banner'] = banner.hero(p)
        (SVG / 'banner.svg').write_text(svg)
        alts['plaque'] = None
    elif style == 'ascii':
        # One piece: the ASCII art with the name plate built in. "painting" in profile.json switches back.
        svg, alts['banner'] = banner.ascii_banner(p)
        (SVG / 'banner.svg').write_text(svg)
        alts['plaque'] = None
    else:
        alts['banner'] = ('A Renaissance-style painting in the manner of The Creation of Adam: a curly-haired young man '
                          'with headphones, a smartwatch and a laptop reaches toward robed women who stand for modern AI, '
                          'carried on glowing ribbons; a spark pulses between their fingertips.')
        (SVG / 'banner.svg').write_text(banner.banner(alts['banner']))
        (SVG / 'plaque.svg').write_text(pl)
    for f in SVG.glob('*.svg'):
        f.write_text(with_font(f.read_text()))
    (ROOT / 'README.md').write_text(readme(p, alts))
    print('built', len(list(SVG.glob('*.svg'))), 'SVGs and README.md')


if __name__ == '__main__':
    main()
