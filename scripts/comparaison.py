"""Comparison board: the three directions side by side, one column each.

Built from the PNG previews of the directions. Writes
`explorations/comparaison.svg` and `explorations/comparaison.png`.
"""
from __future__ import annotations

from dessin import document, render, write
from sources import EXPLORATIONS
from typographie import paragraph, text

COLUMN, GAP, MARGIN = 1100, 70, 90
INK = "#2a2a2c"


def build_comparison(directions) -> None:
    width = 2 * MARGIN + 3 * COLUMN + 2 * GAP
    height = 2720
    parts = [f'<rect width="{width}" height="{height}" fill="#f3f2ef"/>',
             text("instrument-serif", "Guénola Sahut : trois directions d'identité", 84, MARGIN, 150, INK),
             text("instrument-sans", "Exploration, décembre 2026. Chaque colonne montre le logo, l'icône, "
                  "la carte de visite, la page d'accueil du site et la palette.", 30, MARGIN, 210, "#555")]

    def image(href: str, x: float, y: float, w: float, h: float, frame: bool = True) -> None:
        if frame:
            parts.append(f'<rect x="{x - 1}" y="{y - 1}" width="{w + 2}" height="{h + 2}" fill="#000000" fill-opacity="0.14"/>')
        parts.append(f'<image x="{x}" y="{y}" width="{w}" height="{h}" xlink:href="{href}" href="{href}" '
                     f'preserveAspectRatio="xMidYMid meet"/>')

    for index, direction in enumerate(directions):
        x = MARGIN + index * (COLUMN + GAP)
        folder = direction.folder.name
        top = 320
        parts.append(text("instrument-sans-medium", f"DIRECTION {direction.number}", 26, x, top, direction.accent, tracking=200))
        parts.append(text("instrument-serif", direction.name, 76, x, top + 80, INK))
        body, _ = paragraph("instrument-sans", direction.idea, 24, x, top + 130, COLUMN, 34, "#444")
        parts.append(body)
        top = 680
        parts.append(f'<rect x="{x}" y="{top}" width="{COLUMN}" height="360" fill="#ffffff"/>')
        image(f"{folder}/logo.png", x + 60, top + 40, COLUMN - 120, 280, frame=False)
        top = 1080
        image(f"{folder}/icone.png", x, top, 240, 240)
        image(f"{folder}/icone-tailles.png", x + 270, top, 570, 240, frame=False)
        chip = (COLUMN - 870) / 2
        for number, colour in enumerate(direction.palette.colours[:6]):
            column, row = number % 2, number // 2
            parts.append(f'<rect x="{x + 870 + column * chip:.1f}" y="{top + row * 80}" width="{chip:.1f}" '
                         f'height="80" fill="{colour.value}" stroke="#000000" stroke-opacity="0.12"/>')
        top = 1370
        card_width = (COLUMN - 30) / 2
        image(f"{folder}/carte-recto.png", x, top, card_width, card_width * 55 / 85)
        image(f"{folder}/carte-verso.png", x + card_width + 30, top, card_width, card_width * 55 / 85)
        top = 1760
        image(f"{folder}/accueil-site.png", x, top, COLUMN, COLUMN * 900 / 1440)
        top = 2500
        fonts = ", ".join(family for _, family, _, _ in direction.fonts)
        parts.append(text("instrument-sans", f"Polices : {fonts}", 24, x, top, INK))
        parts.append(text("instrument-sans", "Licence SIL Open Font License 1.1", 24, x, top + 36, "#555"))
        parts.append(text("instrument-sans", f"Planche complète : {folder}/planche.png", 24, x, top + 72, "#555"))
    parts.append(text("instrument-sans", "Œuvres : Guénola Sahut, tous droits réservés.", 22, MARGIN, height - 60, "#777"))
    svg = document(width, height, "\n".join(parts), title="Comparaison des trois directions")
    write(EXPLORATIONS / "comparaison.svg", svg)
    render(svg, EXPLORATIONS / "comparaison.png", width, EXPLORATIONS)
