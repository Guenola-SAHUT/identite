"""Direction 1, "La signature": the painted signature is the mark.

The signature traced from the Cabourg painting carries the identity. A
classical serif with small capitals (EB Garamond) sets the name, and the
colours are the ones of paper, of the signature paint and of red chalk.
"""
from __future__ import annotations

from contenu import (
    EMAIL, HERO_NAVIGATION, HERO_TEXT, INSTAGRAM, INVITATION_DATE, INVITATION_DATES,
    INVITATION_KICKER, INVITATION_PLACE, INVITATION_TEXT, INVITATION_TITLE, NAME, PHONE,
    PROFESSION, WEBSITE, WEBSITE_ADDRESS, WORKSHOP_DATES, WORKSHOP_HOURS,
    WORKSHOPS, WORKSHOPS_PITCH, WORKSHOPS_TITLE, NBSP,
)
from dessin import artwork, artwork_sizes, qr_code, signature, signature_initial
from gabarits import Direction
from palettes import signature_palette
from typographie import font, paragraph, text

SMALL_CAPITALS = {"smcp": True}
ALL_SMALL_CAPITALS = {"smcp": True, "c2sc": True}
PT = 0.3528  # millimetres in one point


class Signature(Direction):
    number = 1
    slug = "signature"
    name = "La signature"
    idea = (
        "La signature peinte de Guénola Sahut devient la marque : un geste authentique, "
        "tracé depuis une vraie toile, que personne ne peut copier. Autour, un Garamond "
        "classique en petites capitales et trois couleurs prises au papier, à la peinture "
        "de la signature et à la craie de sanguine."
    )
    palette = signature_palette()
    fonts = [
        ("garamond", "EB Garamond", "Nom, titres et texte", "SIL OFL 1.1"),
        ("garamond-italique", "EB Garamond Italique", "Accroches, légendes", "SIL OFL 1.1"),
    ]

    def __init__(self):
        p = self.palette
        self.paper, self.ink, self.chalk, self.linen = p["Papier"], p["Encre"], p["Sanguine"], p["Lin"]
        self.background, self.accent = self.paper, self.chalk

    # Logo: the signature, and the name in small capitals under it.
    def logo(self):
        width = 760
        mark, mark_height = signature(100, 30, 560, self.ink)
        baseline = 30 + mark_height + 62
        name = text("garamond", NAME, 40, width / 2, baseline, self.ink, "middle", 140, SMALL_CAPITALS)
        role = text("garamond-italique", PROFESSION.lower(), 26, width / 2, baseline + 40, self.chalk, "middle", 20)
        return mark + name + role, width, baseline + 62

    def icon(self):
        # The "G" of the signature, enlarged so that its loop fills the square.
        # A stroke of 10 units (2 % of the square), in the same colour, thickens
        # the thin painted line so that it stays visible at 32 pixels.
        mark, _ = signature_initial(-150, 100, 600, self.ink)
        mark = mark.replace("<path ", f'<path stroke="{self.ink}" stroke-width="10" stroke-linejoin="round" ', 1)
        return f'<rect width="512" height="512" fill="{self.paper}"/>' + mark

    # Business card.
    def card_recto(self):
        _, height = signature(0, 0, 57, self.ink)
        mark, _ = signature(14, 22 - height / 2, 57, self.ink)
        name = text("garamond", NAME, 8 * PT, 42.5, 47, self.linen, "middle", 160, SMALL_CAPITALS)
        return mark + name, self.paper

    def card_verso(self):
        x = 7
        parts = [
            text("garamond", NAME, 13 * PT, x, 13, self.ink, tracking=60, features=SMALL_CAPITALS),
            text("garamond-italique", f"{PROFESSION} · huile, aquarelle, sanguine", 8 * PT, x, 17.6, self.chalk),
            f'<rect x="{x}" y="21.6" width="10" height="0.25" fill="{self.chalk}"/>',
        ]
        y = 28.5
        for line in (PHONE, EMAIL, WEBSITE, f"Instagram {INSTAGRAM}"):
            parts.append(text("garamond", line, 8 * PT, x, y, self.ink))
            y += 3.9
        parts.append(qr_code(WEBSITE_ADDRESS, 62, 30, 16, self.ink))
        return "".join(parts), self.paper

    # A5 workshop flyer.
    def flyer(self):
        x, width = 14, 120
        parts = [
            text("garamond", WORKSHOPS_TITLE, 34 * PT, x, 36, self.ink),
        ]
        body, _ = paragraph("garamond-italique", WORKSHOPS_PITCH, 12 * PT, x, 44.5, width, 5.2, self.ink)
        parts.append(body)
        # The work in a white mat, as under glass.
        parts.append(f'<rect x="{x}" y="54" width="{width}" height="72" fill="#ffffff"/>')
        parts.append(artwork("peintres-en-plein-air", x + 5, 59, width - 10, 62, clip_id="flyer-oeuvre"))
        parts.append(text("garamond-italique", "Peintres en plein air, huile", 7.5 * PT, x + width, 130.5,
                          self.linen, "end"))
        column = width / 3
        for index, workshop in enumerate(WORKSHOPS):
            left = x + index * column
            parts.append(text("garamond-medium", workshop["titre"], 12 * PT, left, 141, self.ink))
            parts.append(text("garamond", f"{workshop['duree']}, {workshop['prix']}", 9.5 * PT, left, 146, self.chalk))
            body, _ = paragraph("garamond", workshop["texte"], 8.5 * PT, left, 151, column - 4, 3.6, self.ink)
            parts.append(body)
        parts.append(f'<rect x="{x}" y="166" width="{width}" height="0.2" fill="{self.linen}"/>')
        parts.append(text("garamond", "prochaines dates", 8.5 * PT, x, 172.5, self.chalk, tracking=100,
                          features=ALL_SMALL_CAPITALS))
        for index, (date, kind) in enumerate(WORKSHOP_DATES):
            left = x + (index % 2) * 60
            y = 178 + (index // 2) * 4.2
            parts.append(text("garamond", f"{date}{NBSP}: {kind}", 8.5 * PT, left, y, self.ink))
        parts.append(text("garamond-italique", WORKSHOP_HOURS, 8.5 * PT, x, 193.5, self.linen))
        parts.append(text("garamond", f"{PHONE} · {EMAIL} · {WEBSITE}", 8.5 * PT, x, 201, self.ink))
        mark, _ = signature(x + width - 30, 184, 30, self.ink)
        parts.append(mark)
        return "".join(parts), self.paper

    # Exhibition invitation, 148 x 105 mm.
    def invitation(self):
        parts = [f'<rect x="-3" y="-3" width="80" height="111" fill="#ffffff"/>',
                 artwork("cabourg", 9, 12, 59, 81, focus=(0.82, 0.5), clip_id="invitation-oeuvre")]
        x = 82
        parts.append(text("garamond", INVITATION_KICKER.lower(), 9 * PT, x, 20, self.chalk, tracking=140,
                          features=ALL_SMALL_CAPITALS))
        body, y = paragraph("garamond", INVITATION_TITLE, 20 * PT, x, 31, 56, 7.6, self.ink)
        parts.append(body)
        body, y = paragraph("garamond-italique", INVITATION_TEXT, 9.5 * PT, x, y + 2, 56, 4.4, self.ink)
        parts.append(body)
        for line in (INVITATION_DATE, INVITATION_PLACE, INVITATION_DATES):
            parts.append(text("garamond", line, 9 * PT, x, y + 4, self.ink))
            y += 4.4
        mark, _ = signature(x, 71, 32, self.ink)
        parts.append(mark)
        parts.append(text("garamond", f"{PHONE} · {WEBSITE}", 7.5 * PT, x, 97, self.linen))
        return "".join(parts), self.paper

    # Website home page, 1440 x 900 pixels.
    def hero(self):
        parts = [f'<rect width="1440" height="900" fill="{self.paper}"/>']
        mark, _ = signature(72, 30, 150, self.ink)
        parts.append(mark)
        x = 1368
        for item in reversed(HERO_NAVIGATION):
            parts.append(text("garamond", item.lower(), 19, x, 72, self.ink, "end", 120, ALL_SMALL_CAPITALS))
            x -= font("garamond").width(item.lower(), 19, 120, ALL_SMALL_CAPITALS) + 44
        # Text column.
        parts.append(text("garamond", NAME, 68, 72, 330, self.ink))
        parts.append(text("garamond-italique", "Peintre", 30, 72, 378, self.chalk))
        body, y = paragraph("garamond", HERO_TEXT, 23, 72, 450, 380, 34, self.ink)
        parts.append(body)
        parts.append(text("garamond", "voir les œuvres", 19, 72, y + 40, self.chalk, tracking=120,
                          features=ALL_SMALL_CAPITALS))
        parts.append(f'<rect x="72" y="{y + 50}" width="{font("garamond").width("voir les œuvres", 19, 120, ALL_SMALL_CAPITALS):.1f}" '
                     f'height="1.5" fill="{self.chalk}"/>')
        # The painting in a white mat.
        parts.append('<rect x="520" y="150" width="848" height="500" fill="#ffffff"/>')
        parts.append(artwork("cabourg", 548, 178, 792, 444, focus=(0.5, 0.5), clip_id="accueil-oeuvre"))
        parts.append(text("garamond-italique", artwork_sizes()["cabourg"]["titre"], 18, 1368, 690, self.linen, "end"))
        # Next section, seen under the fold.
        parts.append(f'<rect x="72" y="770" width="1296" height="1" fill="{self.linen}"/>')
        for index, item in enumerate(("Huile", "Aquarelle", "Sanguine", "Stages")):
            parts.append(text("garamond", item, 30, 72 + index * 330, 830, self.ink))
        return "".join(parts)
