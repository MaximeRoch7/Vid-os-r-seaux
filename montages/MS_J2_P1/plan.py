# Melbourne -> Sydney, jour 2, partie 1/2 : Eagles Nest (Bunurong) puis Cape Liptrap et son phare.
# Rushes dans rushes/MS_J2/ (pièces jointes du chat), sorties dans travail/ms_j2/.
# Chaque segment porte `montre` : ce que l'image montre vraiment (regardé sur les images extraites, 1 image/s).
import os, sys
K = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit', 'code')
sys.path.insert(0, os.path.abspath(K))
from rendu_lib import *
import gfx, gfx4, gfx18
from cover import Cover

R = os.path.join(RUSHES, 'MS_J2') + '/'
WD = os.path.join(TRAVAIL, 'ms_j2')
COVER = WD + '/out/MS_J2_P1_miniature.jpg'


def V(n): return R + f'IMG_{n}.mov'
def M(n): return R + f'IMG_{n}.mp4'
def P(n): return R + f'IMG_{n}.jpeg'
def D(n): return R + f'drive/DJI_{n}_D.MP4'      # originaux 2,7K du Drive


TOTAL = 87.0
STOPS = ['Cowes, Victoria, Australia', 'Eagles Nest, Inverloch, Victoria, Australia',
         'Cape Liptrap Lighthouse, Victoria, Australia', 'Tidal River, Victoria, Australia']
LABELS = ['Phillip Island', 'Eagles Nest', 'Cape Liptrap', 'Wilsons Prom']
segs = [
    dict(kind='cover', src=COVER, montre='miniature'),                                                     # 0
    dict(kind='v', src=V(2485), ss=8.6, eq=IPH, montre='Eagles Nest : l\'aiguille de roche en entier, mer derrière'),  # 1 hook
    dict(kind='v', src=V(2486), ss=0.0, eq=IPH, montre='passerelle du belvédère puis garde-corps, mer'),   # 2
    dict(kind='p', src=P(2490), move='down', amount=0.10, montre='escalier en bois qui descend vers une plage'),  # 3 carte
    dict(kind='v', src=V(2480), ss=0.0, eq=IPH, montre='panoramique : falaises, plateau rocheux, vagues'),  # 4
    dict(kind='p', src=P(2482), move='in', amount=0.10, pfocus=(0.5, 0.5),
         montre='plage en arc, vagues, grand plateau de roche plate au pied de la falaise'),              # 5
    dict(kind='v', src=V(2481), ss=2.0, eq=IPH, montre='vagues qui déferlent sur les rochers plats'),     # 6
    dict(kind='v', src=V(2485), ss=5.2, eq=IPH, montre='plateau rocheux, puis l\'aiguille de roche apparaît', mot='aiguille'),  # 7
    dict(kind='p', src=P(2483), move='in', amount=0.10, pfocus=(0.55, 0.4),
         montre='l\'aiguille de roche sur le plateau, mer et écume derrière'),                            # 8
    dict(kind='p', src=P(2487), move='up', amount=0.10, montre='l\'aiguille de roche en gros plan, fissurée en colonnes'),  # 9
    dict(kind='p', src=P(2489), crop=(0.04, 0.12, 0.36, 0.92), move='in', amount=0.08, pfocus=(0.5, 0.5),
         montre='panneau Bunurong Marine National Park : carte de la côte'),                               # 10
    dict(kind='v', src=V(2481), ss=5.4, eq=IPH, montre='vagues et écume sur les rochers'),                # 11
    dict(kind='p', src=P(2488), move='in', amount=0.10, pfocus=(0.4, 0.5),
         montre='falaise couverte de végétation, plage au loin, vagues'),                                  # 12
    dict(kind='v', src=V(2491), ss=0.0, eq=IPH, montre='Cape Liptrap : mer agitée, rochers, pente verte'),  # 13 carte
    dict(kind='v', src=V(2495), ss=0.0, eq=IPH, focus=0.55, montre='mer déchaînée, écume blanche, rochers noirs'),  # 14
    dict(kind='v', src=M(2501), ss=0.2, montre='rochers à lichen orange, vagues qui s\'écrasent'),         # 15
    dict(kind='p', src=P(2492), move='down', amount=0.10, montre='falaise à lichen orange, récifs, mer bleue'),  # 16
    dict(kind='v', src=V(2496), ss=0.0, eq=IPH, montre='le phare blanc de Cape Liptrap', mot='phare'),    # 17
    dict(kind='v', src=V(2503), ss=0.0, eq=IPH, montre='le phare vu d\'en bas, ciel bleu'),               # 18
    dict(kind='v', src=M(2501), ss=12.8, montre='le phare en entier depuis la plateforme en bois'),                 # 19
    dict(kind='p', src=P(2493), move='left', amount=0.10, montre='vagues et écume vues d\'en haut'),       # 20
    dict(kind='card', src=P(2500), crop=(0.21, 0.56, 0.52, 0.87), tilt=-2.0, bg=P(2494),
         montre='panneau « an unforgiving coastline » en carte : naufrages dont Bertha (1870), récit du Bertha', mot='Bertha'),  # 21
    dict(kind='p', src=P(2494), move='right', amount=0.10, montre='grosses vagues, rochers à gauche'),     # 22
    dict(kind='v', src=V(2502), ss=0.0, eq=IPH, montre='mer, récifs, puis la côte et une plage au loin'), # 23
    dict(kind='v', src=M(2501), ss=15.0, montre='côte et mer turquoise depuis la plateforme du phare'),   # 24
    dict(kind='v', src=D('20261207160714_0011'), ss=4.5, eq=DJI,
         montre='Wilsons Prom en drone : plage blanche, vagues, mer turquoise'),                            # 25 teaser
    dict(kind='v', src=D('20261207161058_0016'), ss=0.0, eq=DJI,
         montre='Wilsons Prom en drone : baie, plage et vagues'),                                          # 26 fin
]
targets = [0, 0.2, 3.6, 7.0, 11.0, 14.4, 17.0, 19.0, 22.2, 26.2, 30.4, 34.4, 37.2, 41.6, 45.0, 49.4, 52.4,
           55.8, 58.0, 60.0, 62.6, 66.2, 70.2, 73.2, 76.0, 78.4, 82.6]
trans = [('fade', 0.12), ('fade', 0.3), ('slideleft', 0.35), ('fade', 0.35), ('fade', 0.35), ('fade', 0.35),
         ('fade', 0.3), ('fade', 0.35), ('fade', 0.35), ('wipeup', 0.35), ('fade', 0.3), ('fade', 0.35),
         ('slideleft', 0.35), ('fade', 0.3), ('fade', 0.3), ('fade', 0.35), ('fade', 0.3), ('fade', 0.3),
         ('fade', 0.3), ('fade', 0.35), ('wipeup', 0.35), ('fade', 0.35), ('fade', 0.35), ('fade', 0.35),
         ('fadewhite', 0.4), ('fade', 0.4)]


def overlay():
    return [
        gfx.Vignette(),
        gfx.Title(0.5, 3.4, 'JOUR 2 · MELBOURNE – SYDNEY', "L'AIGUILLE\nET LE PHARE", y=330),
        gfx4.RealMap(7.1, 10.9, STOPS, 'JOUR 2', 'Phillip Island – Wilsons Prom', p_from=0, p_to=1, show_upto=1,
                     labels=LABELS),
        gfx.Banner(11.3, 14.3, 'EAGLES NEST', 'Bunurong Marine National Park'),
        gfx18.Engage(27.4, 30.0, 'like', sub='si ça te met une claque'),
        gfx.Fact(31.4, 34.3, '1903', 'premier os de dinosaure d\'Australie', y=1250),
        gfx18.Engage(40.0, 42.6, 'comment', sub='t\'aurais cherché des fossiles ?'),
        gfx4.RealMap(41.7, 44.9, STOPS, 'JOUR 2', 'Phillip Island – Wilsons Prom', p_from=1, p_to=2, show_upto=2,
                     labels=LABELS),
        gfx.Banner(45.3, 48.4, 'CAPE LIPTRAP', 'Coastal Park'),
        gfx18.Engage(52.6, 55.2, 'follow', sub='jusqu\'à Sydney'),
        gfx.Fact(56.8, 59.8, '1913', 'première nuit du phare', y=1250),
        gfx18.Engage(63.2, 65.8, 'share', sub='à ton pote qui a le mal de mer'),
        gfx.Fact(70.8, 73.2, '1', 'seul survivant du Bertha, 1870', y=1250),
        gfx18.Engage(73.4, 76.0, 'save', sub='pour ton road trip'),
        gfx.EndCard(83.4, TOTAL, 'PARTIE 2', 'Wilsons Prom vu du ciel', y=620),
    ]


SFXE = [(0.3, 'whoosh_big/gust', 0.7), (0.5, 'swish/soft', 0.6), (6.8, 'whoosh_fast/crisp', 0.6),
        (11.3, 'swish/soft', 0.6), (31.4, 'pro_pop_in/round', 0.7), (41.5, 'whoosh_fast/crisp', 0.6),
        (45.3, 'swish/soft', 0.6), (56.8, 'pro_pop_in/round', 0.7), (70.8, 'pro_impact/short', 0.6),
        (77.8, 'whoosh_big/gust', 0.7), (82.4, 'riser/air', 0.6), (83.4, 'pro_pop_in/round', 0.6)]
BEDS = [(45.0, 52.4, 'vagues_rochers', 0.30)]


def make_cover():
    os.makedirs(os.path.dirname(COVER), exist_ok=True)
    args = dict(hero=P(2487), title="L'AIGUILLE\nET LE PHARE", day=2, part=1, parts=2, series='MELBOURNE → SYDNEY',
                date='7 déc. 2026', place='Eagles Nest - Cape Liptrap', insets=[], focus=(0.5, 0.4))
    c = Cover(**args); c.save(COVER); c.check(WD + '/out/MS_J2_P1_miniature_check.jpg')
    b = Cover(**args, bulle=True)   # mise en page propre à la grille Bulle
    b.save(COVER.replace('.jpg', '_bulle.jpg')); b.check(COVER.replace('.jpg', '_bulle_check.jpg'))


if __name__ == '__main__':
    if 'cover' in sys.argv:
        make_cover(); sys.exit()
    render(segs, trans, targets, TOTAL, overlay, WD + '/work_p1', WD + '/out/MS_J2_P1_rendu1.mp4', SFXE, beds=BEDS,
           only_overlay='overlay' in sys.argv)
