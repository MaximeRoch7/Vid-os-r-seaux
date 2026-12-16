# Pages de publication, Melbourne-Sydney jour 1 (une page par partie). Faits vérifiés : penguins.org.au (boardwalk
# de 800 m, environ 40 000 manchots, plus grande colonie de petits manchots, arrivée au coucher du soleil),
# visitphillipisland.com.au (Cowes, ville principale), Phillip Island Nature Parks et Australian Koala Foundation
# (sommeil ~20 h sur 24), Australian Museum (oie de Cape Barren quasi disparue dans les années 50, parmi les plus
# rares au monde), rapport Nature Parks (2 939 oies en nov. 2025), NOAA (vagues : vent ; marées : Lune et Soleil),
# LPO / MNHN (manchot : hémisphère Sud, ne vole pas ; pingouin torda : hémisphère Nord, vole).
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'kit', 'code'))
import pubpage
from osm import ATTRIBUTION as OSM

P1 = dict(
tiktok="""Des koalas en liberté, juste au-dessus de ma tête 🐨 Jour 1 de la dernière partie de mon road trip : Melbourne – Sydney, avant les fêtes.

Première étape : Phillip Island, au sud-est de Melbourne, et sa Koala Conservation Reserve. Honnêtement, je m'attendais à des koalas dans des enclos, enfermés, comme dans d'autres parcs. Mais non : la réserve est délimitée, mais à l'intérieur ils sont en liberté dans les eucalyptus. Et comme les passerelles passent à travers les arbres (une boucle de 800 mètres au niveau des branches), tu les approches de près sans les déranger.

Le truc, c'est que la plupart du temps… ils dorment. Ceux qui dorment, c'est pas fameux, mais en vrai, c'est toujours mignon à regarder. Et c'est normal : un koala dort près de 20 heures par jour. Il se nourrit de feuilles d'eucalyptus, très pauvres en énergie, alors il économise chaque mouvement.

Mais le plus impressionnant, c'est quand ils bougent. Les voir grimper, passer d'une branche à l'autre, c'est trop bien. Et il y en a un qui m'a regardé droit dans les yeux pendant un bon moment, je te laisse juger dans la vidéo.

Petite question pour toi : t'as vu la marque bleue à l'oreille d'un des koalas ? Je ne sais pas du tout ce que c'est. Si tu sais, dis-le en commentaire, je suis curieux.

Ensuite, direction Cowes, la ville principale de l'île. Petite jetée normale, comme j'en ai déjà vu, mais c'est sympa pour se poser face à la baie avant la suite.

Et la suite, justement : dans la partie 2, des vagues qui sautent plus haut que les rochers aux Nobbies, des oies parmi les plus rares au monde, et la fameuse parade des manchots. Des manchots, pas des pingouins, j'explique pourquoi dans la partie 2.

Mes conseils si tu y vas :
• Commence par la réserve des koalas en journée : c'est là qu'ils sont le plus faciles à voir depuis les passerelles.
• Lève la tête et prends ton temps : ils se fondent dans les branches, et les plus actifs sont souvent un peu plus loin.
• Garde la soirée pour la parade des manchots, ils arrivent sur la plage au coucher du soleil.
• Prévois une journée complète sur l'île : koalas, Cowes, les Nobbies et les manchots, ça s'enchaîne bien.

Le road trip en quelques chiffres : je suis parti de Perth, j'ai traversé jusqu'à Adélaïde, puis Adélaïde – Melbourne par la côte, et maintenant la dernière ligne droite jusqu'à Sydney. Une vidéo par jour, partie par partie.

Like la vidéo si toi aussi t'es fan des koalas, abonne-toi pour suivre la route jusqu'à Sydney, envoie-la à quelqu'un qui rêve d'en voir un en vrai, et enregistre-la pour ton futur road trip en Australie.

Et toi, tu préfères les voir dormir ou grimper ? Réponds en commentaire 👇

""" + OSM + """

#koala #australie #phillipisland #roadtrip #voyage""",
meta="""Des koalas en liberté, juste au-dessus de ma tête 🐨 Jour 1 de Melbourne – Sydney : la Koala Conservation Reserve de Phillip Island. Pas d'enclos, des passerelles dans les arbres, et des koalas qui dorment près de 20 h par jour… sauf quand ils se mettent à grimper. Puis Cowes, la ville principale, et sa jetée. Partie 2 : vagues, oies rares et manchots.
""" + OSM + """
#koala #australie #phillipisland #roadtrip #voyage""",
snap="""Des koalas en liberté au-dessus de ma tête 🐨 Phillip Island, jour 1 de Melbourne – Sydney. Ils dorment 20 h par jour… sauf eux ! #koala #australie #roadtrip""",
yt_title="""Des koalas en liberté juste au-dessus de ma tête 🐨 Melbourne – Sydney, jour 1 #koala #australie""",
yt_desc="""Des koalas en liberté, juste au-dessus de ma tête. Jour 1 de la dernière partie de mon road trip en Australie : Melbourne – Sydney, avant les fêtes. Partie 1 sur 2.

Au programme de cette partie :
0:00 Les koalas en liberté
0:08 Direction Phillip Island
0:12 La Koala Conservation Reserve
0:23 Pourquoi ils dorment autant
0:38 Quand ils se mettent à grimper
1:01 Cowes et sa jetée
1:10 Ce qui t'attend dans la partie 2

La Koala Conservation Reserve, c'est sur Phillip Island, au sud-est de Melbourne. Je m'attendais à voir des koalas dans des enclos, enfermés, comme dans d'autres parcs que j'avais déjà faits. Mais non : la réserve est délimitée, mais à l'intérieur ils vivent en liberté dans les eucalyptus. Des passerelles passent à travers les arbres, une boucle de 800 mètres au niveau des branches, et du coup tu les approches de près et tu les vois trop bien, sans les déranger.

La plupart du temps, ils dorment. Ceux qui dorment, c'est pas fameux, mais en vrai, c'est toujours mignon à regarder. Et ce n'est pas de la paresse : un koala dort près de 20 heures par jour. Il ne mange que des feuilles d'eucalyptus, très pauvres en énergie, alors il économise chaque mouvement. Ça explique pourquoi on en voit autant roulés en boule contre un tronc.

Mais le plus impressionnant, c'est quand ils bougent. Les voir grimper, passer d'une branche à l'autre, c'est trop bien, c'est incroyable. Il y en a même un qui m'a regardé droit dans les yeux pendant un bon moment.

J'ai remarqué une marque bleue à l'oreille d'un des koalas, et je ne sais pas du tout ce que c'est. Si tu sais, dis-le-moi en commentaire, ça m'intéresse vraiment.

Après la réserve, direction Cowes, la ville principale de l'île. Petite jetée normale, comme j'en ai déjà vu, mais c'est un bon endroit pour faire une pause face à la baie avant la suite de la journée.

Dans la partie 2 : les Nobbies, avec des vagues qui sautent plus haut que les rochers et des oies parmi les plus rares au monde, puis la parade des manchots au coucher du soleil. Des manchots, pas des pingouins : je t'explique la différence dans la vidéo suivante.

Mes conseils si tu vas sur Phillip Island :
• Fais la réserve des koalas en journée, c'est le meilleur moment pour les repérer depuis les passerelles.
• Prends ton temps et lève la tête : ils se confondent avec les branches, et les plus actifs ne sont pas toujours les plus proches.
• Garde la soirée pour la parade des manchots, ils sortent de l'eau au coucher du soleil.
• Compte une journée complète sur l'île pour enchaîner koalas, Cowes, les Nobbies et les manchots sans courir.
• Depuis Melbourne, la voiture reste le plus pratique pour tout faire dans la même journée.

Ce road trip, je le raconte jour après jour : départ de Perth, traversée jusqu'à Adélaïde, puis Adélaïde – Melbourne par la côte, et maintenant Melbourne – Sydney pour finir avant les fêtes. Une vidéo par jour, découpée en parties.

Si la vidéo t'a plu : like, abonne-toi pour suivre la route jusqu'à Sydney, partage-la à quelqu'un qui rêve de voir des koalas, et enregistre-la pour ton futur road trip en Australie.

Question pour toi : tu préfères les voir dormir ou grimper ? Réponds en commentaire.

""" + OSM + """

#phillipisland #roadtripaustralie #voyage #victoria #melbourne #koalas #pvt #backpacker #voyageaustralie #nature""",
bulle_title="""Des koalas en liberté juste au-dessus de ma tête, et ils ne dorment pas tous ! Jour 1 vers Sydney 🐨""",
bulle_desc="""Des koalas en liberté, juste au-dessus de ma tête 🐨 Jour 1 de la dernière partie de mon road trip en Australie : Melbourne – Sydney, avant les fêtes. Partie 1 sur 2.

Première étape : Phillip Island, au sud-est de Melbourne, et sa Koala Conservation Reserve. Je m'attendais à des koalas dans des enclos, enfermés, comme dans d'autres parcs. Mais non : la réserve est délimitée, mais à l'intérieur ils sont en liberté dans les eucalyptus. Les passerelles passent à travers les arbres, une boucle de 800 mètres au niveau des branches, alors tu les approches de près sans les déranger.

La plupart du temps, ils dorment. Ceux qui dorment, c'est pas fameux, mais en vrai, c'est toujours mignon. Et c'est normal : un koala dort près de 20 heures par jour, parce que les feuilles d'eucalyptus qu'il mange lui donnent très peu d'énergie.

Mais le plus impressionnant, c'est quand ils bougent : les voir grimper, passer d'une branche à l'autre, c'est trop bien. Il y en a même un qui m'a regardé droit dans les yeux.

Petite énigme : un des koalas avait une marque bleue à l'oreille. Je ne sais pas du tout ce que c'est. Si tu sais, dis-le en commentaire !

Ensuite, Cowes, la ville principale de l'île : petite jetée normale, comme j'en ai déjà vu, mais parfaite pour une pause face à la baie.

Mes conseils si tu y vas :
• La réserve en journée, c'est là qu'on les repère le mieux depuis les passerelles.
• Lève la tête et prends ton temps, ils se fondent dans les branches.
• Garde la soirée pour la parade des manchots, au coucher du soleil.
• Prévois une journée entière sur l'île.

Dans la partie 2 : les Nobbies, des vagues qui sautent plus haut que les rochers, des oies parmi les plus rares au monde, et la parade des manchots. Pas des pingouins : je t'explique pourquoi.

Abonne-toi pour suivre la route jusqu'à Sydney, et dis-moi : tu préfères les voir dormir ou grimper ?

""" + OSM + """

#koala #australie #phillipisland #roadtrip #voyage #melbourne #victoria #nature #backpacker #voyageaustralie""",
)

P2 = dict(
tiktok="""Des vagues qui sautent plus haut que les rochers… et des petits manchots qui passent juste devant moi 🐧 Jour 1 de Melbourne – Sydney, partie 2.

Après les koalas, direction The Nobbies, à la pointe de Phillip Island. Des bonnes vagues, des petites îles, des cailloux, c'est quand même beau à voir. Et là, des oiseaux gris un peu bizarres. J'avais aucune idée de ce que c'était : des oies de Cape Barren. Dans les années 50, elles avaient presque disparu, et encore aujourd'hui c'est une des oies les plus rares au monde. Sur Phillip Island, il y en avait 2 939 au dernier comptage, en novembre 2025.

Mais le plus beau, c'est les vagues. Les voir s'écraser contre les rochers et sauter très haut, c'est incroyable, c'est trop beau.

Alors, à ton avis : c'est quoi qui fait les vagues ? Le vent ou la Lune ? Eh bien c'est le vent. La Lune, elle, s'occupe des marées (avec un coup de main du Soleil). Mais c'est quand même une dinguerie que ce soit la Lune qui fasse bouger l'océan. Partage la vidéo à quelqu'un qui ne le savait pas.

Et qu'est-ce que serait Phillip Island sans la parade des manchots ? Chaque soir, au coucher du soleil, ils sortent de l'eau et traversent la plage pour rejoindre leurs terriers. Environ 40 000 manchots vivent sur l'île : c'est la plus grande colonie de petits manchots au monde. Une partie des images de la vidéo vient du parc : ils donnent un QR code pour les télécharger, et elles sont faites pour être partagées.

Incroyable de les voir passer juste devant nous. Et quand ils marchent dans les cailloux, ils se vautrent par terre : ils n'ont pas de mains pour se retenir, donc c'est rigolo.

Et c'est important à savoir : c'est pas des pingouins, c'est des manchots ! Le manchot vit dans l'hémisphère Sud et ne vole pas. Le pingouin, lui, vit au nord… et il vole.

Mes conseils si tu y vas :
• Arrive aux Nobbies en fin d'après-midi, puis enchaîne avec la parade.
• Prends une veste : au bord de l'eau, le soir, le vent est frais même en été.
• Réserve la parade à l'avance, c'est vraiment l'attraction phare de l'île.
• Garde les yeux sur les buissons en repartant, les manchots traversent jusqu'aux terriers.

Fin du jour 1 : 186 km au compteur. Demain, un rocher géant, un phare au bout du monde… et je sors le drone.

Like, abonne-toi pour la suite jusqu'à Sydney, et enregistre la vidéo pour ton prochain road trip. Tu savais que c'était le vent qui faisait les vagues ? Dis-le en commentaire 👇

""" + OSM + """

#manchot #australie #phillipisland #roadtrip #voyage""",
meta="""Des vagues plus hautes que les rochers et des petits manchots juste devant moi 🐧 Jour 1, partie 2 : les Nobbies, ses oies de Cape Barren parmi les plus rares au monde, puis la parade des manchots de Phillip Island. Pas des pingouins : le manchot vit au sud et ne vole pas. Environ 40 000 vivent sur l'île. 186 km aujourd'hui, et demain le drone sort.
""" + OSM + """
#manchot #australie #phillipisland #roadtrip #voyage""",
snap="""Des vagues plus hautes que les rochers et des manchots juste devant moi 🐧 Phillip Island, jour 1. Pas des pingouins ! #manchot #australie #roadtrip""",
yt_title="""Des petits manchots passent juste devant moi 🐧 Phillip Island, jour 1 #manchot #australie""",
yt_desc="""Des vagues qui sautent plus haut que les rochers, et des petits manchots qui passent juste devant moi. Jour 1 de la dernière partie de mon road trip en Australie, Melbourne – Sydney, partie 2 sur 2.

Au programme de cette partie :
0:00 Les vagues et les manchots
0:06 Direction The Nobbies
0:17 Des oiseaux gris un peu bizarres
0:31 Les vagues
0:38 Le vent ou la Lune ?
0:51 La parade des manchots
1:04 Manchot ou pingouin ?
1:17 186 km et la suite

Après les koalas de la partie 1, direction The Nobbies, à la pointe de Phillip Island. Des bonnes vagues, des petites îles, des cailloux : c'est quand même beau à voir. Et là, des oiseaux gris un peu bizarres. J'avais aucune idée de ce que c'était. Ce sont des oies de Cape Barren. Dans les années 50, elles avaient presque disparu, et encore aujourd'hui c'est une des oies les plus rares au monde. Sur Phillip Island, le dernier comptage, en novembre 2025, en a recensé 2 939.

Mais le plus beau, c'est les vagues. Les voir s'écraser contre les rochers et sauter très haut, c'est incroyable, c'est trop beau.

Petite question : c'est quoi qui fait les vagues, le vent ou la Lune ? C'est le vent : il pousse la surface de l'océan et crée les vagues. La Lune, elle, s'occupe des marées, avec l'aide du Soleil, par la gravité. Mais c'est quand même une dinguerie que ce soit la Lune qui fasse bouger l'océan entier.

Et qu'est-ce que serait Phillip Island sans la parade des manchots ? Chaque soir, au coucher du soleil, les petits manchots sortent de l'eau et traversent la plage pour rejoindre leurs terriers. Environ 40 000 manchots vivent sur l'île, c'est la plus grande colonie de petits manchots au monde. Une partie des images de la vidéo vient du parc : ils donnent un QR code pour les télécharger, et elles sont prévues pour être partagées sur les réseaux.

Incroyable de les voir passer juste devant nous. Et quand ils marchent dans les cailloux, ils se vautrent par terre : ils n'ont pas de mains pour se retenir, donc c'est rigolo à voir.

Et c'est important à savoir : ce ne sont pas des pingouins, ce sont des manchots. Le manchot vit dans l'hémisphère Sud et ne vole pas. Le pingouin, lui, vit dans l'hémisphère Nord, et il vole. En anglais, on dit « penguin » pour le manchot, d'où la confusion en français.

Fin du jour 1 : 186 kilomètres au compteur.

Demain : un rocher géant, un phare au bout du monde, et je sors le drone. Abonne-toi pour ne pas rater la suite.

Mes conseils si tu vas sur Phillip Island :
• Va aux Nobbies en fin d'après-midi, puis enchaîne avec la parade des manchots.
• Prends une veste chaude : au bord de l'eau le soir, le vent est frais, même en été.
• Réserve la parade à l'avance, c'est l'attraction phare de l'île.
• Regarde bien les buissons en repartant : les manchots traversent jusqu'à leurs terriers.
• Compte une journée complète pour l'île : koalas, Cowes, les Nobbies et la parade.

Ce road trip, je le raconte jour après jour : départ de Perth, traversée jusqu'à Adélaïde, Adélaïde – Melbourne par la côte, et maintenant Melbourne – Sydney avant les fêtes.

Si la vidéo t'a plu : like, abonne-toi, partage-la à quelqu'un qui croyait que c'était la Lune qui faisait les vagues, et enregistre-la pour ton prochain road trip.

Et toi, tu savais que c'était le vent ? Dis-le en commentaire.

""" + OSM + """

#phillipisland #roadtripaustralie #voyage #victoria #manchots #manchotpygmee #nature #backpacker #voyageaustralie #pvt""",
bulle_title="""Des petits manchots passent juste devant moi, et c'est pas des pingouins ! Phillip Island, jour 1 🐧""",
bulle_desc="""Des vagues qui sautent plus haut que les rochers, et des petits manchots qui passent juste devant moi 🐧 Jour 1 de Melbourne – Sydney, partie 2 sur 2.

Après les koalas, direction The Nobbies, à la pointe de Phillip Island. Des bonnes vagues, des petites îles, des cailloux, c'est quand même beau à voir. Et là, des oiseaux gris un peu bizarres : des oies de Cape Barren. Dans les années 50, elles avaient presque disparu, et c'est encore une des oies les plus rares au monde. Sur l'île, 2 939 ont été comptées en novembre 2025.

Mais le plus beau, c'est les vagues : les voir s'écraser contre les rochers et sauter très haut, c'est trop beau.

À ton avis, c'est quoi qui fait les vagues, le vent ou la Lune ? C'est le vent ! La Lune, elle, s'occupe des marées. Mais c'est quand même une dinguerie que ce soit la Lune qui fasse bouger l'océan.

Et qu'est-ce que serait Phillip Island sans la parade des manchots ? Chaque soir, au coucher du soleil, ils sortent de l'eau pour rejoindre leurs terriers. Environ 40 000 manchots vivent sur l'île, la plus grande colonie de petits manchots au monde. Une partie des images vient du parc, qui donne un QR code pour les télécharger.

Quand ils marchent dans les cailloux, ils se vautrent par terre : pas de mains pour se retenir, c'est rigolo. Et attention : c'est pas des pingouins, c'est des manchots ! Le manchot vit au sud et ne vole pas ; le pingouin vit au nord, et il vole.

Mes conseils :
• Les Nobbies en fin d'après-midi, puis la parade juste après.
• Une veste chaude pour le soir.
• Réserve la parade à l'avance, c'est l'attraction phare.

Fin du jour 1 : 186 km. Demain : un rocher géant, un phare au bout du monde, et le drone sort. Abonne-toi pour la suite !

Tu savais que c'était le vent qui faisait les vagues ?

""" + OSM + """

#manchot #australie #phillipisland #roadtrip #voyage #melbourne #victoria #nature #backpacker #voyageaustralie""",
)

# Compléments (contenu utile, sans répétition) insérés avant la mention de carte de chaque champ long.
ROAD = "Le road trip jusqu'ici : de Perth à Adélaïde à travers tout le sud de l'Australie, puis d'Adélaïde à Melbourne par la côte, et maintenant Melbourne – Sydney, la dernière étape avant les fêtes. Toutes les parties sont dans mes playlists, jour par jour."
X = {
'P1': {
'tiktok': """Ce que j'ai appris sur place :
• Le koala n'est pas un ours : c'est un marsupial, comme le kangourou. Le petit grandit dans la poche de sa mère.
• Les feuilles d'eucalyptus sont toxiques pour la plupart des animaux, lui les digère. C'est aussi pour ça qu'il a besoin de tant de repos.
• La réserve est gérée par Phillip Island Nature Parks, qui s'occupe aussi des manchots que tu verras dans la partie 2.
• À l'état sauvage, les koalas ne vivent qu'en Australie, dans l'est et le sud-est du pays.

Pour y aller : Phillip Island est reliée au continent par un pont, entre San Remo et Newhaven, donc tu y vas en voiture directement depuis Melbourne.

""" + ROAD,
'yt_desc': """Ce que j'ai appris sur les koalas :
• Le koala n'est pas un ours : c'est un marsupial, comme le kangourou. Le petit grandit dans la poche de sa mère avant de s'accrocher sur son dos.
• Les feuilles d'eucalyptus sont toxiques pour la plupart des animaux. Le koala, lui, les digère, mais ça lui demande beaucoup d'énergie, d'où ses longues siestes.
• La réserve est gérée par Phillip Island Nature Parks, le même organisme qui s'occupe de la parade des manchots.

Pour y aller : Phillip Island est reliée au continent par un pont entre San Remo et Newhaven. Pas besoin de bateau, tu y entres directement en voiture depuis Melbourne, et tout se fait dans la journée.

Sur la même île, au large des Nobbies, Seal Rocks abrite la plus grande colonie d'otaries à fourrure d'Australie : prévois des jumelles si tu y passes.

En arrivant dans la réserve, c'était incroyable. Avec les passerelles qui passent à travers les arbres, on peut les approcher de près et les voir trop bien. Donc ça, c'était trop bien.

""" + ROAD,
'bulle_desc': """En arrivant dans la réserve, c'était incroyable : avec les passerelles, on les approche de près et on les voit trop bien. Les koalas vivent à l'état sauvage seulement en Australie, dans l'est et le sud-est du pays.

Ce que j'ai appris : le koala n'est pas un ours mais un marsupial, comme le kangourou, et il digère les feuilles d'eucalyptus, toxiques pour la plupart des animaux. Pour y aller, Phillip Island est reliée au continent par un pont, entre San Remo et Newhaven.

""" + ROAD,
'meta': "",
},
'P2': {
'tiktok': """Ce que j'ai appris sur place :
• Le petit manchot, c'est la plus petite espèce de manchot au monde. Les Australiens l'appellent aussi « fairy penguin ».
• Il passe ses journées en mer à pêcher, et ne revient sur la plage qu'à la tombée de la nuit.
• Ses ailes sont devenues des nageoires : sous l'eau, il « vole ». Sur terre, il ne peut que marcher, d'où les chutes dans les cailloux.
• L'oie de Cape Barren tient son nom d'une île du détroit de Bass, et elle broute l'herbe, comme une petite vache à plumes.
• Au large des Nobbies, Seal Rocks abrite la plus grande colonie d'otaries à fourrure d'Australie : prévois des jumelles.

Conseil : reste jusqu'au bout de la parade, les manchots continuent d'arriver par petits groupes bien après les premiers, et c'est les voir courir qui est trop bien.

""" + ROAD,
'yt_desc': """Ce que j'ai appris sur place :
• Le petit manchot est la plus petite espèce de manchot au monde. En Australie, on l'appelle aussi « fairy penguin ».
• Il passe ses journées en mer à pêcher et ne revient sur la plage qu'à la tombée de la nuit, en petits groupes, pour être moins exposé.
• L'oie de Cape Barren doit son nom à une île du détroit de Bass, et elle se nourrit surtout d'herbe.
• Au large des Nobbies, Seal Rocks abrite la plus grande colonie d'otaries à fourrure d'Australie : prends des jumelles.
• Phillip Island est reliée au continent par un pont, entre San Remo et Newhaven : tout se fait en voiture depuis Melbourne.

Les petits manchots, c'est les voir courir qui est trop bien : ils trottinent en file, s'arrêtent, repartent, et quand le terrain devient caillouteux, ils se vautrent. Incroyable de les voir passer juste devant nous.

""" + ROAD,
'bulle_desc': """Les voir courir sur la plage puis sur le chemin, en file, c'est trop bien. Il faut juste être patient : ils arrivent par petits groupes, à la tombée de la nuit. Et ses ailes sont devenues des nageoires : sous l'eau il « vole », sur terre il ne peut que marcher.

Ce que j'ai appris : le petit manchot est la plus petite espèce de manchot au monde, il passe ses journées en mer et ne revient qu'à la nuit tombée. Et au large des Nobbies, Seal Rocks abrite la plus grande colonie d'otaries à fourrure d'Australie.

""" + ROAD,
'meta': "",
}}
for _k, _d in (('P1', P1), ('P2', P2)):
    for _f, _add in X[_k].items():
        if _add:
            _i = _d[_f].rindex('\n\n' + OSM)
            _d[_f] = _d[_f][:_i] + '\n\n' + _add + _d[_f][_i:]


if __name__ == '__main__':
    out = os.path.join(ROOT, 'travail', 'ms_j1', 'out')
    for k, d in (('P1', P1), ('P2', P2)):
        rep = {f: pubpage.n_chars(d[f]) for f, *_ in pubpage.ORDER}; print(k, rep)
        if 'check' in sys.argv: continue
        open(f'{out}/MS_J1_{k}_publication.html', 'w').write(pubpage.page(
            f'Publication · Melbourne – Sydney J1 P{k[1]}', 'Jour 1, partie ' + k[1], d, cover=f'{out}/MS_J1_{k}_miniature_bulle.jpg'))
