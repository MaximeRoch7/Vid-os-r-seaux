# Script de voix off, partie 2 (Vagues et manchots). Lignes (timecode, mode, texte).
# Mode : FACE = face caméra plein écran ; CAM = face cam en bas à gauche ; VO = voix seule (face cam cachée).
S = [
    (0.3, 'FACE', "Des vagues qui sautent plus haut que les rochers…"),
    (3.1, 'VO', "et des petits manchots qui passent juste devant moi."),
    (5.9, 'CAM', "Partie 2 du jour 1 : direction The Nobbies."),
    (10.9, 'CAM', "Des bonnes vagues, des petites îles, des cailloux,"),
    (14.4, 'CAM', "c'est quand même beau à voir."),
    (17.0, 'CAM', "Et là… des oiseaux gris un peu bizarres."),
    (19.7, 'CAM', "J'avais aucune idée de ce que c'était."),
    (21.8, 'VO', "Des oies de Cape Barren : presque disparues dans les années 50."),
    (26.0, 'VO', "Encore aujourd'hui, une des oies les plus rares du monde."),
    (30.8, 'CAM', "Mais le plus beau, c'est les vagues."),
    (32.8, 'CAM', "Les voir s'écraser contre les rochers et sauter très haut… c'est incroyable, c'est trop beau."),
    (37.6, 'VO', "Moi je croyais que les vagues venaient de la Lune…"),
    (41.0, 'VO', "En fait, c'est surtout le vent. La Lune fait les marées."),
    (44.3, 'CAM', "Mais la Lune qui fait bouger l'océan, c'est une dinguerie quand même."),
    (47.8, 'CAM', "Partage-la à celui qui croit encore que c'est la Lune !"),
    (50.9, 'VO', "Et qu'est-ce que serait Phillip Island sans la parade des manchots ?"),
    (54.6, 'CAM', "Une partie des images vient du parc : ils te donnent un QR code."),
    (58.6, 'VO', "Environ 40 000 manchots vivent sur l'île."),
    (61.4, 'CAM', "Incroyable de les voir passer juste devant nous."),
    (64.3, 'CAM', "C'est pas des pingouins, c'est des manchots !"),
    (66.6, 'VO', "Le manchot vit au sud, il vole pas. Le pingouin, au nord… et il vole."),
    (70.8, 'CAM', "Quand ils marchent dans les cailloux, ils se vautrent par terre : ils ont pas de mains pour se retenir !"),
    (76.8, 'VO', "Jour 1 : 186 kilomètres."),
    (79.1, 'CAM', "Like, abonne-toi, enregistre la vidéo."),
    (81.8, 'VO', "Demain, un rocher géant,"),
    (83.5, 'VO', "un phare au bout du monde…"),
    (85.2, 'VO', "et je sors le drone !"),
]
SILENCES = {(28.6, 30.6): "la pie au sol, puis les vagues arrivent : respiration avant le moment fort"}
HOOK = ("Des vagues qui sautent plus haut que les rochers… et des petits manchots qui passent juste devant moi.",
        "Première moitié lente et grave (la vague), deuxième moitié plus rapide et souriante (les manchots). "
        "Respire avant « et des petits manchots ». Test : enregistre-la 3 fois, garde celle où le sourire s'entend sur « manchots ».")
LIBRE = "Tu peux dire à ta façon : la phrase des oiseaux bizarres, « c'est trop beau », la phrase des manchots qui se vautrent, et les appels."
