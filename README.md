<h1 align="center"><a href="https://www.guenola-sahut.fr/">Guénola SAHUT</a> : identité</h1>

Visual identity of [Guénola SAHUT](https://www.guenola-sahut.fr/), painter: logo, icon, colour palette, business cards, exhibition invitations, workshop flyers, mail signature and social images. Every element is generated as SVG by scripts, then exported for print and screen.

Status: the website uses a new direction, built on the painted signature and on the colours of the paintings. The artist has not confirmed it yet. The three directions of `explorations/` came before it.

![Comparison of the three directions](explorations/comparaison.png)

## Structure

- `signature/`: the signature of the artist, digitised from the painting "Fontaine de Provence", and two icons: stripes in four colours of the paintings for the browser tab, and the signature under the stripes for the home screen of a telephone. The website uses them, with the blue `#365f6b`: the hue of the logo of 2019, darker. `gestes.json` holds the strokes one by one: the website draws them in the footer. `signature-source.jpg` compares the painting and the result.
- `originale/`: the original logo and icon of 2019, converted to SVG without redrawing. [`originale/README.md`](originale/README.md) gives the sources and the brand colour `#88A2AA`.
- `explorations/`: three identity directions, each in `direction-<number>-<name>/` (logo, icon, palette and type specimen, business card, workshop flyer, exhibition invitation, website home page, board). [`explorations/README.md`](explorations/README.md) explains them in French and gives the recommendation.
- `explorations/palettes/`: the colours measured in a sample of works, for each technique.
- `explorations/oeuvres/`: reduced copies of the works used in the mockups (less than 300 KB each).
- `polices/`: the fonts, with their licence files. All are under the SIL Open Font License 1.1: EB Garamond, Instrument Serif, Instrument Sans, Jost.
- `scripts/`: the Python scripts that build every file.

## Scripts

The Python dependencies are managed with [uv](https://docs.astral.sh/uv/) (`pyproject.toml`, `uv.lock`).

- `uv run scripts/build_explorations.py` builds the SVG masters, the PNG previews and the boards. It uses only the files of the repository.
- `uv run scripts/trace_signature_sahut.py` builds `signature/`. It reads the `sources-odoo` branch of the `oeuvres` repository.
- `uv run scripts/convert_original_logo.py` converts the original logo and icon to SVG in `originale/`. It reads the asset folder.
- `uv run scripts/extract_palette.py`, `uv run scripts/trace_signature.py` and `uv run scripts/prepare_artwork.py` read the original scans and photographs. They need the path of the asset folder in the environment variable `GUENOLA_SAHUT_ASSETS` or in `.local/assets-path` (ignored by git).

Part of the [espace-de-travail](https://github.com/Guenola-SAHUT/espace-de-travail) of Guénola SAHUT.

## About

Artwork, photographs of artwork and visual identity: all rights reserved to Guénola SAHUT. Code: [Alix ANNERAUD](https://alix.anneraud.fr/).
