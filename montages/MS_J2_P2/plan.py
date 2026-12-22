# Melbourne -> Sydney, jour 2, partie 2/2 : Wilsons Promontory (drone 2,7K du Drive), teasing du jour 3.
# Rushes dans rushes/MS_J2/ (drone et photos du drone : rushes/MS_J2/drive/, originaux du Drive),
# lendemain dans rushes/MS_J3/. Sorties dans travail/ms_j2/.
# Chaque segment porte `montre` : ce que l'image montre vraiment (regardé sur les images extraites, 1 image / 2 s).
import os, sys
K = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit', 'code')
sys.path.insert(0, os.path.abspath(K))
from rendu_lib import *
import gfx, gfx4, gfx7, gfx18
from cover import Cover

R = os.path.join(RUSHES, 'MS_J2') + '/'
R3 = os.path.join(RUSHES, 'MS_J3') + '/'
WD = os.path.join(TRAVAIL, 'ms_j2')
COVER = WD + '/out/MS_J2_P2_miniature.jpg'


def V(n): return R + f'IMG_{n}.mov'
def DP(n): return R + f'drive/IMG_{n}.JPG'                      # photos du drone, originaux du Drive
def D(n): return R + f'drive/DJI_20261207{n}_D.MP4'             # vidéos du drone, originaux 2,7K du Drive


TOTAL = 86.0
STOPS = ['Cowes, Victoria, Australia', 'Eagles Nest, Inverloch, Victoria, Australia',
         'Cape Liptrap Lighthouse, Victoria, Australia', 'Tidal River, Victoria, Australia']
LABELS = ['Phillip Island', 'Eagles Nest', 'Cape Liptrap', 'Wilsons Prom']
segs = [
    dict(kind='cover', src=COVER, montre='miniature'),                                                     # 0
    dict(kind='v', src=D('160714_0011'), ss=6.0, eq=DJI, montre='drone : plage blanche, rangées de vagues, mer turquoise'),  # 1 hook
    dict(kind='v', src=D('160500_0004'), ss=0.0, eq=DJI_COUVERT, montre='drone : forêt et montagnes à perte de vue'),  # 2 carte
    dict(kind='v', src=V(2505), ss=2.0, eq=IPH, montre='cimes des arbres, montagnes au loin'),            # 3
    dict(kind='v', src=D('160923_0015'), ss=0.0, eq=DJI, montre='drone : route qui serpente, baies et plages au loin'),  # 4
    dict(kind='p', src=DP(2544), move='in', amount=0.10, pfocus=(0.45, 0.5),
         montre='photo drone : forêt et plaine sauvages à perte de vue, côte à gauche, aucune ville'),      # 5
    dict(kind='p', src=DP(2546), move='in', amount=0.10, pfocus=(0.62, 0.5),
         montre='photo drone : montagnes, route, plages en arc, mer'),                                     # 6
    dict(kind='v', src=D('160500_0004'), ss=12.0, eq=DJI, montre='drone : mer turquoise, pointe rocheuse, plage'),  # 7
    dict(kind='v', src=D('160714_0011'), ss=0.0, eq=DJI, montre='drone : trois plages en arc l\'une après l\'autre'),  # 8
    dict(kind='p', src=DP(2547), move='in', amount=0.14, pfocus=(0.47, 0.42),
         montre='photo drone : Tidal River, maisons et camping derrière la longue plage', mot='Tidal'),   # 9
    dict(kind='v', src=D('160714_0011'), ss=8.0, eq=DJI, montre='drone : Squeaky Beach, sable blanc et vagues', mot='Squeaky'),  # 10
    dict(kind='v', src=D('161058_0016'), ss=4.0, eq=DJI, montre='drone : sable blanc en gros plan, vagues'),  # 11
    dict(kind='v', src=D('160839_0013'), ss=4.0, eq=DJI, montre='drone : plage en arc, vagues, ombres de nuages'),  # 12
    dict(kind='p', src=DP(2548), move='right', amount=0.10, pfocus=(0.4, 0.55),
         montre='photo drone : baie, plages, pointe rocheuse, îles au large'),                             # 13
    dict(kind='v', src=D('160923_0015'), ss=0.0, eq=DJI, montre='drone : la route qui traverse le parc', mot='route'),  # 14
    dict(kind='v', src=D('160610_0008'), ss=8.0, eq=DJI, montre='drone : pointe rocheuse et plage'),       # 15
    dict(kind='v', src=D('160812_0012'), ss=0.0, eq=DJI, montre='drone : pointe rocheuse, plage, mer turquoise'),  # 16
    dict(kind='v', src=D('160901_0014'), ss=2.0, eq=DJI_COUVERT, montre='drone : côte, vagues, plage, personne'),  # 17
    dict(kind='p', src=DP(2545), move='in', amount=0.10, pfocus=(0.35, 0.45),
         montre='photo drone : crête, île au large, longue plage'),                                         # 18
    dict(kind='v', src=D('161058_0016'), ss=0.0, eq=DJI, montre='drone : plage, dunes, baie au loin'),     # 19
    dict(kind='v', src=D('160500_0004'), ss=18.0, eq=DJI_COUVERT, montre='drone : côte et rangées de vagues'),  # 20
    dict(kind='v', src=D('160901_0014'), ss=10.2, eq=DJI, montre='drone : pointe rocheuse et plage en arc'),  # 21
    dict(kind='v', src=R3 + 'IMG_2523.mov', ss=0.0, eq=IPH, montre='jour 3 : Agnes Falls, cascade dans la roche', mot='cascade'),  # 22 teaser
    dict(kind='v', src=R3 + 'IMG_2535.mov', ss=0.0, eq=IPH, montre='jour 3 : pont métallique ancien sur la rivière (Sale)', mot='pont'),  # 23 fin
]
targets = [0, 0.2, 3.6, 7.2, 10.4, 14.4, 18.0, 22.2, 25.4, 29.4, 33.2, 37.6, 41.0, 45.0, 49.8, 52.8, 55.6, 59.0,
           61.8, 65.4, 70.2, 74.0, 78.2, 81.4]
trans = [('fade', 0.12), ('fade', 0.3), ('fade', 0.35), ('fade', 0.35), ('fade', 0.35), ('slideleft', 0.35),
         ('fade', 0.35), ('fade', 0.35), ('fade', 0.35), ('wipeup', 0.35), ('fade', 0.3), ('fade', 0.35),
         ('fade', 0.35), ('fade', 0.35), ('fade', 0.3), ('fade', 0.3), ('fade', 0.35), ('fade', 0.35),
         ('fade', 0.35), ('fade', 0.35), ('fade', 0.35), ('fadewhite', 0.4), ('slideleft', 0.35)]


def overlay():
    return [
        gfx.Vignette(),
        gfx.Title(0.5, 3.4, 'JOUR 2 · PARTIE 2/2', 'WILSONS\nPROM', y=330),
        gfx4.RealMap(3.8, 10.2, STOPS, 'JOUR 2', 'Phillip Island – Wilsons Prom', p_from=2, p_to=3, show_upto=3,
                     labels=LABELS),
        gfx.Banner(10.7, 13.9, 'WILSONS PROMONTORY', 'National Park'),
        gfx18.Engage(25.8, 28.4, 'like', sub='si t\'as les yeux qui brillent'),
        gfx.Banner(29.7, 32.8, 'TIDAL RIVER', 'Le camping du parc'),
        gfx.Banner(33.5, 36.4, 'SQUEAKY BEACH', 'Sable de quartz'),
        gfx7.SoundRings(36.4, 40.4, 540, 1150, 'LE SABLE QUI COUINE'),
        gfx18.Engage(43.1, 45.7, 'comment', sub='du sable qui chante ?'),
        gfx.Fact(46.0, 49.6, '1898', 'plus vieux parc national du Victoria', y=1250),
        gfx18.Engage(55.6, 58.2, 'follow', sub='la suite du road trip'),
        gfx18.Engage(65.4, 68.0, 'share', sub='à ton pote'),
        gfx4.Odometer(70.4, 73.8, 416, sub='Jour 2 · Phillip Island – Wilsons Prom', y=820, dur=2.4, start=186),
        gfx18.Engage(74.0, 76.6, 'save', sub='pour pas oublier'),
        gfx.EndCard(82.6, TOTAL, 'JOUR 3', 'une cascade et un pont vraiment spécial', y=620),
    ]


SFXE = [(0.3, 'whoosh_big/gust', 0.7), (0.5, 'swish/soft', 0.6), (3.6, 'whoosh_fast/crisp', 0.6),
        (10.7, 'swish/soft', 0.6), (29.7, 'swish/soft', 0.6), (33.5, 'swish/soft', 0.6),
        (36.4, 'ui_pop/soft', 0.5), (46.0, 'pro_pop_in/round', 0.7), (70.5, 'pro_typing_run/soft', 0.6),
        (77.6, 'whoosh_big/gust', 0.7), (81.2, 'whoosh_fast/crisp', 0.6), (82.4, 'riser/air', 0.6),
        (82.6, 'pro_pop_in/round', 0.6)]
BEDS = [(33.2, 41.0, 'vagues_plage', 0.25)]


def make_cover():
    os.makedirs(os.path.dirname(COVER), exist_ok=True)
    args = dict(hero=DP(2546), title='WILSONS PROM\nDU CIEL', day=2, part=2, parts=2, series='MELBOURNE → SYDNEY',
                date='7 déc. 2026', place='Wilsons Promontory - Victoria', insets=[], focus=(0.68, 0.5), km=416)
    c = Cover(**args); c.save(COVER); c.check(WD + '/out/MS_J2_P2_miniature_check.jpg')
    b = Cover(**args, bulle=True)   # mise en page propre à la grille Bulle
    b.save(COVER.replace('.jpg', '_bulle.jpg')); b.check(COVER.replace('.jpg', '_bulle_check.jpg'))


if __name__ == '__main__':
    if 'cover' in sys.argv:
        make_cover(); sys.exit()
    render(segs, trans, targets, TOTAL, overlay, WD + '/work_p2', WD + '/out/MS_J2_P2_rendu1.mp4', SFXE, beds=BEDS,
           only_overlay='overlay' in sys.argv)
