#!/usr/bin/env python3
"""Vectorise the painted signature of Guénola SAHUT.

Source: the oil painting of the beach at Cabourg (150 x 80 cm), scanned at
17917 x 9567 pixels: `Site Internet/Huile/Cabourg/cabourg+signature150x80.jpg`
in the asset folder. The signature reads "G de Sandol", her painter's name.
It is painted in dark brown on light sand, bottom right of the canvas.

The script crops the signature at full resolution, keeps the pixels that are
darker than the paint around them, removes the specks of dark paint that do
not touch the signature, and traces the result with potrace (`potracer`, a
pure Python port). The tracing keeps the shape of every stroke: there is no
redrawing.

    uv run scripts/trace_signature.py

Needs the asset folder (see `sources.py`). Writes:
- `explorations/direction-1-signature/signature.svg`: the traced signature;
- `explorations/direction-1-signature/signature-source.jpg`: the crop, reduced,
  for comparison with the tracing;
- `explorations/direction-1-signature/signature.json`: the source, the crop box
  and the measured colour of the signature paint.
"""
from __future__ import annotations

import json

import numpy as np
import potrace
from PIL import Image, ImageFilter
from scipy import ndimage

from couleurs import rgb_to_hex
from sources import EXPLORATIONS, assets_folder

SOURCE = "Site Internet/Huile/Cabourg/cabourg+signature150x80.jpg"
# Crop box in pixels of the full scan (left, top, right, bottom).
CROP = (15250, 8360, 16950, 9150)
# Hysteresis threshold on the blurred crop (luminance 0 to 255). The signature
# paint has a luminance of 30 to 60, the darkest paint around it starts at about
# 75. Pixels darker than CORE are surely ink. Pixels darker than EDGE are ink
# only when they touch a core part: this keeps the full width of the strokes
# and rejects the dark paint of the figures near the signature.
CORE = 62
EDGE = 100
# A blur before the threshold removes the canvas grain from the edges. The
# strokes are 18 to 30 pixels wide, so a 2.5 pixel blur does not change them.
BLUR_RADIUS = 2.5
# Core parts smaller than this area (in pixels of the full scan) are specks.
MINIMUM_PART = 400
OUTPUT = EXPLORATIONS / "direction-1-signature"


def ink_mask(crop: Image.Image) -> np.ndarray:
    grey = np.asarray(crop.convert("L").filter(ImageFilter.GaussianBlur(BLUR_RADIUS)))
    core = grey < CORE
    labels, count = ndimage.label(core)
    sizes = ndimage.sum(core, labels, range(1, count + 1))
    core = np.isin(labels, 1 + np.flatnonzero(sizes >= MINIMUM_PART))
    edge = grey < EDGE
    labels, count = ndimage.label(edge)
    touching = np.unique(labels[core & edge])
    keep = np.isin(labels, touching[touching > 0])
    print(f"core parts kept: {int((sizes >= MINIMUM_PART).sum())}, ink parts: {len(touching)}")
    return keep


def number(value: float) -> str:
    return f"{value:.1f}".rstrip("0").rstrip(".")


def svg_path(mask: np.ndarray) -> tuple[str, tuple[int, int, int, int]]:
    rows = np.flatnonzero(mask.any(axis=1))
    columns = np.flatnonzero(mask.any(axis=0))
    top, bottom = rows[0], rows[-1] + 1
    left, right = columns[0], columns[-1] + 1
    # potracer traces the False pixels of the array: give it the inverse.
    traced = potrace.Bitmap(~mask).trace(
        turdsize=20, alphamax=1.1, opticurve=True, opttolerance=0.4
    )
    commands = []
    for curve in traced:
        start = curve.start_point
        commands.append(f"M{number(start.x - left)} {number(start.y - top)}")
        for segment in curve.segments:
            end = segment.end_point
            if segment.is_corner:
                commands.append(
                    f"L{number(segment.c.x - left)} {number(segment.c.y - top)}"
                    f"L{number(end.x - left)} {number(end.y - top)}"
                )
            else:
                commands.append(
                    f"C{number(segment.c1.x - left)} {number(segment.c1.y - top)} "
                    f"{number(segment.c2.x - left)} {number(segment.c2.y - top)} "
                    f"{number(end.x - left)} {number(end.y - top)}"
                )
        commands.append("Z")
    return "".join(commands), (left, top, right, bottom)


def main() -> None:
    source = assets_folder() / SOURCE
    with Image.open(source) as scan:
        crop = scan.crop(CROP).convert("RGB")
    mask = ink_mask(crop)
    pixels = np.asarray(crop)
    darkest = mask & (np.asarray(crop.convert("L")) < CORE)
    paint = rgb_to_hex(pixels[darkest].mean(axis=0))
    path, (left, top, right, bottom) = svg_path(mask)
    width, height = right - left, bottom - top
    OUTPUT.mkdir(parents=True, exist_ok=True)
    (OUTPUT / "signature.svg").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'width="{width}" height="{height}">\n'
        f"<!-- Traced from {SOURCE}, crop {CROP}, then ink box "
        f"({left}, {top}, {right}, {bottom}) inside the crop. -->\n"
        f'<path fill-rule="evenodd" d="{path}"/>\n</svg>\n',
        encoding="utf-8",
    )
    preview = crop.crop((left - 40, top - 40, right + 40, bottom + 40))
    preview.thumbnail((900, 900), Image.Resampling.LANCZOS)
    preview.save(OUTPUT / "signature-source.jpg", quality=86)
    (OUTPUT / "signature.json").write_text(json.dumps({
        "source": SOURCE,
        "recadrage": CROP,
        "encre": [int(left), int(top), int(right), int(bottom)],
        "couleur_peinture": paint,
        "texte": "G de Sandol",
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"signature: {width} x {height} pixels of the scan, paint {paint}")


if __name__ == "__main__":
    main()
