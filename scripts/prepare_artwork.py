#!/usr/bin/env python3
"""Make the small copies of the works used in the exploration documents.

Each copy is a JPEG of at most 300 KB, in `explorations/oeuvres/`. The list
of the sources is written to `explorations/oeuvres/sources.json`. The copies
only show the works inside the mockups: they are not for print.

    uv run scripts/prepare_artwork.py

Needs the asset folder (see `sources.py`).
"""
from __future__ import annotations

import io
import json

from sources import EXPLORATIONS, assets_folder, open_small

OUTPUT = EXPLORATIONS / "oeuvres"
LIMIT = 300 * 1024

# Name of the copy: (path relative to `Site Internet/`, title, longest side).
WORKS: dict[str, tuple[str, str, int]] = {
    "cabourg": ("Huile/Cabourg/cabourg+signature150x80.jpg", "La plage de Cabourg, huile, 150 x 80 cm", 1800),
    "terrasse-au-soleil": ("Huile/Paris Automne/Optimisés/Huile - Terrasse Au Soleil.jpg", "Terrasse au soleil, huile", 1200),
    "palais-royal": ("Huile/Paris Automne/Optimisés/Huile - Palais Royal.jpg", "Palais Royal, huile", 1200),
    "chalutier-au-port": ("Huile/Chalutiers/Originaux/Huile - Chalutier au port.jpg", "Chalutier au port, huile", 1800),
    "ile-d-yeu": ("Huile/Île D'Yeu/Originaux/Huile - Île d'Yeu.JPG", "Île d'Yeu, huile", 1800),
    "peintres-en-plein-air": ("Huile/Campagne/Optimisés/Huile - Peintres en plein air.jpg", "Peintres en plein air, huile", 1400),
    "peintre-en-plein-air": ("Huile/Campagne/Optimisés/Huile - Peintre en plein air.jpg", "Peintre en plein air, huile", 1400),
    "maroc-rouge": ("Huile/Bazar/Huile - Maroc Rouge-w1280-h1280.jpg", "Maroc rouge, huile", 1280),
    "peintre-dans-l-atelier": ("Huile/Atelier/Optimisés/Huile - Peintre Dans L'Atelier.jpg", "Peintre dans l'atelier, huile", 1200),
    "sanguine-chloe": ("Sanguine/Sanguine - Chloé-w1280-h1280.jpg", "Chloé, sanguine", 1000),
    "sanguine-scan": ("Sanguine/img716.tif", "Portrait d'enfant, sanguine (scan)", 1000),
    "maison-normande": ("Aquarelle/Portraits De Maison/Aquarelle - Maison Normande-w1280-h1280.jpg", "Maison normande, aquarelle", 1280),
    "lieux-de-vie": ("Aquarelle/Portraits De Vie/Aquarelle - Lieux De Vie-w1280-h1280.jpg", "Lieux de vie, aquarelle", 1280),
}


def save_under_limit(image, path) -> int:
    for quality in (86, 82, 78, 74, 70, 66):
        buffer = io.BytesIO()
        image.save(buffer, "JPEG", quality=quality, optimize=True, progressive=True)
        if buffer.tell() <= LIMIT:
            path.write_bytes(buffer.getvalue())
            return buffer.tell()
    image.thumbnail((image.width * 4 // 5, image.height * 4 // 5))
    return save_under_limit(image, path)


def main() -> None:
    folder = assets_folder() / "Site Internet"
    OUTPUT.mkdir(parents=True, exist_ok=True)
    listing = {}
    for name, (source, title, side) in WORKS.items():
        image = open_small(folder / source, side)
        size = save_under_limit(image, OUTPUT / f"{name}.jpg")
        listing[name] = {"source": source, "titre": title, "taille": list(image.size)}
        print(f"{name}: {image.size[0]} x {image.size[1]}, {size // 1024} KB")
    (OUTPUT / "sources.json").write_text(
        json.dumps(listing, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
