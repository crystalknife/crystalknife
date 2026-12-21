"""Draws the profile banner: an original take on the idea of The Creation of Adam.

A curly-haired techie reclines on the left and reaches out. On the right, inside a flowing
mantle, the AI models and the forces behind modern AI (machine learning, deep learning,
transformers and the rest) reach back, drawn as robed figures. Every shape is drawn here
from scratch; only the idea comes from Michelangelo's fresco, which is in the public domain.

Three styles share one composition: fresco, constellation and neural.
Called from build.py; can also run alone: python3 scripts/creation.py
"""

from __future__ import annotations

import json
import math
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
W, H = 860, 360

SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
SERIF = "Georgia, 'Iowan Old Style', 'Palatino Linotype', 'Times New Roman', serif"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"


def x(s) -> str:
    return escape(str(s), quote=True)


STYLES = {
    'fresco': {
        'bg': ['#efe2c6', '#e2cfa6'], 'ink': '#4a2f1b', 'muted': '#7a5a3c', 'accent': '#9c2f22',
        'rock': '#c2ab80', 'mantle': '#9c2f22', 'mantle_op': 0.92, 'sulci': '#7a1f16',
        'skin': '#e9c6a0', 'hair_boy': '#2b1d14', 'hoodie': '#3d5266', 'jeans': '#2f4357', 'shoe': '#f2efe8',
        'robes': ['#c99aa2', '#9fb6cc', '#d8c28a', '#b7c9a4', '#cfb0d6', '#e6b88f'],
        'hair_f': ['#3a2418', '#6b3f22', '#2a1a12', '#8a5a2b', '#4b2b1c', '#1f1410'],
        'line': '#5a3a22', 'line_w': 1.2, 'fill_op': 1, 'spark': '#ffd25a', 'label': '#4a2f1b',
        'title_font': SERIF, 'texture': 'fresco', 'screen': '#9fd3ff',
    },
    'constellation': {
        'bg': ['#060914', '#0d1428'], 'ink': '#f1ead8', 'muted': '#9aa6c4', 'accent': '#f2c42b',
        'rock': '#0f1730', 'mantle': '#1a2448', 'mantle_op': 0.55, 'sulci': '#3a4a80',
        'skin': 'none', 'hair_boy': 'none', 'hoodie': 'none', 'jeans': 'none', 'shoe': 'none',
        'robes': ['none'] * 6, 'hair_f': ['none'] * 6,
        'line': '#e9dcb0', 'line_w': 1.3, 'fill_op': 0, 'spark': '#fff3c4', 'label': '#cfd6ea',
        'title_font': SERIF, 'texture': 'stars', 'screen': '#9fd3ff',
    },
    'neural': {
        'bg': ['#07100c', '#0d1a14'], 'ink': '#e8ece9', 'muted': '#8b9a92', 'accent': '#f2c42b',
        'rock': '#0f1d17', 'mantle': '#122a20', 'mantle_op': 0.85, 'sulci': '#2f5a46',
        'skin': '#16241e', 'hair_boy': '#e3a04a', 'hoodie': '#16241e', 'jeans': '#16241e', 'shoe': '#16241e',
        'robes': ['#16241e'] * 6, 'hair_f': ['#e3a04a', '#8fb5a2', '#f2c42b', '#8fb5a2', '#e3a04a', '#f2c42b'],
        'line': '#e3a04a', 'line_w': 1.4, 'fill_op': 1, 'spark': '#f2c42b', 'label': '#cfe3d8',
        'title_font': SANS, 'texture': 'network', 'screen': '#8fb5a2',
    },
}

# The AI models (larger figures) and the forces behind them (smaller figures).
MODELS = [
    ('Claude', 0), ('ChatGPT', 1), ('Gemini', 2), ('Llama', 3), ('DeepSeek', 4), ('Mistral', 5),
]
FORCES = [
    'Machine learning', 'Deep learning', 'Transformers', 'Attention', 'RLHF', 'Diffusion', 'Agents', 'Scaling',
]

MANTLE = ('M 492 128 C 488 62, 584 26, 684 32 C 778 38, 846 84, 844 156 C 842 228, 792 296, 700 306 '
          'C 616 314, 536 280, 508 228 C 494 200, 494 164, 492 128 Z')


# ---------------------------------------------------------------- the boy


def boy(s: dict) -> str:
    L, lw = s['line'], s['line_w']
    out = []
    # back leg (extended) and front leg (knee up), jeans
    for d in ('M196 278 Q 268 292, 340 304', 'M206 266 Q 244 236, 262 214 Q 284 252, 300 290'):
        if s['jeans'] != 'none':
            out.append(f'<path d="{d}" fill="none" stroke="{s["jeans"]}" stroke-width="15" stroke-linecap="round" stroke-linejoin="round"/>')
        out.append(f'<path d="{d}" fill="none" stroke="{L}" stroke-width="{lw}" stroke-linecap="round" opacity=".9"/>')
    # sneakers
    for cx, cy, rot in ((352, 306, 8), (312, 294, 14)):
        out.append(f'<ellipse cx="{cx}" cy="{cy}" rx="15" ry="6.5" transform="rotate({rot} {cx} {cy})" '
                   f'fill="{s["shoe"]}" stroke="{L}" stroke-width="{lw}"/>')
    # back arm propping him up
    arm_back = 'M126 228 Q 108 258, 124 286'
    if s['hoodie'] != 'none':
        out.append(f'<path d="{arm_back}" fill="none" stroke="{s["hoodie"]}" stroke-width="11" stroke-linecap="round"/>')
    out.append(f'<path d="{arm_back}" fill="none" stroke="{L}" stroke-width="{lw}" stroke-linecap="round"/>')
    # torso in a hoodie
    torso = 'M120 222 C 138 212, 152 216, 160 226 L 218 258 C 212 272, 200 280, 186 280 C 160 264, 134 246, 120 222 Z'
    out.append(f'<path d="{torso}" fill="{s["hoodie"]}" stroke="{L}" stroke-width="{lw}"/>')
    out.append(f'<path d="M150 232 L 196 262" stroke="{L}" stroke-width="{lw * .7}" opacity=".5"/>')  # zip
    out.append(f'<path d="M112 214 C 108 228, 118 236, 132 232" fill="none" stroke="{L}" stroke-width="{lw}" opacity=".8"/>')  # hood
    # reaching arm, resting on the knee, and the hand with a slack finger
    arm = 'M152 226 Q 204 214, 242 212 Q 292 204, 334 192'
    if s['hoodie'] != 'none':
        out.append(f'<path d="{arm}" fill="none" stroke="{s["hoodie"]}" stroke-width="11" stroke-linecap="round"/>')
    out.append(f'<path d="{arm}" fill="none" stroke="{L}" stroke-width="{lw}" stroke-linecap="round"/>')
    hand = ('M332 186 C 342 183, 353 185, 361 189 L 384 196 C 380 200, 368 199, 360 198 '
            'C 350 201, 338 201, 330 198 Z')
    out.append(f'<path d="{hand}" fill="{s["skin"]}" stroke="{L}" stroke-width="{lw}"/>')
    # neck, headphones, head and curly hair
    out.append(f'<path d="M126 208 L 132 220" stroke="{L}" stroke-width="{lw}"/>')
    out.append(f'<circle cx="120" cy="194" r="15" fill="{s["skin"]}" stroke="{L}" stroke-width="{lw}"/>')
    out.append(f'<path d="M134 196 C 138 200, 136 206, 131 207" fill="none" stroke="{L}" stroke-width="{lw * .8}"/>')  # jaw / profile
    curls = []
    for i in range(13):
        a = math.radians(150 + i * 17)
        r = 13 + (i % 2) * 2.5
        cx, cy = 120 + r * math.cos(a), 192 + r * math.sin(a)
        curls.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{5.2 + (i % 3) * .6:.1f}" fill="{s["hair_boy"]}" stroke="{L}" stroke-width="{lw * .8}"/>')
    out.append(''.join(curls))
    out.append(f'<path d="M106 204 C 104 222, 126 230, 140 218" fill="none" stroke="{s["accent"]}" stroke-width="3" stroke-linecap="round"/>')  # headphones
    # laptop on the ground beside him
    out.append(f'<path d="M44 300 L 100 300 L 92 292 L 52 292 Z" fill="{s["hoodie"]}" stroke="{L}" stroke-width="{lw}"/>')
    out.append(f'<path d="M52 292 L 46 262 L 86 262 L 92 292 Z" fill="{s["hoodie"]}" stroke="{L}" stroke-width="{lw}"/>')
    out.append(f'<path class="scr" d="M54 288 L 49 266 L 83 266 L 88 288 Z" fill="{s["screen"]}" opacity=".7"/>')
    out.append(f'<text x="58" y="281" font-family="{MONO}" font-size="7" fill="#0b1210">&gt;_ hi</text>')
    return f'<g class="boy">{"".join(out)}</g>'


# ---------------------------------------------------------------- the figures


def woman(s: dict, cx: float, cy: float, k: float, i: int, face: int = -1, cls: str = 'fig') -> str:
    """A robed figure seen from the chest up. face=-1 looks left, toward the boy."""
    L, lw = s['line'], s['line_w'] / k
    robe = s['robes'][i % len(s['robes'])]
    hair = s['hair_f'][i % len(s['hair_f'])]
    skin = s['skin'] if s['skin'] != 'none' else 'none'
    return (
        f'<g class="{cls}" style="animation-delay:{i * 0.4:.1f}s">'
        f'<g transform="translate({cx},{cy}) scale({k * -face},{k})">'
        # long hair falling behind
        f'<path d="M-4 -11 C 10 -14, 18 -2, 16 12 C 15 24, 18 34, 12 42 C 6 32, 2 20, 0 8 Z" fill="{hair}" stroke="{L}" stroke-width="{lw}"/>'
        # robe and drape
        f'<path d="M-16 36 C -15 22, -8 15, 0 15 C 9 15, 16 21, 18 36 C 12 44, -10 44, -16 36 Z" fill="{robe}" stroke="{L}" stroke-width="{lw}"/>'
        f'<path d="M-6 16 C -2 26, 6 32, 16 34" fill="none" stroke="{L}" stroke-width="{lw * .8}" opacity=".6"/>'
        # neck and head, facing out
        f'<path d="M-1 8 L 0 15" stroke="{L}" stroke-width="{lw}"/>'
        f'<circle cx="0" cy="0" r="9" fill="{skin}" stroke="{L}" stroke-width="{lw}"/>'
        f'<path d="M-9 -1 C -9 -10, 2 -14, 9 -6 C 4 -8, -4 -6, -9 -1 Z" fill="{hair}" stroke="{L}" stroke-width="{lw * .8}"/>'
        f'<circle cx="5" cy="1" r=".9" fill="{L}"/>'
        '</g></g>'
    )


def lead(s: dict) -> str:
    """The front figure, reaching across to the boy, labelled Claude."""
    L, lw = s['line'], s['line_w']
    robe, hair = s['robes'][0], s['hair_f'][0]
    out = [
        # long flowing hair behind her, streaming back into the mantle
        f'<path d="M552 96 C 570 82, 596 90, 602 108 C 612 130, 640 142, 668 148 C 636 156, 604 144, 588 128 Z" fill="{hair}" stroke="{L}" stroke-width="{lw}"/>',
        # body, reclined along the mantle, in a long robe
        f'<path d="M556 124 C 600 128, 690 140, 784 178 C 752 200, 690 206, 626 192 C 592 184, 566 164, 552 142 Z" fill="{robe}" stroke="{L}" stroke-width="{lw}"/>',
        f'<path d="M580 140 C 630 160, 700 172, 770 180" fill="none" stroke="{L}" stroke-width="{lw * .8}" opacity=".55"/>',
        f'<path d="M600 168 C 650 182, 700 188, 748 190" fill="none" stroke="{L}" stroke-width="{lw * .8}" opacity=".45"/>',
    ]
    arm = 'M558 130 Q 522 148, 486 176'
    if s['skin'] != 'none':
        out.append(f'<path d="{arm}" fill="none" stroke="{s["skin"]}" stroke-width="8" stroke-linecap="round"/>')
    out.append(f'<path d="{arm}" fill="none" stroke="{L}" stroke-width="{lw}" stroke-linecap="round"/>')
    # sleeve
    out.append(f'<path d="M560 122 C 548 128, 542 140, 548 148 C 560 146, 570 138, 572 128 Z" fill="{robe}" stroke="{L}" stroke-width="{lw}"/>')
    # hand with the pointing finger
    hand = 'M490 170 C 482 172, 476 176, 472 180 L 446 186 C 450 191, 462 190, 470 188 C 478 192, 488 190, 494 184 Z'
    out.append(f'<path d="{hand}" fill="{s["skin"]}" stroke="{L}" stroke-width="{lw}"/>')
    # head, turned toward the boy
    out.append(f'<circle cx="560" cy="108" r="14" fill="{s["skin"]}" stroke="{L}" stroke-width="{lw}"/>')
    out.append(f'<path d="M546 104 C 546 90, 566 86, 576 98 C 566 96, 556 98, 546 104 Z" fill="{hair}" stroke="{L}" stroke-width="{lw * .8}"/>')
    out.append(f'<circle cx="552" cy="108" r="1.3" fill="{L}"/>')
    return f'<g class="lead">{"".join(out)}</g>'


def label(s: dict, tx: float, ty: float, text: str, size: float, weight: int = 600, anchor: str = 'middle') -> str:
    return (f'<text x="{tx:.1f}" y="{ty:.1f}" text-anchor="{anchor}" font-family="{s["title_font"]}" '
            f'font-size="{size}" font-weight="{weight}" fill="{s["label"]}">{x(text)}</text>')


# ---------------------------------------------------------------- backgrounds and textures


def texture(s: dict) -> str:
    kind = s['texture']
    out = []
    if kind == 'fresco':
        # plaster seams and fine cracks, like an old wall
        for d in ('M0 118 C 140 112, 300 124, 430 116', 'M430 0 C 436 120, 428 240, 436 360',
                  'M230 40 L 252 58 L 248 76', 'M780 300 L 800 318 L 796 340', 'M620 20 L 640 30 L 656 26'):
            out.append(f'<path d="{d}" fill="none" stroke="#a88a5e" stroke-width=".8" opacity=".45"/>')
    elif kind == 'stars':
        seed = 7
        for _ in range(110):
            seed = (seed * 1103515245 + 12345) % 2**31
            sx = seed % W
            seed = (seed * 1103515245 + 12345) % 2**31
            sy = seed % H
            r = .4 + (seed % 7) / 10
            out.append(f'<circle class="tw" style="animation-delay:{(seed % 40) / 10:.1f}s" cx="{sx}" cy="{sy}" r="{r:.1f}" fill="#ffffff" opacity=".6"/>')
    elif kind == 'network':
        seed = 3
        pts = []
        for _ in range(34):
            seed = (seed * 1103515245 + 12345) % 2**31
            px = 510 + seed % 330
            seed = (seed * 1103515245 + 12345) % 2**31
            py = 40 + seed % 260
            pts.append((px, py))
        for a in range(len(pts)):
            for b in range(a + 1, len(pts)):
                d = math.dist(pts[a], pts[b])
                if d < 62:
                    out.append(f'<line x1="{pts[a][0]}" y1="{pts[a][1]}" x2="{pts[b][0]}" y2="{pts[b][1]}" stroke="{s["sulci"]}" stroke-width=".8" opacity=".9"/>')
        for i, (px, py) in enumerate(pts):
            out.append(f'<circle class="nd" style="animation-delay:{(i % 9) * .35:.2f}s" cx="{px}" cy="{py}" r="2" fill="{s["accent"]}" opacity=".55"/>')
    return ''.join(out)


def sulci(s: dict) -> str:
    # folds inside the mantle; in the fresco people have long read it as the shape of a brain
    ds = ('M540 110 C 580 80, 640 70, 700 80', 'M700 80 C 750 90, 800 120, 820 160',
          'M530 200 C 580 230, 650 250, 720 246', 'M740 244 C 790 236, 820 200, 826 170',
          'M610 60 C 620 46, 650 42, 670 50', 'M760 270 C 740 290, 700 298, 670 296')
    return ''.join(f'<path d="{d}" fill="none" stroke="{s["sulci"]}" stroke-width="1.6" opacity=".55"/>' for d in ds)


# ---------------------------------------------------------------- the whole picture


def creation(style: str, p: dict) -> str:
    s = STYLES[style]
    hero = p['hero']
    bg0, bg1 = s['bg']
    # model figures inside the mantle, forces around its rim
    model_pos = [(None, None), (640, 70), (718, 72), (800, 118), (806, 226), (720, 262)]
    force_pos = [(610, 236), (660, 276), (530, 200), (528, 92), (580, 52), (780, 66), (836, 182), (780, 292)]
    figs = []
    for (name, i), (mx, my) in zip(MODELS, model_pos):
        if mx is None:
            continue
        figs.append(woman(s, mx, my, 0.82, i))
        figs.append(label(s, mx, my + 46, name, 11.5))
    forces = []
    for j, (name, (fx, fy)) in enumerate(zip(FORCES, force_pos)):
        forces.append(woman(s, fx, fy, 0.5, j + 1, face=-1 if fx > 560 else 1, cls='frc'))
        forces.append(label(s, fx, fy + 30, name, 8.5, 500))
    spark = (
        f'<g class="spark"><circle cx="415" cy="191" r="16" fill="url(#halo)"/>'
        f'<circle cx="415" cy="191" r="2.6" fill="{s["spark"]}"/>'
        f'<path d="M415 180 L 415 202 M404 191 L 426 191" stroke="{s["spark"]}" stroke-width="1" opacity=".8"/></g>'
    )
    roles = ''.join(
        f'<text class="role" style="animation-delay:{i * 2.6:.1f}s" x="40" y="96" font-family="{s["title_font"]}" '
        f'font-size="19" font-weight="700" fill="{s["accent"]}">{x(r)}</text>'
        for i, r in enumerate(hero['roles'])
    )
    n = len(hero['roles'])
    style_css = (
        '.fig { animation: float 7s ease-in-out infinite; } .frc { animation: float 9s ease-in-out infinite; }'
        '.lead { animation: lean 7s ease-in-out infinite; }'
        '.spark { animation: spark 2.4s ease-in-out infinite; transform-origin: 415px 191px; }'
        '.scr { animation: blink 3s ease-in-out infinite; }'
        '.tw { animation: blink 4s ease-in-out infinite; } .nd { animation: blink 3.2s ease-in-out infinite; }'
        f'.role {{ opacity: 0; animation: cycle {n * 2.6:.1f}s linear infinite; }}'
        '@keyframes float { 50% { transform: translateY(-4px); } }'
        '@keyframes lean { 50% { transform: translate(-3px, 1px); } }'
        '@keyframes spark { 0%, 100% { opacity: .55; transform: scale(.85); } 50% { opacity: 1; transform: scale(1.15); } }'
        '@keyframes blink { 50% { opacity: .25; } }'
        f'@keyframes cycle {{ 0% {{ opacity: 0; }} {100 / n * .12:.2f}% {{ opacity: 1; }} {100 / n * .88:.2f}% {{ opacity: 1; }} '
        f'{100 / n:.2f}% {{ opacity: 0; }} 100% {{ opacity: 0; }} }}'
        '@media (prefers-reduced-motion: reduce) { * { animation: none !important; } .role { opacity: 0; } .role:first-of-type { opacity: 1; } }'
    )
    title_alt = (f'{p["name"]}, after The Creation of Adam: a curly-haired techie reaches toward AI models '
                 f'({", ".join(m for m, _ in MODELS)}) and the forces behind them ({", ".join(FORCES)}), drawn as robed figures.')
    body = (
        '<defs>'
        f'<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{bg0}"/><stop offset="1" stop-color="{bg1}"/></linearGradient>'
        f'<radialGradient id="halo"><stop offset="0" stop-color="{s["spark"]}" stop-opacity=".9"/><stop offset="1" stop-color="{s["spark"]}" stop-opacity="0"/></radialGradient>'
        f'<clipPath id="c"><rect width="{W}" height="{H}" rx="14"/></clipPath>'
        '</defs>'
        f'<g clip-path="url(#c)"><rect width="{W}" height="{H}" fill="url(#bg)"/>'
        + texture(s)
        + f'<path d="M0 300 C 110 276, 250 296, 380 316 L 380 {H} L 0 {H} Z" fill="{s["rock"]}" stroke="{s["line"]}" stroke-width=".8" opacity=".95"/>'
        + f'<path d="{MANTLE}" fill="{s["mantle"]}" fill-opacity="{s["mantle_op"]}" stroke="{s["line"]}" stroke-width="{s["line_w"]}"'
        + (' stroke-dasharray="2 5"' if style == 'constellation' else '') + '/>'
        + sulci(s)
        + ''.join(forces) + ''.join(figs) + lead(s)
        + label(s, 704, 176, 'Claude', 13, 700)
        + boy(s) + spark
        + f'<text x="40" y="52" font-family="{s["title_font"]}" font-size="26" font-weight="700" fill="{s["ink"]}">{x(p["name"])}</text>'
        + f'<text x="40" y="72" font-family="{MONO}" font-size="10" letter-spacing="1.5" fill="{s["muted"]}">THE CREATION OF INTELLIGENCE</text>'
        + roles
        + f'<text x="40" y="118" font-family="{SANS}" font-size="11.5" fill="{s["muted"]}">{x(hero["status"])}</text>'
        + f'<text x="{W - 16}" y="{H - 12}" text-anchor="end" font-family="{MONO}" font-size="9" fill="{s["muted"]}">after Michelangelo · {x(p["website"])}</text>'
        + '</g>'
        + f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="14" fill="none" stroke="{s["line"]}" stroke-opacity=".35"/>'
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{x(title_alt)}">'
        f'<title>{x(title_alt)}</title><style>{style_css}</style>{body}</svg>\n'
    )


def alt_text(p: dict) -> str:
    return (f'{p["name"]}: a curly-haired techie reaching toward AI models and the forces behind modern AI, '
            'after The Creation of Adam. ' + ', '.join(p['hero']['roles']) + '. ' + p['hero']['status'])


if __name__ == '__main__':
    prof = json.loads((ROOT / 'profile.json').read_text())
    (ROOT / 'svg').mkdir(exist_ok=True)
    for name in STYLES:
        (ROOT / f'svg/creation-{name}.svg').write_text(creation(name, prof))
    print('wrote', ', '.join(f'creation-{n}.svg' for n in STYLES))
