"""Palettes of the three directions, derived from the measured colours.

Every colour comes from a cluster of `explorations/palettes/couleurs-extraites.json`
(see `extract_palette.py`) or from the measured paint of the signature
(`explorations/direction-1-signature/signature.json`). When a colour is used
for text, its lightness L* is set so that the text passes WCAG AA; the hue
stays the measured one. `check()` verifies every text pair.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field

from couleurs import contrast, with_lightness
from sources import EXPLORATIONS

MEASURES = json.loads((EXPLORATIONS / "palettes" / "couleurs-extraites.json").read_text(encoding="utf-8"))
SIGNATURE = json.loads((EXPLORATIONS / "direction-1-signature" / "signature.json").read_text(encoding="utf-8"))
AA_TEXT, AA_LARGE_TEXT = 4.5, 3.0


def cluster(group: str, measure: str, colour: str) -> str:
    """Return a measured colour, after a check that it is in the measures."""
    colours = [entry["couleur"] for entry in MEASURES[group][measure]]
    if colour not in colours:
        raise SystemExit(f"{colour} is not a cluster of {group}/{measure}: run extract_palette.py again")
    return colour


@dataclass
class Colour:
    name: str
    value: str
    role: str
    source: str
    # Backgrounds (colour names) on which this colour is used for text.
    text_on: list[str] = field(default_factory=list)
    # True when the colour is used for large text only (3:1 is enough).
    large_text_only: bool = False


@dataclass
class Palette:
    colours: list[Colour]

    def __getitem__(self, name: str) -> str:
        return next(colour.value for colour in self.colours if colour.name == name)

    def check(self) -> list[tuple[str, str, float, bool]]:
        """Return (text, background, ratio, passes) for every text pair, and stop on a failure."""
        results = []
        for colour in self.colours:
            for background in colour.text_on:
                ratio = contrast(colour.value, self[background])
                minimum = AA_LARGE_TEXT if colour.large_text_only else AA_TEXT
                results.append((colour.name, background, ratio, ratio >= minimum))
                if ratio < minimum:
                    raise SystemExit(f"{colour.name} on {background}: {ratio:.2f}:1 is below {minimum}:1")
        return results


def signature_palette() -> Palette:
    paper = cluster("sanguine-scans", "ensemble", "#f5efde")
    chalk = cluster("sanguine-scans", "pigments", "#b67e6b")
    linen = cluster("huile-paris", "ensemble", "#9f9a95")
    return Palette([
        Colour("Papier", with_lightness(paper, 96, 0.8), "Fond principal",
               f"Papier des sanguines scannées ({paper}), éclairci à L* 96"),
        Colour("Encre", SIGNATURE["couleur_peinture"], "Signature, texte",
               "Peinture de la signature, mesurée sur la toile de Cabourg", ["Papier", "Blanc"]),
        Colour("Sanguine", with_lightness(chalk, 42, 1.6), "Accent, titres, liens",
               f"Craie des sanguines scannées ({chalk}), assombrie à L* 42", ["Papier", "Blanc"]),
        Colour("Lin", with_lightness(linen, 46), "Texte secondaire, filets",
               f"Gris chaud des bistrots parisiens ({linen}), assombri à L* 46", ["Papier", "Blanc"]),
        Colour("Blanc", "#ffffff", "Passe-partout des œuvres", "Blanc pur"),
    ])


def cartel_palette() -> Palette:
    graphite = cluster("huile-paris", "ensemble", "#27252c")
    wall = cluster("huile-paris", "ensemble", "#d0cdc6")
    boat = cluster("huile-bateaux", "ensemble", "#3974a6")
    olive = cluster("aquarelle", "pigments", "#70744d")
    chalk = cluster("sanguine-scans", "pigments", "#b67e6b")
    backgrounds = ["Blanc", "Cimaise"]
    return Palette([
        Colour("Blanc", "#ffffff", "Fond principal", "Blanc pur"),
        Colour("Cimaise", with_lightness(wall, 95), "Fond secondaire",
               f"Gris clair des façades parisiennes ({wall}), éclairci à L* 95"),
        Colour("Graphite", graphite, "Texte, nom", "Ombres des bistrots parisiens, mesurées telles quelles",
               backgrounds),
        Colour("Huile", with_lightness(boat, 40), "Repère de la technique huile",
               f"Bleu des coques de chalutiers ({boat}), assombri à L* 40", backgrounds),
        Colour("Aquarelle", with_lightness(olive, 40), "Repère de la technique aquarelle",
               f"Vert des lavis d'aquarelle ({olive}), assombri à L* 40", backgrounds),
        Colour("Sanguine", with_lightness(chalk, 40, 1.5), "Repère de la technique sanguine",
               f"Craie des sanguines scannées ({chalk}), assombrie à L* 40", backgrounds),
    ])


def ardoise_palette() -> Palette:
    slate = cluster("huile-paris", "ensemble", "#555e75")
    foam = cluster("aquarelle", "ensemble", "#c1c7c6")
    hull = cluster("huile-bateaux", "ensemble", "#e65825")
    return Palette([
        Colour("Ardoise", slate, "Carré du monogramme, fonds",
               "Bleu ardoise des toits et des ombres de Paris, mesuré tel quel", ["Blanc", "Écume"]),
        Colour("Nuit", with_lightness(slate, 25), "Texte courant",
               f"Même bleu ardoise ({slate}), assombri à L* 25", ["Blanc", "Écume"]),
        Colour("Écume", with_lightness(foam, 94), "Fond secondaire, texte secondaire sur ardoise",
               f"Gris des ciels d'aquarelle ({foam}), éclairci à L* 94", ["Ardoise", "Nuit"]),
        Colour("Blanc", "#ffffff", "Fond principal, texte sur ardoise", "Blanc pur", ["Ardoise", "Nuit"]),
        Colour("Coque", hull, "Accent graphique, jamais du texte courant",
               "Orange des coques de chalutiers, mesuré tel quel"),
    ])


# The former identity, for comparison: grey-blue square, white letters.
FORMER_GREY_BLUE = "#88a2aa"
