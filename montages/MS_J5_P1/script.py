# Script de voix off, jour 5 (partie unique). Lignes (timecode, mode, texte).
# Mode : FACE = face caméra plein écran ; CAM = face cam en bas à gauche ; VO = voix seule (face cam cachée).
# Ses mots (carnet, réponses du 25 déc. 2026) : « impressionnant à voir le nombre d'autocollants », « j'en ai pas mis […] j'avais rien
# sous la main », « je ne connaissais pas du tout », « c'est fou quand même, les animaux ils aident les hommes », « trop beau »,
# « c'était magnifique », « le plus bel endroit […] cette journée-là », « une grosse maison sur la jetée ».
# Faits : orques d'Eden (panneau 2634) ; la langue en échange, « law of the tongue » (Scientific American ; accord né avec les Thaua, à créditer en description) ; parc renommé Beowa,
# « orque » en langue thaua (NSW Environment and Heritage) ; 65 millions d'années (VisitNSW seulement : le dire) ; quai de Tathra 1862 (Engineers Australia ; 1860-1862 au registre du NSW),
# « un des rares » restants (Crown Lands ; ne pas dire « le seul ») ; route emportée par la mer dans les années 1970 (panneau 2658).
S = [
    (0.3, 'FACE', "Orange en haut, blanc en bas… et la mer turquoise juste derrière !"),
    (4.4, 'VO', "Jour 5 du road trip : on change d'État !"),
    (7.6, 'VO', "Le panneau New South Wales. Le nombre d'autocollants, c'est impressionnant !"),
    (12.2, 'CAM', "Moi, j'en ai pas mis : j'avais rien sous la main."),
    (15.2, 'VO', "Allez, on roule jusqu'à Eden."),
    (17.4, 'VO', "Eden. Et là, une histoire que je connaissais pas du tout."),
    (20.9, 'VO', "Des orques poussaient les baleines… vers les harpons des baleiniers."),
    (25.4, 'VO', "En échange, elles avaient droit à la langue."),
    (28.3, 'CAM', "C'est fou quand même, les animaux qui aident les hommes."),
    (31.4, 'CAM', "Tu le savais, toi ? Dis-le en commentaire."),
    (34.4, 'VO', "On repart, direction le nord."),
    (36.6, 'VO', "Petite marche dans la forêt…"),
    (38.9, 'VO', "Et voilà les Pinnacles. Trop beau !"),
    (41.7, 'CAM', "C'était magnifique. Le plus bel endroit de la journée."),
    (45.0, 'CAM', "Lâche un like si t'es d'accord."),
    (47.6, 'VO', "65 millions d'années, d'après l'office de tourisme."),
    (51.0, 'VO', "Et le parc s'appelle Beowa. Ça veut dire… orque !"),
    (54.8, 'VO', "Un peu de route, et c'est Tathra."),
    (57.2, 'VO', "Une grosse maison sur la jetée, quoi !"),
    (59.8, 'VO', "Le quai date de 1862. Il en reste très peu."),
    (63.8, 'VO', "Et la route d'à côté ? La mer l'a emportée."),
    (66.8, 'CAM', "Enregistre la vidéo pour ton road trip."),
    (69.4, 'VO', "Dernier bout de route."),
    (71.2, 'VO', "Michael Lerner Lookout : une petite crique, et des rochers partout."),
    (75.4, 'CAM', "Envoie ça à un pote qui aime la mer."),
    (78.0, 'CAM', "Un seul arrêt ce jour-là ? Les Pinnacles."),
    (80.8, 'VO', "1228 bornes au compteur."),
    (83.5, 'CAM', "Abonne-toi, on continue jusqu'à Sydney."),
    (86.3, 'VO', "Demain… un chameau au bord de l'eau !"),
]
TEASER = 86.2
SILENCES = {(88.6, 89.6): "le rocher en forme de chameau, sous la carte de fin : on laisse le temps de le reconnaître"}
HOOK = ("Orange en haut, blanc en bas… et la mer turquoise juste derrière !",
        "Commence doucement, lève les yeux sur « en haut », baisse-les sur « en bas », et finis avec un grand sourire sur « turquoise ». "
        "Test : dis-la 3 fois face caméra, garde celle qui te donne envie de voir la suite.")
LIBRE = ("Tu peux dire à ta façon : les autocollants, ta réaction sur les orques, « trop beau », « c'était magnifique », "
         "« une grosse maison sur la jetée », et les 5 appels (commentaire, like, enregistre, envoie, abonne).")
