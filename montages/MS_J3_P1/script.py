# Script de voix off, jour 3 (partie unique). Lignes (timecode, mode, texte).
# Mode : FACE = face caméra plein écran ; CAM = face cam en bas à gauche ; VO = voix seule (face cam cachée).
# Ses mots (carnet, réponses du 22 déc. 2026) : « bien sympathique », « une des cascades avec le plus d'eau que j'ai vu »,
# « comme on en a vu plein… ah oui, si », « hyper longue et coudée », « trop marrant », « j'ai vu des perroquets »,
# « se dégourdir les jambes », « c'est fou de se dire qu'on tournait des ponts à la main avant ».
# Faits : panneau Parks Victoria (Agnes Falls : 59 m, John Gellion, sa fille Agnes Louisa) ; South Gippsland Shire et
# Gippsland Ports (jetée : 190 + 572 = 762 m) ; panneau Swing Bridge (1883, manœuvré à la main) et
# themiddleofeverywhere.com.au, office de tourisme de Wellington (manœuvré par une seule personne, jusqu'à 25 fois
# par jour ; « personne » et pas « homme » : le panneau cite une gardienne, Eliza Ball, 1891-1893).
# « Bin chicken » : surnom australien de l'ibis (Gippsland Monitor, 10 fév. 2026). Ne PAS dire « Bin Chicken Island » :
# c'est l'îlot du lac voisin (Lake Guthridge) ; GPS et soleil des rushes 2529/2530 : l'îlot filmé est dans Lake Guyatt.
S = [
    (0.3, 'FACE', "Ce pont… une seule personne le faisait tourner à la main."),
    (3.9, 'VO', "Jour 3 de Melbourne – Sydney : direction Agnes Falls."),
    (7.6, 'CAM', "Une petite cascade bien sympathique."),
    (10.0, 'CAM', "Je crois que c'est une des cascades avec le plus d'eau que j'ai vues."),
    (14.2, 'VO', "Elle fait 59 mètres. Et Agnes ? C'est la fille d'un éleveur du coin."),
    (19.2, 'CAM', "Lâche un like si t'as envie d'aller la voir."),
    (22.2, 'VO', "Ensuite, Port Welshpool et sa Long Jetty."),
    (25.4, 'CAM', "J'allais te dire : une jetée comme on en a vu plein."),
    (28.8, 'CAM', "Ah non, si ! Elle est hyper longue, et regarde… elle est coudée."),
    (33.4, 'VO', "762 mètres. Moi, je suis pas allé au bout."),
    (37.4, 'CAM', "Et toi, t'irais ? Dis-le en commentaire."),
    (40.4, 'VO', "Après, Lake Guyatt. Et au milieu du lac… un îlot couvert d'ibis."),
    (45.6, 'CAM', "C'est trop marrant de les voir tous rassemblés là."),
    (48.6, 'VO', "Leur surnom ici : les poulets des poubelles."),
    (52.0, 'CAM', "Enregistre la vidéo : c'est une bonne petite pause pour se dégourdir les jambes."),
    (56.8, 'VO', "J'ai même vu un perroquet !"),
    (59.2, 'VO', "Et voilà le pont tournant de Sale, ouvert en 1883."),
    (63.9, 'VO', "Il pivotait pour laisser passer les bateaux, jusqu'à 25 fois par jour."),
    (69.0, 'VO', "C'est fou de se dire qu'on tournait des ponts à la main."),
    (72.3, 'CAM', "Envoie ça à ton pote qui a la flemme de tout."),
    (75.2, 'CAM', "Un seul arrêt à faire ce jour-là ? Agnes Falls."),
    (78.5, 'VO', "688 bornes au compteur."),
    (81.0, 'CAM', "Abonne-toi, on continue jusqu'à Sydney."),
    (84.0, 'VO', "Demain… un pont perdu dans la forêt."),
]
TEASER = 83.8
SILENCES = {(86.4, 88.0): "le pont en bois vu du drone, sous la carte de fin : on laisse l'image intriguer"}
HOOK = ("Ce pont… une seule personne le faisait tourner à la main.",
        "Ton de confidence, puis étonné. Petite pause après « ce pont », appuie « à la main ». "
        "Test : dis-la 3 fois face caméra, garde celle qui te donne envie de voir la suite.")
LIBRE = ("Tu peux dire à ta façon : « bien sympathique », tout le passage sur la jetée (tu changes d'avis en direct), "
         "« trop marrant », « c'est fou de se dire… », et les 5 appels (like, commentaire, enregistre, envoie, abonne).")
