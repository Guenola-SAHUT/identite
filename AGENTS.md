# AGENTS.md

Visual identity of Guénola SAHUT (guenola-sahut.fr), a French painter of oil, watercolour and sanguine. Part of the [espace-de-travail](https://github.com/Guenola-SAHUT/espace-de-travail). The model for the organisation of this repository is [MiniTrainStore/identite](https://github.com/MiniTrainStore/identite): SVG masters built by Python scripts (uv, `pyproject.toml`), print and screen exports generated from them.

## Sources

The local asset folder is `/home/alix_anneraud/Documents/Guénola SAHUT` (outside the repository). The former logo is in `Site Internet/Interface/Logo/`, the former business cards in `Tracs/Carte De Visite/`, the former invitations in `Tracs/Invitations/`.

## Layout

| Path | Role |
| --- | --- |
| `originale/` | Original logo and icon of 2019, converted from `.ai` by `scripts/convert_original_logo.py`. Keep them as they are |
| `signature/` | Painted signature of the artist and icon, used by the website. Built by `scripts/trace_signature_sahut.py` |
| `explorations/direction-<number>-<name>/` | One identity direction: SVG masters and PNG previews, generated |
| `explorations/comparaison.png` | The three directions side by side, generated |
| `explorations/README.md` | The directions, the recommendation and the open questions, in French |
| `explorations/palettes/couleurs-extraites.*` | Colours measured in the works by `scripts/extract_palette.py` |
| `explorations/direction-1-signature/signature.*` | Signature traced from the Cabourg painting by `scripts/trace_signature.py` |
| `explorations/oeuvres/` | Reduced copies of the works (300 KB at most), made by `scripts/prepare_artwork.py` |
| `polices/` | Fonts (SIL OFL 1.1) with their licence files |
| `scripts/build_explorations.py` | Builds every document of the directions and the comparison board |
| `scripts/direction_*.py` | The design of each direction |
| `scripts/palettes.py` | The palettes, derived from the measured colours, with the WCAG contrast check |

## Rules

- Edit the scripts, never the generated SVG and PNG files. Run `uv run scripts/build_explorations.py` to regenerate them.
- Every colour comes from a measured colour (see `scripts/palettes.py`). Text colours must pass WCAG AA: the build stops otherwise.
- Use only fonts under an open licence, stored in `polices/` with their licence file.
- The artist chooses the identity direction. Do not decline a direction on every medium before she has chosen it.
- User-facing content is in French, with correct accents. Never use the em dash or the en dash (the long dashes).
- Commit directly on `main`. Messages follow Conventional Commits, in English. Do not mention AI tools or assistants, and add no `Co-Authored-By` or "Generated with" lines.
- Never commit the original photographs or scans (often 100 MB to 1 GB), and never commit anything from `Contacts/` or `Devis & Factures/` in the asset folder: they hold private client data.
- Do not use `/tmp`. Put scratch files in `~/.cache/guenola-sahut-scratch/`.
