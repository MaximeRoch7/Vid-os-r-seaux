# Pages de publication, Melbourne-Sydney jour 2 (une page par partie).
# Ressentis : uniquement ses mots (carnet/ma_voix.md, 21 déc. 2026), aucun inventé.
# Faits : Parks Victoria (Eagles Nest, premier os de dinosaure d'Australie en 1903 ; Wilsons Prom à environ 3 h de
# Melbourne, Tidal River à 30 min de l'entrée, éviter de rouler entre le crépuscule et l'aube ; sable de quartz ;
# plan de gestion 2002 : plus vieux parc national du Victoria, 1898), panneaux photographiés à Cape Liptrap (1913 ;
# naufrages ; Bertha), australia.com (Mount Oberon), Visit Gippsland (Flat Rocks), guides (8 km de piste vers le phare).
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'kit', 'code'))
import pubpage
from osm import ATTRIBUTION as OSM

ROAD = ("Le road trip jusqu'ici : de Perth à Adélaïde à travers tout le sud de l'Australie, puis d'Adélaïde à "
        "Melbourne par la côte, et maintenant Melbourne – Sydney, la dernière étape avant les fêtes. Jour 1 : Phillip "
        "Island, les koalas et les manchots. Toutes les parties sont dans mes playlists, jour par jour.")
DAY = ("La journée en entier : Eagles Nest près d'Inverloch, puis Cape Liptrap et son phare, et enfin Wilsons "
       "Promontory. La route s'est passée sans encombre, il n'y a pas grand-chose à dire entre les arrêts.")

J3 = ("Et le jour 3, la route continue vers l'est : Agnes Falls et sa cascade, Port Welshpool et sa longue jetée, Lake "
      "Guyatt, puis la ville de Sale avec un pont vraiment spécial.")
J1 = ("Si tu as raté le jour 1 : c'était Phillip Island, avec des koalas en liberté juste au-dessus de ma tête, les vagues "
      "des Nobbies, et la parade des petits manchots qui passent juste devant toi.")
OU1 = ("Où ça se trouve : Eagles Nest et Cape Liptrap sont dans l'État du Victoria, sur la côte au sud-est de Melbourne. "
       "Eagles Nest est entre Cape Paterson et Inverloch, et Cape Liptrap est plus au sud, juste avant Wilsons Promontory. "
       "La carte de la vidéo te montre le trajet du jour, étape par étape.")

# --- partie 1
NID = ("Première étape : Eagles Nest, près d'Inverloch, dans le Bunurong Marine National Park. Et franchement, en arrivant, "
       "c'est grandiose, quoi. Des falaises, des plateaux de roche, et des vagues partout. Et là, l'aiguille : une colonne "
       "de roche au bord de l'eau. C'est quand même fou de se dire que la mer creuse comme ça dans la roche, pour faire "
       "des colonnes comme ça.")
DINO = ("Le truc fou : ici, en 1903, on a trouvé le premier os de dinosaure d'Australie. C'est une griffe, qu'on appelle la "
        "griffe de Cape Paterson. Et à deux kilomètres de là, à Flat Rocks, des chercheurs fouillent depuis les années 90 "
        "l'un des gisements de fossiles les plus riches du Victoria.")
CAP = ("Ensuite, direction Cape Liptrap. Là, il y avait beaucoup de vent. Très, très venteux. Regarde la mer : elle est "
       "déchaînée. Et le phare, il éclaire la côte depuis 1913. Il est quand même plutôt beau, malgré qu'il soit ancien.")
BERTHA = ("L'histoire du cap, je l'ai lue sur le panneau au pied du phare. En 1870, la goélette Bertha est prise dans un gros "
          "coup de vent au large de Cape Liptrap. Le capitaine et un marin sont sur le pont quand elle heurte un récif et "
          "chavire. Sept personnes restent piégées en dessous. Un seul homme a atteint la rive vivant.")
EPAVES = ("Et ce n'est pas le seul naufrage. Le panneau en cite d'autres sur cette côte : le Duke of Wellington et le Cremona "
          "en 1853, le Magnat en 1900, l'Ada Burgess en 1934.")
TIPS1 = """Mes conseils si tu fais ce bout de côte :
• À Eagles Nest et à Flat Rocks, regarde les horaires de marée avant de partir : les plateaux de roche se découvrent à marée basse.
• Prends un coupe-vent pour Cape Liptrap.
• Pour le phare, compte environ 8 kilomètres de piste à la fin : roule doucement.
• Du parking au phare, la marche est courte et facile.
• Les chiens ne sont pas autorisés au phare."""
P1 = dict(
tiktok=f"""Cette colonne de roche… c'est la mer qui l'a creusée 🌊 Jour 2 de Melbourne – Sydney : on longe la côte.

{NID}

{DINO} T'aurais cherché des fossiles, toi ? Dis-le en commentaire.

{CAP}

{BERTHA}

{EPAVES}

{TIPS1}

{DAY}

Tout ça, c'est sur la route de Wilsons Prom. Et dans la partie 2, Wilsons Prom vu du ciel : le bout sud de l'Australie continentale, une plage dont le sable couine quand tu marches dessus, et le plus vieux parc national du Victoria. Une vue de malade mental.

Lâche un like si ça te met une claque à toi aussi, abonne-toi pour suivre la route jusqu'à Sydney, envoie la vidéo à ton pote qui a le mal de mer, et sauvegarde-la pour ton road trip.

{ROAD}

Ce que tu vois dans la vidéo, dans l'ordre : la côte depuis la passerelle, les falaises d'Eagles Nest, l'aiguille de près, la carte des Bunurong Marine Parks, puis la mer à Cape Liptrap, le phare, et un premier plan de drone de Wilsons Prom pour te donner envie de voir la suite.

{OU1}

Et toi, tu préfères l'aiguille d'Eagles Nest ou le phare de Cape Liptrap ? Réponds en commentaire 👇

{OSM}

#australie #roadtrip #eaglesnest #victoria #voyage""",
meta=f"""Cette colonne de roche… c'est la mer qui l'a creusée 🌊 Jour 2 de Melbourne – Sydney : Eagles Nest, près d'Inverloch, où on a trouvé en 1903 le premier os de dinosaure d'Australie. Puis Cape Liptrap, très très venteux, et son phare qui éclaire la côte depuis 1913. Partie 2 : Wilsons Prom vu du ciel. T'aurais cherché des fossiles, toi ? Dis-le en com !
{OSM}
#eaglesnest #australie #victoria #roadtrip #voyage""",
snap="""Cette colonne de roche, c'est la mer qui l'a creusée 🌊 Eagles Nest et Cape Liptrap, jour 2 de Melbourne – Sydney. #australie #roadtrip #victoria""",
yt_title="""Cette colonne de roche, c'est la mer qui l'a creusée 🌊 Melbourne – Sydney, jour 2 #australie""",
yt_desc=f"""Cette colonne de roche… c'est la mer qui l'a creusée. Jour 2 de la dernière partie de mon road trip en Australie : Melbourne – Sydney, avant les fêtes. Partie 1 sur 2.

Au programme de cette partie :
0:00 La colonne creusée par la mer
0:07 Eagles Nest, près d'Inverloch
0:19 L'aiguille
0:30 Le premier os de dinosaure d'Australie
0:41 Cape Liptrap et son vent
0:56 Le phare de 1913
1:06 Le naufrage du Bertha
1:18 Ce qui t'attend dans la partie 2

{NID}

{DINO} T'aurais cherché des fossiles, toi ? Dis-le en commentaire.

{CAP}

{BERTHA}

{EPAVES}

{TIPS1}

{DAY}

Tout ça, c'est sur la route de Wilsons Prom, et c'est la partie 2 : Wilsons Prom vu du ciel, avec le drone. Le bout sud de l'Australie continentale, une plage dont le sable couine quand tu marches dessus, plein d'animaux qui traversent la route, et le plus vieux parc national du Victoria, protégé depuis 1898. Une vue de malade mental.

Ce que tu vois dans la vidéo, dans l'ordre : la côte depuis la passerelle, les falaises d'Eagles Nest, l'aiguille de près, la carte des Bunurong Marine Parks, puis la mer à Cape Liptrap, le phare, et un premier plan de drone de Wilsons Prom pour te donner envie de voir la suite.

{OU1}

{J3}

{ROAD}

Ce road trip, je le raconte jour après jour. Chaque journée est découpée en parties, avec les lieux, les cartes et ce que j'en ai pensé, pour que tu puisses refaire la même route.

Si la vidéo t'a plu : lâche un like, abonne-toi pour suivre la route jusqu'à Sydney, envoie la vidéo à ton pote qui a le mal de mer, et sauvegarde-la pour ton road trip.

Question pour toi : tu préfères l'aiguille d'Eagles Nest ou le phare de Cape Liptrap ? Réponds en commentaire.

{OSM}

#eaglesnest #capeliptrap #roadtripaustralie #voyage #victoria #inverloch #pvt #backpacker #voyageaustralie #nature""",
bulle_title="""Cette colonne de roche, c'est la mer qui l'a creusée ! Eagles Nest et Cape Liptrap, jour 2 🌊""",
bulle_desc=f"""Cette colonne de roche… c'est la mer qui l'a creusée 🌊 Jour 2 de Melbourne – Sydney, partie 1 sur 2.

{NID}

{DINO} T'aurais cherché des fossiles, toi ?

{CAP}

{BERTHA}

{EPAVES}

{TIPS1}

{DAY}

Dans la partie 2 : Wilsons Prom vu du ciel, avec le drone. Une vue de malade mental.

Abonne-toi pour suivre la route jusqu'à Sydney, et dis-moi : tu préfères l'aiguille ou le phare ?

{ROAD}

{OSM}

#eaglesnest #australie #capeliptrap #roadtrip #voyage #victoria #inverloch #nature #backpacker #voyageaustralie""",
)

# --- partie 2
PROM = ("Dernière étape du jour 2 : Wilsons Promontory, le bout sud de l'Australie continentale. Et franchement, c'est "
        "époustouflant, c'est un truc de dingue. C'est ultra sauvage : il n'y a pas beaucoup de villes à cet endroit-là. "
        "Faire voler le drone ici, c'était extraordinaire. Vraiment, une vue de malade mental.")
SABLE = ("En bas, Tidal River, le camping du parc. Et là, Squeaky Beach : son sable blanc couine quand tu marches dessus. "
         "C'est du quartz, et ce sont ses grains arrondis qui font ce bruit. Son nom vient de là : « squeaky », en anglais, "
         "ça veut dire « qui couine ». Tu savais que du sable pouvait chanter ? Dis-le en commentaire.")
PARC = "C'est aussi le plus vieux parc national du Victoria : protégé depuis 1898, ça fait plus de 125 ans."
ANIM = ("Et sur la route, plein d'animaux traversent. Pas le temps de les filmer, ils vont trop vite. Des plages, des "
        "vagues… et personne. Vraiment, Wilsons Prom, c'est à faire. C'est incroyable. Si j'avais un truc à dire à un pote "
        "à faire dans cette région, c'est Wilsons Prom.")
TIPS2 = """Mes conseils si tu y vas :
• Compte environ trois heures de route depuis Melbourne, puis encore 30 minutes entre l'entrée du parc et Tidal River.
• Évite de rouler entre le coucher et le lever du soleil : c'est le conseil du parc, à cause des animaux.
• Squeaky Beach est à environ 300 mètres à pied de son parking, ou à 2 kilomètres du camping de Tidal River.
• Pour la vue d'en haut sans drone, monte au Mount Oberon : environ 7 kilomètres aller-retour et deux heures de marche depuis le parking de Telegraph Saddle, avec vue sur la côte, Tidal River et les îles.
• En haute saison, les places de camping de Tidal River sont tirées au sort : regarde avant de partir."""
FIN = ("Fin du jour 2 : 416 bornes au compteur. Demain, une cascade au milieu de la forêt, et une ville avec un pont "
       "vraiment spécial.")
VU2 = ("Ce que tu vois dans la vidéo : la carte du trajet, puis Wilsons Prom au drone, les baies, les plages et les vagues, "
       "le secteur de Tidal River, et à la fin deux images du jour 3, la cascade et le pont.")
P2 = dict(
tiktok=f"""Si tu dois faire un seul arrêt dans le coin… c'est celui-là 🌊 Jour 2 de Melbourne – Sydney, partie 2.

{PROM}

{SABLE}

{PARC}

{ANIM}

{TIPS2}

{DAY} Eagles Nest et Cape Liptrap, c'est dans la partie 1 : une colonne de roche creusée par la mer, le premier os de dinosaure d'Australie, et un phare qui éclaire la côte depuis 1913.

{FIN}

{J3}

{VU2}

Lâche un cœur si toi aussi t'as les yeux qui brillent, abonne-toi pour pas rater la suite du road trip, envoie ça à ton pote qui croit que l'Australie, c'est que du désert, et enregistre la vidéo pour pas oublier Wilsons Prom.

{ROAD}

Où ça se trouve : Wilsons Promontory est une grande pointe de terre au sud-est de Melbourne, dans l'État du Victoria. C'est l'endroit le plus au sud du continent australien : après, il y a la mer, puis la Tasmanie.

Et toi, tu préfères la plage ou la vue d'en haut ? Réponds en commentaire 👇

{OSM}

#australie #roadtrip #wilsonspromontory #victoria #drone""",
meta=f"""Si tu dois faire un seul arrêt dans le coin… c'est celui-là 🌊 Wilsons Promontory, le bout sud de l'Australie continentale, vu du drone. Ultra sauvage, Squeaky Beach et son sable de quartz qui couine, et le plus vieux parc national du Victoria, protégé depuis 1898. Jour 2 de Melbourne – Sydney. Vraiment, c'est à faire, c'est incroyable.
{OSM}
#wilsonspromontory #australie #victoria #roadtrip #drone""",
snap="""Si tu dois faire un seul arrêt dans le coin, c'est celui-là 🌊 Wilsons Prom vu du drone, jour 2 de Melbourne – Sydney. #australie #roadtrip #drone""",
yt_title="""Si tu dois faire un seul arrêt dans le coin, c'est celui-là 🌊 Wilsons Prom #australie #drone""",
yt_desc=f"""Si tu dois faire un seul arrêt dans le coin… c'est celui-là. Wilsons Promontory, vu du drone. Jour 2 de la dernière partie de mon road trip en Australie : Melbourne – Sydney, avant les fêtes. Partie 2 sur 2.

Au programme de cette partie :
0:00 Le seul arrêt à faire
0:07 Le bout sud de l'Australie continentale
0:19 Le drone au-dessus du parc
0:29 Tidal River
0:33 Squeaky Beach, le sable qui couine
0:44 Le plus vieux parc national du Victoria
0:56 Des plages, des vagues, et personne
1:10 Fin du jour 2 et ce qui t'attend demain

{PROM}

{SABLE}

{PARC}

{ANIM}

{TIPS2}

Où ça se trouve : Wilsons Promontory est une grande pointe de terre au sud-est de Melbourne, dans l'État du Victoria. C'est l'endroit le plus au sud du continent australien : après, il y a la mer, puis la Tasmanie.

{DAY} Eagles Nest et Cape Liptrap, c'est dans la partie 1 : une colonne de roche creusée par la mer, le premier os de dinosaure d'Australie trouvé en 1903, un phare qui éclaire la côte depuis 1913, et l'histoire de la goélette Bertha, qui a chaviré en 1870 avec un seul survivant.

{FIN} {J3}

{J1}

{VU2}

{ROAD}

Ce road trip, je le raconte jour après jour. Chaque journée est découpée en parties, avec les lieux, les cartes et ce que j'en ai pensé, pour que tu puisses refaire la même route.

Si la vidéo t'a plu : lâche un cœur, abonne-toi pour pas rater la suite du road trip, envoie-la à ton pote qui croit que l'Australie, c'est que du désert, et enregistre-la pour pas oublier Wilsons Prom.

Question pour toi : tu préfères la plage ou la vue d'en haut ? Réponds en commentaire.

{OSM}

#wilsonspromontory #roadtripaustralie #voyage #victoria #squeakybeach #pvt #backpacker #voyageaustralie #nature""",
bulle_title="""Si tu dois faire un seul arrêt dans le coin, c'est celui-là ! Wilsons Prom vu du drone, jour 2 🌊""",
bulle_desc=f"""Si tu dois faire un seul arrêt dans le coin… c'est celui-là 🌊 Jour 2 de Melbourne – Sydney, partie 2 sur 2.

{PROM}

{SABLE}

{PARC}

{ANIM}

{TIPS2}

{DAY}

{FIN}

{J3}

Abonne-toi pour pas rater la suite du road trip, et dis-moi : tu préfères la plage ou la vue d'en haut ?

{ROAD}

{OSM}

#wilsonspromontory #australie #squeakybeach #roadtrip #voyage #victoria #drone #nature #backpacker #voyageaustralie""",
)
PARTS = {'P1': P1, 'P2': P2}

if __name__ == '__main__':
    out = os.path.join(ROOT, 'travail', 'ms_j2', 'out')
    for k, d in PARTS.items():
        print(k, {f: (pubpage.n_chars(d[f]), lim) for f, _, _, lim in pubpage.ORDER})
        try: print('CHECK', pubpage.check(d))
        except ValueError as e: print(e); continue
        if 'check' in sys.argv: continue
        open(f'{out}/MS_J2_{k}_publication.html', 'w').write(pubpage.page(
            f'Publication · Melbourne – Sydney J2 P{k[1]}', 'Jour 2, partie ' + k[1], d, cover=f'{out}/MS_J2_{k}_miniature_bulle.jpg'))
