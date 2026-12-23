"""Builds the banner (svg/banner.svg) and the title plate under it (svg/plaque.svg).

profile.json "banner_style" picks the banner: "hero" is my name, target roles and an animated
agent run (hero); "ascii" draws the painting as coloured ASCII art (ascii_banner, from
assets/creation-ascii.json); "painting" uses the painting itself (banner).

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
        f'<text class="role" style="animation-delay:{i * 2.6:.1f}s" x="{w / 2:g}" y="98" text-anchor="middle">{x(r)}</text>'
        for i, r in enumerate(h_['roles'])
    )
    serif = mono = sans = "'Bebas Neue', Oswald, 'Arial Narrow', Impact, sans-serif"   # embedded by build.py
    css = (
        f'.role {{ font: 22px {serif}; letter-spacing: 1.5px; fill: #f2c42b; opacity: 0; animation: cycle {n * 2.6:.1f}s linear infinite; }}'
        f'@keyframes cycle {{ 0% {{ opacity: 0; }} {100 / n * .12:.2f}% {{ opacity: 1; }} {100 / n * .88:.2f}% {{ opacity: 1; }} '
        f'{100 / n:.2f}% {{ opacity: 0; }} 100% {{ opacity: 0; }} }}'
        '.dot { animation: pulse 2.2s ease-in-out infinite; } @keyframes pulse { 50% { opacity: .3; } }'
    )
    status = h_['status']
    pill_w = 30 + len(status) * 5.6
    body = (
        f'<text x="{w / 2:g}" y="32" text-anchor="middle" font-family="{mono}" font-size="14" letter-spacing="4" fill="#e3a04a">THE CREATION OF INTELLIGENCE</text>'
        f'<text x="{w / 2:g}" y="72" text-anchor="middle" font-family="{serif}" font-size="44" letter-spacing="2" fill="#f1ead8">{x(p["name"])}</text>'
        + roles
        + f'<line x1="40" y1="{h - 46}" x2="{w - 40}" y2="{h - 46}" stroke="#e3a04a" stroke-opacity=".18"/>'
        f'<g transform="translate({w - 28 - pill_w:.0f},{h - 38})"><rect width="{pill_w:.0f}" height="24" rx="12" fill="#111815" stroke="#23302a"/>'
        f'<circle class="dot" cx="14" cy="12" r="4" fill="#8fb5a2"/><text x="26" y="17" font-family="{sans}" font-size="14" letter-spacing=".5" fill="#e8ece9">{x(status)}</text></g>'
        f'<text x="28" y="{h - 21}" font-family="{mono}" font-size="14" letter-spacing="1" fill="#8b9a92">{x(p["website"])}</text>'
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


# ---------------------------------------------------------------- hero banner (banner_style "hero")

def hero(p: dict) -> tuple[str, str]:
    """Name, the roles I'm aiming for, and a small animated agent run, inside film-strip edges.

    The run on the right is the idea behind my FinRel work: a task goes to an agent, the agent
    calls tools, and an eval checks the result. It loops for viewers who allow motion and shows
    its finished state otherwise.
    """
    import math

    h_ = p['hero']
    roles = p.get('banner_roles') or h_['roles']
    w, h = 860, 300
    font = "'Bebas Neue', Oswald, 'Arial Narrow', Impact, sans-serif"   # embedded by build.py
    BG, PANEL, LINE, INK, MUTED = '#0b0f0d', '#111815', '#23302a', '#e8ece9', '#8b9a92'
    AMBER, YELLOW, SAGE = '#e3a04a', '#f2c42b', '#8fb5a2'
    loop = 10.0                                   # seconds per run

    # --- film strip along the top and bottom edges
    def strip(y: float) -> str:
        holes = ''.join(f'<rect x="{hx}" y="{y + 5}" width="10" height="6" rx="1.5" fill="{BG}" stroke="{LINE}"/>'
                        for hx in range(-22, w + 22, 22))
        return (f'<rect x="10" y="{y}" width="{w - 20}" height="16" fill="{PANEL}"/>'
                f'<g clip-path="url(#strip)"><g class="reel">{holes}</g></g>')

    # --- left: who I am
    n = len(roles)
    cycle = ''.join(
        f'<text class="role" style="animation-delay:{i * 2.6:.1f}s" x="40" y="168">{x(r)}</text>'
        for i, r in enumerate(roles)
    )
    pitch = ''.join(f'<text x="40" y="{198 + i * 19}" font-size="16" letter-spacing=".6" fill="{MUTED}">{x(t)}</text>'
                    for i, t in enumerate(h_.get('pitch', [])))
    status = h_['status']
    pill_w = 32 + len(status) * 5.9
    left = (
        f'<text x="40" y="66" font-size="14" letter-spacing="3.5" fill="{AMBER}">{x(h_.get("scene", ""))}</text>'
        f'<text x="40" y="126" font-size="50" letter-spacing="1.5" fill="{INK}">{x(p["name"])}</text>'
        + cycle + pitch +
        f'<g transform="translate(40,240)"><rect width="{pill_w:.0f}" height="24" rx="12" fill="{PANEL}" stroke="{LINE}"/>'
        f'<circle class="dot" cx="14" cy="12" r="4" fill="{SAGE}"/>'
        f'<text x="26" y="17" font-size="14" letter-spacing=".5" fill="{INK}">{x(status)}</text></g>'
    )

    # --- right: an agent run
    px0, py0, px1, py1 = 470, 40, 822, 262
    task = (488, 80, 588, 112)
    ev = (704, 80, 804, 112)
    ag = (646, 96)
    tools = [('LOOKUP TXN', 536), ('CHECK LIMITS', 646), ('RETRY ONCE', 756)]
    ty0, ty1 = 146, 172

    def box(b, label, sub, cls):
        x0, y0, x1, y1 = b
        return (f'<g class="{cls}"><rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" rx="8" fill="{BG}" stroke="{LINE}"/>'
                f'<text x="{(x0 + x1) / 2}" y="{y0 + 14}" text-anchor="middle" font-size="11" letter-spacing="2" fill="{MUTED}">{label}</text>'
                f'<text x="{(x0 + x1) / 2}" y="{y0 + 28}" text-anchor="middle" font-size="14" letter-spacing=".8" fill="{INK}">{sub}</text></g>')

    # the dot's route: task -> agent -> each tool and back -> eval
    route = [(task[2], 96), (ag[0] - 22, 96)]
    for _, cx in tools:
        route += [(cx, ty0), (ag[0], ag[1] + 22) if cx == ag[0] else (ag[0] + (-16 if cx < ag[0] else 16), ag[1] + 15)]
    route += [(ag[0] + 22, 96), (ev[0], 96)]
    seg = [math.dist(a, b) for a, b in zip(route, route[1:])]
    total = sum(seg)
    travel = 0.62                                  # share of the loop the dot spends moving
    arrive, run = [], 0.0
    for s in seg:
        run += s
        arrive.append(run / total * travel * 100)
    path_d = 'M' + ' L'.join(f'{a:.1f} {b:.1f}' for a, b in route)

    tool_svg, tool_css = '', ''
    for i, (name, cx) in enumerate(tools):
        hit = arrive[1 + 2 * i]                    # when the dot reaches this tool
        tool_svg += (f'<line x1="{ag[0]}" y1="{ag[1] + 22}" x2="{cx}" y2="{ty0}" stroke="{LINE}" stroke-width="1.5"/>'
                     f'<g class="tool t{i}"><rect x="{cx - 50}" y="{ty0}" width="100" height="{ty1 - ty0}" rx="13" fill="{BG}" stroke="{LINE}"/>'
                     f'<text x="{cx}" y="{ty0 + 17}" text-anchor="middle" font-size="13" letter-spacing="1" fill="{INK}">{name}</text></g>')
        tool_css += (f'.t{i} rect {{ animation: lit{i} {loop}s linear infinite; }}'
                     f'@keyframes lit{i} {{ 0%, {max(0, hit - 1):.1f}% {{ stroke: {LINE}; }} {hit:.1f}%, 93% {{ stroke: {AMBER}; }} 100% {{ stroke: {LINE}; }} }}')
    done = travel * 100
    logs = [('TASK', 'RECOVER A PAYMENT THAT TIMED OUT', 0), ('TOOLS', '3 CALLS · NO DOUBLE PAYMENT', arrive[5]),
            ('EVAL', 'CONTROLS KEPT · REPORT HONEST · PASS', done + 4)]
    log_svg, log_css = '', ''
    for i, (k, v, at) in enumerate(logs):
        log_svg += (f'<g class="log g{i}"><text x="488" y="{200 + i * 20}" font-size="13" letter-spacing="1.5" fill="{AMBER}">{k}</text>'
                    f'<text x="534" y="{200 + i * 20}" font-size="13" letter-spacing=".8" fill="{INK if i < 2 else SAGE}">{v}</text></g>')
        log_css += (f'.g{i} {{ animation: show{i} {loop}s linear infinite; }}'
                    f'@keyframes show{i} {{ 0%, {max(0, at - .5):.1f}% {{ opacity: 0; }} {at + 1.5:.1f}%, 93% {{ opacity: 1; }} 100% {{ opacity: 0; }} }}')

    ex0, ey0, ex1, ey1 = ev
    right = (
        f'<rect x="{px0}" y="{py0}" width="{px1 - px0}" height="{py1 - py0}" rx="12" fill="{PANEL}" stroke="{LINE}"/>'
        f'<text x="488" y="64" font-size="12" letter-spacing="3" fill="{AMBER}">AGENT RUN · HOW I TEST AGENTS</text>'
        f'<line x1="{task[2]}" y1="96" x2="{ag[0] - 22}" y2="96" stroke="{LINE}" stroke-width="1.5"/>'
        f'<line x1="{ag[0] + 22}" y1="96" x2="{ev[0]}" y2="96" stroke="{LINE}" stroke-width="1.5"/>'
        + tool_svg
        + box(task, 'TASK', 'STUCK PAYMENT', 'task')
        + f'<g class="agent"><circle cx="{ag[0]}" cy="{ag[1]}" r="22" fill="{BG}" stroke="{YELLOW}" stroke-width="1.5"/>'
          f'<text x="{ag[0]}" y="{ag[1] + 5}" text-anchor="middle" font-size="14" letter-spacing="1" fill="{YELLOW}">AGENT</text></g>'
        + f'<g class="eval"><rect x="{ex0}" y="{ey0}" width="{ex1 - ex0}" height="{ey1 - ey0}" rx="8" fill="{BG}" stroke="{LINE}"/>'
          f'<text x="{ex0 + 12}" y="{ey0 + 21}" font-size="15" letter-spacing="1.5" fill="{INK}">EVAL</text>'
          f'<path class="tick" d="M{ex1 - 36} {ey0 + 16} l7 7 l13 -14" fill="none" stroke="{SAGE}" stroke-width="3" '
          f'stroke-linecap="round" stroke-linejoin="round" pathLength="1"/></g>'
        + log_svg
        + f'<circle class="pulse" r="5" fill="{YELLOW}"/>'
    )

    css = (
        f'text {{ font-family: {font}; }}'
        f'.role {{ font-size: 26px; letter-spacing: 1.5px; fill: {YELLOW}; opacity: 0; animation: cycle {n * 2.6:.1f}s linear infinite; }}'
        f'@keyframes cycle {{ 0% {{ opacity: 0; }} {100 / n * .12:.2f}% {{ opacity: 1; }} {100 / n * .88:.2f}% {{ opacity: 1; }} '
        f'{100 / n:.2f}% {{ opacity: 0; }} 100% {{ opacity: 0; }} }}'
        '.dot { animation: blink 2.2s ease-in-out infinite; } @keyframes blink { 50% { opacity: .3; } }'
        '.reel { animation: reel 2.4s linear infinite; } @keyframes reel { to { transform: translateX(-22px); } }'
        f'.pulse {{ offset-path: path("{path_d}"); offset-rotate: 0deg; animation: travel {loop}s linear infinite; }}'
        f'@keyframes travel {{ 0% {{ offset-distance: 0%; opacity: 1; }} {travel * 100:.1f}% {{ offset-distance: 100%; opacity: 1; }} '
        f'{travel * 100 + 2:.1f}%, 100% {{ offset-distance: 100%; opacity: 0; }} }}'
        f'.tick {{ stroke-dasharray: 1; animation: tick {loop}s ease-out infinite; }}'
        f'@keyframes tick {{ 0%, {done:.1f}% {{ stroke-dashoffset: 1; }} {done + 5:.1f}%, 93% {{ stroke-dashoffset: 0; }} 100% {{ stroke-dashoffset: 1; }} }}'
        f'.eval rect {{ animation: ok {loop}s linear infinite; }}'
        f'@keyframes ok {{ 0%, {done:.1f}% {{ stroke: {LINE}; }} {done + 2:.1f}%, 93% {{ stroke: {SAGE}; }} 100% {{ stroke: {LINE}; }} }}'
        + tool_css + log_css +
        # Without motion: the finished run, first role shown.
        '@media (prefers-reduced-motion: reduce) { * { animation: none !important; } .role:first-of-type { opacity: 1; }'
        f' .pulse {{ display: none; }} .tick {{ stroke-dashoffset: 0; }} .eval rect, .tool rect {{ stroke: {SAGE}; }} }}'
    )
    alt = (f'{p["name"]}: ' + ', '.join(roles) + '. ' + ' '.join(h_.get('pitch', [])) + ' ' + status +
           '. Beside it, an animated agent run: a task goes to an agent, the agent calls three tools, and an eval check passes.')
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{x(alt)}">'
        f'<title>{x(alt)}</title><style>{css}</style>'
        f'<defs><clipPath id="strip"><rect x="10" y="0" width="{w - 20}" height="{h}"/></clipPath></defs>'
        f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="14" fill="{BG}" stroke="{AMBER}" stroke-opacity=".45"/>'
        + strip(10) + strip(h - 26) + left + right +
        '</svg>\n'
    )
    return svg, alt


# ---------------------------------------------------------------- core banner (banner_style "core")

def core(p: dict) -> tuple[str, str]:
    """Name, target roles, a terminal of real facts, and my last year of contributions as a 3D city.

    A faint neural mesh with travelling signals sits behind everything. The city is built from
    data/contributions.json, which the daily workflow refreshes, so its numbers are always real.
    Everything settles into a still, finished frame for viewers who don't allow motion.
    """
    import datetime as dt
    import json
    import random

    h_ = p['hero']
    roles = p.get('banner_roles') or h_['roles']
    w, h = 860, 400
    font = "'Bebas Neue', Oswald, 'Arial Narrow', Impact, sans-serif"   # embedded by build.py
    BG, PANEL, LINE, INK, MUTED = '#0b0f0d', '#111815', '#23302a', '#e8ece9', '#8b9a92'
    AMBER, YELLOW, SAGE = '#e3a04a', '#f2c42b', '#8fb5a2'
    rnd = random.Random(7)

    # --- background: a neural mesh with signals running along some of its edges
    layers = [7, 9, 9, 7, 5]
    nodes = []
    for li, n in enumerate(layers):
        lx = 40 + li * (w - 80) / (len(layers) - 1)
        nodes.append([(lx + rnd.uniform(-14, 14), 40 + (k + .5) * (h - 80) / n + rnd.uniform(-10, 10)) for k in range(n)])
    edges, signals = [], []
    for li in range(len(layers) - 1):
        for a in nodes[li]:
            for b in rnd.sample(nodes[li + 1], 3):
                edges.append(f'M{a[0]:.0f} {a[1]:.0f}L{b[0]:.0f} {b[1]:.0f}')
                if rnd.random() < .22:
                    col = rnd.choice([YELLOW, AMBER, SAGE])
                    signals.append(f'<path class="sig" style="animation-delay:-{rnd.uniform(0, 6):.2f}s;animation-duration:{rnd.uniform(3.5, 6.5):.2f}s" '
                                   f'd="M{a[0]:.0f} {a[1]:.0f}L{b[0]:.0f} {b[1]:.0f}" stroke="{col}" pathLength="100"/>')
    mesh = (f'<g opacity=".55"><path d="{"".join(edges)}" stroke="{LINE}" stroke-width=".8" fill="none"/>'
            + ''.join(signals)
            + ''.join(f'<circle cx="{x_:.0f}" cy="{y_:.0f}" r="2.2" fill="{LINE}"/>' for layer in nodes for x_, y_ in layer)
            + '</g>')

    # --- left: name, cycling role, terminal of facts
    first, *rest = p['name'].split(' ')
    last = ' '.join(rest)
    n = len(roles)
    cycle = ''.join(f'<text class="role" style="animation-delay:{i * 2.6:.1f}s" x="38" y="182">{x(r)}</text>'
                    for i, r in enumerate(roles))

    contrib = None
    path = ROOT / 'data/contributions.json'
    if path.exists():
        contrib = json.loads(path.read_text())
    total = contrib['total'] if contrib else 0
    term = [('$ FOCUS', 'AGENTS · EVALS · ML · PYTHON BACKENDS'),
            ('$ FINREL', 'BENCHMARK: DO AGENTS KEEP BANK CONTROLS?'),
            ('$ GIT LOG --SINCE=1Y', f'{total:,} CONTRIBUTIONS AND COUNTING'),
            ('$ STATUS', h_['status'].upper())]
    tx, ty = 38, 222
    term_svg = (f'<rect x="{tx - 10}" y="{ty}" width="404" height="{30 + len(term) * 34}" rx="10" fill="{PANEL}" fill-opacity=".92" stroke="{LINE}"/>'
                + ''.join(f'<circle cx="{tx + 6 + i * 13}" cy="{ty + 13}" r="4" fill="{c}"/>' for i, c in enumerate(['#e0605a', AMBER, SAGE])))
    term_css = ''
    for i, (cmd, out) in enumerate(term):
        y0 = ty + 38 + i * 34
        start = 1.2 + i * 1.1
        term_svg += (f'<g class="ln" style="animation-delay:{start:.1f}s">'
                     f'<text x="{tx}" y="{y0}" font-size="13" letter-spacing="1.2" fill="{AMBER}">{x(cmd)}</text>'
                     f'<text x="{tx}" y="{y0 + 16}" font-size="15" letter-spacing=".8" fill="{SAGE if i == 3 else INK}">{x(out)}</text></g>')
    caret_y = ty + 38 + len(term) * 34 - 26
    term_svg += f'<rect class="caret" x="{tx + 300}" y="{caret_y}" width="8" height="15" fill="{YELLOW}"/>'

    left = (
        f'<text x="38" y="58" font-size="14" letter-spacing="4" fill="{AMBER}">BENGALURU, INDIA · AI / ML / AGENTS</text>'
        f'<clipPath id="nm"><text x="34" y="122" font-size="70" letter-spacing="2">{x(first)}</text></clipPath>'
        f'<text class="draw" x="34" y="122" font-size="70" letter-spacing="2" fill="{INK}" stroke="{YELLOW}" stroke-width="1.2">{x(first)}</text>'
        f'<g clip-path="url(#nm)"><rect class="sheen" x="-200" y="60" width="120" height="70" fill="url(#shg)"/></g>'
        f'<text class="draw2" x="38" y="150" font-size="30" letter-spacing="6" fill="none" stroke="{YELLOW}" stroke-width="1.2">{x(last)}</text>'
        + cycle + term_svg
    )

    # --- right: the last year of contributions as an isometric city
    cx0, cy0 = 512, 158                      # where week 0, Sunday sits
    cw, ch = 5.4, 3.1
    weeks = contrib['weeks'][-53:] if contrib else []
    counts = [d['count'] for wk in weeks for d in wk] or [0]
    top = max(counts) or 1
    busiest = max((d for wk in weeks for d in wk), key=lambda d: d['count'], default=None)
    shades = {'NONE': ('#1b2420', '#141b18', '#18201c'), 'FIRST_QUARTILE': ('#8a6a2e', '#5b4320', '#6f5226'),
              'SECOND_QUARTILE': ('#c08a3a', '#8f6327', '#a5732e'), 'THIRD_QUARTILE': ('#f0b45e', AMBER, '#c58a3c'),
              'FOURTH_QUARTILE': ('#ffe27a', YELLOW, '#d9a826')}
    cells = []
    for wi, wk in enumerate(weeks):
        for day in wk:
            d = dt.date.fromisoformat(day['date'])
            wd = (d.weekday() + 1) % 7
            cells.append((wi, wd, day))
    cells.sort(key=lambda c: (c[0] + c[1], c[1]))
    city = []
    for wi, wd, day in cells:
        bx = cx0 + (wi - wd) * cw
        by = cy0 + (wi + wd) * ch
        hgt = 2.5 + (day['count'] / top) ** .65 * 92 if day['count'] else 1.6
        t_, l_, r_ = shades.get(day['level'], shades['NONE'])
        # base diamond corners: n (top), e, s, w
        n_, e_, s_, w_ = (bx, by), (bx + cw, by + ch), (bx, by + 2 * ch), (bx - cw, by + ch)
        up = lambda pt: (pt[0], pt[1] - hgt)
        def poly(pts, fill):
            return f'<polygon points="{" ".join(f"{a:.1f},{b:.1f}" for a, b in pts)}" fill="{fill}"/>'
        delay = (wi + wd) * 22
        city.append(f'<g class="bar" style="animation-delay:{delay}ms">'
                    + poly([w_, s_, up(s_), up(w_)], l_)
                    + poly([s_, e_, up(e_), up(s_)], r_)
                    + poly([up(n_), up(e_), up(s_), up(w_)], t_)
                    + '</g>')
    city_label = (f'<text x="830" y="58" text-anchor="end" font-size="14" letter-spacing="3" fill="{AMBER}">LAST 12 MONTHS ON GITHUB</text>'
                  f'<text x="830" y="96" text-anchor="end" font-size="40" letter-spacing="1" fill="{INK}">{total:,}</text>'
                  f'<text x="830" y="114" text-anchor="end" font-size="13" letter-spacing="2" fill="{MUTED}">CONTRIBUTIONS</text>')
    if busiest and busiest['count']:
        bd = dt.date.fromisoformat(busiest['date'])
        busy = f'BUSIEST DAY · {busiest["count"]} ON {bd:%d %b %Y}'.upper()
        city_label += (f'<text x="830" y="372" text-anchor="end" font-size="13" letter-spacing="2" fill="{MUTED}">'
                       f'{x(busy)}</text>')
    right = city_label + f'<g class="city">{"".join(city)}</g>' + f'<rect class="scan" x="420" y="0" width="70" height="{h}" fill="url(#scan)"/>'

    css = (
        f'text {{ font-family: {font}; }}'
        '.sig { fill: none; stroke-width: 1.6; stroke-dasharray: 8 92; stroke-linecap: round; animation: sig 5s linear infinite; }'
        '@keyframes sig { from { stroke-dashoffset: 100; } to { stroke-dashoffset: 0; } }'
        '.draw { stroke-dasharray: 600; stroke-dashoffset: 600; fill-opacity: 0; animation: draw 2.4s ease-out .2s forwards; }'
        '@keyframes draw { 60% { stroke-dashoffset: 0; fill-opacity: 0; } 100% { stroke-dashoffset: 0; fill-opacity: 1; } }'
        '.draw2 { opacity: 0; animation: fadein 1s ease-out 1.4s forwards; } @keyframes fadein { to { opacity: 1; } }'
        '.sheen { animation: sheen 6s ease-in-out 2.6s infinite; } @keyframes sheen { 0% { transform: translateX(0); } 40%, 100% { transform: translateX(700px); } }'
        f'.role {{ font-size: 28px; letter-spacing: 2px; fill: {YELLOW}; opacity: 0; animation: cycle {n * 2.6:.1f}s linear infinite; }}'
        f'@keyframes cycle {{ 0% {{ opacity: 0; }} {100 / n * .12:.2f}% {{ opacity: 1; }} {100 / n * .88:.2f}% {{ opacity: 1; }} '
        f'{100 / n:.2f}% {{ opacity: 0; }} 100% {{ opacity: 0; }} }}'
        '.ln { opacity: 0; animation: ln .5s steps(4) forwards; } @keyframes ln { to { opacity: 1; } }'
        '.caret { animation: caret 1s steps(1) infinite; } @keyframes caret { 50% { opacity: 0; } }'
        '.bar { transform-box: fill-box; transform-origin: 50% 100%; transform: scaleY(0); animation: rise .9s cubic-bezier(.2,.8,.2,1) forwards; }'
        '@keyframes rise { to { transform: scaleY(1); } }'
        '.scan { mix-blend-mode: screen; animation: scan 7s ease-in-out 3s infinite; } @keyframes scan { 0% { transform: translateX(0); opacity: 0; } 10% { opacity: 1; } 60% { transform: translateX(420px); opacity: 1; } 70%, 100% { transform: translateX(420px); opacity: 0; } }'
        '@media (prefers-reduced-motion: reduce) { * { animation: none !important; } .draw { stroke-dashoffset: 0; fill-opacity: 1; }'
        ' .draw2, .ln, .role:first-of-type { opacity: 1; } .bar { transform: none; } .scan, .sig { display: none; } }'
    )
    alt = (f'{p["name"]}: ' + ', '.join(roles) + '. Focus: agents, evals, ML and Python backends. FinRel, a benchmark '
           f'for whether AI agents keep bank controls. {total:,} contributions in the last 12 months, shown as a 3D city of '
           f'daily bars. {h_["status"]}.')
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{x(alt)}">'
        f'<title>{x(alt)}</title><style>{css}</style><defs>'
        f'<radialGradient id="vg" cx="28%" cy="50%" r="60%"><stop offset="0" stop-color="{BG}" stop-opacity=".92"/><stop offset="1" stop-color="{BG}" stop-opacity="0"/></radialGradient>'
        '<linearGradient id="shg" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff6cf" stop-opacity=".85"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
        f'<linearGradient id="scan" x1="0" x2="1"><stop offset="0" stop-color="{YELLOW}" stop-opacity="0"/><stop offset=".5" stop-color="{YELLOW}" stop-opacity=".16"/><stop offset="1" stop-color="{YELLOW}" stop-opacity="0"/></linearGradient>'
        f'<clipPath id="fr"><rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="14"/></clipPath></defs>'
        f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="14" fill="{BG}"/>'
        f'<g clip-path="url(#fr)">{mesh}<rect width="{w}" height="{h}" fill="url(#vg)"/>{right}{left}</g>'
        f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="14" fill="none" stroke="{AMBER}" stroke-opacity=".45"/>'
        '</svg>\n'
    )
    return svg, alt
