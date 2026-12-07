#!/usr/bin/env python3
"""Measure the dominant colours of a sample of works, for each technique.

For each group of works, the script reads every image at about 320 pixels,
pools the pixels, and groups them with k-means in CIELAB (8 clusters, fixed
seed, so the result is repeatable). Each cluster gives a colour (its mean)
and its share of the pixels. Two measures are made for each group:
- "ensemble": all the pixels, except the black borders of some photographs
  (L* below 4). Paper and canvas tones dominate this measure;
- "pigments": only the coloured pixels (chroma C* of 15 or more). This measure
  shows the paint and chalk colours that the paper hides in the first one.
The palettes of the directions take their colours from these clusters (see
`palettes.py`).

    uv run scripts/extract_palette.py

Needs the asset folder (see `sources.py`). Writes, in `explorations/palettes/`:
- `couleurs-extraites.json`: the clusters of each group, with their share;
- `couleurs-extraites.svg` and `.png`: the clusters as bars, one row a group.
"""
from __future__ import annotations

import json
import math

import cairosvg
import numpy as np

from couleurs import lab_to_rgb, rgb_to_hex, rgb_to_lab
from sources import EXPLORATIONS, assets_folder, open_small

OUTPUT = EXPLORATIONS / "palettes"
CLUSTERS = 8
PIXELS_PER_WORK = 12000
SEED = 1
MINIMUM_LIGHTNESS = 4
MINIMUM_CHROMA = 15

# Paths relative to `Site Internet/` in the asset folder. The reduced web
# copies are enough to measure colours.
GROUPS: dict[str, dict] = {
    "huile-bateaux": {
        "titre": "Huile : bateaux et chalutiers",
        "oeuvres": [
            "Huile/Chalutiers/Optimisés/Huile - Chalutier au port.jpg",
            "Huile/Chalutiers/Optimisés/Huile - Coque orange.jpg",
            "Huile/Chalutiers/Optimisés/Huile - Coque turquoise.jpg",
            "Huile/Chalutiers/Optimisés/Huile - Les bouées.jpg",
            "Huile/Chalutiers/Optimisés/Huile - Reflet de chalutier.jpg",
            "Huile/Voiliers/Optimisés/Huile - Mer agitée.jpg",
            "Huile/Voiliers/Optimisés/Huile - Regate.jpg",
            "Huile/Île D'Yeu/Optimisés/Huile - Île d'Yeu.jpg",
        ],
    },
    "huile-paris": {
        "titre": "Huile : Paris et ses bistrots",
        "oeuvres": [
            "Huile/Paris Automne/Optimisés/Huile - Entre Deux Services.jpg",
            "Huile/Paris Automne/Optimisés/Huile - Palais Royal.jpg",
            "Huile/Paris Automne/Optimisés/Huile - Terrasse Au Soleil.jpg",
            "Huile/Paris Automne/Optimisés/Huile - Pause De 15 Heures.jpg",
            "Huile/Paris/Optimaux/Vente d'Atelier - La Brasserie Du 7ème-w1280-h1280.jpg",
            "Huile/Paris/Optimaux/Vente d'Atelier - Place Des Vosges-w1280-h1280.jpg",
        ],
    },
    "huile-orient": {
        "titre": "Huile : Maroc et Égypte",
        "oeuvres": [
            "Huile/Bazar/Huile - Maroc Rouge-w1280-h1280.jpg",
            "Huile/Bazar/Huile - Village en Egypte-w1280-h1280.jpg",
            "Huile/Bazar/Hule - Les bédouins-w1280-h1280.jpg",
            "Huile/Voyage En Egypte/Optimales/Huile - Voyage En Egypte - Partie Droite.jpg",
        ],
    },
    "aquarelle": {
        "titre": "Aquarelle : maisons, vies, villes",
        "oeuvres": [
            "Aquarelle/Portraits De Maison/Aquarelle - Maison Normande-w1280-h1280.jpg",
            "Aquarelle/Portraits De Maison/Aquarelle - Île d'Yeu-w1280-h1280.jpg",
            "Aquarelle/Portraits De Maison/Aquarelle - Villeblain-w1280-h1280.jpg",
            "Aquarelle/Portraits De Vie/Aquarelle - Chez Aurélie-w1280-h1280.jpg",
            "Aquarelle/Portraits De Vie/Aquarelle - Lieux De Vie-w1280-h1280.jpg",
            "Aquarelle/Villes & Paysages/Aquarelle - Bateau Sur La Saône-w1280-h1280.jpg",
            "Aquarelle/Villes & Paysages/Aquarelle - Les Falaises D'Yport-w1280-h1280.jpg",
            "Aquarelle/Villes & Paysages/Aquarelle - Place Du Lieutenant Aubert-w1280-h1280.jpg",
        ],
    },
    "sanguine": {
        "titre": "Sanguine : portraits",
        "oeuvres": [
            "Sanguine/Sanguine - Clément-w1280-h1280.jpg",
            "Sanguine/Sanguine - Tom-w1280-h1280.jpg",
            "Sanguine/Sanguine - Chloé-w1280-h1280.jpg",
            "Sanguine/Sanguine - Marie-w1280-h1280.jpg",
            "Sanguine/Sanguine - Courtier-w1280-h1280.jpg",
            "Sanguine/Sanguine - Quentin-w1280-h1280.jpg",
            "Sanguine/Sanguine - Edouard-w1280-h1280.jpg",
        ],
    },
    # The web copies above are corrected to a white paper. These two scans
    # keep the real tone of the paper and of the chalk.
    "sanguine-scans": {
        "titre": "Sanguine : scans du papier",
        "oeuvres": [
            "Sanguine/img716.tif",
            "Sanguine/img717.tif",
        ],
    },
}


def kmeans(points: np.ndarray, count: int, rounds: int = 40) -> tuple[np.ndarray, np.ndarray]:
    """Plain k-means with k-means++ starting centres. Returns centres and labels."""
    generator = np.random.default_rng(SEED)
    centres = [points[generator.integers(len(points))]]
    for _ in range(1, count):
        distance = np.min(((points[:, None, :] - np.array(centres)[None]) ** 2).sum(-1), axis=1)
        centres.append(points[generator.choice(len(points), p=distance / distance.sum())])
    centres = np.array(centres)
    for _ in range(rounds):
        labels = np.argmin(((points[:, None, :] - centres[None]) ** 2).sum(-1), axis=1)
        updated = np.array([
            points[labels == index].mean(0) if np.any(labels == index) else centres[index]
            for index in range(count)
        ])
        if np.allclose(updated, centres, atol=1e-3):
            break
        centres = updated
    return centres, labels


def measure(folder, works: list[str], pigments_only: bool) -> list[dict]:
    generator = np.random.default_rng(SEED)
    samples = []
    for work in works:
        image = np.asarray(open_small(folder / "Site Internet" / work, 320)).reshape(-1, 3)
        chosen = generator.choice(len(image), size=min(PIXELS_PER_WORK, len(image)), replace=False)
        samples.append(rgb_to_lab(image[chosen]))
    points = np.concatenate(samples)
    points = points[points[:, 0] >= MINIMUM_LIGHTNESS]
    if pigments_only:
        points = points[np.hypot(points[:, 1], points[:, 2]) >= MINIMUM_CHROMA]
    centres, labels = kmeans(points, CLUSTERS)
    clusters = []
    for index, centre in enumerate(centres):
        share = float(np.mean(labels == index))
        chroma = math.hypot(centre[1], centre[2])
        clusters.append({
            "couleur": rgb_to_hex(lab_to_rgb(centre)),
            "part": round(share, 4),
            "L": round(float(centre[0]), 1),
            "C": round(chroma, 1),
            "h": round(math.degrees(math.atan2(centre[2], centre[1])) % 360, 1),
        })
    return sorted(clusters, key=lambda cluster: -cluster["part"])


def board(result: dict) -> str:
    width, row, label = 1200, 70, 300
    height = 40 + 2 * row * len(result)
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}">',
        f'<rect width="{width}" height="{height}" fill="#ffffff"/>',
    ]
    for line, (key, group) in enumerate(result.items()):
        top = 20 + line * 2 * row
        parts.append(
            f'<text x="20" y="{top + 45}" font-family="DejaVu Sans" font-size="17" '
            f'fill="#222">{group["titre"]}</text>'
            f'<text x="20" y="{top + 70}" font-family="DejaVu Sans" font-size="13" '
            f'fill="#666">{len(group["oeuvres"])} œuvres</text>'
            f'<text x="20" y="{top + 92}" font-family="DejaVu Sans" font-size="12" '
            f'fill="#666">haut : ensemble ; bas : pigments</text>'
        )
        for measure_name, offset in (("ensemble", 0), ("pigments", row)):
            draw_row(parts, group[measure_name], label, top + offset, width - label - 20, row - 10)
    parts.append("</svg>")
    return "\n".join(parts)


def draw_row(parts: list[str], clusters: list[dict], left: float, top: float,
             width: float, height: float) -> None:
    x = left
    for cluster in clusters:
        span = width * cluster["part"]
        text = "#222" if cluster["L"] > 55 else "#fff"
        parts.append(
            f'<rect x="{x:.1f}" y="{top}" width="{span:.1f}" height="{height}" '
            f'fill="{cluster["couleur"]}"/>'
        )
        if span > 60:
            parts.append(
                f'<text x="{x + 6:.1f}" y="{top + height - 10}" font-family="DejaVu Sans Mono" '
                f'font-size="12" fill="{text}">{cluster["couleur"]}</text>'
            )
        x += span


def main() -> None:
    folder = assets_folder()
    result = {}
    for key, group in GROUPS.items():
        result[key] = {
            **group,
            "ensemble": measure(folder, group["oeuvres"], pigments_only=False),
            "pigments": measure(folder, group["oeuvres"], pigments_only=True),
        }
        for measure_name in ("ensemble", "pigments"):
            print(key, measure_name, " ".join(c["couleur"] for c in result[key][measure_name]))
    OUTPUT.mkdir(parents=True, exist_ok=True)
    (OUTPUT / "couleurs-extraites.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    svg = board(result)
    (OUTPUT / "couleurs-extraites.svg").write_text(svg, encoding="utf-8")
    cairosvg.svg2png(bytestring=svg.encode(), write_to=str(OUTPUT / "couleurs-extraites.png"))


if __name__ == "__main__":
    main()
