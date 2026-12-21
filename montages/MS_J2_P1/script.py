# Script de voix off, partie 1 (Le rocher et le phare). Lignes (timecode, mode, texte).
# Mode : FACE = face caméra plein écran ; CAM = face cam en bas à gauche ; VO = voix seule (face cam cachée).
# Ses mots (carnet, réponses du 21 déc. 2026) : « grandiose », « la mer elle creuse comme ça dans la roche… »,
# « très très venteux », « plutôt beau, malgré qu'il soit ancien », « une vue de malade mental ».
# Faits : panneau Parks Victoria (Bunurong), Parks Victoria « When dinosaurs roamed » (griffe de Cape Paterson,
# 1903, Eagles Nest), panneaux AMSA et Parks Victoria photographiés à Cape Liptrap (1913, Bertha 1870).
S = [
    (0.3, 'FACE', "Cette colonne de roche… c'est la mer qui l'a creusée."),
    (3.8, 'CAM', "Jour 2 de Melbourne – Sydney : on longe la côte."),
    (7.2, 'VO', "Première étape : Eagles Nest, près d'Inverloch."),
    (11.2, 'CAM', "Et franchement, en arrivant… c'est grandiose, quoi."),
    (14.6, 'VO', "Des falaises, des plateaux de roche, et des vagues partout."),
    (19.2, 'VO', "Et là… l'aiguille."),
    (21.0, 'CAM', "C'est quand même fou de se dire que la mer creuse comme ça dans la roche, pour faire des colonnes comme ça."),
    (27.0, 'CAM', "Lâche un like si ça te met une claque à toi aussi."),
    (30.6, 'VO', "Le truc fou : ici, en 1903, on a trouvé le premier os de dinosaure d'Australie."),
    (37.4, 'CAM', "T'aurais cherché des fossiles, toi ? Dis-le en commentaire."),
    (41.8, 'VO', "Ensuite, direction Cape Liptrap."),
    (45.2, 'CAM', "Là, il y avait beaucoup de vent. Très, très venteux."),
    (49.6, 'VO', "Regarde la mer… elle est déchaînée."),
    (52.6, 'CAM', "Abonne-toi pour suivre la route jusqu'à Sydney."),
    (56.0, 'VO', "Et le phare. Il éclaire la côte depuis 1913."),
    (60.0, 'CAM', "Il est quand même plutôt beau, malgré qu'il soit ancien."),
    (63.2, 'CAM', "Envoie la vidéo à ton pote qui a le mal de mer."),
    (66.4, 'VO', "En 1870, la goélette Bertha a chaviré ici."),
    (70.8, 'VO', "Un seul homme a atteint la rive vivant."),
    (73.4, 'CAM', "Sauvegarde la vidéo pour ton road trip : tout ça, c'est sur la route de Wilsons Prom."),
    (78.6, 'VO', "Et dans la partie 2… Wilsons Prom vu du ciel."),
    (82.4, 'VO', "Une vue de malade mental."),
]
TEASER = 78.4
SILENCES = {(84.2, 87.0): "le plan de drone sous la carte de fin : il se suffit, on laisse respirer"}
HOOK = ("Cette colonne de roche… c'est la mer qui l'a creusée.",
        "Ton étonné, comme si tu la montrais à un pote. Petite pause après « roche », « la mer » appuyé. "
        "Test : dis-la 3 fois face caméra, garde celle qui te donne envie de voir la suite.")
LIBRE = ("Tu peux dire à ta façon : « c'est grandiose, quoi », la phrase de la mer qui creuse la roche, "
         "« très, très venteux », la phrase sur le phare, et les 5 appels (like, commentaire, abonne, envoie, sauvegarde).")
