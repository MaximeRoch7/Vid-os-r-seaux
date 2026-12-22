# Melbourne -> Sydney, jour 3, partie unique : Agnes Falls, Long Jetty, Lake Guyatt, pont tournant de Sale ; teasing du jour 4.
# Rushes : rushes/MS_J3/ (dont drive/ : originaux de 2529 et 2530), lendemain dans rushes/MS_J4/. Sorties dans travail/ms_j3/.
# Chaque segment porte `montre` : ce que l'image montre vraiment (regardé sur les images extraites, 1 image/s).
import os, sys
K = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit', 'code')
sys.path.insert(0, os.path.abspath(K))
from rendu_lib import *
import gfx, gfx4, gfx6, gfx18, gfx19
from cover import Cover

R = os.path.join(RUSHES, 'MS_J3') + '/'
R4 = os.path.join(RUSHES, 'MS_J4') + '/'
WD = os.path.join(TRAVAIL, 'ms_j3')
COVER = WD + '/out/MS_J3_P1_miniature.jpg'


def V(n): return R + f'IMG_{n}.mov'
def D(n): return R + f'drive/IMG_{n}.MOV'        # originaux du Drive (60 i/s, HLG)
def P(n): return R + f'IMG_{n}.jpg'


def fixe(n, t):
    """Image arrêtée d'un rush (photo zoomable), extraite une fois."""
    o = f'{WD}/fixe_{n}_{t}.jpg'
    if not os.path.exists(o):
        os.makedirs(WD, exist_ok=True)
        run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t), '-i', V(n), '-frames:v', '1', '-vf', IPH, '-q:v', '2', o])
    return o


TOTAL = 88.0
STOPS = ['Tidal River, Victoria, Australia', 'Agnes Falls, Victoria, Australia', 'Port Welshpool, Victoria, Australia',
         'Sale, Victoria, Australia']
LABELS = ['Wilsons Prom', 'Agnes Falls', 'Port Welshpool', 'Sale']
segs = [
    dict(kind='cover', src=COVER, montre='miniature'),                                                     # 0
    dict(kind='v', src=V(2536), ss=2.1, eq=IPH, zoom=1.3, focusy=0.0, montre='pont tournant de Sale : treillis, pivot et mécanisme, piles dans la rivière'),  # 1 hook
    dict(kind='v', src=V(2522), ss=2.6, eq=IPH, montre='gorge et arbres à côté de la cascade'),            # 2 carte
    dict(kind='v', src=V(2524), ss=0.0, eq=IPH, montre='Agnes Falls en entier, plan large', mot='cascade'),  # 3
    dict(kind='v', src=V(2523), ss=0.0, eq=IPH, montre='Agnes Falls en plan serré, beaucoup d\'eau'),      # 4
    dict(kind='p', src=P(2525), move='down', amount=0.10, montre='Agnes Falls de haut en bas, tous ses paliers'),  # 5
    dict(kind='card', src=P(2521), crop=(0.312, 0.568, 0.462, 0.658), tilt=-2.0, bg=P(2525),
         montre='panneau « The Story Behind the Name » : John Gellion, sa fille Agnes Louisa', mot='Agnes'),  # 6
    dict(kind='v', src=V(2522), ss=0.0, speed=0.75, eq=IPH, montre='Agnes Falls au milieu de la forêt, vue de plus loin'),  # 7
    dict(kind='p', src=P(2526), move='in', amount=0.10, pfocus=(0.5, 0.37), montre='panneau Port Welshpool Long Jetty', mot='Welshpool'),  # 8
    dict(kind='v', src=V(2527), ss=0.0, eq=IPH, montre='poteaux gravés Port Welshpool Long Jetty, puis la jetée'),  # 9
    dict(kind='v', src=V(2527), ss=3.4, speed=0.65, eq=IPH, montre='la jetée tout droit, puis son bout qui part à droite, au loin sur l\'eau'),  # 10
    dict(kind='p', src=fixe(2527, 6.2), move='in', amount=0.12, pfocus=(0.4, 0.38), montre='le bout de la jetée, loin sur l\'eau'),  # 11
    dict(kind='p', src=fixe(2527, 3.6), move='in', amount=0.18, pfocus=(0.6, 0.42), montre='la jetée dans l\'axe, à perte de vue'),  # 12
    dict(kind='v', src=D(2529), ss=10.0, eq=IPH, montre='Lake Guyatt : passerelle courbe au-dessus de l\'eau'),  # 13 carte
    dict(kind='v', src=D(2529), ss=18.0, eq=IPH, montre='l\'îlot au milieu du lac, puis zoom sur ses oiseaux', mot='îlot'),  # 14
    dict(kind='v', src=D(2530), ss=4.0, eq=IPH, montre='ibis serrés sur leurs nids de branches'),          # 15
    dict(kind='v', src=D(2530), ss=7.4, eq=IPH, montre='l\'îlot couvert d\'ibis blancs'),                   # 16
    dict(kind='p', src=P(2533), move='in', amount=0.10, pfocus=(0.55, 0.5), montre='panneau Lake Guyatt'),  # 17
    dict(kind='v', src=V(2532), ss=2.6, eq=IPH, montre='parc de Lake Guyatt : pelouse et grands arbres'),  # 18
    dict(kind='v', src=V(2531), ss=0.0, eq=IPH, zoom=1.5, focus=0.5, focusy=0.6, montre='perruche de Pennant rouge et bleue au sol', mot='perroquet'),  # 19
    dict(kind='v', src=V(2535), ss=0.3, speed=0.8, eq=IPH, montre='pont tournant de Sale : pivot et piles, puis le treillis', mot='pont'),  # 20
    dict(kind='p', src=P(2537), move='right', amount=0.10, pfocus=(0.6, 0.5), montre='pont tournant de Sale en entier, sur la rivière'),  # 21 schéma
    dict(kind='card', src=P(2534), crop=(0.150, 0.650, 0.341, 0.737), tilt=-2.0, bg=P(2537),
         montre='photo d\'archive du panneau : un homme en chapeau tourne la manivelle du pont', mot='main'),  # 22
    dict(kind='v', src=V(2536), ss=0.0, eq=IPH, montre='pont tournant de Sale : culée en brique puis treillis'),  # 23
    dict(kind='v', src=V(2524), ss=0.0, eq=IPH, zoom=1.25, focus=0.4, focusy=0.6, montre='Agnes Falls, plus serré'),  # 24
    dict(kind='v', src=V(2535), ss=4.4, eq=IPH, montre='bout du pont, roseaux et pilier en brique'),       # 25 compteur
    dict(kind='v', src=R4 + 'DJI_20261209131432_0004_D.mp4', ss=0.0, eq=DJI,
         montre='jour 4, drone : la voiture sur une piste bordée d\'eau'),                                  # 26
    dict(kind='v', src=R4 + 'DJI_20261209153330_0011_D.mp4', ss=6.0, eq=DJI,
         montre='jour 4, drone : long pont en bois dans la forêt', mot='pont'),                            # 27 teaser
]
targets = [0, 0.2, 3.6, 7.3, 9.8, 14.0, 16.0, 19.0, 22.0, 25.2, 28.6, 33.2, 37.2, 40.2, 42.6, 45.4, 48.4, 51.8, 54.0,
           56.6, 59.0, 63.7, 68.8, 72.1, 75.0, 78.3, 80.8, 83.7]
trans = [('fade', 0.12), ('fade', 0.3), ('fade', 0.35), ('fade', 0.35), ('wipeup', 0.35), ('fade', 0.3), ('fade', 0.35),
         ('slideleft', 0.35), ('fade', 0.35), ('fade', 0.3), ('fade', 0.35), ('fade', 0.35), ('slideleft', 0.35),
         ('fade', 0.35), ('fade', 0.3), ('fade', 0.35), ('fade', 0.35), ('fade', 0.3), ('fade', 0.3), ('slideleft', 0.35),
         ('fade', 0.35), ('fade', 0.35), ('fade', 0.35), ('fade', 0.35), ('fade', 0.35), ('fade', 0.35), ('fadewhite', 0.4)]


def overlay():
    carte = dict(title='JOUR 3', subtitle='Wilsons Prom – Sale', labels=LABELS, offsets={'Agnes Falls': (-30, -62)})
    return [
        gfx.Vignette(),
        gfx.Title(0.5, 3.4, 'JOUR 3 · MELBOURNE – SYDNEY', 'LE PONT\nQUI TOURNE', y=330),
        gfx4.RealMap(3.8, 7.2, STOPS, p_from=0, p_to=1, show_upto=1, **carte),
        gfx.Banner(7.6, 9.9, 'AGNES FALLS', 'Scenic Reserve'),
        gfx4.HeightGauge(14.1, 16.1, 59, 'de chute', vmax=60),
        gfx.Fact(16.6, 19.0, 'AGNES', 'Agnes Louisa Gellion', y=480),
        gfx18.Engage(19.5, 22.1, 'like', sub='si t\'as envie d\'y aller'),
        gfx.Fact(33.5, 36.9, ' m', 'du rivage jusqu\'au bout', y=1250, count=762),
        gfx18.Engage(38.0, 40.6, 'comment', sub='t\'irais au bout ?'),
        gfx4.RealMap(40.3, 42.7, STOPS, p_from=1, p_to=3, show_upto=3, **carte),
        gfx.Banner(42.9, 45.3, 'LAKE GUYATT', 'Sale, Victoria'),
        gfx.Fact(49.6, 51.7, 'BIN CHICKEN', 'le surnom de l\'ibis', y=480, big_size=130),
        gfx18.Engage(52.0, 54.6, 'save', sub='pour ta pause'),
        gfx.Banner(57.0, 58.9, 'PERRUCHE DE PENNANT', 'Platycercus elegans'),
        gfx.Fact(61.6, 63.6, '1883', 'ouverture du pont', y=480),
        gfx19.SwingBridge(63.9, 68.7, 64.3, turn=1.0, boat=1.3),
        gfx18.Engage(72.3, 74.9, 'share', sub='à ton pote'),
        gfx4.Odometer(78.4, 80.9, 688, sub='Jour 3 · Wilsons Prom – Sale', y=820, dur=1.5, start=416),
        gfx18.Engage(81.0, 83.6, 'follow', sub='jusqu\'à Sydney'),
        gfx.EndCard(85.9, TOTAL, 'JOUR 4', 'un pont perdu dans la forêt', y=620),
    ]


SFXE = [(0.3, 'whoosh_big/gust', 0.7), (0.5, 'swish/soft', 0.6), (3.5, 'whoosh_fast/crisp', 0.6), (7.6, 'swish/soft', 0.6),
        (14.1, 'riser/air', 0.5), (16.6, 'pro_pop_in/round', 0.7), (21.9, 'whoosh_fast/crisp', 0.6),
        (33.5, 'pro_pop_in/round', 0.7), (40.1, 'whoosh_fast/crisp', 0.6), (42.9, 'swish/soft', 0.6),
        (49.6, 'pro_pop_in/round', 0.7), (57.0, 'swish/soft', 0.6), (61.6, 'pro_pop_in/round', 0.7),
        (63.9, 'whoosh_fast/crisp', 0.5), (68.7, 'pro_impact/short', 0.5), (78.5, 'pro_typing_run/soft', 0.6),
        (83.4, 'whoosh_big/gust', 0.7), (85.7, 'riser/air', 0.5), (85.9, 'pro_pop_in/round', 0.6)]
BEDS = []


def make_cover():
    os.makedirs(os.path.dirname(COVER), exist_ok=True)
    args = dict(hero=P(2537), title='LE PONT\nQUI TOURNE', day=3, series='MELBOURNE → SYDNEY', date='8 déc. 2026',
                place='Agnes Falls - Sale', insets=[P(2525)], focus=(0.68, 0.5), km=688)
    c = Cover(**args); c.save(COVER); c.check(WD + '/out/MS_J3_P1_miniature_check.jpg')
    b = Cover(**args, bulle=True)
    b.save(COVER.replace('.jpg', '_bulle.jpg')); b.check(COVER.replace('.jpg', '_bulle_check.jpg'))


if __name__ == '__main__':
    if 'cover' in sys.argv:
        make_cover(); sys.exit()
    render(segs, trans, targets, TOTAL, overlay, WD + '/work_p1', WD + '/out/MS_J3_P1_rendu1.mp4', SFXE, beds=BEDS,
           only_overlay='overlay' in sys.argv)
