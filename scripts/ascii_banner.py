"""Turns assets/creation.jpg into coloured ASCII art and saves it as assets/creation-ascii.json.

Run this by hand when the painting changes; the daily build only reads the JSON, so CI needs
nothing beyond the standard library. Needs Pillow and NumPy:

    python -m pip install pillow numpy
    python scripts/ascii_banner.py            # optional: --cols 280 --font path/to/mono.ttf

How it works
- Every character cell is matched to the ASCII glyph whose shape best fits that patch of the
  painting (density first, then shape), so outlines like arms, faces and drapery survive.
- Ink goes where the painting is dark, the way a pencil copy on paper would, so the plaster
  background stays blank and the figures come forward.
- Each figure gets its own colour: the boy (me) and the four AI women. Lightness inside a
  figure follows the painting's light and shade. Everything else (sky, hill, the red cloak,
  ribbons) keeps a muted version of the painting's own colour.
"""

from __future__ import annotations

import argparse
import colorsys
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / 'assets/creation.jpg'
OUT = ROOT / 'assets/creation-ascii.json'

# Figure outlines in the 1600 x 726 frame of creation.jpg. Later entries sit on top.
REGIONS = [
    ('cloak', [(690, 330), (700, 250), (740, 170), (800, 100), (870, 50), (960, 15), (1080, 0), (1600, 0), (1600, 640),
               (1450, 640), (1300, 600), (1150, 600), (1000, 560), (880, 520), (800, 480), (730, 420)]),
    ('chatgpt', [(800, 230), (800, 170), (830, 110), (880, 80), (950, 80), (1010, 100), (1040, 40), (1100, 0), (1330, 0),
                 (1330, 70), (1250, 150), (1150, 200), (1100, 250), (1060, 280), (1000, 300), (960, 290), (900, 260), (850, 250)]),
    ('chatgpt', [(1030, 0), (1330, 0), (1340, 40), (1300, 90), (1200, 140), (1100, 160), (1040, 140)]),
    ('code', [(1160, 200), (1160, 140), (1180, 110), (1230, 100), (1280, 115), (1300, 90), (1400, 40), (1500, 20), (1600, 20),
              (1600, 280), (1500, 300), (1400, 300), (1330, 290), (1270, 280), (1240, 255), (1180, 255), (1120, 265),
              (1060, 285), (1030, 305), (990, 315), (985, 290), (1030, 275), (1100, 250), (1170, 235)]),
    ('copilot', [(1240, 330), (1250, 290), (1270, 270), (1310, 265), (1350, 280), (1420, 290), (1500, 320), (1600, 330),
                 (1600, 640), (1450, 650), (1350, 590), (1280, 560), (1230, 520), (1200, 480), (1150, 470), (1060, 455),
                 (1040, 430), (1070, 420), (1150, 420), (1210, 410), (1240, 380), (1200, 365), (1175, 350), (1190, 335)]),
    ('claude', [(605, 325), (640, 312), (700, 318), (760, 322), (800, 318), (810, 290), (800, 250), (830, 225), (890, 220),
                (950, 230), (990, 260), (980, 300), (1000, 320), (1080, 330), (1180, 345), (1220, 370), (1210, 395),
                (1140, 415), (1060, 420), (1040, 445), (1100, 470), (1200, 490), (1240, 530), (1300, 580), (1250, 590),
                (1150, 580), (1050, 560), (950, 530), (890, 450), (870, 410), (830, 370), (780, 355), (700, 345), (640, 345)]),
    ('boy', [(0, 345), (60, 330), (95, 305), (95, 250), (130, 228), (190, 225), (230, 245), (240, 290), (230, 330), (280, 340),
             (340, 342), (380, 325), (440, 305), (500, 290), (540, 290), (570, 305), (597, 322), (575, 333), (540, 328),
             (500, 325), (440, 350), (400, 375), (420, 390), (455, 405), (470, 445), (480, 500), (510, 560), (555, 620),
             (610, 650), (670, 665), (690, 695), (660, 705), (590, 695), (520, 685), (430, 675), (330, 665), (270, 700),
             (258, 726), (0, 726)]),
]
ORDER = ['bg', 'cloak', 'chatgpt', 'code', 'copilot', 'claude', 'boy']
# One colour per figure, chosen to stay apart from each other on the parchment.
FIGURES = {
    'boy': '#e0a000',       # gold: me, with the headphones and the laptop
    'claude': '#ec3d1c',    # vermilion: the woman in front with the star on her sash
    'chatgpt': '#0ea371',   # emerald: the woman in green under the knot
    'code': '#2563eb',      # royal blue: the woman in blue under the code brackets
    'copilot': '#a21cf0',   # violet: the golden-haired woman on the purple drape
}
LEVELS = 8
BG_INK = 0.38   # how much ink the background gets, so the figures stay in front
BG_L = 0.50
ASPECT = 0.6 / 1.12        # glyph advance / line height, matches the SVG
GLYPHS = [chr(i) for i in range(32, 127) if chr(i) not in '`"\'&<>']


def glyph_bitmaps(font_path: str, gw: int = 8, gh: int = 15) -> tuple[np.ndarray, np.ndarray]:
    font = ImageFont.truetype(font_path, 52)
    maps = []
    for ch in GLYPHS:
        im = Image.new('L', (gw * 4, gh * 4), 0)
        ImageDraw.Draw(im).text((2, 0), ch, fill=255, font=font)
        maps.append(np.asarray(im.resize((gw, gh), Image.BOX)).astype(float) / 255)
    maps = np.stack(maps)
    blurred = np.stack([np.asarray(Image.fromarray((m * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(0.8)))
                        .astype(float) / 255 for m in maps])
    return maps.mean((1, 2)), blurred.reshape(len(GLYPHS), -1)


def hexrgb(h: str) -> tuple[float, float, float]:
    return tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))


def rgbhex(c) -> str:
    return '#%02x%02x%02x' % tuple(max(0, min(255, round(v * 255))) for v in c)


def colour(key: str) -> str:
    if key.startswith('bg'):
        h, l, s = colorsys.rgb_to_hls(*hexrgb('#' + key[2:]))
        return rgbhex(colorsys.hls_to_rgb(h, BG_L + l * 0.22, s * 0.35))
    name, lvl = key[:-1], int(key[-1])
    h, _l, _s = colorsys.rgb_to_hls(*hexrgb(FIGURES[name]))
    return rgbhex(colorsys.hls_to_rgb(h, 0.50 - 0.26 * lvl / (LEVELS - 1), 1.0))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument('--cols', type=int, default=280)
    ap.add_argument('--font', default='/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf')
    ap.add_argument('--preview', help='also save a PNG preview here')
    a = ap.parse_args()

    gmean, gshape = glyph_bitmaps(a.font)
    dens = gmean.max()
    gw, gh = 8, 15

    im = Image.open(SRC).convert('RGB')
    w, h = im.size
    cols = a.cols
    rows = round(h / (w / cols / ASPECT))

    mask = Image.new('L', im.size, 0)
    draw = ImageDraw.Draw(mask)
    for name, poly in REGIONS:
        draw.polygon(poly, fill=ORDER.index(name))
    region = np.asarray(mask.resize((cols, rows), Image.NEAREST))

    # Figures: local contrast so faces and hands keep their shading.
    fig_l = im.convert('L').filter(ImageFilter.UnsharpMask(radius=18, percent=150, threshold=0))
    fig_ink = 1 - np.asarray(fig_l.resize((cols * gw, rows * gh), Image.LANCZOS)).astype(float) / 255
    fig_cell = 1 - np.asarray(fig_l.resize((cols, rows), Image.BOX)).astype(float) / 255
    # Background: softened so the plaster's cracks and grain don't turn into noise.
    bg_l = np.asarray(im.convert('L').filter(ImageFilter.GaussianBlur(3)).resize((cols * gw, rows * gh), Image.LANCZOS)).astype(float) / 255
    bg_ink = np.clip(((1 - np.clip((bg_l - 0.78) * 1.5 + 0.78, 0, 1)) - 0.22) / 0.78, 0, 1)
    rgb = np.asarray(im.resize((cols, rows), Image.BOX)).astype(float) / 255

    fig_p = fig_ink.reshape(rows, gh, cols, gw).transpose(0, 2, 1, 3).reshape(rows, cols, -1)
    bg_p = bg_ink.reshape(rows, gh, cols, gw).transpose(0, 2, 1, 3).reshape(rows, cols, -1)

    lines, keys = [], []
    for r in range(rows):
        line, krow = [], []
        for c in range(cols):
            name = ORDER[region[r, c]]
            fig = name in FIGURES
            t = np.clip((0.16 + 0.84 * fig_p[r, c]) * dens if fig else bg_p[r, c] * dens * BG_INK, 0, 1)
            tm = t.mean()
            cand = np.argsort(np.abs(gmean - tm))[:10]
            err = ((gshape[cand] - t) ** 2).sum(1) + 4 * (gmean[cand] - tm) ** 2 * t.size
            ch = GLYPHS[int(cand[err.argmin()])]
            line.append(ch)
            if fig:
                krow.append(f'{name}{min(LEVELS - 1, int(fig_cell[r, c] * LEVELS))}')
            else:
                krow.append('bg' + rgbhex(np.round(rgb[r, c] * 4) / 4)[1:])
        lines.append(''.join(line))
        keys.append(krow)

    palette = sorted({k for row in keys for k in row})
    index = {k: i for i, k in enumerate(palette)}
    data = {
        'source': 'assets/creation.jpg',
        'cols': cols,
        'rows': rows,
        'paper': '#f4ecda',
        'palette': [colour(k) for k in palette],
        'figures': {k: v for k, v in FIGURES.items()},
        'lines': lines,
        # one palette index per character, as base-36 pairs per row
        'colours': [''.join(np.base_repr(index[k], 36).rjust(2, '0') for k in row) for row in keys],
    }
    OUT.write_text(json.dumps(data, separators=(',', ':')) + '\n')
    print(f'wrote {OUT.relative_to(ROOT)}: {cols} x {rows}, {len(palette)} colours')

    if a.preview:
        pw = 1600
        cw, chh = pw / cols, h / rows
        img = Image.new('RGB', (pw, h), data['paper'])
        d = ImageDraw.Draw(img)
        f = ImageFont.truetype(a.font, max(6, round(chh * 0.9)))
        pal = data['palette']
        for r in range(rows):
            for c in range(cols):
                if lines[r][c] != ' ':
                    d.text((c * cw, r * chh), lines[r][c], fill=pal[index[keys[r][c]]], font=f)
        img.save(a.preview)


if __name__ == '__main__':
    main()
