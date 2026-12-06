# AGENTS.md

Visual identity of Guénola SAHUT (guenola-sahut.fr), a French painter of oil, watercolour and sanguine. Part of the [espace-de-travail](https://github.com/Guenola-SAHUT/espace-de-travail). The model for the organisation of this repository is [MiniTrainStore/identite](https://github.com/MiniTrainStore/identite): SVG masters built by Python scripts (uv, `pyproject.toml`), print and screen exports generated from them.

## Sources

The local asset folder is `/home/alix_anneraud/Documents/Guénola SAHUT` (outside the repository). The former logo is in `Site Internet/Interface/Logo/`, the former business cards in `Tracs/Carte De Visite/`, the former invitations in `Tracs/Invitations/`.

## Rules

- Edit the SVG masters or the scripts, never the generated exports.
- The artist chooses the identity direction. Do not decline a direction on every medium before she has chosen it.
- User-facing content is in French, with correct accents. Never use the em dash or the en dash (the long dashes).
- Commit directly on `main`. Messages follow Conventional Commits, in English. Do not mention AI tools or assistants, and add no `Co-Authored-By` or "Generated with" lines.
- Never commit the original photographs or scans (often 100 MB to 1 GB), and never commit anything from `Contacts/` or `Devis & Factures/` in the asset folder: they hold private client data.
- Do not use `/tmp`. Put scratch files in `~/.cache/guenola-sahut-scratch/`.
