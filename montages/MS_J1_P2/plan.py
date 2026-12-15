# Melbourne -> Sydney, jour 1, partie 2/2 : les Nobbies (oies de Cape Barren, vagues), puis la parade des manchots.
# Rushes dans rushes/J1_MEL_SYD/, sorties dans travail/ms_j1/. Vidéos et photos « Penguin... » et IMG_2459 à 2472 :
# images du parc (Phillip Island Nature Parks), offertes pour être partagées sur les réseaux.
import os, sys
K = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit', 'code')
sys.path.insert(0, os.path.abspath(K))
from rendu_lib import *
import gfx, gfx4, gfx12, gfx17
from cover import Cover

R = os.path.join(RUSHES, 'J1_MEL_SYD') + '/'
J2 = os.path.join(RUSHES, 'J2_MEL_SYD') + '/'   # teasing : rushes du lendemain
WD = os.path.join(TRAVAIL, 'ms_j1')
COVER = WD + '/out/MS_J1_P2_miniature.jpg'


def V(n): return R + f'IMG_{n}.mov'
def M(n): return R + f'IMG_{n}.mp4'
def P(n): return R + f'IMG_{n}.jpg'
def PK(n): return R + n + '.mov'


TOTAL = 88.5
segs = [
    dict(kind='cover', src=COVER, montre='miniature'),                                                   # 0
    dict(kind='v', src=V(2449), ss=2.4, eq=IPH, montre='vague qui explose contre les rochers'),         # 1 hook
    dict(kind='v', src=PK('PenguinParade'), ss=0.0, montre='plage au coucher du soleil, manchots qui arrivent (parc)'),  # 2
    dict(kind='p', src=P(2418), move='down', amount=0.10, montre='panorama des Nobbies, passerelle (sous la carte)'),  # 3
    dict(kind='v', src=V(2427), ss=0.0, eq=IPH, montre='côte des Nobbies, rocher rond au large'),       # 4
    dict(kind='p', src=P(2433), move='in', amount=0.08, montre='rochers noirs, îlot rond, ciel gris'),   # 5
    dict(kind='v', src=V(2421), ss=0.0, eq=IPH, montre='deux oies grises qui broutent'),                # 6
    dict(kind='v', src=V(2422), ss=3.0, eq=IPH, montre='oie grise qui marche vers lui'),                # 7
    dict(kind='p', src=P(2420), move='in', amount=0.12, pfocus=(0.45, 0.35), montre='oie de face, bec vert'),  # 8
    dict(kind='v', src=V(2425), ss=1.0, eq=IPH, montre='pie noire et blanche au sol'),                  # 9
    dict(kind='v', src=M(2441), ss=4.0, montre='vagues turquoise sur les rochers'),                     # 10
    dict(kind='v', src=V(2442), ss=2.0, eq=IPH, montre='vagues blanches sur les rochers noirs'),        # 11
    dict(kind='v', src=V(2446), ss=4.0, eq=IPH, montre='vague qui passe par-dessus un rocher plat'),    # 12
    dict(kind='v', src=V(2448), ss=1.0, eq=IPH, montre='crique, eau blanche, rochers noirs'),           # 13
    dict(kind='v', src=V(2451), ss=4.0, eq=IPH, montre='grotte, gerbe d\'eau'),                         # 14
    dict(kind='v', src=V(2449), ss=3.0, eq=IPH, montre='vague qui explose dans la crique'),             # 15
    dict(kind='v', src=PK('PenguinParade'), ss=4.0, montre='plage au crépuscule, manchots en groupe (parc)'),  # 16
    dict(kind='v', src=V(2473), ss=1.0, eq=IPH, montre='manchots sur un chemin, de nuit'),              # 17
    dict(kind='v', src=PK('PenguinParade_PP_little_penguins'), ss=1.0, montre='manchots qui marchent (parc)'),  # 18
    dict(kind='v', src=V(2477), ss=3.0, eq=IPH, montre='manchots qui courent sur le chemin, de nuit'),  # 19
    dict(kind='v', src=V(2474), ss=1.0, eq=IPH, montre='un manchot de dos, tout près'),                 # 20
    dict(kind='p', src=P(2462), move='in', amount=0.10, montre='trois manchots sur l\'herbe (photo du parc)'),  # 21
    dict(kind='v', src=PK('Penguin-Interaction'), ss=2.0, montre='manchots qui se bousculent (parc)'),  # 22
    dict(kind='v', src=PK('PenguinParade_PenguinsPlus'), ss=2.0, montre='manchots qui passent sous la passerelle (parc)'),  # 23
    dict(kind='p', src=P(2461), move='in', amount=0.12, pfocus=(0.5, 0.58), montre='file de manchots sur la plage (parc)'),  # 24
    dict(kind='v', src=J2 + 'IMG_2485.mov', ss=10.5, eq=IPH, montre='Eagles Nest : rocher en aiguille au bord de la mer (jour 2)'),  # 25 teasing
    dict(kind='v', src=J2 + 'IMG_2501.mp4', ss=12.5, montre='phare blanc du cap Liptrap, ciel bleu (jour 2)'),  # 26 teasing
    dict(kind='v', src=J2 + 'DJI_0004.mp4', ss=15.0, eq=DJI, montre='vue de drone : côte de Wilsons Promontory, mer turquoise (jour 2)'),  # 27 fin
]
targets = [0, 0.2, 3.4, 6.4, 10.8, 14.2, 17.4, 21.0, 24.6, 28.6, 30.6, 34.0, 37.6, 41.2, 44.6, 47.6, 50.6, 54.4,
           57.6, 61.0, 64.4, 67.4, 70.4, 74.0, 77.4, 81.6, 83.3, 85.0]
trans = [('fade', 0.12), ('fadeblack', 0.35), ('slideleft', 0.35), ('fade', 0.4), ('fade', 0.35), ('fade', 0.35),
         ('fade', 0.35), ('fade', 0.35), ('slideleft', 0.35), ('fade', 0.35), ('fade', 0.3), ('fade', 0.3),
         ('fade', 0.3), ('fade', 0.3), ('fade', 0.3), ('fadeblack', 0.45), ('fade', 0.35), ('fade', 0.35),
         ('fade', 0.35), ('fade', 0.35), ('fade', 0.35), ('fade', 0.35), ('fade', 0.35), ('fade', 0.35),
         ('fadeblack', 0.4), ('slideleft', 0.3), ('fade', 0.3)]


def overlay():
    return [
        gfx.Vignette(),
        gfx.Title(0.5, 3.2, 'JOUR 1 · PARTIE 2/2', 'VAGUES\nET MANCHOTS', y=330),
        gfx4.RealMap(6.6, 10.6, ['Cowes, Victoria, Australia', 'The Nobbies, Victoria, Australia'], 'JOUR 1',
                     'Cowes – Nobbies', labels=['Cowes', 'Nobbies']),
        gfx.Banner(11.0, 14.0, 'THE NOBBIES', 'Phillip Island'),
        gfx12.AnimalCard(21.2, 27.8, 'OIE DE CAPE BARREN', 'Cereopsis novaehollandiae',
                         [(22.0, 'ANNÉES 1950', 'quasi disparue'), (23.6, 'PHILLIP ISLAND', '2 939 en 2025')],
                         status=(25.2, 'UNE DES OIES LES PLUS RARES')),
        gfx.Caption(38.0, 44.2, 'Les vagues : le vent · Les marées : la Lune', y=330, size=48),
        gfx.Banner(50.9, 54.2, 'PENGUIN PARADE', 'Chaque soir, au coucher du soleil'),
        gfx.Fact(57.9, 60.8, '', 'manchots vivent sur l\'île', y=1250, count=40000, fmt='{:,d}',
                 big_size=160),
        gfx17.VersusCard(64.6, 70.2, 'MANCHOT', 'PINGOUIN', [(65.4, 'HÉMISPHÈRE', 'SUD', 'NORD'),
                                                             (66.8, 'IL VOLE ?', 'NON', 'OUI')], win=(68.2, 0)),
        gfx4.Odometer(77.6, 81.4, 186, sub='Jour 1 · Melbourne – Phillip Island', y=820, dur=2.4),
        gfx.EndCard(85.4, TOTAL, 'JOUR 2', 'un rocher géant, un phare et le drone', y=620),
    ]


SFXE = [(0.3, 'whoosh_big/gust', 0.7), (0.5, 'swish/soft', 0.6), (6.4, 'whoosh_fast/crisp', 0.6),
        (11.0, 'swish/soft', 0.6), (21.2, 'ui_pop/soft', 0.6), (22.0, 'pro_pop_in/round', 0.5),
        (23.6, 'pro_pop_in/round', 0.5), (25.2, 'pro_impact/short', 0.6), (38.0, 'ui_pop/soft', 0.5),
        (50.9, 'swish/soft', 0.6), (57.9, 'pro_pop_in/round', 0.7), (64.6, 'ui_pop/soft', 0.6),
        (65.4, 'pro_pop_in/round', 0.5), (66.8, 'pro_pop_in/round', 0.5), (68.2, 'pro_impact/short', 0.6),
        (77.7, 'pro_typing_run/soft', 0.6), (81.6, 'whoosh_big/gust', 0.6), (83.3, 'swish/soft', 0.5), (85.0, 'riser/air', 0.6)]
BEDS = [(0.2, 3.4, 'vagues_rochers', 0.35), (30.6, 50.6, 'vagues_rochers', 0.30), (50.6, 54.4, 'vagues_plage', 0.25)]


def make_cover():
    os.makedirs(os.path.dirname(COVER), exist_ok=True)
    c = Cover(hero=P(2459), title='LA PARADE\nDES MANCHOTS', day=1, part=2, parts=2, series='MELBOURNE → SYDNEY', date='6 déc. 2026',
              place='Phillip Island - Victoria', insets=[P(2447)], focus=(0.42, 0.5), km=186)
    c.save(COVER); c.check(WD + '/out/MS_J1_P2_miniature_check.jpg')


if __name__ == '__main__':
    if 'cover' in sys.argv:
        make_cover(); sys.exit()
    render(segs, trans, targets, TOTAL, overlay, WD + '/work_p2', WD + '/out/MS_J1_P2_rendu1.mp4', SFXE, beds=BEDS,
           only_overlay='overlay' in sys.argv)
