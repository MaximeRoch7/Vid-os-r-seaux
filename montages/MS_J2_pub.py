# Pages de publication, Melbourne-Sydney jour 2 (une page par partie). Faits vérifiés : Parks Victoria (Bunurong
# Marine National Park, Eagles Nest ; « When dinosaurs roamed » : premier os de dinosaure d'Australie, la griffe de
# Cape Paterson, trouvé en 1903 à Eagles Nest), panneaux AMSA et Parks Victoria photographiés à Cape Liptrap
# (phare allumé en 1913 ; goélette Bertha, 1870, un seul survivant). Ses mots : carnet/ma_voix.md (21 déc. 2026).
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'kit', 'code'))
import pubpage
from osm import ATTRIBUTION as OSM

ROAD = ("Le road trip jusqu'ici : de Perth à Adélaïde à travers tout le sud de l'Australie, puis d'Adélaïde à "
        "Melbourne par la côte, et maintenant Melbourne – Sydney, la dernière étape avant les fêtes. Jour 1 : Phillip "
        "Island, les koalas et les manchots. Toutes les parties sont dans mes playlists, jour par jour.")

P1 = dict(
tiktok="""Cette colonne de roche… c'est la mer qui l'a creusée 🌊 Jour 2 de Melbourne – Sydney : on longe la côte du Victoria vers le sud.

Première étape : Eagles Nest, près d'Inverloch, dans le Bunurong Marine National Park. Et franchement, en arrivant, c'est grandiose, quoi. Des falaises, des plateaux de roche à perte de vue, et des vagues partout. Et au milieu, l'aiguille : une colonne de roche plantée au bord de l'eau. C'est quand même fou de se dire que la mer creuse comme ça dans la roche, pour faire des colonnes comme ça.

Le truc fou, c'est ce qu'on a trouvé ici : en 1903, à Eagles Nest, on a découvert le premier os de dinosaure d'Australie, une griffe. Toute cette côte est un ancien terrain de dinosaures, et des fossiles y sont encore étudiés aujourd'hui. Alors, t'aurais cherché des fossiles, toi ? Dis-le en commentaire.

Ensuite, direction Cape Liptrap, un peu plus loin sur la côte. Là, il y avait beaucoup de vent. Très, très venteux. Regarde la mer dans la vidéo : elle est déchaînée, les vagues se fracassent sur les rochers tout en bas.

Et au bout du cap, le phare. Il éclaire la côte depuis 1913. Il est quand même plutôt beau, malgré qu'il soit ancien. De la plateforme, tu as une vue sur toute la côte, les récifs et une grande plage au loin.

L'histoire qui fait froid dans le dos : en 1870, la goélette Bertha a chaviré ici, devant ce cap. Un seul homme a atteint la rive vivant. Quand tu vois la mer ce jour-là, tu comprends pourquoi on a fini par construire un phare.

Mes conseils si tu fais ce bout de côte :
• Eagles Nest se visite à pied depuis le parking, le long des plateaux de roche. Regarde les horaires de marée avant d'y aller : à marée basse, tu peux t'approcher beaucoup plus des rochers.
• Prends une veste coupe-vent pour Cape Liptrap, même s'il fait beau à Inverloch. Le cap est exposé de tous les côtés.
• La route vers le phare se termine en piste : roule doucement, et garde un œil sur les animaux.
• Enchaîne Eagles Nest, Cape Liptrap et Wilsons Promontory dans la même journée : tout est sur la même route, et c'est le plus bel enchaînement de la côte.

Tout ça, c'est sur la route de Wilsons Prom. Et dans la partie 2, Wilsons Prom vu du ciel, avec le drone. Une vue de malade mental, je te préviens.

Lâche un like si ça te met une claque à toi aussi, abonne-toi pour suivre la route jusqu'à Sydney, envoie la vidéo à ton pote qui a le mal de mer, et sauvegarde-la pour ton road trip.

Et toi, tu serais monté jusqu'au phare avec ce vent ? Réponds en commentaire 👇

""" + ROAD + """

""" + OSM + """

#australie #roadtrip #eaglesnest #victoria #voyage""",
meta="""Cette colonne de roche… c'est la mer qui l'a creusée 🌊 Jour 2 de Melbourne – Sydney : Eagles Nest, près d'Inverloch, où on a trouvé en 1903 le premier os de dinosaure d'Australie. Puis Cape Liptrap, très très venteux, et son phare de 1913. Partie 2 : Wilsons Prom vu du ciel.
""" + OSM + """
#eaglesnest #australie #victoria #roadtrip #voyage""",
snap="""Cette colonne de roche, c'est la mer qui l'a creusée 🌊 Eagles Nest et Cape Liptrap, jour 2 de Melbourne – Sydney. #australie #roadtrip #victoria""",
yt_title="""Cette colonne de roche, c'est la mer qui l'a creusée 🌊 Melbourne – Sydney, jour 2 #australie""",
yt_desc="""Cette colonne de roche… c'est la mer qui l'a creusée. Jour 2 de la dernière partie de mon road trip en Australie : Melbourne – Sydney, avant les fêtes. Partie 1 sur 2.

Au programme de cette partie :
0:00 La colonne creusée par la mer
0:07 Eagles Nest, près d'Inverloch
0:19 L'aiguille
0:30 Le premier os de dinosaure d'Australie
0:41 Cape Liptrap et son vent
0:56 Le phare de 1913
1:06 Le naufrage du Bertha
1:18 Ce qui t'attend dans la partie 2

Eagles Nest, c'est sur la côte sud du Victoria, près d'Inverloch, dans le Bunurong Marine National Park. Et franchement, en arrivant, c'est grandiose, quoi. Des falaises, des plateaux de roche à perte de vue, et des vagues partout. Au milieu, l'aiguille : une colonne de roche plantée au bord de l'eau, que la mer a sculptée au fil du temps. C'est quand même fou de se dire que la mer creuse comme ça dans la roche, pour faire des colonnes comme ça.

Le truc fou, c'est l'histoire de cet endroit : en 1903, à Eagles Nest, on a trouvé le premier os de dinosaure d'Australie, une griffe. Toute cette côte est un ancien terrain de dinosaures, et des fossiles y sont encore étudiés aujourd'hui. Moi, je n'en ai pas trouvé, mais je n'ai pas vraiment cherché non plus. Et toi, t'aurais cherché des fossiles ? Dis-le en commentaire.

Ensuite, direction Cape Liptrap, un peu plus loin sur la côte. Là, il y avait beaucoup de vent. Très, très venteux. La mer était déchaînée, les vagues se fracassaient sur les rochers tout en bas des falaises, et j'avais du mal à tenir le téléphone droit.

Au bout du cap, il y a le phare. Il éclaire la côte depuis 1913. Il est quand même plutôt beau, malgré qu'il soit ancien. De la plateforme, tu vois toute la côte, les récifs et une grande plage au loin.

Et le cap a son histoire sombre : en 1870, la goélette Bertha a chaviré ici. Un seul homme a atteint la rive vivant. Quand tu vois l'état de la mer ce jour-là, tu comprends mieux pourquoi un phare a fini par être construit sur ce cap.

Mes conseils si tu fais ce bout de côte :
• Eagles Nest se fait à pied depuis le parking, le long des plateaux de roche. Regarde les horaires de marée : à marée basse, tu peux t'approcher beaucoup plus des rochers.
• Reste loin du bord quand la mer est forte : les vagues montent vite sur les plateaux.
• Prends une veste coupe-vent pour Cape Liptrap, même s'il fait beau à Inverloch : le cap est exposé de tous les côtés.
• La route vers le phare finit en piste : roule doucement, et garde un œil sur les animaux qui traversent.
• Enchaîne Eagles Nest, Cape Liptrap et Wilsons Promontory dans la même journée : tout est sur la même route vers le sud.

Tout ça, c'est sur la route de Wilsons Prom, et c'est la partie 2 : Wilsons Prom vu du ciel, avec le drone. Une vue de malade mental.

Ce road trip, je le raconte jour après jour : départ de Perth, traversée jusqu'à Adélaïde, puis Adélaïde – Melbourne par la côte, et maintenant Melbourne – Sydney pour finir avant les fêtes. Une vidéo par jour, découpée en parties.

Si la vidéo t'a plu : lâche un like, abonne-toi pour suivre la route jusqu'à Sydney, envoie la vidéo à ton pote qui a le mal de mer, et sauvegarde-la pour ton road trip.

Question pour toi : tu serais monté jusqu'au phare avec ce vent, ou tu serais resté dans la voiture ? Réponds en commentaire.

""" + OSM + """

#eaglesnest #capeliptrap #roadtripaustralie #voyage #victoria #inverloch #pvt #backpacker #voyageaustralie #nature""",
bulle_title="""Cette colonne de roche, c'est la mer qui l'a creusée ! Eagles Nest et Cape Liptrap, jour 2 🌊""",
bulle_desc="""Cette colonne de roche… c'est la mer qui l'a creusée 🌊 Jour 2 de la dernière partie de mon road trip en Australie : Melbourne – Sydney, avant les fêtes. Partie 1 sur 2.

Première étape : Eagles Nest, près d'Inverloch, dans le Bunurong Marine National Park. Franchement, en arrivant, c'est grandiose, quoi. Des falaises, des plateaux de roche, des vagues partout, et au milieu l'aiguille, une colonne de roche au bord de l'eau. C'est quand même fou de se dire que la mer creuse comme ça dans la roche, pour faire des colonnes comme ça.

Le truc fou : en 1903, ici, on a trouvé le premier os de dinosaure d'Australie, une griffe. Toute cette côte est un ancien terrain de dinosaures. T'aurais cherché des fossiles, toi ?

Ensuite, Cape Liptrap. Il y avait beaucoup de vent, très, très venteux, et la mer était déchaînée. Au bout du cap, le phare éclaire la côte depuis 1913. Il est quand même plutôt beau, malgré qu'il soit ancien.

Et l'histoire du cap : en 1870, la goélette Bertha a chaviré ici. Un seul homme a atteint la rive vivant.

Mes conseils si tu y vas :
• Eagles Nest à marée basse, pour t'approcher des rochers.
• Une veste coupe-vent pour Cape Liptrap, même s'il fait beau à Inverloch.
• Roule doucement sur la piste du phare, des animaux traversent.
• Enchaîne avec Wilsons Promontory dans la même journée : c'est sur la même route.

Dans la partie 2 : Wilsons Prom vu du ciel, avec le drone. Une vue de malade mental.

Abonne-toi pour suivre la route jusqu'à Sydney, et dis-moi : tu serais monté jusqu'au phare avec ce vent ?

""" + ROAD + """

""" + OSM + """

#eaglesnest #australie #capeliptrap #roadtrip #voyage #victoria #inverloch #nature #backpacker #voyageaustralie""",
)

DAY = ("La journée en entier : départ de Phillip Island le matin, Eagles Nest près d'Inverloch, puis Cape Liptrap et son "
       "phare, et enfin Wilsons Promontory pour finir. La route s'est passée sans encombre, il n'y a pas grand-chose à "
       "dire entre les arrêts, mais chaque arrêt vaut le coup.")
X = {'P1': {
'tiktok': """Ce qui m'a marqué : à Eagles Nest, c'est l'échelle. Sur les photos, l'aiguille paraît petite ; sur place, avec les vagues qui tapent à ses pieds, tu te sens minuscule. À Cape Liptrap, c'est le vent : il te pousse, il siffle dans les oreilles, et tu comprends tout de suite pourquoi cette côte a fait des naufrages. Et le phare blanc, posé au milieu de tout ça, a vraiment de l'allure, surtout avec la mer en furie derrière.

""" + DAY,
'meta': "Conseil : Eagles Nest à marée basse, et une veste coupe-vent pour le cap.",
'yt_desc': """Ce qui m'a marqué : à Eagles Nest, c'est l'échelle. Sur les photos, l'aiguille paraît petite ; sur place, avec les vagues qui tapent à ses pieds, tu te sens minuscule face à la roche. Et tout autour, les plateaux de roche sont pleins de creux, de rigoles et de flaques laissées par la mer, c'est un vrai terrain de jeu à marée basse.

À Cape Liptrap, c'est le vent qui m'a marqué : il te pousse, il siffle dans les oreilles, et il ne s'arrête jamais. Le cap avance dans la mer, rien ne l'abrite, et tu comprends tout de suite pourquoi les marins redoutaient cette côte. Le phare blanc, posé au milieu de tout ça, a vraiment de l'allure.

""" + DAY + """

Pourquoi ce coin vaut le détour : la plupart des gens filent directement de Melbourne vers Wilsons Promontory. Prendre la route de la côte par Inverloch et Cape Liptrap rallonge un peu, mais tu gagnes deux arrêts que presque personne ne fait, et tu arrives à Wilsons Prom déjà dans l'ambiance sauvage du sud.

""",
'bulle_desc': """Ce qui m'a marqué : à Eagles Nest, l'échelle. Sur place, avec les vagues qui tapent au pied de l'aiguille, tu te sens minuscule. À Cape Liptrap, le vent : il te pousse, il siffle, et il ne s'arrête jamais. Tu comprends vite pourquoi cette côte a fait des naufrages. Le phare blanc, posé au milieu de ce vent, a vraiment de l'allure. Et sur les plateaux d'Eagles Nest, la mer laisse des creux et des flaques partout à marée basse.

""" + DAY,
}}
for _k, _d in (('P1', P1),):
    for _f, _add in X[_k].items():
        if _f == 'meta':
            _i = _d[_f].index('\n' + OSM); _d[_f] = _d[_f][:_i] + ' ' + _add + _d[_f][_i:]
        elif _f == 'yt_desc':
            _i = _d[_f].index('Tout ça, c\'est sur la route'); _d[_f] = _d[_f][:_i] + _add + _d[_f][_i:]
        else:
            _i = _d[_f].rindex('\n\n' + ROAD); _d[_f] = _d[_f][:_i] + '\n\n' + _add + _d[_f][_i:]
PARTS = {'P1': P1}

if __name__ == '__main__':
    out = os.path.join(ROOT, 'travail', 'ms_j2', 'out')
    for k, d in PARTS.items():
        if len(sys.argv) > 1 and sys.argv[1] in PARTS and sys.argv[1] != k: continue
        rep = {f: (pubpage.n_chars(d[f]), lim) for f, _, _, lim in pubpage.ORDER}; print(k, rep)
        print('CHECK', pubpage.check(d))
        if 'check' in sys.argv: continue
        open(f'{out}/MS_J2_{k}_publication.html', 'w').write(pubpage.page(
            f'Publication · Melbourne – Sydney J2 P{k[1]}', 'Jour 2, partie ' + k[1], d, cover=f'{out}/MS_J2_{k}_miniature_bulle.jpg'))
