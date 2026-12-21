"""Builds the animated banner (svg/banner.svg) and the title plate under it (svg/plaque.svg).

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
GLINTS = [  # light running along the glowing ribbons
    'M1440 300 C 1560 270, 1680 240, 1862 150',
    'M1520 660 C 1640 640, 1760 600, 1862 560',
    'M1240 60 C 1320 30, 1400 20, 1500 30',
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
    glints = ''.join(
        f'<path class="glint" style="animation-delay:{i * 1.7:.1f}s" d="{d}" pathLength="100" fill="none" '
        f'stroke="#fff6d8" stroke-width="5" stroke-linecap="round"/>'
        for i, d in enumerate(GLINTS)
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
        '.glint { stroke-dasharray: 8 92; stroke-dashoffset: 100; opacity: 0; mix-blend-mode: screen; animation: glint 5.1s ease-in-out infinite; }'
        '.mote { opacity: 0; animation: mote 7.2s linear infinite; }'
        '.sheen { mix-blend-mode: soft-light; animation: sheen 11s ease-in-out infinite; }'
        '@keyframes drift { from { transform: scale(1); } to { transform: scale(1.035) translate(-8px, -4px); } }'
        '@keyframes glow { 0%, 100% { opacity: .12; } 50% { opacity: .62; } }'
        '@keyframes spark { 0%, 100% { opacity: .55; transform: scale(.8); } 50% { opacity: 1; transform: scale(1.25); } }'
        '@keyframes ring { 0% { opacity: .8; transform: scale(.2); } 100% { opacity: 0; transform: scale(1.6); } }'
        '@keyframes glint { 0% { stroke-dashoffset: 100; opacity: 0; } 15% { opacity: .9; } 70% { opacity: .9; } 100% { stroke-dashoffset: 0; opacity: 0; } }'
        '@keyframes mote { 0% { opacity: 0; transform: translate(0, 0); } 20% { opacity: .85; } 100% { opacity: 0; transform: translate(-18px, -90px); } }'
        '@keyframes sheen { 0% { transform: translateX(-1400px); } 60%, 100% { transform: translateX(2000px); } }'
        '@media (prefers-reduced-motion: reduce) { * { animation: none !important; } .glint, .mote { opacity: 0; } }'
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


def plaque(p: dict) -> tuple[str, str]:
    h_ = p['hero']
    w, h = 860, 150
    n = len(h_['roles'])
    roles = ''.join(
        f'<text class="role" style="animation-delay:{i * 2.6:.1f}s" x="430" y="96" text-anchor="middle">{x(r)}</text>'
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
        '@media (prefers-reduced-motion: reduce) { * { animation: none !important; } .role:first-of-type { opacity: 1; } }'
    )
    status = h_['status']
    pill_w = 30 + len(status) * 6.4
    body = (
        f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="14" fill="#0b0f0d" stroke="#e3a04a" stroke-opacity=".45"/>'
        f'<rect x="8" y="8" width="{w - 16}" height="{h - 16}" rx="9" fill="none" stroke="#e3a04a" stroke-opacity=".18"/>'
        f'<text x="430" y="32" text-anchor="middle" font-family="{mono}" font-size="10" letter-spacing="3" fill="#e3a04a">THE CREATION OF INTELLIGENCE</text>'
        f'<text x="430" y="66" text-anchor="middle" font-family="{serif}" font-size="30" font-weight="700" fill="#f1ead8">{x(p["name"])}</text>'
        + roles
        + f'<line x1="40" y1="{h - 46}" x2="{w - 40}" y2="{h - 46}" stroke="#e3a04a" stroke-opacity=".18"/>'
        f'<g transform="translate({w - 28 - pill_w:.0f},{h - 38})"><rect width="{pill_w:.0f}" height="24" rx="12" fill="#111815" stroke="#23302a"/>'
        f'<circle class="dot" cx="14" cy="12" r="4" fill="#8fb5a2"/><text x="26" y="16" font-family="{sans}" font-size="11" fill="#e8ece9">{x(status)}</text></g>'
        f'<text x="28" y="{h - 21}" font-family="{mono}" font-size="10" fill="#8b9a92">{x(p["website"])}</text>'
    )
    alt = f'{p["name"]}: ' + ', '.join(h_['roles']) + '. ' + status
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{x(alt)}">'
           f'<title>{x(alt)}</title><style>{css}</style>{body}</svg>\n')
    return svg, alt
