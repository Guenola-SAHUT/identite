"""Text content of the exploration documents, in French.

Contact details come from the former business card (2020) and from the
current website (guenola-sahut.fr, read on 6 December 2026). The workshop
dates and prices come from the "Stages" page of the website. Text in square
brackets is a placeholder: the information is not known and must be given by
the artist. No detail is invented.
"""
from __future__ import annotations

NBSP = " "

NAME = "Guénola Sahut"
NAME_CAPITALS = "GUÉNOLA SAHUT"
PROFESSION = "Artiste peintre"
TECHNIQUES = ["Huile", "Aquarelle", "Sanguine"]
PHONE = f"06{NBSP}79{NBSP}64{NBSP}48{NBSP}80"
EMAIL = "guenola@guenola-sahut.fr"
WEBSITE = "guenola-sahut.fr"
WEBSITE_ADDRESS = "https://www.guenola-sahut.fr/"
INSTAGRAM = "@guenolasahut"
WORKSHOPS_TITLE = "Stages de peinture"
WORKSHOPS_PITCH = (
    "Un stage est une parenthèse enchantée où le regard et la main "
    "s'unissent pour capturer les couleurs."
)
WORKSHOPS = [
    {
        "titre": "Aquarelle",
        "duree": "1 jour",
        "prix": f"90{NBSP}€",
        "texte": "Débuter ou progresser, avec un conseil individuel et l'aide au cadrage.",
    },
    {
        "titre": "Huile",
        "duree": "3 jours",
        "prix": f"250{NBSP}€",
        "texte": "Trois natures mortes et la méthode « ombre et lumière », pas à pas.",
    },
    {
        "titre": "Voyage au Maroc",
        "duree": "7 jours",
        "prix": f"environ 1{NBSP}000{NBSP}€",
        "texte": "Croquis, aquarelle et gouache à Ouarzazate. Vol, hébergement, repas et enseignement inclus.",
    },
]
WORKSHOP_HOURS = f"De 9{NBSP}h à 18{NBSP}h, déjeuner partagé offert."
WORKSHOP_DATES = [
    ("8, 9 et 10 décembre 2026", "huile"),
    ("13 janvier 2027", "aquarelle"),
    ("29 mars au 5 avril 2027", "Maroc"),
    ("21 avril 2027", "aquarelle"),
    ("9 juin 2027", "aquarelle"),
    ("6, 8 et 9 juillet 2027", "huile"),
]

INVITATION_KICKER = "Invitation"
INVITATION_TITLE = "[Titre de l'exposition]"
INVITATION_TEXT = (
    "Guénola Sahut a le plaisir de vous inviter à découvrir ses huiles, "
    "aquarelles et sanguines."
)
INVITATION_DATE = "[Date et heure du vernissage]"
INVITATION_PLACE = "[Lieu et adresse]"
INVITATION_DATES = "[Dates de l'exposition]"

HERO_NAVIGATION = ["Huile", "Aquarelle", "Sanguine", "Stages", "Moi"]
HERO_TEXT = "Huiles, aquarelles et sanguines. Portraits de maison sur commande, stages de peinture."
