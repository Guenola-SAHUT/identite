#!/usr/bin/env python3
"""Convert the original logo and icon from Adobe Illustrator to SVG.

The `.ai` files of 2019 are PDF 1.5 documents. `pdftocairo -svg` (Poppler)
converts their vector paths without redrawing them. The script then sets the
view box to the bounds of the artwork, so the SVG files have no empty margin.
The bounds come from `inkscape --query-all` on the converted files.

    uv run scripts/convert_original_logo.py

Needs the asset folder (see `sources.py`) and `pdftocairo`.
"""
from __future__ import annotations

import re
import subprocess
import tempfile
from pathlib import Path

from sources import ROOT, assets_folder

OUTPUT = ROOT / "originale"

# Name of the SVG master: (source file in `Logo/`, view box of the artwork).
# The icon without border keeps the inner square of the icon: the white
# border stroke is 4 pt wide inside the clip path of the `.ai` file.
FILES: dict[str, tuple[str, tuple[float, float, float, float]]] = {
    "logo": ("Guenola Sahut.ai", (2.489, 4.709, 353.578, 46.975)),
    "icone": ("Guenola Sahut Icone.ai", (0, 0, 180.836, 180.836)),
    "icone-sans-bordure": ("Guenola Sahut Icone.ai", (4, 4, 172.836, 172.836)),
}

ROOT_ELEMENT = re.compile(r'width="[^"]*" height="[^"]*" viewBox="[^"]*"')


def number(value: float) -> str:
    return f"{value:g}"


def main() -> None:
    folder = assets_folder() / "Logo"
    OUTPUT.mkdir(exist_ok=True)
    # Scratch files go to the cache folder of the project, never to /tmp (RAM-backed).
    cache = Path.home() / ".cache" / "guenola-sahut-scratch"
    cache.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=cache) as scratch:
        for name, (source, (x, y, width, height)) in FILES.items():
            converted = Path(scratch) / f"{name}.svg"
            subprocess.run(["pdftocairo", "-svg", str(folder / source), str(converted)], check=True)
            svg = converted.read_text(encoding="utf-8")
            size = f'width="{number(width)}" height="{number(height)}" '
            box = f'viewBox="{number(x)} {number(y)} {number(width)} {number(height)}"'
            svg, count = ROOT_ELEMENT.subn(size + box, svg, count=1)
            if count != 1:
                raise SystemExit(f"No view box in the conversion of {source}")
            (OUTPUT / f"{name}.svg").write_text(svg, encoding="utf-8")
            print(f"originale/{name}.svg")


if __name__ == "__main__":
    main()
