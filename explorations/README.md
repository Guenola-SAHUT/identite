# Explorations : trois directions d'identité

Trois pistes pour la nouvelle identité de Guénola Sahut. Chaque piste est déclinée sur le logo, l'icône, la carte de visite, le flyer des stages, l'invitation d'exposition et la page d'accueil du site. Rien n'est encore décliné au-delà : Guénola choisit d'abord une direction.

![Comparaison des trois directions](comparaison.png)

## Principes communs

- **L'œuvre est la vedette.** L'identité reste calme : peu de couleurs, des fonds clairs, aucune couleur vive en grande surface. Elle doit tenir sur du blanc, sur un papier crème et à côté d'une huile saturée.
- **Pas de clichés.** Pas de coup de pinceau, de palette, de chevalet, de police « manuscrite d'artiste » ni d'arc-en-ciel.
- **Des couleurs mesurées dans les œuvres.** Le script `scripts/extract_palette.py` regroupe en 8 couleurs dominantes (k-moyennes dans l'espace CIELAB) les pixels d'un échantillon d'œuvres par technique : bateaux et chalutiers, Paris, Maroc et Égypte, aquarelles, sanguines. Le résultat est dans [palettes/couleurs-extraites.png](palettes/couleurs-extraites.png) et [palettes/couleurs-extraites.json](palettes/couleurs-extraites.json). Chaque couleur des palettes cite le groupe mesuré dont elle vient (voir `scripts/palettes.py`).
- **Un texte lisible.** Toute couleur utilisée pour du texte atteint le niveau AA des WCAG (contraste de 4,5:1 au moins) sur ses fonds. Le script de construction s'arrête si une paire échoue. Les rapports sont dans chaque `palette-typographie.png`.
- **Des polices libres.** Toutes sous licence SIL Open Font License 1.1, rangées dans [`../polices/`](../polices) avec leur fichier `OFL.txt`.
- **Des coordonnées réelles.** Téléphone, adresse électronique et adresse viennent de la carte de visite de 2020 et du site actuel. Les dates et les tarifs des stages viennent de la page « Stages » du site. Ce qui n'est pas connu (titre, dates et lieu d'une exposition) apparaît entre crochets, par exemple « [Lieu et adresse] ».

## Direction 1 : La signature

![Planche de la direction 1](direction-1-signature/planche.png)

La signature peinte de Guénola devient la marque. Ce n'est pas une police : c'est le tracé exact de la signature d'une vraie toile, vectorisé sans être redessiné. Le nom est composé en EB Garamond, en petites capitales, sous la signature. Trois couleurs : le papier des sanguines, l'encre brune de la signature (mesurée sur la toile) et la sanguine. L'icône agrandit le « G » de la signature jusqu'à remplir le carré.

- **Source de la signature :** `Site Internet/Huile/Cabourg/cabourg+signature150x80.jpg` (huile de 150 x 80 cm, scan de 17 917 x 9 567 pixels), recadrage (15250, 8360, 16950, 9150) en bas à droite. Le script `scripts/trace_signature.py` isole la peinture de la signature (seuil à hystérésis), retire les taches voisines et vectorise avec potrace. Comparer [signature-source.jpg](direction-1-signature/signature-source.jpg) et [signature.svg](direction-1-signature/signature.svg).
- **Polices :** EB Garamond et EB Garamond Italique (SIL OFL 1.1).
- **Couleurs :** Papier `#f8f3e6`, Encre `#462d25` (11,4:1 sur le papier), Sanguine `#9c4c32` (5,4:1), Lin `#716c68` (4,7:1).
- **Icône :** à 32 pixels, le trait peint est très fin. L'icône l'épaissit d'un contour de 2 % dans la même couleur : la forme reste celle de la signature.

## Direction 2 : Le cartel

![Planche de la direction 2](direction-2-cartel/planche.png)

L'identité se comporte comme le cartel d'un musée, la petite étiquette posée à côté d'un tableau : discrète, précise, au service de l'œuvre. Le nom est composé en Instrument Serif, un caractère contemporain et élancé ; les informations en Instrument Sans. Beaucoup de blanc. Trois petits carrés de couleur, mesurés dans les toiles, repèrent l'huile, l'aquarelle et la sanguine sur tous les supports, et peuvent guider la navigation du site.

- **Polices :** Instrument Serif et Instrument Sans (SIL OFL 1.1).
- **Couleurs :** Blanc, Cimaise `#f4f0e9`, Graphite `#27252c` (15,1:1 sur blanc), Huile `#216293`, Aquarelle `#5d613b`, Sanguine `#934931` (6,5:1 sur blanc pour les trois).
- **Icône :** « GS » blanc sur graphite, avec les trois couleurs des techniques en pied.

## Direction 3 : Ardoise

![Planche de la direction 3](direction-3-ardoise/planche.png)

Une évolution de l'identité actuelle, pour que les personnes qui connaissent les anciennes cartes la reconnaissent : le carré, le « G » et le nom en capitales espacées restent. Ce qui change :

- le gris-bleu `#88a2aa` ne donnait au texte blanc qu'un contraste de 2,7:1. Le bleu ardoise `#555e75`, mesuré dans les toits et les ombres des huiles parisiennes, donne 6,5:1 ;
- le nom retrouve son accent : « GUÉNOLA » ;
- Jost, une linéale géométrique dans l'esprit des affiches françaises des années 1930, remplace Lato ;
- un point orange, la couleur des coques de chalutiers, apporte de la chaleur. Il n'est jamais utilisé pour du texte.

- **Polices :** Jost Light, Regular et Medium (SIL OFL 1.1).
- **Couleurs :** Ardoise `#555e75`, Nuit `#323b50` (11,2:1 sur blanc), Écume `#e9efee`, Blanc, Coque `#e65825`.

## Recommandation : la direction 1, « La signature »

1. **C'est la seule identité qu'on ne peut pas copier.** Les directions 2 et 3 sont soignées, mais une galerie ou un autre peintre pourrait les utiliser. La signature n'appartient qu'à Guénola.
2. **Elle relie l'identité aux œuvres.** La même signature figure en bas des toiles : la carte, le site et le tableau portent la même marque.
3. **Elle est la plus discrète à côté des peintures.** Papier, encre brune et un seul accent sanguine : aucune couleur ne rivalise avec une huile saturée ni avec une aquarelle claire.
4. **Le Garamond convient à une peinture figurative** et reste très lisible en petit corps, sur une carte comme sur le site.

Deux conditions :

- la signature tracée se lit « G de Sandol ». Les œuvres récentes sont signées « Guénola Sahut », mais aucune n'est disponible en haute définition (voir les questions) ;
- la signature doit toujours être accompagnée du nom composé en Garamond, car tout le monde ne la déchiffre pas.

La direction 2 est la meilleure alternative si Guénola préfère une identité plus contemporaine et plus neutre. Ses repères de couleur par technique pourraient aussi servir à la navigation du site dans la direction 1. La direction 3 est la plus prudente : elle corrige les défauts de l'identité actuelle sans en changer le caractère.

## Questions pour Guénola

1. **Quelle signature ?** « G de Sandol » (toiles plus anciennes, utilisée ici) ou « Guénola Sahut » (œuvres récentes) ? Pour la seconde, il faut un scan de la signature à 600 dpi au moins, sur papier blanc, au crayon ou à la peinture : `scripts/trace_signature.py` la vectorisera de la même façon.
3. **L'adresse électronique** `guenola@guenola-sahut.fr` est confirmée comme adresse de contact.
4. **Quels réseaux** faut-il montrer : Instagram seul, ou aussi Facebook et Pinterest ?
5. **« Artiste peintre » ou « Peintre » ?** Les anciennes cartes disent « artiste peintre ».
6. **Pour l'invitation :** quelle exposition, quelles dates, quel lieu ?
7. **Pour l'impression :** papier crème naturel, ou papier blanc avec un fond crème imprimé ?
8. **Les œuvres des maquettes** (Cabourg, Palais Royal, Île d'Yeu, Peintres en plein air) conviennent-elles, ou faut-il en préférer d'autres pour la page d'accueil ?

## Contenu des dossiers

Chaque dossier `direction-<numéro>-<nom>/` contient, en SVG (maître) et en PNG (aperçu) :

| Fichier | Contenu |
| --- | --- |
| `logo` | Logo principal |
| `icone` | Icône carrée (favicon) ; `icone-tailles.png` la montre à 16, 32, 48 et 180 pixels |
| `palette-typographie` | Couleurs, sources, contrastes et spécimens des polices |
| `carte-recto`, `carte-verso` | Carte de visite 85 x 55 mm |
| `flyer-stages` | Flyer A5 (148 x 210 mm) des stages |
| `invitation` | Invitation d'exposition 148 x 105 mm |
| `accueil-site` | Page d'accueil du site, 1440 x 900 pixels |
| `planche` | Planche de synthèse de la direction |

Les documents imprimés incluent un fond perdu de 3 mm de chaque côté (carte : document de 91 x 61 mm pour un format fini de 85 x 55 mm). Les aperçus PNG montrent le format fini. Le texte est vectorisé : les SVG s'affichent sans les polices.

Les images d'œuvres de [`oeuvres/`](oeuvres) sont des copies réduites (moins de 300 Ko) pour les maquettes uniquement. Leurs sources sont listées dans `oeuvres/sources.json`.

## Régénérer

```sh
uv run scripts/build_explorations.py
```

Ce script n'a besoin que des fichiers du dépôt. Les trois scripts suivants lisent les originaux du dossier de ressources (chemin dans `GUENOLA_SAHUT_ASSETS` ou dans `.local/assets-path`) :

```sh
uv run scripts/extract_palette.py   # couleurs mesurées
uv run scripts/trace_signature.py   # signature vectorisée
uv run scripts/prepare_artwork.py   # copies réduites des œuvres
```

Œuvres et identité : tous droits réservés à Guénola Sahut.
