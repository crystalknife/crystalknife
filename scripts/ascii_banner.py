"""Turns assets/creation.jpg into coloured ASCII art and saves it as assets/creation-ascii.json.

Run this by hand when the painting changes; the daily build only reads the JSON, so CI needs
nothing beyond the standard library. Needs Pillow, NumPy and OpenCV:

    python -m pip install pillow numpy opencv-python-headless
    python scripts/ascii_banner.py            # optional: --cols 280 --font path/to/mono.ttf

How it works
- Every character cell is matched to the ASCII glyph whose shape best fits that patch of the
  painting (density first, then shape), so outlines like arms, faces and drapery survive.
- It sits on the same near-black as the rest of the README. Inside the figures, characters get
  denser and brighter where the painting is lit (skin, robes, ribbons); the plaster wall stays
  empty and the dark cloak and hill show only as a faint texture, so the figures come forward.
- Each figure is cut out of the painting (GrabCut, seeded by the rough outlines below), which
  decides its colour cell by cell, and its silhouette is saved as an outline drawn over the art.
- The AI logos (and the stickers on the laptop) stay as they are in the painting: cut out with
  their background removed and laid over cells cleared for them.
- Each figure gets its own colour: the boy (me) and the four AI women. Lightness inside a
  figure follows the painting's light and shade. Everything else keeps a dim version of the
  painting's own colour.
"""

from __future__ import annotations

import argparse
import base64
import io
import colorsys
import json
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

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
# One colour per figure, taken from the README's own palette (scripts/build.py) so the banner
# matches the work map, buttons and activity map.
FIGURES = {
    'boy': '#f2c42b',       # yellow: me, with the headphones and the laptop
    'claude': '#ff8a1f',    # orange: the woman in front with the star on her sash
    'chatgpt': '#8fb5a2',   # sage: the woman in green under the knot
    'code': '#7fb8e6',      # sky: the woman in blue under the code brackets
    'copilot': '#d68fd6',   # orchid: the golden-haired woman on the purple drape
}
LEVELS = 8
BG_INK = 0.34   # how much ink the background gets, so the figures stay in front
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
        return rgbhex(colorsys.hls_to_rgb(h, 0.20 + l * 0.14, min(1, s * 0.7)))
    name, lvl = key[:-1], int(key[-1])
    return shade(FIGURES[name], lvl / (LEVELS - 1))


def lift(c: str, k: float) -> str:
    """Mix a colour toward white by k, so logos read brighter than the figure around them."""
    r, g, b = hexrgb(c)
    return rgbhex((r + (1 - r) * k, g + (1 - g) * k, b + (1 - b) * k))


def shade(base: str, t: float) -> str:
    """The palette colour, dimmer in shadow (t = 0) and a touch brighter in full light (t = 1)."""
    h, l, s = colorsys.rgb_to_hls(*hexrgb(base))
    return rgbhex(colorsys.hls_to_rgb(h, min(0.94, l * (0.88 + 0.45 * t)), s))


# Logos in the painting: box in the 1600 x 726 frame, how wide their strokes are (px), gain, and
# an oval fade (0 = none) that drops the swirls around them.
LOGOS = {
    'openai': ((1025, 40, 1135, 150), 15, 3.2, 0.06),
    'code': ((1365, 135, 1480, 205), 11, 3.0, 0.0),
    'claude': ((947, 312, 1013, 378), 9, 3.0, 0.08),
    'copilot': ((1430, 390, 1545, 490), 41, 2.2, 0.08),
    'laptop': ((88, 592, 258, 698), 15, 2.6, 0.0),
}


def logo_alpha(im: Image.Image, box, stroke: int, gain: float, oval: float) -> np.ndarray:
    """How strongly each pixel of the box belongs to the logo's bright strokes (0..1), at 3x."""
    s = 3
    c = im.crop(box)
    c = c.resize((c.width * s, c.height * s), Image.LANCZOS)
    lum = c.convert('L')
    k = stroke * s | 1
    opened = lum.filter(ImageFilter.MinFilter(k)).filter(ImageFilter.MaxFilter(k))
    a = np.clip((np.asarray(ImageChops.subtract(lum, opened)).astype(float) / 255 - 0.06) * gain, 0, 1)
    if stroke > 30:   # a filled, colourful mark: keep what is bright and saturated
        hsv = np.asarray(c.convert('HSV')).astype(float) / 255
        a = np.clip(a * 0.4 + np.clip((hsv[..., 1] * hsv[..., 2] - 0.35) * 2.5, 0, 1), 0, 1)
    if oval:
        m = Image.new('L', c.size, 0)
        w, h = c.size
        ImageDraw.Draw(m).ellipse((w * oval, h * oval, w * (1 - oval), h * (1 - oval)), fill=255)
        a = a * np.asarray(m.filter(ImageFilter.GaussianBlur(w * 0.05))).astype(float) / 255
    return a


def logo_png(im: Image.Image, box, alpha: np.ndarray) -> str:
    """The logo in its own colours, background transparent, as a base64 PNG at 1.5x."""
    c = im.crop(box)
    c = c.resize((c.width * 3, c.height * 3), Image.LANCZOS)
    rgb = np.clip(np.asarray(c).astype(float) / 255 * 1.3 + 0.05, 0, 1)
    rgb[alpha < 0.02] = 0                       # empty pixels compress to nothing
    out = Image.fromarray((np.dstack([rgb, alpha]) * 255).astype('uint8'), 'RGBA')
    out = out.resize((round(c.width / 3 * 1.5), round(c.height / 3 * 1.5)), Image.LANCZOS)
    out = out.quantize(96, method=Image.Quantize.FASTOCTREE)
    buf = io.BytesIO()
    out.save(buf, 'PNG', optimize=True)
    return base64.b64encode(buf.getvalue()).decode()


def figure_masks(im: Image.Image) -> np.ndarray:
    """Region index per pixel (ORDER), with each figure refined from its rough outline by GrabCut."""
    w, h = im.size
    bgr = cv2.bilateralFilter(cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR), 9, 50, 9)
    region = np.zeros((h, w), np.uint8)
    rough = np.zeros((h, w), np.uint8)
    for name, poly in REGIONS:
        cv2.fillPoly(rough, [np.array(poly, np.int32)], ORDER.index(name))
    region[rough == ORDER.index('cloak')] = ORDER.index('cloak')
    k = np.ones((3, 3), np.uint8)
    for name in ORDER[2:]:                      # back to front, so later figures sit on top
        poly = np.zeros((h, w), np.uint8)
        for n, pts in REGIONS:
            if n == name:
                cv2.fillPoly(poly, [np.array(pts, np.int32)], 1)
        gm = np.full((h, w), cv2.GC_BGD, np.uint8)
        gm[cv2.dilate(poly, k, iterations=30) > 0] = cv2.GC_PR_BGD
        gm[poly > 0] = cv2.GC_PR_FGD
        gm[cv2.erode(poly, k, iterations=12) > 0] = cv2.GC_FGD
        cv2.grabCut(bgr, gm, None, np.zeros((1, 65)), np.zeros((1, 65)), 5, cv2.GC_INIT_WITH_MASK)
        m = ((gm == cv2.GC_FGD) | (gm == cv2.GC_PR_FGD)).astype(np.uint8)
        m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((7, 7), np.uint8))
        m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
        region[m > 0] = ORDER.index(name)
    return region


def outlines(region: np.ndarray) -> dict[str, list[list[int]]]:
    """Each figure's visible silhouette as smoothed polylines (flat x, y lists), frame edges left out."""
    h, w = region.shape
    out = {}
    for name in FIGURES:
        m = (region == ORDER.index(name)).astype(np.uint8)
        cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        lines = []
        for c in cs:
            if cv2.contourArea(c) < 1500:
                continue
            pts = c[:, 0, :].astype(float)
            n = len(pts)
            win = 15
            pad = np.concatenate([pts[-win:], pts, pts[:win]])
            ker = np.ones(2 * win + 1) / (2 * win + 1)
            smooth = np.stack([np.convolve(pad[:, i], ker, 'valid') for i in (0, 1)], 1)[:n]
            on_edge = (pts[:, 0] < 4) | (pts[:, 1] < 4) | (pts[:, 0] > w - 5) | (pts[:, 1] > h - 5)
            run = []
            for i in range(n + 1):
                j = i % n
                if on_edge[j] or i == n:
                    if len(run) > 20:
                        lines.append(run)
                    run = []
                else:
                    run.append(j)
            out.setdefault(name, [])
            for run in lines:
                seg = cv2.approxPolyDP(smooth[run].astype(np.float32).reshape(-1, 1, 2), 1.5, False)[:, 0, :]
                out[name].append([int(round(v)) for xy in seg for v in xy])
            lines = []
    return out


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

    full_region = figure_masks(im)
    region = np.asarray(Image.fromarray(full_region).resize((cols, rows), Image.NEAREST))

    # Figures: local contrast so faces and hands keep their shading; lit = more ink.
    fig_l = im.convert('L').filter(ImageFilter.UnsharpMask(radius=18, percent=150, threshold=0))
    fig_ink = np.asarray(fig_l.resize((cols * gw, rows * gh), Image.LANCZOS)).astype(float) / 255
    fig_cell = np.asarray(fig_l.resize((cols, rows), Image.BOX)).astype(float) / 255
    # Background: softened; only the darker cloak and hill get a little ink, the plaster none.
    bg_l = np.asarray(im.convert('L').filter(ImageFilter.GaussianBlur(3)).resize((cols * gw, rows * gh), Image.LANCZOS)).astype(float) / 255
    bg_ink = np.clip((0.70 - bg_l) / 0.55, 0, 1)
    rgb = np.asarray(im.resize((cols, rows), Image.BOX)).astype(float) / 255

    fig_p = fig_ink.reshape(rows, gh, cols, gw).transpose(0, 2, 1, 3).reshape(rows, cols, -1)
    bg_p = bg_ink.reshape(rows, gh, cols, gw).transpose(0, 2, 1, 3).reshape(rows, cols, -1)

    lines, keys = [], []
    for r in range(rows):
        line, krow = [], []
        for c in range(cols):
            name = ORDER[region[r, c]]
            fig = name in FIGURES
            t = np.clip((0.26 + 0.74 * fig_p[r, c] ** 0.75) * dens if fig else bg_p[r, c] * dens * BG_INK, 0, 1)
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

    # Logos: clear the main grid under their strokes, then keep the painting's own logo on top.
    logos = []
    for name, (box, stroke, gain, oval) in LOGOS.items():
        x0, y0, x1, y1 = box
        al = logo_alpha(im, box, stroke, gain, oval)
        alim = Image.fromarray((al * 255).astype('uint8'))
        grown = alim.filter(ImageFilter.MaxFilter(3 * 7))
        full = Image.new('L', (w, h), 0)
        full.paste(grown.resize((x1 - x0, y1 - y0), Image.LANCZOS), (x0, y0))
        clear = np.asarray(full.resize((cols, rows), Image.BOX)).astype(float) / 255
        for r, c in zip(*np.nonzero(clear > 0.04)):
            lines[r] = lines[r][:c] + ' ' + lines[r][c + 1:]
        logos.append({'name': name, 'box': list(box), 'png': logo_png(im, box, al)})

    palette = sorted({k for row in keys for k in row})
    index = {k: i for i, k in enumerate(palette)}
    data = {
        'source': 'assets/creation.jpg',
        'cols': cols,
        'rows': rows,
        'paper': '#0b0f0d',
        'palette': [colour(k) for k in palette],
        'figures': {k: v for k, v in FIGURES.items()},
        'logos': logos,
        'outlines': outlines(full_region),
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
