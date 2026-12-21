# Script de voix off, partie 2 (Wilsons Prom). Lignes (timecode, mode, texte).
# Mode : FACE = face caméra plein écran ; CAM = face cam en bas à gauche ; VO = voix seule (face cam cachée).
# Ses mots (carnet, réponses du 21 déc. 2026) : « époustouflant, c'est un truc de dingue », « ultra sauvage »,
# « il n'y a pas beaucoup de villes à cet endroit-là », « faire voler le drone ici c'était extraordinaire »,
# « une vue de malade mental », les animaux qui traversent la route, « c'est à faire, c'est incroyable ».
# Faits : Parks Victoria (bout sud du continent ; Squeaky Beach, sable de quartz qui couine ;
# plan de gestion 2002 : plus vieux parc national du Victoria, réservé en 1898). Teasing : rushes du 8 déc.
S = [
    (0.3, 'FACE', "Si tu dois faire un seul arrêt dans le coin… c'est celui-là."),
    (3.8, 'CAM', "Dernière étape du jour 2 : Wilsons Promontory."),
    (7.4, 'VO', "Le bout sud de l'Australie continentale."),
    (10.6, 'CAM', "Et franchement… c'est époustouflant, c'est un truc de dingue."),
    (14.6, 'VO', "C'est ultra sauvage : il y a pas beaucoup de villes à cet endroit-là."),
    (19.0, 'CAM', "Faire voler le drone ici, c'était extraordinaire."),
    (22.4, 'VO', "Vraiment, une vue de malade mental."),
    (25.6, 'CAM', "Lâche un cœur si toi aussi t'as les yeux qui brillent."),
    (29.6, 'VO', "En bas, Tidal River, le camping du parc."),
    (33.4, 'VO', "Et là, Squeaky Beach."),
    (35.6, 'CAM', "Son sable blanc couine quand tu marches dessus : c'est du quartz."),
    (40.6, 'CAM', "Tu savais que du sable pouvait chanter ? Dis-le en commentaire."),
    (44.8, 'VO', "Le plus vieux parc national du Victoria : protégé depuis 1898."),
    (50.2, 'CAM', "Et sur la route, plein d'animaux traversent."),
    (52.9, 'CAM', "Pas le temps de les filmer, ils vont trop vite."),
    (55.6, 'CAM', "Abonne-toi pour pas rater la suite du road trip."),
    (59.0, 'VO', "Des plages, des vagues… et personne."),
    (61.8, 'CAM', "Vraiment, Wilsons Prom, c'est à faire. C'est incroyable."),
    (65.4, 'CAM', "Envoie ça à ton pote qui croit que l'Australie, c'est que du désert."),
    (70.2, 'VO', "Fin du jour 2 : 416 bornes au compteur."),
    (74.0, 'CAM', "Enregistre la vidéo pour pas oublier Wilsons Prom."),
    (78.4, 'VO', "Demain… une cascade au milieu de la forêt,"),
    (81.6, 'VO', "et une ville avec un pont… vraiment spécial."),
]
TEASER = 78.2
SILENCES = {(84.4, 86.0): "le pont de Sale sous la carte de fin : on laisse l'image intriguer"}
HOOK = ("Si tu dois faire un seul arrêt dans le coin… c'est celui-là.",
        "Ton de confidence, comme un conseil à un pote. Pause avant « c'est celui-là », appuie « celui-là ». "
        "Test : dis-la 3 fois face caméra, garde celle qui te donne envie de voir la suite.")
LIBRE = ("Tu peux dire à ta façon : « c'est époustouflant, c'est un truc de dingue », la phrase du drone, "
         "celle des animaux sur la route, « c'est à faire », et les 5 appels (cœur, commentaire, abonne, envoie, enregistre).")
