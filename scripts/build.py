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


def dots(y: int = 22) -> str:
    return ''.join(
        f'<circle cx="{22 + i * 16}" cy="{y}" r="5" fill="{c}"/>' for i, c in enumerate(['#e0605a', YELLOW, SAGE])
    )


# ---------------------------------------------------------------- portrait


def portrait(p: dict) -> str:
    lines = (ROOT / 'assets/phoenix.txt').read_text().rstrip('\n').split('\n')
    w, h = 370, 340
    lh = 11.6
    top = 64
    rows = []
    for i, line in enumerate(lines):
        rows.append(
            f'<text class="r" style="animation-delay:{i * 45}ms" x="16" y="{top + i * lh:.1f}" '
            f'xml:space="preserve">{x(line)}</text>'
        )
    embers = ''.join(
        f'<circle class="e" style="animation-delay:{d}ms" cx="{cx}" cy="{cy}" r="1.4" fill="{YELLOW}"/>'
        for cx, cy, d in [(70, 250, 0), (110, 262, 900), (52, 276, 1700), (140, 240, 2500), (90, 286, 3300)]
    )
    style = (
        f'.r {{ font: 9.6px {MONO}; fill: url(#fire); opacity: 0; animation: in .5s ease forwards; }}'
        f'.e {{ opacity: 0; animation: up 4.2s ease-in infinite; }}'
        '@keyframes in { to { opacity: 1; } }'
        '@keyframes up { 0% { opacity: 0; transform: translateY(0); } 20% { opacity: .9; } '
        '100% { opacity: 0; transform: translateY(-60px); } }'
    )
    body = (
        '<defs><linearGradient id="fire" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0" stop-color="{YELLOW}"/><stop offset=".55" stop-color="#ff8a1f"/>'
        '<stop offset="1" stop-color="#e0322b"/></linearGradient></defs>'
        f'{dots()}<text x="76" y="26" font-family="{MONO}" font-size="11" fill="{MUTED}">~/{x(p["handle"])}/phoenix.txt</text>'
        + ''.join(rows)
        + embers
        + f'<text x="16" y="{h - 18}" font-family="{MONO}" font-size="10.5" fill="{MUTED}">rises, fails, recovers. tested.</text>'
    )
    return frame(w, h, body, 'ASCII-art phoenix, the emblem from my portfolio site', style)


# ---------------------------------------------------------------- info card


def card(p: dict) -> str:
    w, h = 490, 340
    rows = []
    y = 92
    for i, (k, v) in enumerate(p['card']):
        rows.append(
            f'<g class="row" style="animation-delay:{150 + i * 70}ms">'
            f'<text x="24" y="{y}" class="k">{x(k)}</text><text x="112" y="{y}" class="v">{x(v)}</text></g>'
        )
        y += 19.5
    style = (
        f'.k {{ font: 600 12px {MONO}; fill: {AMBER}; }} .v {{ font: 12px {MONO}; fill: {INK}; }}'
        '.row { opacity: 0; animation: in .45s ease forwards; }'
        '.cur { animation: blink 1.1s steps(1) infinite; }'
        '@keyframes in { to { opacity: 1; } } @keyframes blink { 50% { opacity: 0; } }'
    )
    body = (
        f'{dots()}'
        f'<text x="24" y="58" font-family="{MONO}" font-size="14" font-weight="700" fill="{YELLOW}">bala</text>'
        f'<text x="62" y="58" font-family="{MONO}" font-size="14" fill="{MUTED}">@{x(p["handle"])}</text>'
        f'<text x="200" y="58" font-family="{SANS}" font-size="13" fill="{INK}" font-weight="600">{x(p["name"])}</text>'
        f'<line x1="24" y1="70" x2="{w - 24}" y2="70" stroke="{LINE}"/>'
        + ''.join(rows)
        + f'<text x="24" y="{h - 20}" font-family="{MONO}" font-size="12" fill="{SAGE}">$ open {x(p["website"])}</text>'
        f'<rect class="cur" x="{24 + 7.25 * (len(p["website"]) + 7)}" y="{h - 31}" width="7" height="14" fill="{SAGE}"/>'
    )
    return frame(w, h, body, f'{p["name"]}, {p["headline"]}', style)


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
        headline = f'{total:,} contributions in the last year'
    else:
        for wi in range(53):
            for wd in range(7):
                cells.append(
                    f'<rect x="{left + wi * (cell + gap)}" y="{top + wd * (cell + gap)}" width="{cell}" height="{cell}" rx="2.5" fill="{levels["NONE"]}"/>'
                )
        headline = 'Contributions, updated every day'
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


# ---------------------------------------------------------------- work and open-to panels


def work(p: dict) -> tuple[str, str]:
    w, h = 430, 300
    items = []
    y = 66
    for i, pr in enumerate(p['projects']):
        items.append(
            f'<g class="it" style="animation-delay:{i * 90}ms">'
            f'<text x="24" y="{y}" class="n">{x(pr["name"])}</text>'
            f'<text x="{w - 24}" y="{y}" text-anchor="end" class="g">{x(pr["tag"])}</text>'
            f'<text x="24" y="{y + 18}" class="d">{x(pr["line"])}</text></g>'
        )
        y += 46
    style = (
        f'.n {{ font: 600 13px {SANS}; fill: {INK}; }} .g {{ font: 10.5px {MONO}; fill: {AMBER}; }}'
        f'.d {{ font: 11.5px {SANS}; fill: {MUTED}; }}'
        '.it { opacity: 0; animation: in .45s ease forwards; } @keyframes in { to { opacity: 1; } }'
    )
    body = f'<text x="24" y="34" font-family="{MONO}" font-size="12" font-weight="600" fill="{AMBER}">What I\'ve built</text>' + ''.join(items)
    alt = "What I've built: " + '; '.join(f'{pr["name"]} ({pr["tag"]})' for pr in p['projects'])
    return frame(w, h, body, alt, style), alt


def open_to(p: dict) -> tuple[str, str]:
    w, h = 430, 300
    items = []
    y = 74
    for i, role in enumerate(p['open_to']):
        items.append(
            f'<g class="it" style="animation-delay:{i * 90}ms">'
            f'<rect x="24" y="{y - 15}" width="{w - 48}" height="26" rx="13" fill="{PANEL}" stroke="{LINE}"/>'
            f'<circle cx="42" cy="{y - 2}" r="4" fill="{SAGE}"/>'
            f'<text x="56" y="{y + 2}" class="r">{x(role)}</text></g>'
        )
        y += 36
    style = (
        f'.r {{ font: 12.5px {SANS}; fill: {INK}; }}'
        '.it { opacity: 0; animation: in .45s ease forwards; } @keyframes in { to { opacity: 1; } }'
        '.pulse { animation: pulse 2.2s ease-in-out infinite; } @keyframes pulse { 50% { opacity: .35; } }'
    )
    body = (
        f'<circle class="pulse" cx="28" cy="30" r="5" fill="{SAGE}"/>'
        f'<text x="42" y="34" font-family="{MONO}" font-size="12" font-weight="600" fill="{AMBER}">Open to</text>'
        + ''.join(items)
        + f'<text x="24" y="{h - 22}" font-family="{SANS}" font-size="11.5" fill="{MUTED}">{x(p["open_to_note"])}</text>'
    )
    alt = 'Open to: ' + ', '.join(p['open_to']) + '. ' + p['open_to_note']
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
    w = int(52 + len(b['label']) * 7.6)
    h = 40
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{x(b["label"])}">'
        f'<title>{x(b["label"])}</title>'
        f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="20" fill="{BG}" stroke="{LINE}"/>'
        f'<g transform="translate(22,20)" color="{YELLOW}" style="color:{YELLOW}">{GLYPHS[b["icon"]]}</g>'
        f'<text x="38" y="25" font-family="{SANS}" font-size="13" font-weight="600" fill="{INK}">{x(b["label"])}</text></svg>\n'
    )


# ---------------------------------------------------------------- README


def readme(p: dict, alts: dict) -> str:
    buttons = '\n'.join(
        f'<a href="{x(b["url"])}"><img src="./svg/button-{i}.svg" height="40" alt="{x(b["label"])}" /></a>'
        for i, b in enumerate(p['buttons'])
    )
    projects = '\n'.join(f'- **[{pr["name"]}]({pr["url"]})** · {pr["tag"]}: {pr["line"]}' for pr in p['projects'])
    return f'''<!-- Generated by scripts/build.py from profile.json. Edit those, not this file; it is rewritten on every build. -->
<div align="center">

<table>
  <tr>
    <td valign="top"><img src="./svg/portrait.svg" width="370" alt="ASCII-art phoenix, the emblem from my portfolio site" /></td>
    <td valign="top"><img src="./svg/card.svg" width="490" alt="{x(p["name"])}, {x(p["headline"])}" /></td>
  </tr>
</table>

<img src="./svg/heatmap.svg" width="860" alt="{x(alts["heatmap"])}" />

<img src="./svg/toolbox.svg" width="860" alt="{x(alts["toolbox"])}" />

<table>
  <tr>
    <td valign="top"><img src="./svg/work.svg" width="430" alt="{x(alts["work"])}" /></td>
    <td valign="top"><img src="./svg/open-to.svg" width="430" alt="{x(alts["open"])}" /></td>
  </tr>
</table>

{buttons}

</div>

### Projects

{projects}

<sub>Profile built by <code>scripts/build.py</code>; the contribution map refreshes every day through GitHub Actions. Logos from <a href="https://simpleicons.org/">Simple Icons</a> (CC0).</sub>
'''


def main() -> None:
    p = json.loads((ROOT / 'profile.json').read_text())
    SVG.mkdir(exist_ok=True)
    (SVG / 'portrait.svg').write_text(portrait(p))
    (SVG / 'card.svg').write_text(card(p))
    hm, hm_alt = heatmap(p)
    (SVG / 'heatmap.svg').write_text(hm)
    tb, tb_alt = toolbox(p)
    (SVG / 'toolbox.svg').write_text(tb)
    wk, wk_alt = work(p)
    (SVG / 'work.svg').write_text(wk)
    op, op_alt = open_to(p)
    (SVG / 'open-to.svg').write_text(op)
    for old in SVG.glob('button-*.svg'):
        old.unlink()
    for i, b in enumerate(p['buttons']):
        (SVG / f'button-{i}.svg').write_text(button(b))
    alts = {'heatmap': hm_alt, 'toolbox': tb_alt, 'work': wk_alt, 'open': op_alt}
    (ROOT / 'README.md').write_text(readme(p, alts))
    print('built', len(list(SVG.glob('*.svg'))), 'SVGs and README.md')


if __name__ == '__main__':
    main()
