# Page de publication, Melbourne-Sydney jour 4 (partie unique).
# Ressentis : uniquement ses mots (carnet/ma_voix.md, 23 déc. 2026, et voix enregistrée le 24), aucun inventé.
# Faits : Victorian Resources Online et Visit Gippsland (silt jetties : 8 km, limon, delta, érosion depuis l'arrivée de l'eau
# salée) ; Victorian Places (passe de Lakes Entrance, 1889) ; panneau photographié de Stony Creek (1916, 247 m, 20 m, bois,
# 1964, 1980, 1988, 97 km) ; visiteastgippsland.com.au (276 m, accès, plateforme, pique-nique) ; Parks Victoria et
# Visit Gippsland (Cape Conran) ; Victorian Heritage Database 14058 (Sailors Grave).
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'kit', 'code'))
import pubpage
from osm import ATTRIBUTION as OSM

HOOK = "De l'eau à droite, de l'eau à gauche… et moi au milieu 🌊"
SILT = ("Première étape : les silt jetties de la Mitchell River. Quand j'ai vu la route se rétrécir, avec de l'eau juste à droite "
        "et à gauche, je me suis dit : il faut que je sorte le drone. C'était ouf de rouler sur un petit lopin de terre comme ça.")
SILT2 = ("C'est la rivière qui a déposé toute cette terre, sur environ 8 kilomètres, en plein milieu du lac King. Du limon, crue "
         "après crue, jusqu'à former deux longues bandes de terre, une de chaque côté de la rivière. Les rochers que tu vois au "
         "bord ont été posés pour les protéger, parce que l'eau les grignote depuis le début des années 1900.")
LAKES = ("Ensuite, Lakes Entrance. C'est juste une belle vue, mais ça vaut l'arrêt. Et ce passage vers la mer, il a été creusé par "
         "l'homme : après des années de chantier, une grosse tempête a percé le reste du sable en juin 1889.")
LAKES2 = ("Et les deux arrêts sont liés : par ce passage, l'eau salée est entrée dans les lacs, elle a tué les plantes qui "
          "tenaient les berges, et c'est depuis ce moment-là que les silt jetties s'abîment.")
PONT = ("Après, j'avais vu un petit pont sur Google. Bah go, j'y vais ! Une route de gravier, et le voilà, le pont perdu dans la "
        "forêt : le Stony Creek Trestle Bridge, construit en 1916 pour le train, tout en bois. 247 mètres de long d'après le "
        "panneau, 276 d'après l'office de tourisme, et 20 mètres de haut. Passer le drone entre les poteaux ? Tranquille.")
PONT2 = ("En juin 1964, un train déraille ici. 11 wagons chargés de bois sortent des rails. Trois tombent du pont tout de suite, "
         "les huit autres pendant le nettoyage. La locomotive, elle, reste sur la voie, et il n'y a aucun blessé. Un feu de brousse "
         "abîme le pont en 1980, et le dernier train passe en 1988.")
CONRAN = ("On repart, direction la côte. Cape Conran, c'est beau, hein ? Mais bon, des rochers, des vagues, c'est la côte, et voilà "
          "quoi. Ça ressemble à tout ce que j'ai vu avant.")
GRAVE = ("Dernier arrêt, juste à côté : Sailors Grave, la tombe des marins. J'ai vu que le panneau, et personne n'est sûr de "
         "l'histoire. Certains parlent de marins du Ridge Park, un voilier naufragé dans le coin. D'autres, d'hommes morts en "
         "essayant de récupérer l'épave.")
TIPS = """Mes conseils si tu fais cette route :
• Silt jetties : l'accès se fait par Rivermouth Road, à Eagle Point. C'est du gravier, ça peut être boueux après la pluie.
• Les chiens ne sont pas acceptés sur les silt jetties.
• Stony Creek : c'est juste à côté de la Princes Highway, entre Lakes Entrance et Nowa Nowa. Il y a un parking au pied du pont, une plateforme pour le voir d'en haut, des tables de pique-nique et des toilettes.
• On ne monte pas sur le pont, il est fermé par une grille. D'en bas, tu le vois en entier.
• Le chemin qui passe à côté, c'est l'East Gippsland Rail Trail : presque 100 kilomètres à pied ou à vélo sur l'ancienne ligne de train.
• Cape Conran : si tu veux marcher, le Nature Trail fait environ 3 kilomètres, entre East Cape et Salmon Rocks."""
SEUL = ("Si t'as un seul arrêt à faire, les silt jetties. Et ça y est, on a passé les mille bornes : 1003 kilomètres au compteur "
        "depuis Melbourne, dont 315 ce jour-là. Pas de galère sur la route.")
J5 = "Demain, on change d'État : passage en Nouvelle-Galles du Sud, avec une falaise orange et blanche au programme."
ROAD = ("Le road trip jusqu'ici : de Perth à Adélaïde à travers tout le sud de l'Australie, puis d'Adélaïde à Melbourne par la "
        "côte, et maintenant Melbourne – Sydney, la dernière étape avant les fêtes. Jour 1 : Phillip Island, les koalas et les "
        "manchots. Jour 2 : Eagles Nest, Cape Liptrap et Wilsons Prom vu du drone. Jour 3 : Agnes Falls et le pont tournant de "
        "Sale. Toutes les parties sont dans mes playlists, jour par jour.")
OU = ("Où ça se trouve : tout est dans l'East Gippsland, à l'est de Melbourne, dans l'État du Victoria. Je suis parti de Sale, et la "
      "route suit les lacs puis la côte vers l'est. La carte de la vidéo te montre le trajet, étape par étape.")
VU = ("Ce que tu vois dans la vidéo, dans l'ordre : les silt jetties au drone, la vue sur la passe de Lakes Entrance, la piste de "
      "gravier, le pont en bois avec un schéma du déraillement, Cape Conran, le panneau de Sailors Grave, puis deux images du lendemain.")
APPELS = ("Lâche un like si toi aussi t'aurais sorti le drone, enregistre la vidéo si tu prépares ton road trip, envoie-la à un "
          "pote qui aime les mystères, et abonne-toi, on continue jusqu'à Sydney.")
Q = "Et toi, tu oserais passer le drone entre les poteaux ? Dis-le en commentaire."

P1 = dict(
tiktok=f"""{HOOK} Jour 4 de Melbourne – Sydney.

{SILT}

{SILT2}

{LAKES}

{LAKES2}

{PONT} {Q}

{PONT2}

{CONRAN}

{GRAVE}

{TIPS}

{SEUL}

{J5}

{APPELS}

{OSM}

#australie #roadtrip #victoria #gippsland #voyage""",
meta=f"""{HOOK} Jour 4 de Melbourne – Sydney : les silt jetties, 8 km de terre déposée par une rivière, un pont perdu dans la forêt où un train a déraillé en 1964, et la tombe des marins, dont personne n'est sûr de l'histoire. Et ça y est, on a passé les mille bornes ! Et toi, tu passerais le drone entre les poteaux du pont ? Dis-le en com !
{OSM}
#australie #victoria #gippsland #roadtrip #voyage""",
snap="""De l'eau à droite, de l'eau à gauche, et moi au milieu 🌊 Les silt jetties, jour 4 de Melbourne – Sydney. #australie #roadtrip #victoria #voyage #drone""",
yt_title="""De l'eau à droite, de l'eau à gauche et moi au milieu ! 🌊 Melbourne – Sydney J4 #australie""",
yt_desc=f"""{HOOK} Jour 4 de la dernière partie de mon road trip en Australie : Melbourne – Sydney, avant les fêtes.

Au programme :
0:00 Entre deux eaux
0:07 Les silt jetties
0:26 Lakes Entrance
0:37 Le pont perdu dans la forêt
0:58 Cape Conran
1:09 Sailors Grave
1:17 Le seul arrêt à faire
1:25 Ce qui t'attend demain

{SILT}

{SILT2}

{LAKES}

{LAKES2}

{PONT}

{PONT2}

{CONRAN}

{GRAVE}

{TIPS}

{SEUL}

{J5}

{OU}

{ROAD}

{APPELS}

{Q}

{OSM}

#siltjetties #gippsland #roadtripaustralie #voyage #victoria #lakesentrance #capeconran #pvt #backpacker #voyageaustralie #drone""",
bulle_title="""De l'eau à droite, de l'eau à gauche et moi au milieu ! Une route en plein lac en Australie 🌊""",
bulle_desc=f"""{HOOK} Jour 4 de Melbourne – Sydney.

{SILT}

{SILT2}

{LAKES}

{LAKES2}

{PONT}

{PONT2}

{CONRAN}

{GRAVE}

{SEUL} Les silt jetties, c'est à Eagle Point, accès par Rivermouth Road.

{J5}

Abonne-toi, on continue jusqu'à Sydney. {Q}

{OSM}

#australie #gippsland #siltjetties #roadtrip #voyage #victoria #lakesentrance #drone #backpacker #voyageaustralie""",
)

if __name__ == '__main__':
    out = os.path.join(ROOT, 'travail', 'ms_j4', 'out')
    print({f: (pubpage.n_chars(P1[f]), lim) for f, _, _, lim in pubpage.ORDER})
    print('CHECK', pubpage.check(P1))
    open(f'{out}/MS_J4_P1_publication.html', 'w').write(pubpage.page(
        'Publication · Melbourne – Sydney J4', 'Jour 4', P1, cover=f'{out}/MS_J4_P1_miniature_bulle.jpg'))
