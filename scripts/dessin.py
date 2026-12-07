"""SVG helpers shared by the directions: documents, images, signature, QR code, export."""
from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path

import cairosvg
import segno

from sources import EXPLORATIONS

ARTWORK = EXPLORATIONS / "oeuvres"
SIGNATURE_FILE = EXPLORATIONS / "direction-1-signature" / "signature.svg"
BLEED = 3.0  # mm, on every side of the print documents


def document(width: float, height: float, body: str, unit: str = "px", title: str = "",
             description: str = "", view_box: str | None = None) -> str:
    box = view_box or f"0 0 {width:g} {height:g}"
    head = f"<title>{title}</title>" if title else ""
    if description:
        head += f"<desc>{description}</desc>"
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'width="{width:g}{unit if unit != "px" else ""}" height="{height:g}{unit if unit != "px" else ""}" '
        f'viewBox="{box}">\n{head}\n{body}\n</svg>\n'
    )


def print_document(width: float, height: float, body: str, background: str, title: str) -> str:
    """A print master in millimetres, with BLEED on every side.

    `body` uses the coordinates of the trimmed format (0, 0 at the top left
    corner of the trimmed sheet). The background extends into the bleed. Any
    element that touches the trim edge must also extend into the bleed.
    """
    full_width, full_height = width + 2 * BLEED, height + 2 * BLEED
    description = (
        f"Format fini {width:g} x {height:g} mm. Fond perdu de {BLEED:g} mm de chaque côté "
        f"inclus : document de {full_width:g} x {full_height:g} mm."
    )
    content = (
        f'<rect x="0" y="0" width="{full_width:g}" height="{full_height:g}" fill="{background}"/>\n'
        f'<g transform="translate({BLEED:g} {BLEED:g})">\n{body}\n</g>'
    )
    return document(full_width, full_height, content, "mm", title, description)


def trimmed(svg: str, width: float, height: float) -> str:
    """Return the same print master, cut to the trimmed format (for previews)."""
    svg = re.sub(r'width="[\d.]+mm" height="[\d.]+mm" viewBox="[^"]+"',
                 f'width="{width:g}mm" height="{height:g}mm" viewBox="{BLEED:g} {BLEED:g} {width:g} {height:g}"',
                 svg, count=1)
    return svg


@lru_cache(maxsize=None)
def artwork_sizes() -> dict:
    return json.loads((ARTWORK / "sources.json").read_text(encoding="utf-8"))


def artwork(name: str, x: float, y: float, width: float, height: float, href_prefix: str = "../oeuvres/",
            focus: tuple[float, float] = (0.5, 0.5), clip_id: str | None = None) -> str:
    """Place a work so that it covers the box, cropped around `focus` (0 to 1)."""
    image_width, image_height = artwork_sizes()[name]["taille"]
    scale = max(width / image_width, height / image_height)
    shown_width, shown_height = image_width * scale, image_height * scale
    left = x - (shown_width - width) * focus[0]
    top = y - (shown_height - height) * focus[1]
    identifier = clip_id or f"clip-{name}-{abs(hash((x, y, width, height))) % 100000}"
    return (
        f'<clipPath id="{identifier}"><rect x="{x:g}" y="{y:g}" width="{width:g}" height="{height:g}"/></clipPath>'
        f'<image clip-path="url(#{identifier})" x="{left:.3f}" y="{top:.3f}" width="{shown_width:.3f}" '
        f'height="{shown_height:.3f}" preserveAspectRatio="none" xlink:href="{href_prefix}{name}.jpg" '
        f'href="{href_prefix}{name}.jpg"/>'
    )


def artwork_ratio(name: str) -> float:
    width, height = artwork_sizes()[name]["taille"]
    return width / height


@lru_cache(maxsize=None)
def signature_data() -> tuple[str, float, float]:
    content = SIGNATURE_FILE.read_text(encoding="utf-8")
    width, height = (float(v) for v in re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', content).groups())
    path = re.search(r' d="([^"]+)"', content).group(1)
    return path, width, height


def signature(x: float, y: float, width: float, fill: str) -> tuple[str, float]:
    """Place the traced signature with its top left corner at (x, y). Return SVG and height."""
    path, source_width, source_height = signature_data()
    scale = width / source_width
    return (
        f'<path fill="{fill}" fill-rule="evenodd" transform="translate({x:.3f} {y:.3f}) scale({scale:.5f})" d="{path}"/>',
        source_height * scale,
    )


def signature_initial(x: float, y: float, height: float, fill: str) -> tuple[str, float]:
    """Place only the first part of the signature: the "G" and its long stroke.

    Return the SVG and the width. The "G" is the first closed outline of the
    tracing, and it covers x 0 to 585 of the 1529 units of the signature.
    """
    path, _, _ = signature_data()
    first = "M" + path.split("M")[1]
    numbers = [float(v) for v in re.findall(r"-?\d+\.?\d*", first)]
    xs, ys = numbers[0::2], numbers[1::2]
    left, top, right, bottom = min(xs), min(ys), max(xs), max(ys)
    scale = height / (bottom - top)
    return (
        f'<path fill="{fill}" transform="translate({x:.3f} {y:.3f}) scale({scale:.5f}) '
        f'translate({-left:.2f} {-top:.2f})" d="{first}"/>',
        (right - left) * scale,
    )


def qr_code(data: str, x: float, y: float, size: float, fill: str) -> str:
    """A QR code (error correction M) drawn as one path, with no quiet zone."""
    code = segno.make(data, error="m", micro=False)
    matrix = [list(row) for row in code.matrix]
    modules = len(matrix)
    unit = size / modules
    commands = []
    for row_index, row in enumerate(matrix):
        column = 0
        while column < modules:
            if row[column]:
                start = column
                while column < modules and row[column]:
                    column += 1
                commands.append(
                    f"M{x + start * unit:.3f} {y + row_index * unit:.3f}h{(column - start) * unit:.3f}"
                    f"v{unit:.3f}h{-(column - start) * unit:.3f}z"
                )
            else:
                column += 1
    return f'<path fill="{fill}" d="{"".join(commands)}"/>'


def write(path: Path, svg: str, preview_width: int | None = None, preview_svg: str | None = None) -> None:
    """Write an SVG master and, when asked, its PNG preview (same name, .png)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(svg, encoding="utf-8")
    if preview_width:
        render(preview_svg or svg, path.with_suffix(".png"), preview_width, path.parent)


def render(svg: str, output: Path, width: int, folder: Path, background: str | None = None) -> None:
    # A file URL in the folder of the SVG resolves the relative image links.
    cairosvg.svg2png(bytestring=svg.encode("utf-8"), url=str(folder / "document.svg"),
                     write_to=str(output), output_width=width, background_color=background,
                     unsafe=True)
