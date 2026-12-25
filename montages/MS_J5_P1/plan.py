# Melbourne -> Sydney, jour 5, partie unique : frontière du NSW, Eden, Pinnacles, Tathra, Michael Lerner Lookout ; teasing du jour 6.
# Rushes : rushes/MS_J5/, lendemain dans rushes/MS_J6/, routes dans la banque /home/user/plans-de-route. Sorties dans travail/ms_j5/.
# Chaque segment porte `montre` : ce que l'image montre vraiment (regardé sur les images extraites).
import os, sys
K = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit', 'code')
sys.path.insert(0, os.path.abspath(K))
from rendu_lib import *
import gfx, gfx4, gfx18, gfx21
from cover import Cover

R = os.path.join(RUSHES, 'MS_J5') + '/'
R6 = os.path.join(RUSHES, 'MS_J6') + '/'
B = '/home/user/plans-de-route/'
WD = os.path.join(TRAVAIL, 'ms_j5')
COVER = WD + '/out/MS_J5_P1_miniature.jpg'


def V(n): return R + f'IMG_{n}.mov'
def P(n): return R + f'IMG_{n}.jpeg'


TOTAL = 89.6
STOPS = ['Cape Conran, Victoria, Australia', 'Eden, New South Wales, Australia', 'Haycock Point, New South Wales, Australia',
         'Tathra, New South Wales, Australia', 'Bermagui, New South Wales, Australia']
LABELS = ['Cape Conran', 'Eden', 'Pinnacles', 'Tathra', 'Bermagui']
segs = [
    dict(kind='cover', src=COVER, montre='miniature'),                                                     # 0
    dict(kind='v', src=V(2644), ss=2.3, eq=IPH, montre='les Pinnacles, orange en haut et blancs en bas, mer turquoise à gauche au début'),  # 1 hook
    dict(kind='v', src=B + 'bitume_cote/DJI_1128_a.mp4', ss=0.5, eq=DJI, montre='banque : la voiture sur une route de côte, vue du drone'),  # 2 carte
    dict(kind='p', src=P(2632), move='in', amount=0.10, montre='panneau Welcome to New South Wales, plein d\'autocollants', mot='panneau'),  # 3
    dict(kind='p', src=P(2632), move='right', amount=0.9, pfocus=(0.40, 0.50), montre='le bas du panneau de près : des dizaines d\'autocollants', mot='autocollants'),  # 4
    dict(kind='p', src=P(2632), move='in', amount=0.5, pfocus=(0.55, 0.42), montre='le panneau de plus près, signatures et autocollants'),  # 5
    dict(kind='v', src=B + 'bitume_foret/IMG_0671.mov', ss=8.6, eq=IPH, montre='banque : route droite entre les eucalyptus'),  # 6
    dict(kind='v', src=V(2633), ss=4.0, speed=0.9, eq=IPH, montre='la baie d\'Eden, collines en face', mot='Eden'),  # 7
    dict(kind='v', src=V(2633), ss=1.6, speed=0.45, eq=IPH, montre='la mer à Eden, un navire blanc au large (sous le schéma)'),  # 8 schéma
    dict(kind='p', src=P(2634), move='right', amount=0.15, pfocus=(0.45, 0.5), montre='panneau d\'Eden sur les orques et les baleiniers (sous le schéma)'),  # 9 schéma
    dict(kind='card', src=P(2636), crop=(0.11, 0.29, 0.31, 0.50), montre='dessin d\'une orque sur un panneau d\'Eden'),  # 10
    dict(kind='p', src=P(2635), move='in', amount=0.10, pfocus=(0.70, 0.5), montre='panneau Watching Whales : deux baleines dessinées'),  # 11
    dict(kind='v', src=B + 'bitume_cote/DJI_1128_f.mp4', ss=1.0, eq=DJI, montre='banque : la voiture de dos sur une route droite, vue du drone'),  # 12
    dict(kind='v', src=V(2637), ss=0.0, eq=IPH, montre='selfie en marchant dans la forêt', mot='marche'),   # 13
    dict(kind='v', src=V(2648), ss=0.3, eq=IPH, montre='les Pinnacles de près, falaise orange et blanche', mot='Pinnacles'),  # 14
    dict(kind='pano', src=P(2645), dir=1, montre='la côte et la mer turquoise, puis les Pinnacles'),        # 15
    dict(kind='p', src=P(2649), move='in', amount=0.14, pfocus=(0.55, 0.45), montre='les Pinnacles serrés, orange sur blanc'),  # 16 like
    dict(kind='v', src=V(2650), ss=2.8, speed=0.9, eq=IPH, montre='zoom sur la falaise des Pinnacles, puis la mer derrière'),  # 17
    dict(kind='v', src=V(2643), ss=0.2, eq=IPH, montre='selfie au belvédère des Pinnacles, falaise orange puis plage'),  # 18
    dict(kind='v', src=B + 'bitume_cote/DJI_1128_b.mp4', ss=1.0, eq=DJI, montre='banque : la voiture sur la route, mer turquoise derrière'),  # 19
    dict(kind='pano', src=P(2659), dir=1, montre='Tathra : la grande maison rouge, puis la jetée en bois', mot='maison'),  # 20
    dict(kind='v', src=V(2652), ss=0.0, speed=0.8, eq=IPH, montre='Tathra : la maison rouge et le quai sur pilotis', mot='quai'),  # 21
    dict(kind='card', src=P(2658), crop=(0.618, 0.445, 0.835, 0.67), montre='photo du panneau : l\'ancienne route de Tathra au bord de la mer', mot='route'),  # 22
    dict(kind='v', src=V(2653), ss=0.4, eq=IPH, montre='vagues et écume autour d\'un rocher à Tathra'),    # 23
    dict(kind='v', src=B + 'bitume_cote/DJI_1128_e.mp4', ss=0.5, eq=DJI, montre='banque : la voiture sur la route, rochers et vagues derrière'),  # 24
    dict(kind='v', src=V(2663), ss=0.0, speed=0.9, eq=IPH, montre='la crique vue d\'en haut, puis les rochers', mot='Lookout'),  # 25
    dict(kind='p', src=P(2662), move='up', amount=0.18, montre='la crique, sable blanc et rochers dans l\'écume'),  # 26
    dict(kind='pano', src=P(2651), dir=1, montre='les Pinnacles face à la mer, vus de l\'autre côté', mot=('Pinnacles', 70.0)),  # 27
    dict(kind='v', src=B + 'bitume_cote/DJI_1128_c.mp4', ss=0.5, eq=DJI, montre='banque : la voiture sur la route au-dessus de la mer'),  # 28 compteur
    dict(kind='v', src=V(2665), ss=5.6, eq=IPH, montre='mer et rochers depuis Michael Lerner Lookout'),    # 29 abonne-toi
    dict(kind='v', src=R6 + 'IMG_2678.mov', ss=7.9, eq=IPH, montre='jour 6 : Camel Rock, rocher en forme de chameau sur la plage'),  # 30
]
targets = [0, 0.2, 4.1, 7.4, 9.8, 12.0, 15.0, 17.2, 20.8, 25.1, 28.1, 31.2, 34.2, 36.4, 38.7, 41.5, 44.8, 47.4, 50.8, 54.6, 57.0,
           59.6, 63.6, 66.6, 69.2, 71.0, 75.2, 77.8, 80.7, 83.3, 86.1]
trans = [('fade', 0.12), ('fade', 0.3), ('fade', 0.35), ('fade', 0.3), ('fade', 0.3), ('slideleft', 0.35), ('slideleft', 0.35),
         ('fade', 0.35), ('fade', 0.35), ('fade', 0.3), ('fade', 0.35), ('slideleft', 0.35), ('slideleft', 0.35), ('fade', 0.3),
         ('fade', 0.35), ('fade', 0.35), ('fade', 0.35), ('fade', 0.35), ('slideleft', 0.35), ('slideleft', 0.35), ('fade', 0.35),
         ('fade', 0.3), ('fade', 0.35), ('slideleft', 0.35), ('slideleft', 0.35), ('fade', 0.35), ('fade', 0.35), ('fade', 0.35),
         ('fade', 0.35), ('fadewhite', 0.4)]


def overlay():
    return [
        gfx.Vignette(),
        gfx.Title(0.5, 3.8, 'JOUR 5 · MELBOURNE – SYDNEY', 'ORANGE ET BLANC', y=320),
        gfx4.RealMap(4.3, 7.3, STOPS, 'JOUR 5', 'Cape Conran – Bermagui', labels=LABELS),
        gfx.Banner(7.8, 9.9, 'NEW SOUTH WALES', 'la frontière', y=1260),
        gfx.Banner(17.5, 20.4, 'EDEN', 'New South Wales'),
        gfx21.OrcaHunt(21.0, 28.0, 25.4, 'EDEN · LES ORQUES ET LES BALEINIERS', 'elles poussent la baleine vers la barque',
                       'en échange : la langue de la baleine'),
        gfx18.Engage(32.4, 35.0, 'comment', sub='tu le savais ?'),
        gfx.Banner(39.0, 41.3, 'LES PINNACLES', 'Beowa National Park'),
        gfx18.Engage(45.0, 47.6, 'like', sub='si t\'es d\'accord'),
        gfx.Fact(47.8, 50.6, ' MILLIONS', 'd\'années, d\'après Visit NSW', y=1180, count=65),
        gfx.Fact(51.6, 54.4, 'BEOWA', '« orque » en langue thaua', y=480),
        gfx.Banner(57.3, 59.4, 'TATHRA', 'New South Wales'),
        gfx.Fact(60.4, 63.4, '1862', 'Tathra Wharf', y=480),
        gfx18.Engage(66.8, 69.4, 'save', sub='pour ton road trip'),
        gfx.Banner(71.4, 74.8, 'MICHAEL LERNER LOOKOUT', 'près de Bermagui'),
        gfx18.Engage(75.4, 78.0, 'share', sub='à ton pote'),
        gfx4.Odometer(80.9, 83.2, 1228, sub='Jour 5 · Cape Conran – Bermagui', y=820, dur=1.3, start=1003),
        gfx18.Engage(83.5, 86.1, 'follow', sub='jusqu\'à Sydney'),
        gfx.EndCard(87.4, TOTAL, 'JOUR 6', 'un drôle de rocher', y=1050),
    ]


SFXE = [(3.9, 'whoosh_fast/crisp', 0.6), (7.8, 'swish/soft', 0.6), (9.8, 'pro_pop_in/round', 0.5), (14.8, 'whoosh_fast/crisp', 0.6),
        (17.5, 'swish/soft', 0.6), (21.0, 'swish/soft', 0.5), (25.4, 'pro_pop_in/round', 0.7), (34.0, 'whoosh_fast/crisp', 0.6),
        (39.0, 'swish/soft', 0.6), (47.8, 'pro_pop_in/round', 0.7), (51.6, 'pro_pop_in/round', 0.7), (54.4, 'whoosh_fast/crisp', 0.6),
        (57.3, 'swish/soft', 0.6), (60.4, 'pro_impact/short', 0.5), (69.0, 'whoosh_fast/crisp', 0.6), (71.4, 'swish/soft', 0.6),
        (81.0, 'pro_typing_run/soft', 0.6), (86.0, 'whoosh_big/gust', 0.6), (87.4, 'pro_pop_in/round', 0.6)]
BEDS = []


def make_cover():
    os.makedirs(os.path.dirname(COVER), exist_ok=True)
    args = dict(hero=P(2649), title='ORANGE\nET BLANC', day=5, series='MELBOURNE → SYDNEY', date='10 déc. 2026',
                place='Eden - Pinnacles - Tathra', insets=[P(2632)], focus=(0.55, 0.5), km=1228)
    c = Cover(**args); c.save(COVER); c.check(WD + '/out/MS_J5_P1_miniature_check.jpg')
    b = Cover(**args, bulle=True)
    b.save(COVER.replace('.jpg', '_bulle.jpg')); b.check(COVER.replace('.jpg', '_bulle_check.jpg'))


if __name__ == '__main__':
    if 'cover' in sys.argv:
        make_cover(); sys.exit()
    render(segs, trans, targets, TOTAL, overlay, WD + '/work_p1', WD + '/out/MS_J5_P1_rendu1.mp4', SFXE, beds=BEDS,
           only_overlay='overlay' in sys.argv)
