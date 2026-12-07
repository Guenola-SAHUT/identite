"""Direction 2, "Le cartel": the identity behaves like a museum label.

A cartel is the small label next to a work in a museum. The name is set in a
sharp contemporary serif (Instrument Serif), the information in a sober sans
(Instrument Sans), with much white. Three small colour marks, measured in the
works, code the three techniques on every medium.
"""
from __future__ import annotations

from contenu import (
    EMAIL, HERO_NAVIGATION, INSTAGRAM, INVITATION_DATE, INVITATION_DATES, INVITATION_KICKER,
    INVITATION_PLACE, INVITATION_TEXT, INVITATION_TITLE, NAME, PHONE, PROFESSION,
    WEBSITE, WORKSHOP_DATES, WORKSHOP_HOURS, WORKSHOPS, WORKSHOPS_PITCH, WORKSHOPS_TITLE, NBSP,
)
from dessin import artwork
from gabarits import Direction
from palettes import cartel_palette
from typographie import font, paragraph, text

PT = 0.3528


class Cartel(Direction):
    number = 2
    slug = "cartel"
    name = "Le cartel"
    idea = (
        "L'identité se comporte comme le cartel d'un musée : discrète, précise, au service "
        "de l'œuvre. Un nom en Instrument Serif, des informations en Instrument Sans, beaucoup "
        "de blanc, et trois petits repères de couleur, mesurés dans les toiles, pour l'huile, "
        "l'aquarelle et la sanguine."
    )
    palette = cartel_palette()
    fonts = [
        ("instrument-serif", "Instrument Serif", "Nom, titres", "SIL OFL 1.1"),
        ("instrument-sans", "Instrument Sans", "Texte, informations, navigation", "SIL OFL 1.1"),
    ]

    def __init__(self):
        p = self.palette
        self.white, self.wall, self.graphite = p["Blanc"], p["Cimaise"], p["Graphite"]
        self.techniques = [("Huile", p["Huile"]), ("Aquarelle", p["Aquarelle"]), ("Sanguine", p["Sanguine"])]
        self.background, self.ink, self.accent = self.wall, self.graphite, p["Sanguine"]
        self.technique_colour = {name.lower(): colour for name, colour in self.techniques}
        self.technique_colour["maroc"] = p["Aquarelle"]

    def marks(self, x: float, y: float, size: float, gap: float) -> str:
        """The three technique marks, side by side, top left corner at (x, y)."""
        return "".join(
            f'<rect x="{x + index * (size + gap):.3f}" y="{y:.3f}" width="{size:g}" height="{size:g}" fill="{colour}"/>'
            for index, (_, colour) in enumerate(self.techniques)
        )

    def technique_line(self, x: float, baseline: float, size: float, mark: float) -> str:
        """Each technique name after its colour mark."""
        parts = []
        for name, colour in self.techniques:
            parts.append(f'<rect x="{x:.3f}" y="{baseline - mark * 1.02:.3f}" width="{mark:g}" height="{mark:g}" fill="{colour}"/>')
            x += mark * 1.8
            parts.append(text("instrument-sans", name.upper(), size, x, baseline, self.graphite, tracking=110))
            x += font("instrument-sans").width(name.upper(), size, 110) + mark * 2.6
        return "".join(parts)

    # Logo.
    def logo(self):
        name = text("instrument-serif", NAME, 128, 20, 130, self.graphite)
        line = self.technique_line(24, 190, 22, 15)
        return name + line, 760, 220

    def icon(self):
        parts = [f'<rect width="512" height="512" fill="{self.graphite}"/>',
                 text("instrument-serif", "GS", 330, 256, 352, self.white, "middle", -20)]
        for index, (_, colour) in enumerate(self.techniques):
            parts.append(f'<rect x="{index * 512 / 3:.2f}" y="452" width="{512 / 3 + 0.5:.2f}" height="60" fill="{colour}"/>')
        return "".join(parts)

    # Business card.
    def card_recto(self):
        x = 7
        parts = [
            text("instrument-serif", NAME, 21 * PT, x, 37, self.graphite),
            text("instrument-sans", PROFESSION, 7.5 * PT, x, 42.5, self.graphite),
            self.technique_line(x, 48.5, 6 * PT, 1.7),
        ]
        return "".join(parts), self.white

    def card_verso(self):
        parts = [artwork("terrasse-au-soleil", -3, -3, 37, 61, focus=(0.5, 0.45), clip_id="carte-oeuvre")]
        x = 41
        y = 12
        for line in (PHONE, EMAIL, WEBSITE, f"Instagram {INSTAGRAM}"):
            parts.append(text("instrument-sans", line, 7.5 * PT, x, y, self.graphite))
            y += 3.8
        parts.append(f'<rect x="{x}" y="33" width="37" height="0.2" fill="{self.graphite}"/>')
        parts.append(text("instrument-serif-italique", "Terrasse au soleil", 9 * PT, x, 39, self.graphite))
        parts.append(text("instrument-sans", "Huile", 6.5 * PT, x, 43, self.graphite))
        parts.append(f'<rect x="{x + 7.5}" y="40.8" width="1.6" height="1.6" fill="{self.technique_colour["huile"]}"/>')
        return "".join(parts), self.white

    # A5 workshop flyer.
    def flyer(self):
        parts = [artwork("peintre-en-plein-air", -3, -3, 154, 98, focus=(0.5, 0.5), clip_id="flyer-oeuvre")]
        # Cartel of the work, on the image.
        parts.append(f'<rect x="96" y="80" width="52" height="15" fill="{self.white}"/>')
        parts.append(text("instrument-serif-italique", "Peintre en plein air", 10 * PT, 100, 87, self.graphite))
        parts.append(text("instrument-sans", "Huile", 7 * PT, 100, 91.5, self.graphite))
        x = 12
        parts.append(text("instrument-serif", WORKSHOPS_TITLE, 36 * PT, x, 113, self.graphite))
        body, _ = paragraph("instrument-sans", WORKSHOPS_PITCH, 9.5 * PT, x, 121, 82, 4.4, self.graphite)
        parts.append(body)
        parts.append(text("instrument-sans", WORKSHOP_HOURS, 8 * PT, x, 134, self.graphite))
        # Offers, as a table.
        y = 144
        for workshop in WORKSHOPS:
            key = workshop["titre"].split()[-1].lower()
            colour = self.technique_colour.get(key, self.technique_colour["aquarelle"])
            parts.append(f'<rect x="{x}" y="{y - 3.6}" width="3" height="3" fill="{colour}"/>')
            parts.append(text("instrument-serif", workshop["titre"], 15 * PT, x + 6, y, self.graphite))
            parts.append(text("instrument-sans-medium", f"{workshop['duree']}  {workshop['prix']}", 8.5 * PT,
                              136, y, self.graphite, "end"))
            body, _ = paragraph("instrument-sans", workshop["texte"], 8 * PT, x + 6, y + 4.6, 110, 3.6, self.graphite)
            parts.append(body)
            parts.append(f'<rect x="{x}" y="{y + 9.5}" width="124" height="0.15" fill="{self.graphite}"/>')
            y += 15
        # Dates.
        parts.append(text("instrument-sans-medium", "PROCHAINES DATES", 7.5 * PT, x, 192, self.graphite, tracking=120))
        for index, (date, kind) in enumerate(WORKSHOP_DATES):
            left = x + (index % 3) * 42
            top = 197 + (index // 3) * 4.4
            parts.append(f'<rect x="{left}" y="{top - 2}" width="2" height="2" fill="{self.technique_colour[kind.lower()]}"/>')
            parts.append(text("instrument-sans", date, 7 * PT, left + 3.5, top, self.graphite))
        parts.append(f'<rect x="-3" y="203" width="154" height="10" fill="{self.wall}"/>')
        parts.append(text("instrument-sans", f"{NAME}  ·  {PHONE}  ·  {EMAIL}  ·  {WEBSITE}", 7.5 * PT, 74, 207.6,
                          self.graphite, "middle"))
        return "".join(parts), self.white

    # Exhibition invitation.
    def invitation(self):
        parts = [artwork("palais-royal", -3, -3, 93, 111, focus=(0.45, 0.5), clip_id="invitation-oeuvre")]
        x = 96
        parts.append(text("instrument-sans-medium", INVITATION_KICKER.upper(), 7.5 * PT, x, 16, self.accent, tracking=140))
        body, y = paragraph("instrument-serif", INVITATION_TITLE, 24 * PT, x, 27, 46, 8.2, self.graphite)
        parts.append(body)
        body, y = paragraph("instrument-sans", INVITATION_TEXT, 8 * PT, x, y + 1, 46, 3.8, self.graphite)
        parts.append(body)
        y += 3
        for line in (INVITATION_DATE, INVITATION_PLACE, INVITATION_DATES):
            body, y = paragraph("instrument-sans-medium", line, 8 * PT, x, y, 46, 3.8, self.graphite)
            parts.append(body)
        parts.append(text("instrument-serif", NAME, 14 * PT, x, 88, self.graphite))
        parts.append(self.technique_line(x, 93, 5.5 * PT, 1.5))
        parts.append(text("instrument-serif-italique", "Palais Royal, huile", 7 * PT, x, 100, self.graphite))
        return "".join(parts), self.white

    # Website home page.
    def hero(self):
        parts = [f'<rect width="1440" height="900" fill="{self.white}"/>',
                 text("instrument-serif", NAME, 36, 72, 76, self.graphite)]
        x = 1368
        colours = {"Huile": self.technique_colour["huile"], "Aquarelle": self.technique_colour["aquarelle"],
                   "Sanguine": self.technique_colour["sanguine"]}
        for item in reversed(HERO_NAVIGATION):
            width = font("instrument-sans").width(item, 17)
            parts.append(text("instrument-sans", item, 17, x, 72, self.graphite, "end"))
            if item in colours:
                parts.append(f'<rect x="{x - width - 16:.1f}" y="60" width="10" height="10" fill="{colours[item]}"/>')
                width += 16
            x -= width + 40
        parts.append(f'<rect x="72" y="108" width="1296" height="1" fill="{self.wall}"/>')
        parts.append(artwork("palais-royal", 72, 150, 760, 654, focus=(0.5, 0.5), clip_id="accueil-oeuvre"))
        # Cartel of the work.
        x = 880
        parts.append(text("instrument-serif-italique", "Palais Royal", 34, x, 760, self.graphite))
        parts.append(f'<rect x="{x}" y="777" width="10" height="10" fill="{colours["Huile"]}"/>')
        parts.append(text("instrument-sans", "Huile", 17, x + 18, 787, self.graphite))
        # Introduction.
        parts.append(text("instrument-serif", "Huiles, aquarelles", 64, x, 250, self.graphite))
        parts.append(text("instrument-serif", "et sanguines", 64, x, 318, self.graphite))
        body, y = paragraph("instrument-sans", "Paris et ses bistrots, les ports et les chalutiers, l'Île d'Yeu, "
                            "le Maroc. Portraits de maison sur commande et stages de peinture à l'atelier.",
                            20, x, 380, 440, 30, self.graphite)
        parts.append(body)
        parts.append(f'<rect x="{x}" y="{y + 20}" width="200" height="52" fill="{self.graphite}"/>')
        parts.append(text("instrument-sans-medium", "Voir la galerie", 17, x + 100, y + 52, self.white, "middle"))
        parts.append(text("instrument-sans-medium", "Les stages", 17, x + 250, y + 52, self.graphite))
        parts.append(f'<rect x="{x + 250}" y="{y + 58}" width="{font("instrument-sans-medium").width("Les stages", 17):.1f}" '
                     f'height="1.5" fill="{self.graphite}"/>')
        return "".join(parts)
