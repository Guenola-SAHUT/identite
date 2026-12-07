"""Set text as SVG paths, from the font files in `polices/`.

HarfBuzz shapes the text (kerning, ligatures, OpenType features such as small
capitals), and fontTools draws the glyph outlines. The SVG files thus do not
need the fonts to display correctly. Variable fonts are first reduced to a
static instance at the requested axis values (`fontTools.varLib.instancer`).
"""
from __future__ import annotations

import io
from functools import lru_cache
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

FONTS = Path(__file__).resolve().parents[1] / "polices"

# Name: (file in `polices/`, axis values of the variable font).
STYLES: dict[str, tuple[str, dict[str, float]]] = {
    "garamond": ("ebgaramond/EBGaramond[wght].ttf", {"wght": 400}),
    "garamond-medium": ("ebgaramond/EBGaramond[wght].ttf", {"wght": 500}),
    "garamond-italique": ("ebgaramond/EBGaramond-Italic[wght].ttf", {"wght": 400}),
    "instrument-serif": ("instrumentserif/InstrumentSerif-Regular.ttf", {}),
    "instrument-serif-italique": ("instrumentserif/InstrumentSerif-Italic.ttf", {}),
    "instrument-sans": ("instrumentsans/InstrumentSans[wdth,wght].ttf", {"wght": 400, "wdth": 100}),
    "instrument-sans-medium": ("instrumentsans/InstrumentSans[wdth,wght].ttf", {"wght": 520, "wdth": 100}),
    "jost-light": ("jost/Jost[wght].ttf", {"wght": 300}),
    "jost": ("jost/Jost[wght].ttf", {"wght": 400}),
    "jost-medium": ("jost/Jost[wght].ttf", {"wght": 500}),
}


class Font:
    def __init__(self, style: str):
        file, axes = STYLES[style]
        font = TTFont(FONTS / file)
        if axes:
            font = instancer.instantiateVariableFont(font, axes)
        data = io.BytesIO()
        font.save(data)
        self.font = TTFont(io.BytesIO(data.getvalue()))
        self.hb_font = hb.Font(hb.Face(data.getvalue()))
        self.units = self.font["head"].unitsPerEm
        self.glyph_set = self.font.getGlyphSet()
        self.order = self.font.getGlyphOrder()
        self.cap_height = self.font["OS/2"].sCapHeight / self.units
        self.x_height = self.font["OS/2"].sxHeight / self.units

    def shape(self, text: str, tracking: float = 0, features: dict | None = None):
        """Return the glyphs as (name, x) in em, and the advance width in em.

        `tracking` is the letter-spacing in thousandths of an em. It is not
        added after the last glyph, so that alignment stays exact.
        """
        buffer = hb.Buffer()
        buffer.add_str(text)
        buffer.guess_segment_properties()
        hb.shape(self.hb_font, buffer, {"kern": True, "liga": True, **(features or {})})
        glyphs, x = [], 0.0
        positions = list(zip(buffer.glyph_infos, buffer.glyph_positions))
        for index, (info, position) in enumerate(positions):
            glyphs.append((self.order[info.codepoint], (x + position.x_offset) / self.units))
            x += position.x_advance
            if index < len(positions) - 1:
                x += tracking * self.units / 1000
        return glyphs, x / self.units

    def width(self, text: str, size: float, tracking: float = 0, features: dict | None = None) -> float:
        return self.shape(text, tracking, features)[1] * size

    def path(self, text: str, size: float, x: float, y: float, anchor: str = "start",
             tracking: float = 0, features: dict | None = None) -> str:
        glyphs, advance = self.shape(text, tracking, features)
        start = x - {"start": 0, "middle": advance * size / 2, "end": advance * size}[anchor]
        commands = []
        for name, offset in glyphs:
            pen = SVGPathPen(self.glyph_set, ntos=lambda v: f"{v:.3f}".rstrip("0").rstrip("."))
            scale = size / self.units
            self.glyph_set[name].draw(TransformPen(pen, (scale, 0, 0, -scale, start + offset * size, y)))
            commands.append(pen.getCommands())
        return "".join(commands)


@lru_cache(maxsize=None)
def font(style: str) -> Font:
    return Font(style)


def text(style: str, content: str, size: float, x: float, y: float, fill: str,
         anchor: str = "start", tracking: float = 0, features: dict | None = None,
         opacity: float | None = None) -> str:
    """Return an SVG path element that draws `content` with its baseline at y."""
    d = font(style).path(content, size, x, y, anchor, tracking, features)
    extra = f' fill-opacity="{opacity}"' if opacity is not None else ""
    return f'<path fill="{fill}"{extra} d="{d}"/>'


def wrap(style: str, content: str, size: float, width: float, tracking: float = 0) -> list[str]:
    """Break `content` into lines no wider than `width` (greedy, at spaces)."""
    lines, current = [], ""
    # Split at plain spaces only: a no-break space (U+00A0) keeps its words together.
    for word in content.split(" "):
        candidate = f"{current} {word}".strip()
        if current and font(style).width(candidate, size, tracking) > width:
            lines.append(current)
            current = word
        else:
            current = candidate
    if current:
        lines.append(current)
    return lines


def paragraph(style: str, content: str, size: float, x: float, y: float, width: float,
              leading: float, fill: str, anchor: str = "start", tracking: float = 0) -> tuple[str, float]:
    """Set a wrapped paragraph. Return the SVG and the baseline after the last line."""
    parts = []
    for line in wrap(style, content, size, width, tracking):
        parts.append(text(style, line, size, x, y, fill, anchor, tracking))
        y += leading
    return "".join(parts), y
