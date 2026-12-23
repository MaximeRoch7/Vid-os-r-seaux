# Page de publication, Melbourne-Sydney jour 3 (partie unique).
# Ressentis : uniquement ses mots (carnet/ma_voix.md, 22 déc. 2026, et voix enregistrée le 23), aucun inventé.
# Faits : panneaux photographiés (Parks Victoria à Agnes Falls : 59 m, John Gellion, barrage de 1925, 220 et 340 m de
# marche, baignade interdite, chiens en laisse, animaux ; Swing Bridge Historic Precinct : 1883, John Grainger, Peter
# Platt, gardiens) ; themiddleofeverywhere.com.au (une seule personne, jusqu'à 25 fois par jour ; tour des deux lacs) ;
# visitgippsland.com.au (treillis 61 m, travée tournante de près de 46 m) ; citation patrimoniale HO61 (service de
# vapeurs, rivière ensablée après les années 1920) ; South Gippsland Shire et Gippsland Ports (762 m, réouverture 2019) ;
# Victorian Heritage Database (seule jetée en bois courbe connue du Victoria, dragueurs de mines).
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'kit', 'code'))
import pubpage
from osm import ATTRIBUTION as OSM

FALLS = ("Première étape : Agnes Falls, une petite cascade bien sympathique. Je crois que c'est une des cascades avec le plus "
         "d'eau que j'ai vues jusqu'à maintenant. Elle fait 59 mètres. Et Agnes, c'est la fille d'un éleveur du coin : John "
         "Gellion, un des premiers colons de la région, a donné son prénom à la rivière. Elle s'appelait Agnes Louisa.")
WEIR = ("Le petit barrage que tu vois tout en haut date de 1925 : la rivière donne encore de l'eau potable aux villages d'à "
        "côté, juste grâce à la pente. D'après le panneau, il y a aussi des kookaburras, des échidnés et des ornithorynques "
        "dans la réserve.")
JETTY = ("Ensuite, Port Welshpool et sa Long Jetty. J'allais dire : une jetée comme on en a vu plein. Mais non, celle-ci est "
         "hyper longue, et elle est courbée. 762 mètres ! Moi, je ne suis pas allé au bout.")
JETTY2 = ("C'est la seule jetée en bois courbe connue du Victoria. Pendant la Seconde Guerre mondiale, elle servait de base à "
          "des dragueurs de mines. Fermée au public en 2004 après un "
          "incendie, elle a rouvert en 2019, entièrement rénovée.")
IBIS = ("Après, Lake Guyatt, à Sale. Au milieu du lac, un îlot couvert d'ibis. Des ibis, on en voit énormément en Australie, "
        "mais les voir tous rassemblés là, c'est trop marrant. Leur surnom ici : « bin chickens », les poulets des poubelles. "
        "J'ai même vu un perroquet : une perruche de Pennant, rouge et bleue. C'est une bonne petite pause pour se dégourdir "
        "les jambes.")
PONT = ("Et voilà le pont tournant de Sale, ouvert en 1883. Il pivotait pour laisser passer les bateaux, jusqu'à 25 fois par "
        "jour, et une seule personne suffisait pour le faire tourner à la main. Je ne savais pas du tout, j'ai lu les affiches "
        "sur place. C'est fou de se dire qu'on tournait des ponts à la main avant.")
PONT2 = ("La partie qui tourne fait près de 46 mètres. Le pont a été dessiné par John Grainger, le père du pianiste et "
         "compositeur Percy Grainger, et le panneau en parle comme du plus vieux pont tournant d'Australie encore en état de "
         "marche. Le panneau donne même le nom des gardiens du pont : George Bailey le premier, puis John Towner, Eliza Ball "
         "et Tom Kivlighon, jusqu'en 1938. À l'époque, les bateaux à vapeur remontaient jusqu'à Sale, qui était un vrai port. Et "
         "en 2008, un film a même été tourné sur le pont : The Tender Hook, avec Hugo Weaving et Rose Byrne.")
TIPS = """Mes conseils si tu fais cette route :
• Agnes Falls : du parking au point de vue, 220 mètres de marche, ou 340 mètres par la rivière, c'est plus joli.
• On ne se baigne pas à Agnes Falls : la rivière sert à l'eau potable. Et il n'y a pas de poubelle, repars avec tes déchets.
• Les chiens sont acceptés à la cascade, en laisse.
• Long Jetty : compte environ 1,5 kilomètre aller-retour si tu vas au bout.
• Lake Guyatt : tu peux enchaîner avec le lac d'à côté, Lake Guthridge. Le tour des deux fait un peu plus de 3 kilomètres.
• Le pont tournant est à environ 5 kilomètres au sud de Sale."""
SEUL = ("Un seul arrêt à faire ce jour-là ? Agnes Falls. C'est vraiment le truc le plus impressionnant de la journée. Pas de "
        "galère sur la route, et 688 bornes au compteur depuis Melbourne.")
J4 = ("Demain, un pont perdu dans la forêt : un très long pont en bois, vu du drone. Et avant ça, une piste entourée d'eau des "
      "deux côtés.")
ROAD = ("Le road trip jusqu'ici : de Perth à Adélaïde à travers tout le sud de l'Australie, puis d'Adélaïde à Melbourne par la "
        "côte, et maintenant Melbourne – Sydney, la dernière étape avant les fêtes. Jour 1 : Phillip Island, les koalas et les "
        "manchots. Jour 2 : Eagles Nest, Cape Liptrap et Wilsons Prom vu du drone. Toutes les parties sont dans mes playlists, "
        "jour par jour.")
OU = ("Où ça se trouve : tout est dans le Gippsland, à l'est de Melbourne, dans l'État du Victoria. Je suis parti de Wilsons Prom, "
      "et la route remonte vers le nord-est jusqu'à la ville de Sale. La carte de la vidéo te montre le trajet, étape par étape.")
VU = ("Ce que tu vois dans la vidéo, dans l'ordre : le pont de Sale, Agnes Falls et le panneau qui raconte son nom, la jetée de Port "
      "Welshpool, l'îlot aux ibis, le perroquet, le pont tournant avec un schéma qui montre comment il pivotait et une photo "
      "d'époque, puis deux plans de drone du lendemain.")
APPELS = ("Lâche un like si t'as envie d'aller voir la cascade, enregistre la vidéo pour ta pause, envoie-la à ton pote qui a la "
          "flemme de tout, et abonne-toi, on continue jusqu'à Sydney.")
HOOK = "Ce pont… une seule personne le faisait tourner à la main 🌉"

P1 = dict(
tiktok=f"""{HOOK} Jour 3 de Melbourne – Sydney.

{FALLS}

{WEIR}

{JETTY} Et toi, est-ce que tu irais ? Dis-le en commentaire.

{JETTY2}

{IBIS}

{PONT}

{PONT2}

{TIPS}

{SEUL}

{J4}

{APPELS} Toutes les parties du road trip sont dans mes playlists, jour par jour.

{OSM}

#australie #roadtrip #victoria #gippsland #voyage""",
meta=f"""{HOOK} Le pont tournant de Sale, ouvert en 1883, pivotait jusqu'à 25 fois par jour. Jour 3 de Melbourne – Sydney : Agnes Falls et ses 59 mètres, une jetée courbée de 762 mètres, et un îlot couvert d'ibis, les poulets des poubelles. Demain, un pont perdu dans la forêt. Et toi, tu irais au bout de la jetée ? Dis-le en com !
{OSM}
#australie #victoria #gippsland #roadtrip #voyage""",
snap="""Ce pont, une seule personne le faisait tourner à la main 🌉 Agnes Falls et Sale, jour 3 de Melbourne – Sydney. #australie #roadtrip #victoria #voyage""",
yt_title="""Ce pont, une seule personne le faisait tourner à la main 🌉 Melbourne – Sydney J3 #australie""",
yt_desc=f"""Ce pont… une seule personne le faisait tourner à la main. Jour 3 de la dernière partie de mon road trip en Australie : Melbourne – Sydney, avant les fêtes.

Au programme :
0:00 Le pont qui tourne
0:07 Agnes Falls
0:22 Port Welshpool et sa Long Jetty
0:40 Lake Guyatt et l'îlot aux ibis
0:59 Le pont tournant de Sale
1:15 Le seul arrêt à faire
1:23 Ce qui t'attend demain

{FALLS}

{WEIR}

{JETTY}

{JETTY2}

{IBIS}

{PONT}

{PONT2}

{TIPS}

{SEUL}

{J4}

{OU}

{ROAD}

{APPELS}

Question pour toi : la jetée, tu irais jusqu'au bout ? Réponds en commentaire.

{OSM}

#agnesfalls #gippsland #roadtripaustralie #voyage #victoria #portwelshpool #pvt #backpacker #voyageaustralie #nature""",
bulle_title="""Ce pont, une seule personne le faisait tourner à la main ! Le pont tournant de Sale, jour 3 🌉""",
bulle_desc=f"""{HOOK} Jour 3 de Melbourne – Sydney.

{FALLS}

{WEIR}

{JETTY}

{JETTY2}

{IBIS}

{PONT}

{PONT2}

{SEUL}

{J4}

Abonne-toi, on continue jusqu'à Sydney, et dis-moi : la jetée, tu irais jusqu'au bout ?

{OSM}

#australie #gippsland #agnesfalls #roadtrip #voyage #victoria #portwelshpool #nature #backpacker #voyageaustralie""",
)

if __name__ == '__main__':
    out = os.path.join(ROOT, 'travail', 'ms_j3', 'out')
    print({f: (pubpage.n_chars(P1[f]), lim) for f, _, _, lim in pubpage.ORDER})
    print('CHECK', pubpage.check(P1))
    open(f'{out}/MS_J3_P1_publication.html', 'w').write(pubpage.page(
        'Publication · Melbourne – Sydney J3', 'Jour 3', P1, cover=f'{out}/MS_J3_P1_miniature_bulle.jpg'))
