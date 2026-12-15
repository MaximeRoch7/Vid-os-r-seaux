# Exemple réel : jour 8, partie 2. Plan de montage (segments, timecodes prévus, incrustations, bruitages). Utilisé par rendu_final.py (run_part).
# Rushes attendus dans rushes/j8/ du repo (téléchargés depuis le Drive), sorties dans travail/j8/.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rendu_lib import *
import gfx, gfx4, gfx8

R = os.path.join(RUSHES, 'j8') + '/'
J8 = os.path.join(TRAVAIL, 'j8')


def P(n):
    return R + f'photo_{n}.jpg'


DJ = R + 'DJI_madura.mp4'
TOTAL = 85.0
segs = [
    dict(kind='cover', src=J8 + '/out/J8_P2_miniature.jpg'),                        # 0 miniature
    dict(kind='v', src=R + 'IMG_1095.mov', ss=0.0, eq=IPH),                            # 1 hook blowhole
    dict(kind='p', src=P(12), move='in', amount=0.12, pfocus=(0.5, 0.48)),             # 2 panneau Caiguna
    dict(kind='p', src=P(13), move='down', amount=0.12),                               # 3 panneau explicatif
    dict(kind='p', src=P(15), move='in', amount=0.16, pfocus=(0.55, 0.62)),            # 4 le trou
    dict(kind='p', src=P(14), move='up', amount=0.12),                                 # 5 panneau grottes
    dict(kind='v', src=R + 'IMG_1097.mov', ss=0.0, speed=0.95, eq=IPH),                # 6 fin de la ligne droite
    dict(kind='stamp', src=P(17), tilt=-2.0),                                          # 7 tampon 90 Mile
    dict(kind='stamp', src=P(18), tilt=2.0),                                           # 8 tampon Eagles Nest
    dict(kind='v', src=DJ, ss=0.0, eq=DJI_COUVERT, focus=0.5),                                 # 9 drone route
    dict(kind='v', src=DJ, ss=6.3, eq=DJI_COUVERT, focus=0.45),                                # 10 drone + carte
    dict(kind='pano', src=P(19), dir=1),                                               # 11 Madura Pass photo
    dict(kind='v', src=DJ, ss=11.6, eq=DJI_COUVERT, focus=0.5),                                # 12 drone plaine
    dict(kind='pano', src=P(21), dir=-1),                                              # 13 camions
    dict(kind='stamp', src=P(24), tilt=-2.0),                                          # 14 tampon Brumby's Run
    dict(kind='pano', src=P(20), dir=1),                                               # 15 plaine
    dict(kind='stamp', src=P(25), tilt=2.0),                                           # 16 tampon Watering Hole
    dict(kind='pano', src=P(22), dir=-1),                                              # 17 plaine (météorite)
    dict(kind='pano', src=P(23), dir=1),                                               # 18 route (compteur)
    dict(kind='v', src=DJ, ss=19.0, eq=DJI_COUVERT, focus=0.5),                                # 19 fin + teasing
]
targets = [0, 0.2, 7.0, 10.2, 15.0, 19.0, 21.6, 27.2, 30.6, 34.0, 40.2, 45.2, 49.8, 55.4, 58.8, 62.4, 66.0, 69.6,
           74.0, 79.0]
trans = [('fade', 0.12), ('fadeblack', 0.35), ('slideleft', 0.35), ('fade', 0.4), ('fade', 0.35), ('wipeup', 0.4),
         ('slideleft', 0.35), ('slideleft', 0.35), ('fadewhite', 0.45), ('fade', 0.4), ('fade', 0.4), ('fade', 0.4),
         ('fade', 0.4), ('slideleft', 0.35), ('fade', 0.4), ('slideleft', 0.35), ('fade', 0.4), ('fade', 0.4),
         ('fadeblack', 0.4)]

HOLES_A = [('90 Mile Straight', 'Par 4', '263 m', 'Caiguna', 27.9), ('Eagles Nest', 'Par 4', '368 m', 'Cocklebiddy', 31.3)]
HOLES_B = [("Brumby's Run", 'Par 3', '125 m', 'Madura', 59.5)]
HOLES_C = [('Watering Hole', 'Par 3', '145 m', 'Mundrabilla', 66.7)]


def overlay():
    return [
        gfx.Vignette(),
        gfx.Title(0.6, 3.6, 'JOUR 8 · PARTIE 2/2', 'LE SOL\nQUI RESPIRE', y=330),
        gfx.Banner(7.4, 10.0, 'CAIGUNA BLOWHOLE', 'Plaine du Nullarbor'),
        gfx.Fact(10.8, 14.7, ' km/h', 'vent mesuré à l\'entrée d\'une grotte', y=1300, count=72, fmt='{:d}',
                 big_size=150),
        gfx.Caption(15.5, 18.8, 'Le karst calcaire le plus sec du monde', y=330, size=50),
        gfx.Caption(22.0, 26.9, 'Fin des 146,6 km de ligne droite', y=330, size=50),
        gfx8.StampCard(27.4, 34.0, HOLES_A, before=7, y=300),
        gfx.Fact(34.6, 39.9, '+45 min', 'un fuseau horaire non officiel', y=1250, big_size=170),
        gfx8.MapJ8(40.4, 45.1, 1.9, 4, 4),
        gfx.Banner(45.6, 49.6, 'MADURA PASS', 'Vue depuis le lookout'),
        gfx.Fact(50.3, 55.0, '1876', 'élevage de chevaux pour l\'armée des Indes', y=1250, big_size=170),
        gfx8.StampCard(59.0, 62.3, HOLES_B, before=9, y=300),
        gfx.Banner(62.8, 65.9, 'MUNDRABILLA', 'Fin de la journée'),
        gfx8.StampCard(66.2, 69.5, HOLES_C, before=10, y=300),
        gfx.Fact(70.0, 73.8, '12,4 t', 'la plus grosse météorite trouvée en Australie', y=1250, big_size=160),
        gfx4.Odometer(74.3, 78.9, 2570, start=1931, sub='+639 km aujourd\'hui', y=820, dur=2.6),
        gfx.EndCard(81.4, TOTAL, 'JOUR 9', 'direction la frontière', y=620),
    ]


SFXE = [(0.3, 'whoosh_big/gust', 0.7), (0.6, 'swish/soft', 0.6), (6.9, 'whoosh_fast/crisp', 0.6),
        (7.4, 'swish/soft', 0.6), (10.8, 'pro_pop_in/round', 0.7), (15.5, 'ui_pop/soft', 0.6), (21.5, 'whoosh_fast/crisp', 0.6),
        (22.0, 'ui_pop/soft', 0.5), (27.1, 'swipe/paper', 0.7), (30.5, 'swipe/paper', 0.7), (33.9, 'whoosh_big/gust', 0.7),
        (34.6, 'pro_impact/short', 0.7), (40.4, 'whoosh_fast/crisp', 0.6), (45.6, 'swish/soft', 0.6),
        (50.3, 'pro_pop_in/round', 0.7), (58.7, 'swipe/paper', 0.7), (62.8, 'swish/soft', 0.6), (65.9, 'swipe/paper', 0.7),
        (70.0, 'pro_pop_in/round', 0.7), (74.4, 'pro_typing_run/soft', 0.6), (78.9, 'whoosh_big/gust', 0.6),
        (81.0, 'riser/air', 0.6)]
for h in HOLES_A + HOLES_B + HOLES_C:
    SFXE += stamp_sfx(h[4])

if __name__ == '__main__':
    render(segs, trans, targets, TOTAL, overlay, J8 + '/work_p2', J8 + '/out/J8_P2_rendu1.mp4', SFXE,
           only_overlay=len(sys.argv) > 1)
