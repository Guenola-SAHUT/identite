#!/usr/bin/env python3
"""Digitise the signature "g Sahut", the mark of the visual identity.

Source: the oil painting "Fontaine de Provence", where the signature is complete and painted
in madder. The file is the public export of the former website, on the `sources-odoo` branch
of the `oeuvres` repository (934 x 1280 pixels).

The signature is only 260 pixels wide in this file: an automatic tracing closes the loops and
gives ragged edges. The constants `G` and `SAHUT` therefore follow the painted line by hand: each point is the
centre of the stroke and its width, read on the crop enlarged 6 times. The order and the
direction of the strokes are those of the painting. `signature-source.jpg` shows the painting,
then the result over the painting. Use a tracing instead when a scan of a signature is
available.

    uv run scripts/trace_signature_sahut.py [path of the oeuvres repository]

The default path is `../oeuvres`. Writes in `signature/`:
- `signature.svg`: the signature, in the colour `currentColor`;
- `icone.svg`: four stripes in colours of the paintings, for the browser tab;
- `signature-source.jpg`: the painting, then the painting with the digitised signature.
"""
from __future__ import annotations

import io
import subprocess
import sys
from pathlib import Path

import numpy as np
import potrace
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "signature"
SOURCE = "origin/sources-odoo:Archives Odoo/fontaine-de-provence.jpg"
# Origin of the coordinates of the strokes in the source, and their scale.
ORIGIN = (655, 1120)
SCALE = 6
# The madder of the signature, then the lemons of "Citrons et azulejos", the hull of "Chalutier
# au port" and the hull of "Bateau orange".
STRIPES = ("#8a1346", "#f0c02c", "#1b5bb0", "#dc3e1b")

# (x, y, width) of the centre line.
G = [
    [(338, 396, 9), (290, 393, 14), (220, 414, 16), (150, 458, 18), (92, 510, 25), (66, 548, 32),
     (88, 566, 30), (135, 548, 33), (200, 502, 34), (260, 446, 30), (302, 404, 20)],
    [(302, 404, 18), (264, 462, 25), (207, 525, 26), (150, 578, 22), (80, 640, 15), (0, 705, 13),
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
    """Centripetal Catmull-Rom curve through the points, the width included."""
    values = np.array(points, dtype=float)
    values = np.vstack([2 * values[0] - values[1], values, 2 * values[-1] - values[-2]])
    samples = []
    for index in range(len(values) - 3):
        p0, p1, p2, p3 = values[index:index + 4]
        t = np.cumsum([0, *(np.linalg.norm(b[:2] - a[:2]) ** 0.5 for a, b in ((p0, p1), (p1, p2), (p2, p3)))])
        for u in np.linspace(t[1], t[2], 60, endpoint=False):
            a1 = (t[1] - u) / (t[1] - t[0]) * p0 + (u - t[0]) / (t[1] - t[0]) * p1
            a2 = (t[2] - u) / (t[2] - t[1]) * p1 + (u - t[1]) / (t[2] - t[1]) * p2
            a3 = (t[3] - u) / (t[3] - t[2]) * p2 + (u - t[2]) / (t[3] - t[2]) * p3
            b1 = (t[2] - u) / (t[2] - t[0]) * a1 + (u - t[0]) / (t[2] - t[0]) * a2
            b2 = (t[3] - u) / (t[3] - t[1]) * a2 + (u - t[1]) / (t[3] - t[1]) * a3
            samples.append((t[2] - u) / (t[2] - t[1]) * b1 + (u - t[1]) / (t[2] - t[1]) * b2)
    samples.append(values[-2])
    return np.array(samples)


def outline(strokes: list, thicken: float = 0) -> tuple[str, float, float]:
    """Path of the strokes, its width and its height, in the unit of the strokes."""
    zoom, margin = 4, 60
    every = np.vstack([curve(stroke) for stroke in strokes])
    left, top = every[:, 0].min() - margin, every[:, 1].min() - margin
    right, bottom = every[:, 0].max() + margin, every[:, 1].max() + margin
    sheet = Image.new("1", (int((right - left) * zoom), int((bottom - top) * zoom)))
    draw = ImageDraw.Draw(sheet)
    for x, y, width in every:
        x, y, radius = (x - left) * zoom, (y - top) * zoom, (width + thicken) * zoom / 2
        draw.ellipse((x - radius, y - radius, x + radius, y + radius), fill=1)
    mask = np.asarray(sheet)
    rows, columns = np.flatnonzero(mask.any(axis=1)), np.flatnonzero(mask.any(axis=0))
    x0, y0, x1, y1 = columns[0], rows[0], columns[-1] + 1, rows[-1] + 1

    def text(point) -> str:
        return " ".join(f"{value:.1f}".rstrip("0").rstrip(".") for value in ((point.x - x0) / zoom, (point.y - y0) / zoom))

    commands = []
    # potracer traces the False pixels of the array: give it the inverse.
    for part in potrace.Bitmap(~mask).trace(turdsize=60, alphamax=1.3, opticurve=True, opttolerance=3):
        commands.append(f"M{text(part.start_point)}")
        for segment in part.segments:
            commands.append(f"L{text(segment.c)}L{text(segment.end_point)}" if segment.is_corner
                            else f"C{text(segment.c1)} {text(segment.c2)} {text(segment.end_point)}")
        commands.append("Z")
    return "".join(commands), (x1 - x0) / zoom, (y1 - y0) / zoom


def main() -> None:
    repository = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT.parent / "oeuvres"
    OUTPUT.mkdir(exist_ok=True)

    path, width, height = outline(G + SAHUT)
    (OUTPUT / "signature.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width:.0f} {height:.0f}" fill="currentColor">'
        f'<path fill-rule="evenodd" d="{path}"/></svg>\n', encoding="utf-8")
    print(f"signature: {width:.0f} x {height:.0f}")

    # The signature is not legible at 16 pixels: the icon has the stripes of the website.
    stripes = "".join(f'<path fill="{colour}" d="M{index * 128} 0h128v512h-128z"/>' for index, colour in enumerate(STRIPES))
    (OUTPUT / "icone.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512">{stripes}</svg>\n', encoding="utf-8")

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
