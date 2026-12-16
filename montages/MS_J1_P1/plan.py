# Melbourne -> Sydney, jour 1, partie 1/2 : la réserve des koalas de Phillip Island, puis Cowes.
# Rushes dans rushes/J1_MEL_SYD/ (pièces jointes du chat), sorties dans travail/ms_j1/.
# Chaque segment porte `montre` : ce que l'image montre vraiment (regardé sur les images extraites).
import os, sys
K = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit', 'code')
sys.path.insert(0, os.path.abspath(K))
from rendu_lib import *
import gfx, gfx4, gfx13
from cover import Cover

R = os.path.join(RUSHES, 'J1_MEL_SYD') + '/'
WD = os.path.join(TRAVAIL, 'ms_j1')
COVER = WD + '/out/MS_J1_P1_miniature.jpg'


def V(n): return R + f'IMG_{n}.mov'
def M(n): return R + f'IMG_{n}.mp4'
def P(n): return R + f'IMG_{n}.jpg'


TOTAL = 82.0
segs = [
    dict(kind='cover', src=COVER, montre='miniature'),                                                   # 0
    dict(kind='p', src=P(2376), move='in', amount=0.10, pfocus=(0.5, 0.35),
         montre='selfie de lui, un koala dans l\'arbre au-dessus'),                                     # 1 hook
    dict(kind='v', src=V(2378), ss=0.0, eq=IPH, montre='koala qui grimpe, vu d\'en dessous'),           # 2
    dict(kind='p', src=P(2375), move='down', amount=0.10, montre='eucalyptus, koala caché (sous la carte)'),  # 3 carte
    dict(kind='v', src=V(2392), ss=0.5, eq=IPH, montre='koala sur une branche, passerelle derrière'),   # 4
    dict(kind='v', src=V(2393), ss=2.0, eq=IPH, montre='koala assis, passerelle en bois et grillage derrière'),  # 5
    dict(kind='p', src=P(2395), move='in', amount=0.10, pfocus=(0.45, 0.4),
         montre='koala qui dort contre un tronc, passerelle derrière'),                                 # 6
    dict(kind='v', src=V(2374), ss=0.5, eq=IPH, montre='koala endormi, tête contre le tronc'),          # 7
    dict(kind='p', src=P(2373), move='in', amount=0.12, pfocus=(0.4, 0.5), montre='koala endormi, gros plan'),  # 8
    dict(kind='p', src=P(2372), move='down', amount=0.10, montre='koala endormi, griffes sur le tronc'), # 9
    dict(kind='p', src=P(2385), crop=(0.25, 0.05, 0.85, 0.65), move='in', amount=0.15, pfocus=(0.55, 0.42),
         montre='koala de dos, gros plan sur la tête, marque bleue à l\'oreille', mot='bleue'),        # 10
    dict(kind='v', src=V(2377), ss=0.0, eq=IPH, montre='koala qui grimpe dans les branches'),           # 11
    dict(kind='v', src=V(2379), ss=0.0, eq=IPH, montre='koala qui grimpe, de face'),                    # 12
    dict(kind='v', src=M(2410), ss=2.0, eq=IPH, montre='koala qui marche le long d\'une branche'),      # 13
    dict(kind='v', src=V(2412), ss=0.0, eq=IPH, montre='koala qui monte le long d\'un tronc'),          # 14
    dict(kind='v', src=V(2413), ss=0.0, eq=IPH, montre='koala qui descend un tronc'),                   # 15
    dict(kind='v', src=V(2406), ss=4.0, eq=IPH, montre='koala assis sur une branche, regarde vers lui'),# 16
    dict(kind='p', src=P(2404), move='in', amount=0.10, pfocus=(0.5, 0.4), montre='koala assis, tourne la tête'),  # 17
    dict(kind='v', src=V(2415), ss=1.5, eq=IPH, montre='allée vers la jetée de Cowes, puis la plage'),  # 18
    dict(kind='p', src=P(2416), move='in', amount=0.08, pfocus=(0.4, 0.3), montre='panneau Welcome to Cowes Jetty'),  # 19
    dict(kind='v', src=V(2417), ss=0.0, eq=IPH, montre='sur la jetée de Cowes, puis l\'eau'),          # 20
    dict(kind='v', src=V(2449), ss=2.4, eq=IPH, montre='vague qui explose contre les rochers (Nobbies)'),  # 21 teasing
    dict(kind='v', src=R + 'PenguinParade_little_penguins.mov', ss=0.0,
         montre='manchots qui sortent de l\'eau sur la plage (vidéo du parc)'),                         # 22 teasing
    dict(kind='v', src=V(2398), ss=11.0, eq=IPH, montre='koala en gros plan qui grimpe'),               # 23 fin
]
targets = [0, 0.2, 3.4, 6.8, 11.6, 15.4, 19.0, 22.6, 26.0, 28.8, 33.6, 37.0, 40.4, 43.8, 47.8, 51.2, 54.6, 57.8,
           61.0, 64.4, 67.2, 70.6, 74.2, 77.6]
trans = [('fade', 0.12), ('fade', 0.3), ('slideleft', 0.35), ('fade', 0.4), ('fade', 0.35), ('fade', 0.35),
         ('fade', 0.4), ('fade', 0.35), ('fade', 0.35), ('fade', 0.35), ('wipeup', 0.35), ('fade', 0.3),
         ('fade', 0.3), ('fade', 0.3), ('fade', 0.3), ('fade', 0.35), ('fade', 0.35), ('slideleft', 0.35),
         ('fade', 0.35), ('fade', 0.35), ('fadewhite', 0.4), ('fade', 0.4), ('fadeblack', 0.4)]


def overlay():
    return [
        gfx.Vignette(),
        gfx.Title(0.5, 3.2, 'JOUR 1 · MELBOURNE – SYDNEY', 'KOALAS\nEN LIBERTÉ', y=330),
        gfx4.RealMap(6.9, 11.4, ['Melbourne, Victoria, Australia', 'Koala Conservation Reserve, Phillip Island'],
                     'JOUR 1', 'Melbourne – Phillip Island', labels=['Melbourne', 'Phillip Island']),
        gfx.Banner(11.9, 15.2, 'KOALA CONSERVATION RESERVE', 'Phillip Island'),
        gfx.Fact(19.3, 22.4, '800 m', 'de passerelles au milieu des arbres', y=1250, big_size=150),
        gfx13.EarthClock(29.0, 33.4, [(30.2, 20.0, 'SOMMEIL', '20 h sur 24')], title='UNE JOURNÉE\nDE KOALA', y=330),
        gfx.Banner(61.3, 64.2, 'COWES', 'La ville principale de l\'île'),
        gfx.EndCard(78.6, TOTAL, 'PARTIE 2', 'vagues, oies rares et manchots', y=620),
    ]


SFXE = [(0.3, 'whoosh_big/gust', 0.7), (0.5, 'swish/soft', 0.6), (6.6, 'whoosh_fast/crisp', 0.6),
        (11.9, 'swish/soft', 0.6), (19.3, 'pro_pop_in/round', 0.7), (29.0, 'ui_pop/soft', 0.6),
        (30.2, 'pro_impact/short', 0.6), (61.3, 'swish/soft', 0.6), (67.0, 'whoosh_fast/crisp', 0.6),
        (70.4, 'whoosh_big/gust', 0.7), (77.4, 'riser/air', 0.6), (78.6, 'pro_pop_in/round', 0.6)]
BEDS = [(70.6, 74.4, 'vagues_rochers', 0.35)]


def make_cover():
    os.makedirs(os.path.dirname(COVER), exist_ok=True)
    c = Cover(hero=P(2404), title='KOALAS\nEN LIBERTÉ', day=1, part=1, parts=2, series='MELBOURNE → SYDNEY', date='6 déc. 2026',
              place='Phillip Island - Victoria', insets=[P(2376)], focus=(0.5, 0.4))
    c.save(COVER); c.check(WD + '/out/MS_J1_P1_miniature_check.jpg')


if __name__ == '__main__':
    if 'cover' in sys.argv:
        make_cover(); sys.exit()
    render(segs, trans, targets, TOTAL, overlay, WD + '/work_p1', WD + '/out/MS_J1_P1_rendu1.mp4', SFXE, beds=BEDS,
           only_overlay='overlay' in sys.argv)
