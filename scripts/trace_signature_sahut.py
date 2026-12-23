#!/usr/bin/env python3
"""Digitise the signature "g Sahut", the mark of the visual identity.

Source: the oil painting "Fontaine de Provence", where the signature is complete and painted
in madder. The file is the public export of the former website, on the `sources-odoo` branch
of the `oeuvres` repository (934 x 1280 pixels).

The signature is only 260 pixels wide in this file: an automatic tracing closes the loops and
gives ragged edges. The constants `G` and `SAHUT` therefore follow the painted line by hand: each point is the
centre of the stroke and its width, read on the crop enlarged 6 times. A smooth curve passes
near the points, and the outline is drawn from this curve. The order and the
direction of the strokes are those of the painting. `signature-source.jpg` shows the painting,
then the result over the painting. Use a tracing instead when a scan of a signature is
available.

    uv run scripts/trace_signature_sahut.py [path of the oeuvres repository]

The default path is `../oeuvres`. Writes in `signature/`:
- `signature.svg`: the signature, in the colour `currentColor`;
- `gestes.json`: the strokes one by one, in the order of the hand, for the animation of the website;
- `icone.svg`: four stripes in colours of the paintings, for the browser tab;
- `icone-grande.svg`: the signature under the stripes, for the home screen of a telephone;
- `signature-source.jpg`: the painting, then the painting with the digitised signature.
"""
from __future__ import annotations

import io
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy.interpolate import PchipInterpolator, splev, splprep
from scipy.ndimage import gaussian_filter1d

ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "signature"
SOURCE = "origin/sources-odoo:Archives Odoo/fontaine-de-provence.jpg"
# Origin of the coordinates of the strokes in the source, and their scale.
ORIGIN = (655, 1120)
SCALE = 6
# Mean distance between the smooth curve and the points of the strokes, and length over which the
# width is averaged (in half units). The strokes are 6 to 42 units wide.
TOLERANCE = 3.5
WIDTH_SMOOTHING = 24
# The madder of the signature, then the lemons of "Citrons et azulejos", the hull of "Chalutier
# au port" and the hull of "Bateau orange".
STRIPES = ("#8a1346", "#f0c02c", "#1b5bb0", "#dc3e1b")
# The large icon: the brand blue of the website as its ground, under four stripes.
GROUND = "#365f6b"
BAND = ("#8a1346", "#f0c02c", "#dc3e1b", "#66823f")

# (x, y, width) of the centre line.
G = [
    [(338, 396, 9), (290, 393, 14), (220, 414, 16), (150, 458, 18), (92, 510, 25), (66, 548, 32),
     (88, 566, 30), (135, 548, 33), (200, 502, 34), (260, 446, 30), (302, 404, 20)],
    [(300, 406, 14), (264, 462, 25), (207, 525, 26), (150, 578, 22), (80, 640, 15), (0, 705, 13),
     (-100, 780, 13), (-180, 845, 14), (-232, 886, 20), (-257, 882, 24), (-250, 842, 22),
     (-215, 790, 24), (-150, 742, 21), (-80, 702, 12), (0, 657, 10), (80, 614, 10), (140, 594, 9),
     (178, 590, 6)],
]
SAHUT = [
    [(585, 234, 25), (577, 213, 23), (540, 208, 18), (490, 225, 20), (440, 265, 22), (402, 315, 26),
     (381, 370, 30), (374, 430, 30), (365, 490, 28), (349, 545, 20), (318, 592, 14), (270, 645, 12),
     (200, 715, 10), (130, 775, 8), (85, 805, 5)],
    [(500, 548, 15), (465, 538, 20), (415, 556, 21), (360, 592, 26), (330, 622, 30), (352, 632, 28),
     (405, 607, 23), (455, 567, 19), (478, 548, 16)],
    [(478, 548, 16), (452, 582, 20), (432, 618, 23), (460, 630, 22), (510, 616, 16), (560, 602, 14)],
    [(728, 338, 42), (702, 385, 29), (665, 440, 27), (630, 500, 26), (600, 560, 24), (572, 614, 18)],
    [(576, 608, 12), (612, 574, 16), (658, 541, 17), (692, 537, 20), (680, 575, 21), (650, 622, 18)],
    [(654, 616, 11), (692, 580, 15), (734, 552, 17), (762, 548, 19), (760, 580, 19), (768, 606, 19),
     (800, 588, 17), (845, 549, 19), (871, 530, 23), (862, 565, 22), (850, 602, 20), (874, 614, 15),
     (920, 605, 12), (962, 592, 9)],
    [(1150, 278, 30), (1105, 345, 26), (1060, 420, 26), (1020, 500, 22), (985, 560, 18), (950, 606, 19),
     (930, 630, 26), (965, 627, 26), (1020, 622, 20), (1076, 628, 7)],
    [(845, 462, 20), (900, 446, 24), (980, 444, 26), (1060, 440, 28), (1160, 432, 30), (1250, 426, 30),
     (1300, 425, 29)],
]


def curve(points: list[tuple[float, float, float]]) -> np.ndarray:
    """Smooth curve near the points, the width included.

    The points are read by eye: a curve through each of them shows every small error as a bump.
    A smoothing spline passes near them, at `TOLERANCE` on average, as a hand does in one
    gesture. It keeps the two ends of the stroke.
    """
    values = np.array(points, dtype=float)
    steps = np.linalg.norm(np.diff(values[:, :2], axis=0), axis=1) ** 0.5
    position = np.concatenate([[0], np.cumsum(steps)]) / steps.sum()
    weights = np.ones(len(values))
    weights[[0, -1]] = 20
    degree = min(3, len(values) - 1)
    line, _ = splprep(values[:, :2].T, u=position, w=weights, k=degree, s=len(values) * TOLERANCE**2)
    # Points at equal distances along the line: the width then changes at a regular pace.
    fine = np.linspace(0, 1, 4000)
    x, y = splev(fine, line)
    length = np.concatenate([[0], np.cumsum(np.hypot(np.diff(x), np.diff(y)))])
    even = np.interp(np.linspace(0, length[-1], max(int(length[-1] * 2), 50)), length, fine)
    width = gaussian_filter1d(PchipInterpolator(position, values[:, 2])(even), sigma=WIDTH_SMOOTHING, mode="nearest")
    return np.column_stack([*splev(even, line), width])


def outline(strokes: list) -> tuple[list[dict], float, float]:
    """The shape of each stroke with its centre line, then the width and the height of the whole.

    Each stroke is one closed shape: its two sides, as cubic Bézier curves, and a round cap at
    each end. The shapes overlap where the strokes cross. The rule `nonzero` fills them as one.
    """
    curves = [curve(stroke) for stroke in strokes]
    every = np.vstack(curves)
    radius = every[:, 2] / 2
    left, top = (every[:, 0] - radius).min(), (every[:, 1] - radius).min()
    right, bottom = (every[:, 0] + radius).max(), (every[:, 1] + radius).max()

    def text(x: float, y: float) -> str:
        return " ".join(f"{value:.1f}".rstrip("0").rstrip(".") for value in (x - left, y - top))

    def side(points: np.ndarray, knots: np.ndarray) -> str:
        """Cubic Bézier curves through the knots, with the tangents of the line."""
        commands = []
        for start, end in zip(knots, knots[1:]):
            step = 1 if end > start else -1
            first, last = points[start], points[end]
            before = points[start + step] - first
            after = last - points[end - step]
            span = np.abs(np.diff(points[start:end + step if end + step >= 0 else None:step], axis=0))
            handle = np.hypot(*span.T).sum() / 3
            control = [
                point + sign * vector / max(np.hypot(*vector), 1e-9) * handle
                for point, vector, sign in ((first, before, 1), (last, after, -1))
            ]
            commands.append(f"C{text(*control[0])} {text(*control[1])} {text(*last)}")
        return "".join(commands)

    shapes = []
    for samples in curves:
        line, half = samples[:, :2], samples[:, 2:] / 2
        tangent = np.gradient(line, axis=0)
        tangent /= np.hypot(*tangent.T)[:, None]
        normal = np.column_stack([-tangent[:, 1], tangent[:, 0]])
        # More knots where the line turns.
        turn = np.abs(np.gradient(np.unwrap(np.arctan2(tangent[:, 1], tangent[:, 0]))))
        pace = np.concatenate([[0], np.cumsum(np.maximum(turn[1:] / 0.4, 0.5 / 45))])
        knots = np.unique(np.searchsorted(pace, np.linspace(0, pace[-1], int(np.ceil(pace[-1])) + 1)).clip(0, len(line) - 1))
        one, two = line + normal * half, line - normal * half
        start, end = half[0, 0], half[-1, 0]
        # The centre line goes beyond the two round caps: a mask drawn along it uncovers them.
        first, last = line[0] - tangent[0] * start, line[-1] + tangent[-1] * end
        shapes.append({
            "shape": f"M{text(*one[0])}{side(one, knots)}"
                     f"A{end:.1f} {end:.1f} 0 0 0 {text(*two[-1])}{side(two, knots[::-1])}"
                     f"A{start:.1f} {start:.1f} 0 0 0 {text(*one[0])}Z",
            "line": f"M{text(*first)}L{text(*line[0])}{side(line, knots)}L{text(*last)}",
            "width": round(float(samples[:, 2].max()) * 1.2 + 2),
            "length": round(float(np.hypot(*np.diff(line, axis=0).T).sum())),
        })
    return shapes, right - left, bottom - top


def main() -> None:
    repository = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT.parent / "oeuvres"
    OUTPUT.mkdir(exist_ok=True)

    strokes, width, height = outline(G + SAHUT)
    path = "".join(stroke["shape"] for stroke in strokes)
    (OUTPUT / "signature.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width:.0f} {height:.0f}" fill="currentColor">'
        f'<path d="{path}"/></svg>\n', encoding="utf-8")
    print(f"signature: {width:.0f} x {height:.0f}")
    # The strokes in the order of the hand: the website draws them one after the other.
    (OUTPUT / "gestes.json").write_text(json.dumps(
        {"width": round(width), "height": round(height), "strokes": strokes}, indent=1) + "\n", encoding="utf-8")

    # The browser tab has 16 to 32 pixels: no letter of the signature is legible there. The small
    # icon has the stripes of the website only.
    size = 512 // len(STRIPES)
    (OUTPUT / "icone.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512">'
        + "".join(f'<path fill="{colour}" d="M{index * size} 0h{size}v512h-{size}z"/>' for index, colour in enumerate(STRIPES))
        + "</svg>\n", encoding="utf-8")

    # The icon of a home screen is large enough for the whole signature, under the stripes.
    scale = 424 / width
    band = 512 / len(BAND)
    (OUTPUT / "icone-grande.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512">'
        f'<path fill="{GROUND}" d="M0 0h512v512H0z"/>'
        + "".join(f'<path fill="{colour}" d="M{index * band:g} 0h{band:g}v132h-{band:g}z"/>' for index, colour in enumerate(BAND))
        + f'<path fill="#fff" stroke="#fff" stroke-width="8" transform="translate(44 {322 - height * scale / 2:.1f}) scale({scale:.4f})" d="{path}"/>'
        "</svg>\n", encoding="utf-8")

    data = subprocess.run(["git", "-C", str(repository), "show", SOURCE], check=True, capture_output=True).stdout
    painting = Image.open(io.BytesIO(data)).convert("RGB")
    box = (ORIGIN[0] - 55, ORIGIN[1] + 15, ORIGIN[0] + 235, ORIGIN[1] + 158)
    zoom = 4
    crop = painting.crop(box).resize(((box[2] - box[0]) * zoom, (box[3] - box[1]) * zoom), Image.Resampling.LANCZOS)
    overlay = crop.copy()
    draw = ImageDraw.Draw(overlay)
    for stroke in G + SAHUT:
        for x, y, stroke_width in curve(stroke):
            x = (x / SCALE + ORIGIN[0] - box[0]) * zoom
            y = (y / SCALE + ORIGIN[1] - box[1]) * zoom
            radius = stroke_width / SCALE * zoom / 2
            draw.ellipse((x - radius, y - radius, x + radius, y + radius), fill="white")
    check = Image.new("RGB", (crop.width, crop.height * 2))
    check.paste(crop, (0, 0))
    check.paste(overlay, (0, crop.height))
    check.save(OUTPUT / "signature-source.jpg", quality=85)


if __name__ == "__main__":
    main()
