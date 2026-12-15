# Script de voix off, partie 1 (Koalas en liberté). Lignes (timecode, mode, texte).
# Mode : FACE = face caméra plein écran ; CAM = face cam en bas à gauche ; VO = voix seule (face cam cachée).
S = [
    (0.3, 'FACE', "Des koalas en liberté… juste au-dessus de moi !"),
    (3.7, 'CAM', "Dernière partie de ma longue route : Melbourne – Sydney, avant les fêtes."),
    (8.6, 'VO', "Jour 1 : Phillip Island, et sa réserve de koalas."),
    (12.4, 'CAM', "En arrivant, c'était incroyable."),
    (14.4, 'CAM', "Je m'attendais à des enclos… Mais non, ils sont en liberté !"),
    (19.4, 'VO', "Avec les passerelles dans les arbres, on les approche de près."),
    (23.8, 'CAM', "Et la plupart du temps… ils dorment."),
    (26.1, 'CAM', "Ceux qui dorment, c'est pas fameux, mais en vrai, c'est toujours mignon."),
    (30.5, 'VO', "Normal : il dort près de 20 heures par jour."),
    (33.8, 'CAM', "T'as vu la marque bleue à son oreille ?"),
    (36.0, 'CAM', "Si tu sais ce que c'est, dis-le en commentaire."),
    (38.8, 'CAM', "Mais le plus impressionnant, c'est quand ils bougent !"),
    (41.8, 'VO', "Les voir grimper, passer d'une branche à l'autre… c'est trop bien. C'est incroyable."),
    (47.6, 'CAM', "Like la vidéo si toi aussi t'es fan des koalas."),
    (54.8, 'CAM', "Et celui-là… il me regarde droit dans les yeux."),
    (58.0, 'CAM', "Abonne-toi pour suivre la route jusqu'à Sydney."),
    (61.2, 'VO', "Ensuite, Cowes, la ville principale de l'île."),
    (64.4, 'CAM', "Petite jetée normale, comme j'en ai déjà vu."),
    (67.6, 'CAM', "Envoie cette vidéo à quelqu'un qui rêve de voir des koalas."),
    (70.8, 'VO', "Et dans la partie 2… des vagues qui sautent très haut,"),
    (74.2, 'VO', "et une parade… de manchots. Pas de pingouins !"),
    (77.0, 'CAM', "Enregistre la vidéo pour ton futur road trip en Australie."),
]
SILENCES = {(45.4, 47.6): "les koalas qui grimpent, sans voix : c'est le moment fort, on le laisse respirer",
            (50.4, 54.8): "le koala qui descend le tronc : image qui se suffit"}
HOOK = ("Des koalas en liberté… juste au-dessus de moi !",
        "Ton surpris et content, comme si tu le découvrais. « liberté » appuyé, petite pause avant « juste », "
        "sourire audible sur « moi ». Test : dis-la 3 fois face caméra, garde celle qui te donne envie de regarder la suite.")
LIBRE = "Tu peux dire à ta façon : « En arrivant, c'était incroyable », la phrase du koala qui te regarde, et les 4 appels (like, abonne, envoie, enregistre)."
