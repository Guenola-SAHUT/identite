"""Locate the asset folder and read large source images at a small size.

The asset folder holds the original photographs and scans of the artwork. It
is outside the repository, and its files can be 100 MB to 1 GB. The path comes
from the environment variable GUENOLA_SAHUT_ASSETS or from the first line of
`.local/assets-path` (ignored by git). Only the scripts that extract data from
the originals need it: the build scripts use the committed results.
"""
from __future__ import annotations

import os
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
EXPLORATIONS = ROOT / "explorations"

# Pillow refuses images above about 179 million pixels by default.
# The painted originals reach 175 million pixels, which is expected here.
Image.MAX_IMAGE_PIXELS = 400_000_000


def assets_folder() -> Path:
    value = os.environ.get("GUENOLA_SAHUT_ASSETS")
    if not value:
        setting = ROOT / ".local" / "assets-path"
        if setting.exists():
            value = setting.read_text(encoding="utf-8").splitlines()[0].strip()
    if not value:
        raise SystemExit(
            "Set GUENOLA_SAHUT_ASSETS, or write the asset folder path in .local/assets-path"
        )
    folder = Path(value).expanduser()
    if not folder.is_dir():
        raise SystemExit(f"Asset folder not found: {folder}")
    return folder


def open_small(path: Path, longest_side: int) -> Image.Image:
    """Open an image and reduce it so that its longest side is near `longest_side`.

    For a JPEG, Pillow's draft mode decodes at 1/2, 1/4 or 1/8 of the size
    directly from the compressed data, so the full image never goes in memory.
    """
    image = Image.open(path)
    if image.format == "JPEG":
        image.draft("RGB", (longest_side, longest_side))
    image = image.convert("RGB")
    image.thumbnail((longest_side, longest_side), Image.Resampling.LANCZOS)
    return image
