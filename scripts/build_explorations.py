#!/usr/bin/env python3
"""Build the documents of the three identity directions and the comparison board.

    uv run scripts/build_explorations.py

Reads the committed measures (`explorations/palettes/`), the traced signature
and the small copies of the works (`explorations/oeuvres/`): the asset folder
is not needed. Writes every SVG master and PNG preview in
`explorations/direction-<number>-<slug>/`, then `explorations/comparaison.png`.
"""
from __future__ import annotations

import sys

from comparaison import build_comparison
from direction_ardoise import Ardoise
from direction_cartel import Cartel
from direction_signature import Signature


def main() -> None:
    directions = [Signature(), Cartel(), Ardoise()]
    chosen = set(sys.argv[1:])
    for direction in directions:
        if not chosen or direction.slug in chosen:
            print(f"direction {direction.number}: {direction.name}")
            direction.build()
    build_comparison(directions)


if __name__ == "__main__":
    main()
