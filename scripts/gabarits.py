"""Base of a direction: the list of its documents, the specimen and the board.

Each direction (`direction_*.py`) gives its palette, its fonts and the body of
each document. This module writes the SVG masters and the PNG previews in
`explorations/direction-<number>-<slug>/`, with the same file names for every
direction, so that the boards can be compared.
"""
from __future__ import annotations

import io
from pathlib import Path

import cairosvg
from PIL import Image, ImageDraw, ImageFont

from dessin import document, print_document, render, trimmed, write
from palettes import Palette
from sources import EXPLORATIONS
from typographie import FONTS, paragraph, text

CARD = (85, 55)
FLYER = (148, 210)
INVITATION = (148, 105)
HERO = (1440, 900)
SPECIMEN_TEXT = "Le regard et la main s'unissent pour capturer les couleurs."
ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ abcdefghijklmnopqrstuvwxyz"
ACCENTS = "àâçéèêëîïôœùûü ÀÉÈÇ 0123456789 € « » , ; : ! ?"
LABEL_FONT = FONTS / "instrumentsans" / "InstrumentSans[wdth,wght].ttf"


class Direction:
    number: int
    slug: str
    name: str
    idea: str
    palette: Palette
    # (style for the specimen, family name, role, licence)
    fonts: list[tuple[str, str, str, str]]
    background: str  # page colour of the board
    ink: str  # main text colour of the board
    accent: str

    @property
    def folder(self) -> Path:
        return EXPLORATIONS / f"direction-{self.number}-{self.slug}"

    # Each direction gives these bodies.
    def logo(self) -> tuple[str, float, float]:
        raise NotImplementedError

    def icon(self) -> str:
        """Body of the square icon, in a 512 x 512 box."""
        raise NotImplementedError

    def card_recto(self) -> tuple[str, str]:
        raise NotImplementedError

    def card_verso(self) -> tuple[str, str]:
        raise NotImplementedError

    def flyer(self) -> tuple[str, str]:
        raise NotImplementedError

    def invitation(self) -> tuple[str, str]:
        raise NotImplementedError

    def hero(self) -> str:
        raise NotImplementedError

    # Shared output.
    def build(self) -> None:
        self.palette.check()
        folder = self.folder
        body, width, height = self.logo()
        write(folder / "logo.svg", document(width, height, body, title=f"{self.name} : logo"),
              preview_width=int(width * 2))
        icon_svg = document(512, 512, self.icon(), title=f"{self.name} : icône")
        write(folder / "icone.svg", icon_svg, preview_width=512)
        self.icon_sizes(icon_svg)
        for name, size, method in (
            ("carte-recto", CARD, self.card_recto),
            ("carte-verso", CARD, self.card_verso),
            ("flyer-stages", FLYER, self.flyer),
            ("invitation", INVITATION, self.invitation),
        ):
            body, background = method()
            svg = print_document(*size, body, background, f"{self.name} : {name}")
            preview = int(size[0] / 25.4 * 300 * (0.6 if size[0] > 100 else 1))
            write(folder / f"{name}.svg", svg, preview_width=preview, preview_svg=trimmed(svg, *size))
        write(folder / "accueil-site.svg",
              document(*HERO, self.hero(), title=f"{self.name} : page d'accueil du site"),
              preview_width=HERO[0])
        write(folder / "palette-typographie.svg", self.specimen(), preview_width=1600)
        self.board()

    def icon_sizes(self, icon_svg: str) -> None:
        """Show the icon at its real sizes, on a light and a dark tab bar."""
        renders = {}
        for size in (16, 32, 48, 180):
            output = io.BytesIO()
            cairosvg.svg2png(bytestring=icon_svg.encode(), write_to=output, output_width=size)
            renders[size] = Image.open(io.BytesIO(output.getvalue())).convert("RGBA")
        canvas = Image.new("RGB", (1000, 420), "#ffffff")
        draw = ImageDraw.Draw(canvas)
        label = ImageFont.truetype(str(LABEL_FONT), 18)
        for row, (background, colour) in enumerate((("#f1f1f1", "#333333"), ("#2b2b2e", "#dddddd"))):
            top = row * 210
            draw.rectangle((0, top, 1000, top + 210), fill=background)
            x = 30
            for size in (16, 32, 48):
                canvas.paste(renders[size], (x, top + 100 - size // 2), renders[size])
                draw.text((x, top + 160), f"{size} px", fill=colour, font=label)
                x += size + 60
            zoom = renders[32].resize((192, 192), Image.Resampling.NEAREST)
            canvas.paste(zoom, (x + 20, top + 9), zoom)
            draw.text((x + 230, top + 90), "32 px agrandi 6 fois", fill=colour, font=label)
            if row == 0:
                canvas.paste(renders[180], (790, 15), renders[180])
        canvas.save(self.folder / "icone-tailles.png", optimize=True)

    def specimen(self) -> str:
        width, height = 1600, 1200
        parts = [f'<rect width="{width}" height="{height}" fill="#ffffff"/>']
        parts.append(text("instrument-sans-medium", f"{self.name} : couleurs", 26, 60, 80, "#222"))
        y = 120
        for colour in self.palette.colours:
            parts.append(f'<rect x="60" y="{y}" width="150" height="110" fill="{colour.value}" '
                         f'stroke="#d8d8d8" stroke-width="1"/>')
            parts.append(text("instrument-sans-medium", f"{colour.name}  {colour.value}", 20, 230, y + 26, "#222"))
            parts.append(text("instrument-sans", colour.role, 16, 230, y + 52, "#444"))
            body, _ = paragraph("instrument-sans", colour.source, 14, 230, y + 76, 470, 19, "#666")
            parts.append(body)
            y += 135
        # Contrast table.
        y += 20
        parts.append(text("instrument-sans-medium", "Contraste du texte (WCAG AA : 4,5:1 au moins)", 18, 60, y, "#222"))
        y += 30
        for name, background, ratio, passes in self.palette.check():
            sample = self.palette[name]
            ground = self.palette[background]
            parts.append(f'<rect x="60" y="{y - 20}" width="120" height="28" fill="{ground}" stroke="#d8d8d8"/>')
            parts.append(text("instrument-sans-medium", "Texte", 16, 72, y, sample))
            verdict = "conforme AA" if passes else "non conforme"
            parts.append(text("instrument-sans", f"{name} sur {background} : {ratio:.1f}:1, {verdict}".replace(".", ","),
                              15, 195, y, "#333"))
            y += 34
        # Typography.
        x = 780
        parts.append(text("instrument-sans-medium", f"{self.name} : typographie", 26, x, 80, "#222"))
        y = 140
        for style, family, role, licence in self.fonts:
            parts.append(text("instrument-sans-medium", family, 18, x, y, "#222"))
            parts.append(text("instrument-sans", f"{role} ; licence {licence}", 15, x, y + 24, "#666"))
            parts.append(text(style, "Guénola Sahut", 54, x, y + 90, self.ink))
            parts.append(text(style, SPECIMEN_TEXT, 22, x, y + 130, self.ink))
            parts.append(text(style, ALPHABET, 17, x, y + 162, "#444"))
            parts.append(text(style, ACCENTS, 17, x, y + 188, "#444"))
            y += 250
        return document(width, height, "\n".join(parts), title=f"{self.name} : palette et typographie")

    def board(self) -> None:
        """One page that sums up the direction, built from the PNG previews."""
        width, height = 2400, 3300
        margin = 100
        palette = self.palette.colours
        parts = [f'<rect width="{width}" height="{height}" fill="{self.background}"/>']
        parts.append(text("instrument-sans-medium", f"DIRECTION {self.number}", 26, margin, 120,
                          self.accent, tracking=200))
        parts.append(text("instrument-serif", self.name, 96, margin, 220, self.ink))
        body, _ = paragraph("instrument-sans", self.idea, 30, margin, 290, 1500, 42, self.ink)
        parts.append(body)

        def image(name: str, x: float, y: float, w: float, h: float, frame: bool = False) -> None:
            if frame:
                parts.append(f'<rect x="{x - 1}" y="{y - 1}" width="{w + 2}" height="{h + 2}" fill="#000000" fill-opacity="0.14"/>')
            parts.append(f'<image x="{x}" y="{y}" width="{w}" height="{h}" xlink:href="{name}" href="{name}" '
                         f'preserveAspectRatio="xMidYMid meet"/>')

        # Logo on white and on the direction's background, icon sizes.
        top = 470
        parts.append(f'<rect x="{margin}" y="{top}" width="1080" height="420" fill="#ffffff"/>')
        image("logo.png", margin + 60, top + 60, 960, 300)
        image("icone.png", margin + 1140, top, 420, 420)
        image("icone-tailles.png", margin + 1620, top, 580, 244)
        # Palette strip.
        strip_top = top + 260
        strip_width = 580 / len(palette)
        for index, colour in enumerate(palette):
            parts.append(f'<rect x="{margin + 1620 + index * strip_width:.1f}" y="{strip_top}" '
                         f'width="{strip_width:.1f}" height="160" fill="{colour.value}" stroke="#000000" stroke-opacity="0.12"/>')
        # Cards.
        top = 960
        card_width, card_height = 680, 440
        image("carte-recto.png", margin, top, card_width, card_height, frame=True)
        image("carte-verso.png", margin + card_width + 40, top, card_width, card_height, frame=True)
        # Invitation.
        image("invitation.png", margin + 2 * (card_width + 40), top, 780 * 0.6, 553 * 0.6, frame=True)
        # Flyer and hero.
        top = 1480
        flyer_height = 1000
        flyer_width = flyer_height * 148 / 210
        image("flyer-stages.png", margin, top, flyer_width, flyer_height, frame=True)
        hero_width = width - 2 * margin - flyer_width - 60
        image("accueil-site.png", margin + flyer_width + 60, top, hero_width, hero_width * 900 / 1440, frame=True)
        # The specimen stays in its own file: the board shows the type in use.
        fonts = ", ".join(f"{family} ({licence})" for _, family, _, licence in self.fonts)
        parts.append(text("instrument-sans", f"Typographie : {fonts}", 26, margin, 2580, self.ink))
        colours = " · ".join(f"{c.name} {c.value}" for c in palette)
        parts.append(text("instrument-sans", f"Couleurs : {colours}", 26, margin, 2625, self.ink))
        svg = document(width, 2700, "\n".join(parts), title=f"{self.name} : planche")
        write(self.folder / "planche.svg", svg)
        render(svg, self.folder / "planche.png", 2400, self.folder)
