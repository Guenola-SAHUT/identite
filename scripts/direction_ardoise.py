"""Direction 3, "Ardoise": an evolution of the current identity.

The current identity has a white "G" on a grey-blue square and the name in
spaced capitals (Lato). This direction keeps that structure, so that the
people who know the cards recognise it, and corrects its defects:
- the grey-blue (#88a2aa) gives white text a contrast of 2.7:1 only. The slate
  blue measured in the Paris paintings (#555e75) gives 6.5:1;
- the name gets its accent: "GUÉNOLA";
- Jost, a geometric sans in the spirit of the French posters of the 1930s,
  replaces Lato;
- a small orange mark, the colour of the trawler hulls, gives a point of
  warmth. It is never used for text.
"""
from __future__ import annotations

from contenu import (
    EMAIL, HERO_NAVIGATION, INSTAGRAM, INVITATION_DATE, INVITATION_DATES, INVITATION_KICKER,
    INVITATION_PLACE, INVITATION_TEXT, INVITATION_TITLE, NAME_CAPITALS, PHONE, PROFESSION,
    WEBSITE, WEBSITE_ADDRESS, WORKSHOP_DATES, WORKSHOP_HOURS, WORKSHOPS,
    WORKSHOPS_PITCH, WORKSHOPS_TITLE, NBSP,
)
from dessin import artwork, qr_code
from gabarits import Direction
from palettes import ardoise_palette
from typographie import font, paragraph, text

PT = 0.3528


class Ardoise(Direction):
    number = 3
    slug = "ardoise"
    name = "Ardoise"
    idea = (
        "Une évolution de l'identité actuelle : on garde le carré et le G, le nom en capitales "
        "espacées. Le gris-bleu devient le bleu ardoise des toits de Paris peints par Guénola "
        "(contraste du blanc : 6,5:1 au lieu de 2,7:1), le nom retrouve son accent, Jost remplace "
        "Lato, et un point orange, couleur des coques de chalutiers, apporte la chaleur."
    )
    palette = ardoise_palette()
    fonts = [
        ("jost-light", "Jost Light", "Nom en capitales espacées, titres", "SIL OFL 1.1"),
        ("jost", "Jost Regular et Medium", "Texte, monogramme, navigation", "SIL OFL 1.1"),
    ]

    def __init__(self):
        p = self.palette
        self.slate, self.night, self.foam, self.white, self.hull = (
            p["Ardoise"], p["Nuit"], p["Écume"], p["Blanc"], p["Coque"])
        self.background, self.ink, self.accent = self.foam, self.night, self.slate

    def monogram(self, x: float, y: float, size: float, weight: str = "jost-light", square: str | None = None) -> str:
        """The slate square with the white G and the orange point (the buoy).

        On a slate background, the square takes the darker "Nuit" colour.
        """
        return (
            f'<rect x="{x:g}" y="{y:g}" width="{size:g}" height="{size:g}" fill="{square or self.slate}"/>'
            + text(weight, "G", size * 0.7, x + size * 0.49, y + size * 0.745, self.white, "middle")
            + f'<circle cx="{x + size * 0.83:.3f}" cy="{y + size * 0.83:.3f}" r="{size * 0.055:.3f}" fill="{self.hull}"/>'
        )

    def wordmark(self, x: float, baseline: float, size: float, colour: str, second: str, anchor: str = "start",
                 tag_size: float | None = None) -> str:
        """The name in spaced capitals and the tagline under it.

        In print, give `tag_size` so that the tagline stays at 5.5 points or more.
        """
        name = text("jost-light", NAME_CAPITALS, size, x, baseline, colour, anchor, 220)
        # The former tagline was stretched to the width of the name, with
        # gaps wider than the letters. A fixed letter-spacing reads better.
        tag = text("jost", PROFESSION.upper(), tag_size or size * 0.36, x, baseline + size * 0.78, second,
                   anchor, 380)
        return name + tag

    # Logo: monogram and name side by side.
    def logo(self):
        body = self.monogram(10, 10, 170)
        body += self.wordmark(215, 100, 58, self.night, self.slate)
        width = 215 + font("jost-light").width(NAME_CAPITALS, 58, 220) + 40
        return body, width, 190

    def icon(self):
        # Jost Regular for the icon: Light is too thin at 32 pixels.
        return self.monogram(0, 0, 512, "jost")

    # Business card.
    def card_recto(self):
        parts = [f'<rect x="-3" y="-3" width="91" height="61" fill="{self.slate}"/>',
                 self.wordmark(42.5, 29, 12 * PT, self.white, self.foam, "middle", 5.5 * PT),
                 f'<circle cx="42.5" cy="38.5" r="0.9" fill="{self.hull}"/>']
        return "".join(parts), self.slate

    def card_verso(self):
        parts = [self.monogram(7, 7, 11, "jost")]
        x, y = 7, 29
        for line in (PHONE, EMAIL, WEBSITE, f"Instagram {INSTAGRAM}"):
            parts.append(text("jost", line, 7.5 * PT, x, y, self.night))
            y += 4.7
        parts.append(qr_code(WEBSITE_ADDRESS, 61, 29, 17, self.night))
        parts.append(text("jost", WEBSITE.upper(), 5.5 * PT, 69.5, 50, self.slate, "middle", 120))
        return "".join(parts), self.foam

    # A5 workshop flyer.
    def flyer(self):
        parts = [f'<rect x="-3" y="-3" width="154" height="78" fill="{self.slate}"/>']
        x = 14
        parts.append(self.monogram(x, 12, 12, "jost", self.night))
        parts.append(text("jost-light", WORKSHOPS_TITLE.upper(), 22 * PT, x, 44, self.white, tracking=160))
        parts.append(f'<rect x="{x}" y="50" width="12" height="0.6" fill="{self.hull}"/>')
        body, _ = paragraph("jost-light", WORKSHOPS_PITCH, 10.5 * PT, x, 59, 105, 5, self.white)
        parts.append(body)
        parts.append(artwork("peintre-dans-l-atelier", 74, 66, 60, 62, focus=(0.6, 0.4), clip_id="flyer-oeuvre"))
        # Offers.
        y = 84
        for workshop in WORKSHOPS:
            parts.append(text("jost-medium", workshop["titre"].upper(), 9 * PT, x, y, self.night, tracking=100))
            parts.append(text("jost", f"{workshop['duree']}, {workshop['prix']}", 9 * PT, x, y + 4.6, self.slate))
            body, _ = paragraph("jost", workshop["texte"], 7.5 * PT, x, y + 9, 54, 3.4, self.night)
            parts.append(body)
            y += 19
        parts.append(text("jost", WORKSHOP_HOURS, 8 * PT, x, 143.5, self.night))
        # Dates on the foam band.
        parts.append(f'<rect x="-3" y="149" width="154" height="38" fill="{self.foam}"/>')
        parts.append(text("jost-medium", "PROCHAINES DATES", 8 * PT, x, 158, self.slate, tracking=160))
        for index, (date, kind) in enumerate(WORKSHOP_DATES):
            left = x + (index % 2) * 62
            top = 165 + (index // 2) * 6.5
            parts.append(text("jost", date, 8.5 * PT, left, top, self.night))
            parts.append(text("jost-light", kind, 8.5 * PT, left + font("jost").width(date, 8.5 * PT) + 2, top, self.slate))
        parts.append(self.wordmark(x, 197, 10 * PT, self.night, self.slate, tag_size=5.5 * PT))
        parts.append(text("jost", PHONE, 9 * PT, 134, 198, self.night, "end"))
        parts.append(text("jost", f"{EMAIL} · {WEBSITE}", 7.5 * PT, 134, 202.5, self.slate, "end"))
        return "".join(parts), self.white

    # Exhibition invitation.
    def invitation(self):
        parts = [artwork("ile-d-yeu", -3, -3, 154, 64, focus=(0.5, 0.6), clip_id="invitation-oeuvre"),
                 f'<rect x="-3" y="61" width="154" height="47" fill="{self.slate}"/>']
        x = 10
        parts.append(text("jost-medium", INVITATION_KICKER.upper(), 7.5 * PT, x, 70, self.foam, tracking=200))
        parts.append(text("jost-light", INVITATION_TITLE, 17 * PT, x, 79, self.white, tracking=20))
        body, _ = paragraph("jost-light", INVITATION_TEXT, 8 * PT, x, 86, 72, 3.7, self.white)
        parts.append(body)
        y = 72
        for line in (INVITATION_DATE, INVITATION_PLACE, INVITATION_DATES):
            parts.append(text("jost", line, 8 * PT, 92, y, self.white))
            y += 4.2
        parts.append(self.monogram(92, 86, 9, "jost", self.night))
        parts.append(text("jost-light", NAME_CAPITALS, 7 * PT, 104, 91.2, self.white, tracking=200))
        parts.append(text("jost", WEBSITE, 6.5 * PT, 104, 94.4, self.foam))
        parts.append(text("jost", "Île d'Yeu, huile", 6 * PT, 138, 58, self.white, "end"))
        return "".join(parts), self.slate

    # Website home page: the painting covers the page, the name sits on a slate panel.
    def hero(self):
        parts = [artwork("ile-d-yeu", 0, 0, 1440, 900, focus=(0.5, 0.5), clip_id="accueil-oeuvre"),
                 '<linearGradient id="haut" x1="0" y1="0" x2="0" y2="1">'
                 '<stop offset="0" stop-color="#000000" stop-opacity="0.45"/>'
                 '<stop offset="1" stop-color="#000000" stop-opacity="0"/></linearGradient>',
                 '<rect width="1440" height="150" fill="url(#haut)"/>',
                 self.monogram(72, 40, 56, "jost")]
        x = 1368
        for item in reversed(HERO_NAVIGATION):
            parts.append(text("jost-medium", item.upper(), 15, x, 75, self.white, "end", 160))
            x -= font("jost-medium").width(item.upper(), 15, 160) + 44
        parts.append(f'<rect x="72" y="560" width="620" height="268" fill="{self.slate}"/>')
        parts.append(self.wordmark(112, 652, 44, self.white, self.foam))
        body, y = paragraph("jost-light", "Huiles, aquarelles et sanguines. Portraits de maison, stages de peinture.",
                            20, 112, 730, 520, 30, self.white)
        parts.append(body)
        parts.append(text("jost-medium", "DÉCOUVRIR LES ŒUVRES", 14, 112, y + 22, self.white, tracking=180))
        parts.append(f'<rect x="112" y="{y + 32}" width="40" height="2" fill="{self.hull}"/>')
        parts.append(text("jost", "Île d'Yeu, huile", 15, 1368, 870, self.white, "end"))
        return "".join(parts)
