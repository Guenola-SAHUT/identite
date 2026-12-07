# Identité originale

Le logo et l’icône de Guénola SAHUT, dessinés en 2019. Le site web les utilise tels quels. Ces fichiers sont les originaux convertis en SVG, sans aucun nouveau tracé.

| Fichier | Contenu |
| --- | --- |
| `logo.svg` | Le nom « GUENOLA SAHUT », un filet et « ARTISTE PEINTRE », en blanc. À poser sur un fond coloré. |
| `icone.svg` | Le carré gris-bleu avec le « G » blanc et la bordure blanche. |
| `icone-sans-bordure.svg` | La même icône, recadrée à l’intérieur de la bordure. Elle sert pour le favicon. |

## Couleur de marque

Gris-bleu `#88A2AA` (RVB 136, 162, 170), mesuré dans le fichier source. Ne pas la modifier. Le texte blanc sur ce gris-bleu n’atteint que 2,7:1 : pour du texte courant, utiliser un ton plus sombre de la même teinte (voir les variables de `src/styles/website.css` dans le dépôt `website`).

## Sources

Dans le dossier de ressources, sous `Logo/` :

- `Guenola Sahut.ai` pour le logo ;
- `Guenola Sahut Icone.ai` pour les deux icônes (`Guenola Sahut Icone - Copie.ai` est un doublon exact).

Ces fichiers `.ai` sont des documents PDF 1.5. Les images PNG du même dossier ont servi de contrôle : le logo et l’icône sans bordure se superposent aux PNG. Dans le PNG de l’icône avec bordure, la bordure est deux fois plus large : le fichier `.ai` coupe la moitié extérieure du trait de 8 points, le SVG suit le fichier `.ai`.

## Conversion

```sh
uv run scripts/convert_original_logo.py
```

Le script lance `pdftocairo -svg` (Poppler) sur chaque fichier `.ai`, puis règle la `viewBox` sur les limites du dessin, mesurées avec `inkscape --query-all`. Il lit le dossier de ressources indiqué par `GUENOLA_SAHUT_ASSETS` ou par `.local/assets-path`.

Tous droits réservés à Guénola SAHUT.
