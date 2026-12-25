# Melbourne -> Sydney, jour 4, partie unique : silt jetties, Lakes Entrance, Stony Creek, Cape Conran, Sailors Grave ; teasing du jour 5.
# Rushes : rushes/MS_J4/ (dont drive/ : originaux drone), lendemain dans rushes/MS_J5/. Sorties dans travail/ms_j4/.
# Chaque segment porte `montre` : ce que l'image montre vraiment (regardé sur les images extraites).
import os, sys
K = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit', 'code')
sys.path.insert(0, os.path.abspath(K))
from rendu_lib import *
import gfx, gfx4, gfx18, gfx20
from cover import Cover

R = os.path.join(RUSHES, 'MS_J4') + '/'
R5 = os.path.join(RUSHES, 'MS_J5') + '/'
WD = os.path.join(TRAVAIL, 'ms_j4')
COVER = WD + '/out/MS_J4_P1_miniature.jpg'
HERO = WD + '/out/hero.png'


def V(n): return R + f'IMG_{n}.mov'
def D(n): return R + f'drive/DJI_{n}.MP4'        # originaux du Drive
def P(n): return R + f'IMG_{n}.jpg'


TOTAL = 89.0
STOPS = ['Sale, Victoria, Australia', 'Silt Jetties, Eagle Point, Victoria, Australia', 'Lakes Entrance, Victoria, Australia',
         'Stony Creek Trestle Bridge, Nowa Nowa, Victoria, Australia', 'Cape Conran, Victoria, Australia']
LABELS = ['Sale', 'Silt jetties', 'Lakes Entrance', 'Stony Creek', 'Cape Conran']
segs = [
    dict(kind='cover', src=COVER, montre='miniature'),                                                     # 0
    dict(kind='v', src=D('0001'), ss=39.0, eq=DJI, montre='drone : la voiture sur la piste, de l\'eau des deux côtés'),  # 1 hook
    dict(kind='v', src=D('0002'), ss=8.0, eq=DJI, montre='drone : la piste vue du dessus, arbres et eau'),  # 2 carte
    dict(kind='v', src=D('0004'), ss=6.0, eq=DJI, montre='drone : la piste qui se resserre entre les arbres', mot='route'),  # 3
    dict(kind='v', src=D('0009'), ss=0.0, eq=DJI, montre='lui debout devant sa voiture, filmé par le drone', mot='drone'),  # 4
    dict(kind='v', src=D('0009'), ss=5.0, speed=1.6, eq=DJI, montre='le drone monte : toute la langue de terre dans le lac'),  # 5
    dict(kind='v', src=D('0001'), ss=26.0, eq=DJI, montre='drone : la voiture sur la piste, digue de pierres et eau'),  # 6
    dict(kind='v', src=D('0008'), ss=43.0, speed=1.3, eq=DJI, montre='drone : le bout de la jetée, la voiture garée, eau partout autour'),  # 7 like
    dict(kind='v', src=V(2591), ss=0.0, speed=0.5, eq=IPH, montre='transition : route goudronnée en forêt'),  # 8
    dict(kind='v', src=V(2571), ss=0.0, eq=IPH, montre='cadre orange #LakesEntrance, puis la mer', mot='Lakes'),  # 9
    dict(kind='v', src=V(2572), ss=0.8, eq=IPH, montre='la passe entre les lacs et la mer', mot='passage'),  # 10
    dict(kind='v', src=V(2574), ss=2.5, eq=IPH, montre='transition : piste de gravier en forêt, vers Stony Creek'),  # 11
    dict(kind='v', src=D('0014'), ss=0.0, eq=DJI, montre='drone : le pont en bois entier, dans la forêt', mot=('pont', 37.0)),  # 12
    dict(kind='v', src=D('0010'), ss=20.0, eq=DJI, montre='drone : au-dessus des rails, tout le long du pont'),  # 13
    dict(kind='v', src=D('0010'), ss=25.0, eq=DJI, montre='drone : les rails et les traverses abîmées, vus du dessus'),  # 14 schéma
    dict(kind='v', src=D('0013'), ss=0.0, eq=DJI, montre='drone : passage entre les poteaux du pont'),     # 15
    dict(kind='v', src=D('0015'), ss=1.0, eq=DJI, montre='drone : sous le pont, puis la voiture garée'),   # 16
    dict(kind='v', src=R + 'IMG_2592.mp4', ss=0.5, eq=IPH, montre='transition : virage sur une route goudronnée en forêt'),  # 17
    dict(kind='v', src=V(2579), ss=3.2, eq=IPH, montre='Cape Conran : rochers et vagues, puis la plage', mot='Conran'),  # 18
    dict(kind='v', src=V(2580), ss=0.8, eq=IPH, montre='selfie à Cape Conran, vagues et plage derrière'),  # 19
    dict(kind='v', src=V(2579), ss=8.6, eq=IPH, montre='Cape Conran : la grande plage courbe'),            # 20
    dict(kind='v', src=R + 'IMG_2592.mp4', ss=9.3, eq=IPH, montre='transition : route en forêt, plus loin'),  # 21
    dict(kind='p', src=P(2588), move='in', amount=0.10, pfocus=(0.52, 0.45), montre='panneau vert Sailors Grave', mot='Sailors'),  # 22
    dict(kind='v', src=V(2587), ss=3.6, eq=IPH, montre='plage grise, algues et rochers près de Sailors Grave'),  # 23
    dict(kind='v', src=V(2587), ss=9.6, eq=IPH, montre='la même plage, vagues et forêt au loin'),          # 24
    dict(kind='v', src=D('0002'), ss=20.0, eq=DJI, montre='drone : la voiture sur la langue de terre des silt jetties', mot=('jetties', 70.0)),  # 25
    dict(kind='v', src=D('0004'), ss=16.0, eq=DJI, montre='drone : la voiture de dos sur la piste'),       # 26 compteur
    dict(kind='v', src=D('0009'), ss=13.5, eq=DJI, montre='drone : les silt jetties vues de très haut'),   # 27 abonne-toi
    dict(kind='p', src=R5 + 'IMG_2632.jpg', move='in', amount=0.12, pfocus=(0.38, 0.45), montre='jour 5 : panneau Welcome to New South Wales', mot='État'),  # 28
    dict(kind='v', src=R5 + 'IMG_2650.mov', ss=4.6, eq=IPH, montre='jour 5 : falaise orange et blanche, mer bleue'),  # 29
]
targets = [0, 0.2, 3.6, 7.3, 10.0, 12.4, 17.2, 20.7, 24.0, 26.2, 30.1, 33.6, 37.3, 40.2, 42.2, 47.9, 52.9, 56.0, 58.3,
           61.6, 63.8, 66.8, 69.0, 71.6, 74.2, 76.8, 79.5, 82.4, 85.1, 87.1]
trans = [('fade', 0.12), ('fade', 0.3), ('fade', 0.35), ('fade', 0.3), ('fade', 0.3), ('fade', 0.35), ('fade', 0.35),
         ('slideleft', 0.35), ('slideleft', 0.35), ('fade', 0.35), ('slideleft', 0.35), ('slideleft', 0.35), ('fade', 0.3),
         ('fade', 0.35), ('fade', 0.35), ('fade', 0.3), ('slideleft', 0.35), ('slideleft', 0.35), ('fade', 0.35),
         ('fade', 0.35), ('slideleft', 0.35), ('slideleft', 0.35), ('fade', 0.3), ('fade', 0.35), ('fade', 0.35),
         ('fade', 0.35), ('fade', 0.35), ('fadewhite', 0.4), ('fade', 0.3)]


def overlay():
    return [
        gfx.Vignette(),
        gfx.Title(0.5, 3.4, 'JOUR 4 · MELBOURNE – SYDNEY', 'ENTRE DEUX EAUX', y=320),
        gfx4.RealMap(3.8, 7.2, STOPS, 'JOUR 4', 'Sale – Cape Conran', labels=LABELS,
                     offsets={'Silt jetties': (-10, -72), 'Lakes Entrance': (10, 26), 'Stony Creek': (-10, -66), 'Cape Conran': (-4, 26)}),
        gfx.Banner(7.6, 9.9, 'SILT JETTIES', 'Mitchell River, Victoria'),
        gfx.Fact(14.6, 17.0, ' km', 'environ, de terre dans le lac', y=1180, count=8),
        gfx18.Engage(21.0, 23.6, 'like', sub='pour la vue'),
        gfx.Banner(26.6, 29.4, 'LAKES ENTRANCE', 'Victoria', y=1000),
        gfx.Fact(37.7, 39.75, 'STONY CREEK', 'Trestle Bridge, 1916', y=480, big_size=120),
        gfx.Fact(39.95, 42.1, ' m', 'd\'après le panneau sur place', y=480, count=247),
        gfx20.TrestleWreck(42.5, 47.7, 45.6, 'JUIN 1964 · LE DÉRAILLEMENT', '11 wagons déraillent, 3 tombent aussitôt'),
        gfx18.Engage(53.9, 56.5, 'comment', sub='t\'oserais ?'),
        gfx.Banner(58.6, 61.3, 'CAPE CONRAN', 'Coastal Park, Victoria'),
        gfx18.Engage(64.0, 66.6, 'save', sub='pour ton road trip'),
        gfx18.Engage(74.4, 77.0, 'share', sub='à ton pote'),
        gfx4.Odometer(79.6, 82.3, 1003, sub='Jour 4 · Sale – Cape Conran', y=820, dur=1.5, start=688),
        gfx18.Engage(82.6, 85.2, 'follow', sub='jusqu\'à Sydney'),
        gfx.EndCard(87.0, TOTAL, 'JOUR 5', 'on change d\'État', y=620),
    ]


SFXE = [(3.4, 'whoosh_fast/crisp', 0.6), (7.6, 'swish/soft', 0.6), (12.3, 'riser/air', 0.4), (14.6, 'pro_pop_in/round', 0.7),
        (23.8, 'whoosh_fast/crisp', 0.6), (26.6, 'swish/soft', 0.6), (33.4, 'whoosh_fast/crisp', 0.6), (37.7, 'pro_pop_in/round', 0.7),
        (39.95, 'pro_pop_in/round', 0.6), (42.4, 'swish/soft', 0.5), (46.2, 'pro_impact/short', 0.7),
        (55.8, 'whoosh_fast/crisp', 0.5), (58.6, 'swish/soft', 0.6), (66.6, 'whoosh_fast/crisp', 0.6),
        (69.2, 'pro_impact/short', 0.4), (79.7, 'pro_typing_run/soft', 0.6), (85.0, 'whoosh_big/gust', 0.7),
        (86.8, 'riser/air', 0.5), (87.0, 'pro_pop_in/round', 0.6)]
BEDS = []


def make_cover():
    os.makedirs(os.path.dirname(COVER), exist_ok=True)
    run(['ffmpeg', '-v', 'error', '-y', '-ss', '42', '-i', D('0001'), '-frames:v', '1', HERO])
    args = dict(hero=HERO, title='ENTRE\nDEUX EAUX', day=4, series='MELBOURNE → SYDNEY', date='9 déc. 2026',
                place='Silt jetties - Cape Conran', insets=[P(2578)], focus=(0.5, 0.5), km=1003, grade=(1.08, 1.15))
    c = Cover(**args); c.save(COVER); c.check(WD + '/out/MS_J4_P1_miniature_check.jpg')
    b = Cover(**args, bulle=True)
    b.save(COVER.replace('.jpg', '_bulle.jpg')); b.check(COVER.replace('.jpg', '_bulle_check.jpg'))


if __name__ == '__main__':
    if 'cover' in sys.argv:
        make_cover(); sys.exit()
    render(segs, trans, targets, TOTAL, overlay, WD + '/work_p1', WD + '/out/MS_J4_P1_rendu1.mp4', SFXE, beds=BEDS,
           only_overlay='overlay' in sys.argv)
