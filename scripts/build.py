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
BG = '#0b0f0d'
PANEL = '#111815'
LINE = '#23302a'
INK = '#e8ece9'
MUTED = '#8b9a92'
AMBER = '#e3a04a'
YELLOW = '#f2c42b'
SAGE = '#8fb5a2'
MONO = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"
SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"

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


# ---------------------------------------------------------------- hero

PHOENIX = (
    '<g fill="url(#fire)">'
    '<path d="M44 44 C 30 46, 16 56, 2 70 C 18 62, 30 58, 46 50 Z"/>'
    '<path d="M44 46 C 30 54, 22 66, 14 78 C 28 68, 36 60, 48 52 Z" opacity="0.85"/>'
    '<path d="M46 42 C 32 40, 18 44, 4 52 C 20 50, 32 48, 46 47 Z" opacity="0.7"/></g>'
    '<path class="wb" d="M62 40 C 56 24, 44 10, 30 4 C 40 16, 44 26, 46 36 Z" fill="url(#wing)" opacity="0.6"/>'
    '<path d="M42 46 C 50 36, 70 32, 84 36 C 92 38, 94 44, 88 48 C 76 54, 56 54, 42 46 Z" fill="url(#fire)"/>'
    '<circle cx="92" cy="36" r="8" fill="url(#fire)"/>'
    '<path d="M90 29 C 92 20, 98 16, 104 14 C 100 20, 98 24, 97 30 Z" fill="#ffb12e"/>'
    '<path d="M99 34 L 112 37 L 99 40 Z" fill="#ffd25a"/>'
    '<circle cx="94" cy="34.5" r="1.6" fill="#3b0a0a"/>'
    '<path class="wf" d="M64 40 C 60 22, 50 6, 36 0 C 44 14, 46 26, 48 38 C 52 34, 58 36, 64 40 Z" fill="url(#wing)"/>'
)


def hero(p: dict) -> tuple[str, str]:
    h_ = p['hero']
    w, h = 860, 300
    bar = 26
    n = len(h_['roles'])
    period = n * 2.6
    roles = []
    for i, role in enumerate(h_['roles']):
        roles.append(
            f'<text class="role" style="animation-delay:{i * 2.6:.1f}s" x="40" y="150">{x(role)}</text>'
        )
    holes = ''.join(
        f'<rect x="{18 + i * 28}" y="{y}" width="12" height="8" rx="2" fill="#1c2420"/>'
        for i in range(30) for y in (9, h - 17)
    )
    embers = ''.join(
        f'<circle class="em" style="animation-delay:{d}ms" cx="{cx}" cy="{cy}" r="{r}" fill="{c}"/>'
        for cx, cy, r, c, d in [(612, 214, 1.6, YELLOW, 0), (640, 226, 1.2, '#ff8a1f', 800), (590, 232, 1.4, YELLOW, 1600),
                                (660, 210, 1.1, '#ff8a1f', 2400), (622, 240, 1.3, YELLOW, 3200)]
    )
    style = (
        f'.scene {{ font: 600 11px {MONO}; fill: {AMBER}; letter-spacing: 2px; }}'
        f'.name {{ font: 800 40px {SANS}; fill: {INK}; letter-spacing: -0.5px; }}'
        f'.lead {{ font: 22px {SANS}; fill: {MUTED}; }}'
        f'.role {{ font: 700 26px {SANS}; fill: {YELLOW}; opacity: 0; animation: cycle {period:.1f}s linear infinite; }}'
        f'.pitch {{ font: 15px {SANS}; fill: {INK}; opacity: .82; }}'
        f'.pill {{ font: 600 12px {SANS}; fill: {INK}; }}'
        f'.edge {{ font: 10px {MONO}; fill: {MUTED}; letter-spacing: 1.5px; }}'
        '.bird { animation: glide 6s ease-in-out infinite; transform-origin: 650px 140px; }'
        '.wf { transform-origin: 64px 40px; animation: flap 1.6s ease-in-out infinite; }'
        '.wb { transform-origin: 62px 40px; animation: flap 1.6s ease-in-out infinite .1s; }'
        '.em { opacity: 0; animation: rise 4s ease-in infinite; }'
        '.dot { animation: pulse 2.2s ease-in-out infinite; }'
        f'@keyframes cycle {{ 0% {{ opacity: 0; transform: translateY(8px); }} '
        f'{100 / n * 0.12:.2f}% {{ opacity: 1; transform: none; }} {100 / n * 0.88:.2f}% {{ opacity: 1; transform: none; }} '
        f'{100 / n:.2f}% {{ opacity: 0; transform: translateY(-8px); }} 100% {{ opacity: 0; }} }}'
        '@keyframes glide { 50% { transform: translate(-10px, -8px) rotate(-2deg); } }'
        '@keyframes flap { 50% { transform: scaleY(.82) rotate(4deg); } }'
        '@keyframes rise { 0% { opacity: 0; transform: none; } 20% { opacity: .9; } 100% { opacity: 0; transform: translate(-14px, -70px); } }'
        '@keyframes pulse { 50% { opacity: .35; } }'
    )
    defs = (
        '<defs>'
        '<linearGradient id="fire" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffd25a"/>'
        '<stop offset=".45" stop-color="#ff8a1f"/><stop offset="1" stop-color="#e0322b"/></linearGradient>'
        '<linearGradient id="wing" x1="0" y1="1" x2=".4" y2="0"><stop offset="0" stop-color="#ff6a1f"/>'
        '<stop offset=".6" stop-color="#ffb12e"/><stop offset="1" stop-color="#fff1b8"/></linearGradient>'
        '<radialGradient id="glow" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#ff8a1f" stop-opacity=".28"/>'
        '<stop offset="1" stop-color="#ff8a1f" stop-opacity="0"/></radialGradient>'
        '<clipPath id="clip"><rect x="0" y="0" width="860" height="300" rx="14"/></clipPath>'
        '</defs>'
    )
    pill_w = 26 + len(h_['status']) * 6.6
    body = (
        defs + '<g clip-path="url(#clip)">'
        f'<rect x="0" y="0" width="{w}" height="{bar}" fill="#050706"/><rect x="0" y="{h - bar}" width="{w}" height="{bar}" fill="#050706"/>'
        + holes
        + '<ellipse cx="650" cy="150" rx="210" ry="120" fill="url(#glow)"/>'
        + f'<g class="bird"><g transform="translate(520,72) scale(2.3)">{PHOENIX}</g></g>'
        + embers
        + f'<text x="40" y="62" class="scene">{x(h_["scene"])}</text>'
        f'<text x="40" y="108" class="name">{x(p["name"])}</text>'
        + ''.join(roles)
        + f'<text x="40" y="188" class="pitch">{x(h_["pitch"][0])}</text>'
        f'<text x="40" y="209" class="pitch">{x(h_["pitch"][1])}</text>'
        f'<rect x="40" y="228" width="{pill_w:.0f}" height="26" rx="13" fill="{PANEL}" stroke="{LINE}"/>'
        f'<circle class="dot" cx="56" cy="241" r="4" fill="{SAGE}"/>'
        f'<text x="68" y="245" class="pill">{x(h_["status"])}</text>'
        f'<text x="{w - 40}" y="{h - 34}" text-anchor="end" class="edge">{x(p["website"])}</text>'
        '</g>'
        f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="14" fill="none" stroke="{LINE}"/>'
    )
    alt = f'{p["name"]}: ' + ', '.join(h_['roles']) + '. ' + ' '.join(h_['pitch']) + ' ' + h_['status']
    return frame(w, h, body, alt, style), alt


# ---------------------------------------------------------------- work map

PROJECT_COLORS = [YELLOW, '#ff8a1f', SAGE, '#7fb8e6', '#d68fd6', '#e0605a']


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
        f'.pt {{ font: 600 12.5px {SANS}; fill: {INK}; }} .ps {{ font: 10.5px {MONO}; fill: {MUTED}; }}'
        f'.st {{ font: 12px {SANS}; fill: {INK}; }} .sc {{ font: 700 8.5px {SANS}; fill: {AMBER}; }}'
        '.pn, .sn { opacity: 0; animation: in .45s ease forwards; }'
        '.ln { stroke-dasharray: 1; stroke-dashoffset: 1; animation: draw 1.2s ease forwards; }'
        '@keyframes in { to { opacity: 1; } } @keyframes draw { to { stroke-dashoffset: 0; } }'
    )
    body = (
        f'<text x="24" y="34" font-family="{MONO}" font-size="12" font-weight="600" fill="{AMBER}">{x(m["title"])}</text>'
        f'<text x="24" y="54" font-family="{SANS}" font-size="11.5" fill="{MUTED}">Each line joins a project to a tool it uses. '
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
    levels = {'NONE': '#18211d', 'FIRST_QUARTILE': '#5b4320', 'SECOND_QUARTILE': '#8f6327',
              'THIRD_QUARTILE': AMBER, 'FOURTH_QUARTILE': YELLOW}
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
        f'<text x="24" y="26" font-family="{SANS}" font-size="13" font-weight="600" fill="{INK}">{x(headline)}</text>'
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
        f'.l {{ font: 10.5px {SANS}; fill: {MUTED}; }}'
        '.t { opacity: 0; animation: in .45s ease forwards; } @keyframes in { to { opacity: 1; } }'
    )
    body = (
        f'<text x="24" y="30" font-family="{MONO}" font-size="12" font-weight="600" fill="{AMBER}">{x(p["toolbox_title"])}</text>'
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
          f'<text x="0" y="4" text-anchor="middle" font-family="{SANS}" font-size="9" font-weight="700" fill="{BG}">in</text>',
    'mail': '<rect x="-7.5" y="-5.5" width="15" height="11" rx="2" fill="none" stroke="currentColor" stroke-width="1.5"/>'
            '<path d="M-7 -4.5 L0 1 L7 -4.5" fill="none" stroke="currentColor" stroke-width="1.5"/>',
    'chart': '<rect x="-6" y="0" width="3" height="6" fill="currentColor"/><rect x="-1.5" y="-4" width="3" height="10" fill="currentColor"/>'
             '<rect x="3" y="-7" width="3" height="13" fill="currentColor"/>',
}


def button(b: dict) -> str:
    w = int(66 + len(b['label']) * 7.3)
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
        f'<text x="{stub + 12}" y="25" font-family="{SANS}" font-size="13" font-weight="600" fill="{INK}">{x(b["label"])}</text></svg>\n'
    )


# ---------------------------------------------------------------- README


def readme(p: dict, alts: dict) -> str:
    buttons = '\n'.join(
        f'<a href="{x(b["url"])}"><img src="./svg/button-{i}.svg" height="40" alt="{x(b["label"])}" /></a>'
        for i, b in enumerate(p['buttons'])
    )
    return f'''<!-- Generated by scripts/build.py from profile.json. Edit those, not this file; it is rewritten on every build. -->
<p align="center">
  <a href="https://{x(p["website"])}/"><img src="./svg/hero.svg" width="860" alt="{x(alts["hero"])}" /></a>
</p>

<p align="center">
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
    for name, fn, key in [('hero', hero, 'hero'), ('workmap', workmap, 'map'), ('heatmap', heatmap, 'heatmap'), ('toolbox', toolbox, 'toolbox')]:
        svg, alt = fn(p)
        (SVG / f'{name}.svg').write_text(svg)
        alts[key] = alt
    for i, b in enumerate(p['buttons']):
        (SVG / f'button-{i}.svg').write_text(button(b))
    import creation  # noqa: E402  (same folder)
    for style in creation.STYLES:
        (SVG / f'creation-{style}.svg').write_text(creation.creation(style, p))
    (ROOT / 'README.md').write_text(readme(p, alts))
    print('built', len(list(SVG.glob('*.svg'))), 'SVGs and README.md')


if __name__ == '__main__':
    main()
