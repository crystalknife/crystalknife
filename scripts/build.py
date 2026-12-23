"""Builds the GitHub profile: every SVG in svg/ and README.md.

Reads profile.json (the words), assets/phoenix.txt (the ASCII phoenix), assets/icons.json
(Simple Icons paths, CC0) and data/contributions.json (written by scripts/fetch_stats.py).
Standard library only. Run: python3 scripts/build.py
"""

from __future__ import annotations

import datetime as dt
import json
import math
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



# ---------------------------------------------------------------- featured research

DIM = '#525252'


def _window(x0: float, y0: float, w: float, h: float, title: str) -> str:
    """A terminal window: panel, title bar with three dots and a path as its title."""
    return (f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" rx="12" fill="{PANEL}" stroke="{LINE}"/>'
            f'<line x1="{x0}" y1="{y0 + 34}" x2="{x0 + w}" y2="{y0 + 34}" stroke="{LINE}"/>'
            + ''.join(f'<circle cx="{x0 + 20 + i * 16}" cy="{y0 + 17}" r="5" fill="{c}"/>' for i, c in enumerate([DIM, INK, AMBER]))
            + f'<text x="{x0 + w / 2}" y="{y0 + 21.5}" text-anchor="middle" font-size="12" fill="{MUTED}">{x(title)}</text>')


def featured(p: dict) -> tuple[str, str]:
    """Featured research: FinRel's published headline numbers and how it grades an agent.

    The numbers come from profile.json ("featured"), copied from the project's results page with the date
    they were read, so the card never claims more than that page shows.
    """
    f = p['featured']
    w, h = 860, 336
    body = _window(24, 16, w - 48, h - 32, f['window'])
    body += (f'<text x="48" y="86" font-size="17" font-weight="700" fill="{INK}">{x(f["title"])}</text>'
             f'<text x="48" y="108" font-size="11.5" fill="{MUTED}">{x(f["subtitle"])}</text>')
    # headline numbers
    for i, s in enumerate(f['stats']):
        sx = 48 + i * 192
        body += (f'<g class="st" style="animation-delay:{.2 + i * .15:.2f}s">'
                 f'<text x="{sx}" y="160" font-size="34" font-weight="700" fill="{AMBER if i == len(f["stats"]) - 1 else INK}">{x(s["value"])}</text>'
                 f'<text x="{sx}" y="180" font-size="11" fill="{MUTED}">{x(s["label"])}</text></g>')
    # how a trial is graded: a pipeline with a pulse running through it
    steps = f['pipeline']
    n = len(steps)
    bw, gap, y0 = 112, (w - 96 - n * 112) / (n - 1), 214
    for i, s in enumerate(steps):
        bx = 48 + i * (bw + gap)
        last = i == n - 1
        body += (f'<rect x="{bx:.1f}" y="{y0}" width="{bw}" height="34" rx="8" fill="{BG}" stroke="{AMBER if last else LINE}"/>'
                 f'<text x="{bx + bw / 2:.1f}" y="{y0 + 21.5}" text-anchor="middle" font-size="11" fill="{AMBER if last else INK}">{x(s)}</text>')
        if not last:
            ax = bx + bw
            body += (f'<line x1="{ax + 3:.1f}" y1="{y0 + 17}" x2="{ax + gap - 4:.1f}" y2="{y0 + 17}" stroke="{DIM}"/>'
                     f'<path d="M{ax + gap - 8:.1f} {y0 + 13} L{ax + gap - 3:.1f} {y0 + 17} L{ax + gap - 8:.1f} {y0 + 21}" fill="none" stroke="{DIM}"/>')
    track = w - 96 - bw
    body += (f'<line x1="{48 + bw / 2}" y1="{y0 + 44}" x2="{w - 48 - bw / 2}" y2="{y0 + 44}" stroke="{LINE}" stroke-dasharray="2 4"/>'
             f'<circle class="pulse" cx="{48 + bw / 2}" cy="{y0 + 44}" r="3" fill="{SAGE}"/>')
    body += (f'<text x="48" y="282" font-size="11.5" fill="{INK}">{x(f["note"])}</text>'
             f'<text x="48" y="302" font-size="10.5" fill="{MUTED}">{x(f["source"])}</text>')
    style = (f'text {{ font-family: {SANS}; }}'
             '.st { opacity: 0; animation: in .5s ease forwards; } @keyframes in { to { opacity: 1; } }'
             f'.pulse {{ animation: run 4s cubic-bezier(.5,0,.5,1) infinite; }} @keyframes run {{ 0% {{ transform: translateX(0); opacity: 0; }} '
             f'8% {{ opacity: 1; }} 85% {{ opacity: 1; }} 100% {{ transform: translateX({track:.0f}px); opacity: 0; }} }}'
             '@media (prefers-reduced-motion: reduce) { .st { opacity: 1; } .pulse { display: none; } }')
    alt = (f'{f["title"]}' + ('' if f['title'].endswith('?') else '.') + ' ' + ', '.join(f'{s["value"]} {s["label"]}' for s in f['stats'])
           + '. Each trial goes: ' + ' to '.join(steps) + f'. {f["note"]} {f["source"]}')
    return frame(w, h, body, alt, style), alt


# ---------------------------------------------------------------- technical expertise


def expertise(p: dict) -> tuple[str, str]:
    groups = p['expertise']
    certs = p.get('certifications', [])
    w = 860
    lines = []                                   # (area or '', text) after wrapping to the width
    for g in groups:
        text, row = '', []
        for item in g['items']:
            cand = (text + ' · ' + item) if text else item
            if len(cand) * 7.0 > 560:
                row.append(text)
                text = item
            else:
                text = cand
        row.append(text)
        lines += [(g['area'] if i == 0 else '', t) for i, t in enumerate(row)]
    rows = ''
    y = 16 + 34 + 32
    for i, (area, text) in enumerate(lines):
        if area and i:
            y += 6
        rows += (f'<g class="ex" style="animation-delay:{i * 70}ms">'
                 + (f'<text x="48" y="{y}" font-size="12" font-weight="700" fill="{AMBER}">{x(area)}</text>' if area else '')
                 + f'<text x="236" y="{y}" font-size="12" fill="{INK}">{x(text)}</text></g>')
        y += 24
    if certs:
        y += 8
        rows += f'<line x1="48" y1="{y - 14}" x2="{w - 48}" y2="{y - 14}" stroke="{LINE}" stroke-dasharray="3 4"/>'
        rows += f'<text x="48" y="{y + 4}" font-size="12" font-weight="700" fill="{SAGE}">Certified</text>'
        for c in certs:
            rows += f'<text x="236" y="{y + 4}" font-size="11.5" fill="{MUTED}">{x(c)}</text>'
            y += 20
    h = y + 22
    body = _window(24, 16, w - 48, h - 32, p.get('expertise_title', '~/skills/expertise')) + rows
    style = f'text {{ font-family: {SANS}; }}' '.ex { opacity: 0; animation: in .4s ease forwards; } @keyframes in { to { opacity: 1; } }'
    alt = 'Technical expertise. ' + '. '.join(f'{g["area"]}: ' + ', '.join(g['items']) for g in groups)
    if certs:
        alt += '. Certified: ' + '; '.join(certs)
    return frame(w, h, body, alt, style), alt


# ---------------------------------------------------------------- find me on

SOCIAL_ICONS = {
    'instagram': f'<g transform="translate(-16,-16) scale(1.3333)"><path d="M7.0301.084c-1.2768.0602-2.1487.264-2.911.5634-.7888.3075-1.4575.72-2.1228 1.3877-.6652.6677-1.075 1.3368-1.3802 2.127-.2954.7638-.4956 1.6365-.552 2.914-.0564 1.2775-.0689 1.6882-.0626 4.947.0062 3.2586.0206 3.6671.0825 4.9473.061 1.2765.264 2.1482.5635 2.9107.308.7889.72 1.4573 1.388 2.1228.6679.6655 1.3365 1.0743 2.1285 1.38.7632.295 1.6361.4961 2.9134.552 1.2773.056 1.6884.069 4.9462.0627 3.2578-.0062 3.668-.0207 4.9478-.0814 1.28-.0607 2.147-.2652 2.9098-.5633.7889-.3086 1.4578-.72 2.1228-1.3881.665-.6682 1.0745-1.3378 1.3795-2.1284.2957-.7632.4966-1.636.552-2.9124.056-1.2809.0692-1.6898.063-4.948-.0063-3.2583-.021-3.6668-.0817-4.9465-.0607-1.2797-.264-2.1487-.5633-2.9117-.3084-.7889-.72-1.4568-1.3876-2.1228C21.2982 1.33 20.628.9208 19.8378.6165 19.074.321 18.2017.1197 16.9244.0645 15.6471.0093 15.236-.005 11.977.0014 8.718.0076 8.31.0215 7.0301.0839m.1402 21.6932c-1.17-.0509-1.8053-.2453-2.2287-.408-.5606-.216-.96-.4771-1.3819-.895-.422-.4178-.6811-.8186-.9-1.378-.1644-.4234-.3624-1.058-.4171-2.228-.0595-1.2645-.072-1.6442-.079-4.848-.007-3.2037.0053-3.583.0607-4.848.05-1.169.2456-1.805.408-2.2282.216-.5613.4762-.96.895-1.3816.4188-.4217.8184-.6814 1.3783-.9003.423-.1651 1.0575-.3614 2.227-.4171 1.2655-.06 1.6447-.072 4.848-.079 3.2033-.007 3.5835.005 4.8495.0608 1.169.0508 1.8053.2445 2.228.408.5608.216.96.4754 1.3816.895.4217.4194.6816.8176.9005 1.3787.1653.4217.3617 1.056.4169 2.2263.0602 1.2655.0739 1.645.0796 4.848.0058 3.203-.0055 3.5834-.061 4.848-.051 1.17-.245 1.8055-.408 2.2294-.216.5604-.4763.96-.8954 1.3814-.419.4215-.8181.6811-1.3783.9-.4224.1649-1.0577.3617-2.2262.4174-1.2656.0595-1.6448.072-4.8493.079-3.2045.007-3.5825-.006-4.848-.0608M16.953 5.5864A1.44 1.44 0 1 0 18.39 4.144a1.44 1.44 0 0 0-1.437 1.4424M5.8385 12.012c.0067 3.4032 2.7706 6.1557 6.173 6.1493 3.4026-.0065 6.157-2.7701 6.1506-6.1733-.0065-3.4032-2.771-6.1565-6.174-6.1498-3.403.0067-6.156 2.771-6.1496 6.1738M8 12.0077a4 4 0 1 1 4.008 3.9921A3.9996 3.9996 0 0 1 8 12.0077" fill="#E4405F"/></g>',
    'in': '<rect x="-17" y="-17" width="34" height="34" rx="7" fill="#0A66C2"/>'
          f'<text x="0" y="7.5" text-anchor="middle" font-family="{SANS}" font-size="21" font-weight="700" fill="#ffffff">in</text>',
    'mail': f'<rect x="-17" y="-12" width="34" height="24" rx="4" fill="none" stroke="{INK}" stroke-width="2.2"/>'
            f'<path d="M-15 -9 L0 3 L15 -9" fill="none" stroke="{INK}" stroke-width="2.2" stroke-linejoin="round"/>',
    'globe': f'<circle r="15" fill="none" stroke="{AMBER}" stroke-width="2.2"/><ellipse rx="6.5" ry="15" fill="none" stroke="{AMBER}" stroke-width="2.2"/>'
             f'<line x1="-15" y1="0" x2="15" y2="0" stroke="{AMBER}" stroke-width="2.2"/>',
    'chart': f'<rect x="-14" y="2" width="7" height="13" rx="1.5" fill="{AMBER}"/><rect x="-3.5" y="-6" width="7" height="21" rx="1.5" fill="{AMBER}"/>'
             f'<rect x="7" y="-14" width="7" height="29" rx="1.5" fill="{SAGE}"/>',
}


def findme_heading(p: dict) -> str:
    w, h = 860, 64
    t = p.get('findme_title', 'Find me on')
    body = (f'<text x="{w / 2}" y="40" text-anchor="middle" font-family="{SANS}" font-size="22" font-weight="700" fill="{INK}">{x(t)}</text>'
            f'<line x1="{w / 2 - 150}" y1="32" x2="{w / 2 - 82}" y2="32" stroke="{AMBER}" stroke-opacity=".6"/>'
            f'<line x1="{w / 2 + 82}" y1="32" x2="{w / 2 + 150}" y2="32" stroke="{AMBER}" stroke-opacity=".6"/>')
    return frame(w, h, body, t)


def social(b: dict) -> str:
    w, h = 124, 96
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{x(b["label"])}">'
            f'<title>{x(b["label"])}</title>'
            f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="14" fill="{PANEL}" stroke="{LINE}"/>'
            f'<g transform="translate({w / 2},38)">{SOCIAL_ICONS[b["icon"]]}</g>'
            f'<text x="{w / 2}" y="80" text-anchor="middle" font-family="{SANS}" font-size="11.5" fill="{INK}">{x(b["label"])}</text></svg>\n')

# ---------------------------------------------------------------- README


def readme(p: dict, alts: dict) -> str:
    buttons = '\n'.join(
        f'<a href="{x(b["url"])}"><img src="./svg/button-{i}.svg" height="40" alt="{x(b["label"])}" /></a>'
        for i, b in enumerate(p['buttons'])
    )
    plaque = ('<p align="center">\n  <img src="./svg/plaque.svg" width="860" alt="' + x(alts['plaque']) + '" />\n</p>\n\n'
              if alts.get('plaque') else '')
    def card(name, key):
        return f'<p align="center">\n  <img src="./svg/{name}.svg" width="860" alt="{x(alts[key])}" />\n</p>\n\n'
    socials = '\n'.join(
        f'<a href="{x(b["url"])}"><img src="./svg/social-{i}.svg" height="96" alt="{x(b["label"])}" /></a>'
        for i, b in enumerate(p['buttons'])
    )
    return (f'''<!-- Generated by scripts/build.py from profile.json. Edit those, not this file; it is rewritten on every build. -->
<p align="center">
  <a href="https://{x(p["website"])}/"><img src="./svg/banner.svg" width="860" alt="{x(alts["banner"])}" /></a>
</p>

''' + plaque + card('heatmap', 'heatmap') + f'<p align="center">\n  <a href="{x(p["featured"]["url"])}"><img src="./svg/featured.svg" width="860" alt="{x(alts["featured"])}" /></a>\n</p>\n\n' + card('toolbox', 'toolbox')
            + card('expertise', 'expertise') + card('workmap', 'map') + f'''<p align="center">
  <img src="./svg/findme.svg" width="860" alt="{x(p.get('findme_title', 'Find me on'))}" />
</p>

<p align="center">
{socials}
</p>

<p align="center"><sub>Built by <code>scripts/build.py</code>; the activity map refreshes every day through GitHub Actions. Logos from <a href="https://simpleicons.org/">Simple Icons</a> (CC0).</sub></p>
''')


def main() -> None:
    p = json.loads((ROOT / 'profile.json').read_text())
    SVG.mkdir(exist_ok=True)
    for old in SVG.glob('*.svg'):
        old.unlink()
    alts = {}
    for name, fn, key in [('workmap', workmap, 'map'), ('heatmap', heatmap, 'heatmap'), ('toolbox', toolbox, 'toolbox'),
                          ('featured', featured, 'featured'), ('expertise', expertise, 'expertise')]:
        svg, alt = fn(p)
        (SVG / f'{name}.svg').write_text(svg)
        alts[key] = alt
    for i, b in enumerate(p['buttons']):
        (SVG / f'social-{i}.svg').write_text(social(b))
    (SVG / 'findme.svg').write_text(findme_heading(p))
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
