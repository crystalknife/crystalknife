"""Builds the banner (svg/banner.svg) and the title plate under it (svg/plaque.svg).

profile.json "banner_style" picks the banner: "ascii" draws the painting as coloured ASCII art
(ascii_banner, from assets/creation-ascii.json), "painting" uses the painting itself (banner).

The banner is my own Creation of Adam artwork (assets/creation.jpg), embedded in an SVG with
light animation on top: a spark between the fingertips, glowing icons, a slow drift and a
passing sheen. Everything moves only for viewers who allow motion.
"""

from __future__ import annotations

import base64
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Points in the original artwork's 1862 x 845 frame.
SRC_W, SRC_H = 1862, 845
SPARK = (696.5, 378)
GLOWS = [  # (x, y, radius, colour, delay in s)
    (1258, 112, 70, '#d8f5e4', 0.0),   # the knot icon on the green ribbon
    (1655, 198, 70, '#6fb0ff', 1.3),   # the code brackets on the blue ribbon
    (1730, 510, 78, '#ff7ad9', 2.6),   # the ribbon icon on the purple drape
    (915, 400, 60, '#ffb067', 3.9),    # the star on the robe
    (175, 735, 70, '#9fe3ff', 5.2),    # the stickers on the laptop
]
MOTES = [(640, 300), (660, 430), (720, 280), (760, 420), (600, 360), (735, 470), (690, 250), (780, 330)]


def x(s) -> str:
    return escape(str(s), quote=True)


def banner(alt: str) -> str:
    data = base64.b64encode((ROOT / 'assets/creation.jpg').read_bytes()).decode()
    sx, sy = SPARK
    glows = ''.join(
        f'<circle class="glow" style="animation-delay:{d}s" cx="{gx}" cy="{gy}" r="{r}" fill="url(#g{i})"/>'
        for i, (gx, gy, r, _c, d) in enumerate(GLOWS)
    )
    grads = ''.join(
        f'<radialGradient id="g{i}"><stop offset="0" stop-color="{c}" stop-opacity=".85"/>'
        f'<stop offset=".45" stop-color="{c}" stop-opacity=".3"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>'
        for i, (_x, _y, _r, c, _d) in enumerate(GLOWS)
    )
    motes = ''.join(
        f'<circle class="mote" style="animation-delay:{i * 0.9:.1f}s" cx="{mx}" cy="{my}" r="{2 + i % 3}" fill="#fff3c4"/>'
        for i, (mx, my) in enumerate(MOTES)
    )
    css = (
        '.art { transform-origin: 931px 422px; animation: drift 26s ease-in-out infinite alternate; }'
        '.glow { mix-blend-mode: screen; opacity: .15; animation: glow 6.5s ease-in-out infinite; }'
        '.spark { transform-origin: SXpx SYpx; animation: spark 2.6s ease-in-out infinite; mix-blend-mode: screen; }'
        '.ring { transform-origin: SXpx SYpx; animation: ring 2.6s ease-out infinite; }'
        '.mote { opacity: 0; animation: mote 7.2s linear infinite; }'
        '.sheen { mix-blend-mode: soft-light; animation: sheen 11s ease-in-out infinite; }'
        '@keyframes drift { from { transform: scale(1); } to { transform: scale(1.035) translate(-8px, -4px); } }'
        '@keyframes glow { 0%, 100% { opacity: .12; } 50% { opacity: .62; } }'
        '@keyframes spark { 0%, 100% { opacity: .55; transform: scale(.8); } 50% { opacity: 1; transform: scale(1.25); } }'
        '@keyframes ring { 0% { opacity: .8; transform: scale(.2); } 100% { opacity: 0; transform: scale(1.6); } }'
        '@keyframes mote { 0% { opacity: 0; transform: translate(0, 0); } 20% { opacity: .85; } 100% { opacity: 0; transform: translate(-18px, -90px); } }'
        '@keyframes sheen { 0% { transform: translateX(-1400px); } 60%, 100% { transform: translateX(2000px); } }'
        '@media (prefers-reduced-motion: reduce) { * { animation: none !important; } .mote { opacity: 0; } }'
    ).replace('SX', str(sx)).replace('SY', str(sy))
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="860" '
        f'height="{round(860 * SRC_H / SRC_W)}" viewBox="0 0 {SRC_W} {SRC_H}" role="img" aria-label="{x(alt)}">'
        f'<title>{x(alt)}</title><style>{css}</style>'
        '<defs>'
        f'{grads}'
        '<radialGradient id="spk"><stop offset="0" stop-color="#ffffff"/><stop offset=".25" stop-color="#fff1b0" stop-opacity=".95"/>'
        '<stop offset=".6" stop-color="#ffcf5a" stop-opacity=".35"/><stop offset="1" stop-color="#ffcf5a" stop-opacity="0"/></radialGradient>'
        '<linearGradient id="sh" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
        '<stop offset=".5" stop-color="#fff" stop-opacity=".35"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
        f'<clipPath id="frame"><rect width="{SRC_W}" height="{SRC_H}" rx="28"/></clipPath>'
        '<filter id="og" x="-5%" y="-5%" width="110%" height="110%"><feGaussianBlur in="SourceGraphic" stdDeviation="4" result="b"/>'
        '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
        '<filter id="lg" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur in="SourceAlpha" stdDeviation="6" result="a"/>'
        '<feFlood flood-color="#0b0f0d" flood-opacity=".85"/><feComposite in2="a" operator="in" result="s"/>'
        '<feMerge><feMergeNode in="s"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
        '</defs>'
        '<g clip-path="url(#frame)">'
        f'<g class="art"><image width="{SRC_W}" height="{SRC_H}" preserveAspectRatio="xMidYMid slice" '
        f'href="data:image/jpeg;base64,{data}" xlink:href="data:image/jpeg;base64,{data}"/>'
        f'{glows}</g>'
        f'<rect class="sheen" x="0" y="0" width="420" height="{SRC_H}" fill="url(#sh)" transform="skewX(-18)"/>'
        f'{motes}'
        f'<circle class="ring" cx="{sx}" cy="{sy}" r="26" fill="none" stroke="#fff3c4" stroke-width="2"/>'
        f'<g class="spark"><circle cx="{sx}" cy="{sy}" r="42" fill="url(#spk)"/>'
        f'<path d="M{sx} {sy - 26} L {sx} {sy + 26} M{sx - 26} {sy} L {sx + 26} {sy}" stroke="#fffbe8" stroke-width="2" stroke-linecap="round" opacity=".8"/></g>'
        '</g>'
        f'<rect x="1.5" y="1.5" width="{SRC_W - 3}" height="{SRC_H - 3}" rx="27" fill="none" stroke="#e3a04a" stroke-opacity=".45" stroke-width="3"/>'
        '</svg>\n'
    )


def ascii_banner(p: dict) -> tuple[str, str]:
    """The painting as coloured ASCII art with the name plate built in, from assets/creation-ascii.json.

    scripts/ascii_banner.py makes that JSON from the painting. Each figure has its own colour, the
    AI logos are laid over the art and glow softly, the spark between the fingertips pulses, and
    the name plate (title, name, cycling roles, status) sits under the art in the same frame.
    """
    import json

    d = json.loads((ROOT / 'assets/creation-ascii.json').read_text())
    cols, rows, pal = d['cols'], d['rows'], d['palette']
    art_w, art_h = 1600, 726            # the painting's own frame
    pad = 24
    k = (art_w + 2 * pad) / 860         # the plate was designed 860 wide
    plate_h = round(132 * k)
    w, h = art_w + 2 * pad, art_h + 2 * pad + plate_h
    lh = art_h / rows
    fs = lh / 1.12
    mono = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'DejaVu Sans Mono', 'Liberation Mono', monospace"
    scale = art_w / SRC_W
    sx, sy = pad + SPARK[0] * scale, pad + SPARK[1] * scale

    lines = []
    for r, (line, codes) in enumerate(zip(d['lines'], d['colours'])):
        idx = [int(codes[i:i + 2], 36) for i in range(0, len(codes), 2)]
        runs, cur, buf = [], None, ''
        for ch, c in zip(line, idx):
            if ch == ' ' and cur is not None:   # spaces take whatever colour is running
                buf += ch
                continue
            if c != cur and buf:
                runs.append((cur, buf))
                buf = ''
            cur = c
            buf += ch
        if buf:
            runs.append((cur, buf))
        spans = ''.join(x(t) if c is None else f'<tspan class="c{c}">{x(t)}</tspan>' for c, t in runs)
        lines.append(f'<text x="{pad}" y="{pad + (r + 0.82) * lh:.2f}" textLength="{art_w}" lengthAdjust="spacing">{spans}</text>')

    # The painting's own logos, on cells the generator cleared for them.
    logos = ''.join(
        f'<image class="logo" style="animation-delay:{i * 1.3:.1f}s" x="{pad + bx0}" y="{pad + by0}" '
        f'width="{bx1 - bx0}" height="{by1 - by0}" href="data:image/png;base64,{lg["png"]}"/>'
        for i, lg in enumerate(d['logos']) for bx0, by0, bx1, by1 in [lg['box']]
    )
    # Each figure's silhouette, in its own colour, so the figures read apart.
    figs = d['figures']
    outl = ''.join(
        f'<polyline class="ol" points="{" ".join(f"{pad + pts[i]},{pad + pts[i + 1]}" for i in range(0, len(pts), 2))}" stroke="{figs[name]}"/>'
        for name, polys in d['outlines'].items() for pts in polys
    )
    logo_css = ''

    plate_css, plate_body, alt_plate = _plate(p)
    classes = ''.join(f'.c{i}{{fill:{c}}}' for i, c in enumerate(pal))
    css = (
        f'.art text {{ font-family: {mono}; font-size: {fs:.2f}px; font-weight: 700; white-space: pre; }}'
        + classes + logo_css +
        '.logo { filter: url(#lg); animation: logo 7.8s ease-in-out infinite; }'
        '.ol { fill: none; stroke-width: 3.2; stroke-linejoin: round; stroke-linecap: round; opacity: .95; }'
        '.outlines { filter: url(#og); }'
        '@keyframes logo { 0%, 100% { opacity: .85; } 50% { opacity: 1; } }'
        f'.spark {{ transform-origin: {sx:.1f}px {sy:.1f}px; animation: spark 2.6s ease-in-out infinite; mix-blend-mode: screen; }}'
        f'.ring {{ transform-origin: {sx:.1f}px {sy:.1f}px; animation: ring 2.6s ease-out infinite; }}'
        '@keyframes spark { 0%, 100% { opacity: .55; transform: scale(.8); } 50% { opacity: 1; transform: scale(1.25); } }'
        '@keyframes ring { 0% { opacity: .8; transform: scale(.2); } 100% { opacity: 0; transform: scale(1.6); } }'
        + plate_css +
        '@media (prefers-reduced-motion: reduce) { * { animation: none !important; } .ring { opacity: 0; } .role:first-of-type { opacity: 1; } }'
    )
    alt = ('A coloured ASCII-art copy of my Creation of Adam-style painting: a curly-haired young man with headphones '
           'and a laptop, drawn in yellow, reaches toward four robed women who stand for modern AI, drawn in orange, sage, '
           'sky blue and orchid, each outlined in its colour, with their logos shown as in the painting; a spark pulses between their fingertips. Below it: ' + alt_plate)
    plate_y = art_h + 2 * pad
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="860" height="{round(860 * h / w)}" viewBox="0 0 {w} {h}" '
        f'role="img" aria-label="{x(alt)}"><title>{x(alt)}</title><style>{css}</style>'
        '<defs><radialGradient id="spk"><stop offset="0" stop-color="#ffffff"/><stop offset=".25" stop-color="#fff1b0" stop-opacity=".95"/>'
        '<stop offset=".6" stop-color="#ffcf5a" stop-opacity=".35"/><stop offset="1" stop-color="#ffcf5a" stop-opacity="0"/></radialGradient>'
        '<filter id="og" x="-5%" y="-5%" width="110%" height="110%"><feGaussianBlur in="SourceGraphic" stdDeviation="4" result="b"/>'
        '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
        '<filter id="lg" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur in="SourceAlpha" stdDeviation="6" result="a"/>'
        '<feFlood flood-color="#0b0f0d" flood-opacity=".85"/><feComposite in2="a" operator="in" result="s"/>'
        '<feMerge><feMergeNode in="s"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
        '</defs>'
        f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="{14 * k:.0f}" fill="{d["paper"]}" stroke="#e3a04a" stroke-opacity=".45" stroke-width="2"/>'
        f'<rect x="{8 * k:.0f}" y="{8 * k:.0f}" width="{w - 16 * k:.0f}" height="{h - 16 * k:.0f}" rx="{9 * k:.0f}" fill="none" stroke="#e3a04a" stroke-opacity=".18" stroke-width="2"/>'
        '<g class="art" xml:space="preserve">' + ''.join(lines) + '</g>'
        + '<g class="outlines">' + outl + '</g>'
        + logos +
        f'<circle class="ring" cx="{sx:.1f}" cy="{sy:.1f}" r="24" fill="none" stroke="#fff3c4" stroke-width="2"/>'
        f'<circle class="spark" cx="{sx:.1f}" cy="{sy:.1f}" r="36" fill="url(#spk)"/>'
        f'<line x1="{40 * k:.0f}" y1="{plate_y - 2}" x2="{w - 40 * k:.0f}" y2="{plate_y - 2}" stroke="#e3a04a" stroke-opacity=".22" stroke-width="2"/>'
        f'<g transform="translate(0 {plate_y - 14 * k:.1f}) scale({k:.4f})">{plate_body}</g>'
        '</svg>\n'
    )
    return svg, alt


def _plate(p: dict, w: int = 860, h: int = 150) -> tuple[str, str, str]:
    """The name plate's CSS, its contents (without a frame) and its alt text, drawn w x h."""
    h_ = p['hero']
    n = len(h_['roles'])
    roles = ''.join(
        f'<text class="role" style="animation-delay:{i * 2.6:.1f}s" x="{w / 2:g}" y="96" text-anchor="middle">{x(r)}</text>'
        for i, r in enumerate(h_['roles'])
    )
    serif = "Georgia, 'Iowan Old Style', 'Palatino Linotype', 'Times New Roman', serif"
    mono = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"
    sans = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
    css = (
        f'.role {{ font: 600 17px {serif}; font-style: italic; fill: #f2c42b; opacity: 0; animation: cycle {n * 2.6:.1f}s linear infinite; }}'
        f'@keyframes cycle {{ 0% {{ opacity: 0; }} {100 / n * .12:.2f}% {{ opacity: 1; }} {100 / n * .88:.2f}% {{ opacity: 1; }} '
        f'{100 / n:.2f}% {{ opacity: 0; }} 100% {{ opacity: 0; }} }}'
        '.dot { animation: pulse 2.2s ease-in-out infinite; } @keyframes pulse { 50% { opacity: .3; } }'
    )
    status = h_['status']
    pill_w = 30 + len(status) * 6.4
    body = (
        f'<text x="{w / 2:g}" y="32" text-anchor="middle" font-family="{mono}" font-size="10" letter-spacing="3" fill="#e3a04a">THE CREATION OF INTELLIGENCE</text>'
        f'<text x="{w / 2:g}" y="66" text-anchor="middle" font-family="{serif}" font-size="30" font-weight="700" fill="#f1ead8">{x(p["name"])}</text>'
        + roles
        + f'<line x1="40" y1="{h - 46}" x2="{w - 40}" y2="{h - 46}" stroke="#e3a04a" stroke-opacity=".18"/>'
        f'<g transform="translate({w - 28 - pill_w:.0f},{h - 38})"><rect width="{pill_w:.0f}" height="24" rx="12" fill="#111815" stroke="#23302a"/>'
        f'<circle class="dot" cx="14" cy="12" r="4" fill="#8fb5a2"/><text x="26" y="16" font-family="{sans}" font-size="11" fill="#e8ece9">{x(status)}</text></g>'
        f'<text x="28" y="{h - 21}" font-family="{mono}" font-size="10" fill="#8b9a92">{x(p["website"])}</text>'
    )
    alt = f'{p["name"]}: ' + ', '.join(h_['roles']) + '. ' + status
    return css, body, alt


def plaque(p: dict) -> tuple[str, str]:
    """The name plate on its own, used under the painting banner."""
    w, h = 860, 150
    css, inner, alt = _plate(p, w, h)
    css += '@media (prefers-reduced-motion: reduce) { * { animation: none !important; } .role:first-of-type { opacity: 1; } }'
    body = (
        f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="14" fill="#0b0f0d" stroke="#e3a04a" stroke-opacity=".45"/>'
        f'<rect x="8" y="8" width="{w - 16}" height="{h - 16}" rx="9" fill="none" stroke="#e3a04a" stroke-opacity=".18"/>'
        + inner
    )
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{x(alt)}">'
            f'<title>{x(alt)}</title><style>{css}</style>{body}</svg>\n'), alt
