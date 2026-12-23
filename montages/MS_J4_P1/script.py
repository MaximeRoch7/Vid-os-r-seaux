# Script de voix off, jour 4 (partie unique). Lignes (timecode, mode, texte).
# Mode : FACE = face caméra plein écran ; CAM = face cam en bas à gauche ; VO = voix seule (face cam cachée).
# Ses mots (carnet, réponses du 23 déc. 2026) : « la route elle se rétrécissait », « il faut que je sorte le drone »,
# « c'était ouf », « un petit lopin de terre », « c'est juste une belle vue […] ça vaut quand même l'arrêt », « bah go »,
# « moi je sais maîtriser mon drone quoi », « c'est la côte et voilà, quoi », « j'ai vu seulement le panneau ».
# Faits : silt jetties, environ 8 km, limon de la rivière Mitchell (Parks Victoria, Visit Gippsland) ; NE PAS dire
# « les plus longues du monde » (contesté). Lakes Entrance : passe artificielle, creusée puis percée par une tempête en 1889 (Victorian Places). Panneau Stony Creek : 247 m,
# juin 1964, 11 wagons déraillent, 3 tombent tout de suite et les 8 autres au déblaiement, aucun blessé.
# Sailors Grave : histoire incertaine (Victorian Heritage Database, fiche 14058).
S = [
    (0.3, 'FACE', "De l'eau à droite, de l'eau à gauche… et moi au milieu !"),
    (3.9, 'VO', "Jour 4 de Melbourne – Sydney : direction les silt jetties."),
    (7.6, 'CAM', "Quand j'ai vu la route se rétrécir, je me suis dit : il faut que je sorte le drone."),
    (12.6, 'VO', "C'est la rivière qui a déposé toute cette terre, sur environ 8 kilomètres."),
    (17.4, 'CAM', "C'était ouf de rouler sur un petit lopin de terre comme ça."),
    (21.0, 'CAM', "Lâche un like si toi aussi, t'aurais sorti le drone."),
    (24.2, 'VO', "Allez, on reprend la route."),
    (26.4, 'VO', "Lakes Entrance. C'est juste une belle vue, mais ça vaut l'arrêt."),
    (30.3, 'CAM', "Et ce passage vers la mer, il a été creusé par l'homme."),
    (33.8, 'VO', "Après, j'avais vu un pont sur Google. Bah go, j'y vais !"),
    (37.6, 'VO', "Le voilà, le pont perdu dans la forêt. 247 mètres de long !"),
    (42.4, 'VO', "En 1964, un train déraille ici. Trois wagons tombent… et aucun blessé."),
    (48.1, 'CAM', "Passer le drone entre les poteaux ? Tranquille. Je sais maîtriser mon drone, quoi."),
    (53.1, 'CAM', "Et toi, t'oserais ? Dis-le en commentaire."),
    (56.2, 'VO', "On repart, direction la côte."),
    (58.5, 'VO', "Cape Conran. C'est beau, hein. Mais bon, des rochers, des vagues… c'est la côte et voilà, quoi."),
    (64.0, 'CAM', "Enregistre la vidéo si tu prépares ton road trip."),
    (67.0, 'VO', "Dernier arrêt, juste à côté."),
    (69.2, 'VO', "Sailors Grave, la tombe des marins. J'ai vu que le panneau… et personne n'est sûr de l'histoire."),
    (74.4, 'CAM', "Envoie ça à un pote qui aime les mystères."),
    (77.0, 'CAM', "Un seul arrêt ce jour-là ? Les silt jetties."),
    (79.7, 'VO', "Et ça y est, on a passé les mille bornes !"),
    (82.6, 'CAM', "Abonne-toi, on continue jusqu'à Sydney."),
    (85.4, 'VO', "Demain… on change d'État."),
]
TEASER = 85.2
SILENCES = {(87.0, 89.0): "les falaises orange et blanches du lendemain, sous la carte de fin : on laisse l'image intriguer"}
HOOK = ("De l'eau à droite, de l'eau à gauche… et moi au milieu !",
        "Commence calme, tourne la tête à droite puis à gauche, et finis avec un grand sourire sur « et moi au milieu ». "
        "Test : dis-la 3 fois face caméra, garde celle qui te donne envie de voir la suite.")
LIBRE = ("Tu peux dire à ta façon : le moment où tu sors le drone, « c'était ouf », « bah go », « je sais maîtriser mon drone », "
         "ton avis sur Cape Conran, et les 5 appels (like, commentaire, enregistre, envoie, abonne).")
