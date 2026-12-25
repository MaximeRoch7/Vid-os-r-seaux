# Exemple réel : jour 1 Adélaïde -> Melbourne, méthode face cam (27 nov. 2026).
# Fichiers de la partie attendus dans travail/j1/ : plan_j1.py (segs, TOTAL, SFXE, CLIPS des sons de rushes), gfx_j1.py
# (carte MapA1 du jour), vo.mkv + vo.wav (prises), voix posée vo_placed2.wav et mots alignés. Ces deux modules de la
# partie n'ont pas été gardés à l'époque : l'exemple montre l'enchaînement, il ne se relance pas tel quel.
# ===== prises gardées -> timecodes du montage =====
# Prises gardées (secondes dans vo.mkv = IMG_1844 puis IMG_1845) -> début voulu sur le montage
CLIPS = [  # (src0, src1, cible, texte)
    (0.91, 2.77, 0.35, "Aujourd'hui j'ai réveillé un monstre. Un vrai."),
    (5.69, 7.50, 4.70, "Mais avant ça, mes derniers jours à Adélaïde."),
    (12.51, 17.48, 12.60, "Réponse : un phalanger renard. Gros comme un chat, il ne sort que la nuit, et ici il est protégé."),
    (25.28, 27.00, 20.40, "Le lendemain matin, un loriquet arc-en-ciel."),
    (40.20, 42.30, 22.40, "Sa langue finit en pinceau pour boire le nectar des fleurs."),
    (50.01, 53.59, 26.10, "Dernier tour en ville, l'Adelaide Arcade, ouverte en 1885."),
    (65.45, 68.11, 29.90, "Un des premiers bâtiments d'Adélaïde éclairés à l'électricité."),
    (84.87, 89.76, 32.80, "Deux ans plus tard, le gardien meurt dans le générateur, et il hanterait encore les lieux. Tu y crois, toi ?"),
    (94.71, 97.33, 39.40, "Bon, compteur remis à zéro et cap sur Melbourne."),
    (99.58, 101.07, 42.30, "Et le monstre arrive bientôt, promis."),
    (104.96, 108.62, 44.80, "Premier arrêt, Mount Lofty, le sommet qui domine Adélaïde."),
    (114.41, 116.31, 48.70, "Cet obélisque rend hommage à Matthew Flinders."),
    (123.51, 125.45, 50.85, "C'est lui qui a repéré et baptisé ce lieu"),
    (127.19, 127.79, 53.10, "en 1802."),
    (133.50, 135.02, 54.70, "D'en haut, tout Adélaïde à tes pieds."),
    (138.31, 139.75, 56.60, "Enregistre la vidéo pour ton futur road trip."),
    (142.79, 144.93, 59.60, "Direction Murray Bridge et son monstre."),
    (151.94, 153.00, 65.20, "Le voilà, le Bunyip !"),
    (175.46, 177.69, 66.60, "Pour le peuple Ngarrindjeri, c'est le Mulyawonk."),
    (193.95, 196.23, 69.10, "Un pêcheur trop gourmand, transformé en mi-homme, mi-poisson."),
    (203.94, 205.80, 71.80, "Une légende pour que les enfants ne nagent jamais seuls."),
    (209.20, 210.24, 74.00, "Partage à ton pote trouillard !"),
    (215.22, 217.83, 77.60, "Le soir, une pizza peri peri chicken chez Jedz Pizzeria."),
    (220.40, 221.53, 80.50, "Dans la voiture, évidemment."),
    (224.19, 225.29, 81.90, "Like si toi aussi t'aimes les pizzas."),
    (237.02, 240.95, 83.40, "Abonne-toi parce que demain, un village pionnier, des pélicans et un homard géant."),
]
PAD0, PAD1 = 0.08, 0.15          # marge avant / après la parole mesurée (jamais dans une autre phrase)
HIDE = [(0.0, 4.4), (7.2, 20.25), (62.0, 77.4)]   # face cam cachée (hook = plein écran à part)
HOOK = (0.2, 2.95)
PRE, POST, BRIDGE = 0.5, 0.35, 0.9


# ===== rendu final face cam =====
import sys, os, json, subprocess
import numpy as np
K = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, K)
from engine import W, H, FPS, TRAVAIL
J1 = os.path.join(TRAVAIL, 'j1'); sys.path.insert(0, J1)
import plan_j1 as PJ
import gfx, gfx4, gfx6, gfx12
from gfx_j1 import MapA1
from rendu_lib import build_beds, build_clips
from gfx4 import build_sfx
import facecam as fc

T = PJ.TOTAL; WD = J1 + '/work'; OUT = J1 + '/out/J1_P1_final.mp4'
FACE = J1 + '/face'
WIN = fc.windows(CLIPS, HIDE, PRE, POST, BRIDGE)

if 'prep' in sys.argv:   # détourage (MatAnyone 2) + planche fond vert + orientation de la tête, une seule fois
    fc.segment(J1 + '/vo.mkv', FACE, WIN, hook=(HOOK[0], HOOK[1], CLIPS[0][0] - (CLIPS[0][2] - HOOK[0])))
    print(fc.green_check(FACE, J1 + '/fond_vert.jpg'))
    fc.pose(FACE, J1 + '/pose.json')
    sys.exit()
POSE = json.load(open(J1 + '/pose.json'))


def subs_y(t):
    for a, b, y in [(0.0, 2.35, 1330), (7.2, 12.4, 1250), (12.4, 20.2, 380), (20.2, 25.8, 600), (25.8, 29.4, 720),
                    (32.8, 39.2, 720), (39.2, 44.6, 1045), (59.4, 62.0, 1130), (62.0, 77.4, 1390), (77.4, 80.6, 580),
                    (83.0, 86.4, 860), (86.4, 99, 1045)]:
        if a <= t < b: return y
    return 960


def words():
    vo = json.load(open(J1 + '/words_vo_al.json'))
    r = json.load(open(J1 + '/r1601.words.json'))
    fixes = {"t'il": 'vois-t-y', 'ces': 'ce', 'trucs': 'truc'}
    rw = []
    for w in r:
        if w['w'] == 'vois': continue
        if w['w'] == 'qui': continue
        if w['w'] == '?' and rw: rw[-1]['w'] += ' ?'; rw[-1]['t1'] = w['t0']; continue
        w = dict(w); w['w'] = fixes.get(w['w'], w['w'])
        if w['w'] == 'coucher': w['w'] = 'coucher,'
        w['t0'] = round(w['t0'] + 7.2, 3); w['t1'] = round(min(w['t1'] + 7.2, 12.3), 3); rw.append(w)
    allw = sorted(vo + rw, key=lambda w: w['t0'])
    return allw


def overlay():
    return [
        gfx.Vignette(),
        fc.FaceHook(FACE, 0.2, 2.35, freeze=56),   # au-delà de l'image 56 il tourne la tête : image figée
        gfx.Title(4.6, 7.1, 'JOUR 1 · ADÉLAÏDE – MELBOURNE', 'DERNIERS JOURS\nÀ ADÉLAÏDE', y=330),
        gfx12.AnimalCard(12.8, 20.0, 'PHALANGER RENARD', 'Trichosurus vulpecula',
                         [(14.4, 'TAILLE', 'celle d\'un chat'), (15.6, 'VIE', 'nocturne'),
                          (17.1, 'STATUT', 'espèce protégée')], y=860),
        gfx.Banner(20.6, 24.8, 'LORIQUET ARC-EN-CIEL', 'Trichoglossus moluccanus'),
        gfx.Banner(26.1, 29.2, 'ADELAIDE ARCADE', 'Rundle Mall · depuis 1885'),
        gfx.Fact(34.2, 38.6, '1887', 'le gardien meurt dans le générateur', y=330, big_size=150),
        gfx4.Odometer(39.6, 41.9, 0, start=4938, sub='remis à zéro', y=640, dur=1.3),
        MapA1(41.9, 44.5),
        gfx.Banner(44.8, 48.2, 'MOUNT LOFTY SUMMIT', 'Adelaide Hills'),
        gfx.Fact(50.9, 54.6, '1802', 'Matthew Flinders baptise le sommet', y=330, big_size=150),
        gfx.Caption(54.9, 59.0, 'Adélaïde, vue du sommet', y=330),
        gfx.Banner(59.6, 62.4, 'MURRAY BRIDGE', 'Sturt Reserve · fleuve Murray'),
        gfx6.NameOrigin(67.4, 71.9, 'MULYAWONK', 'le Bunyip des Ngarrindjeri', 'se prononce « Moul-ya-wonk »', y=330),
        gfx.Fact(72.2, 77.0, '1972', 'Bertha sort de l\'eau pour les visiteurs', y=330, big_size=150),
        gfx.Banner(77.6, 80.6, 'JEDZ PIZZERIA', 'peri peri chicken'),
        gfx4.Odometer(83.2, 86.3, 77, start=0, sub='Jour 1 · 77,3 km', y=380, dur=1.8),
        gfx.EndCard(87.0, T, 'JOUR 2', 'pionniers, pélicans et homard géant', y=620),
        fc.FaceCam(FACE, WIN, POSE),
        gfx.Subs(words(), subs_y),
    ]


SFXE = [e for e in PJ.SFXE]
SFXE = [(t if t != 33.4 else 34.2, i, g) for t, i, g in SFXE]
SFXE = [(t if t != 65.4 else 67.4, i, g) for t, i, g in SFXE]
SFXE = [(t if t != 71.0 else 72.2, i, g) for t, i, g in SFXE]
SFXE = [(t if t != 48.6 else 50.9, i, g) for t, i, g in SFXE]
import importlib; importlib.reload(PJ)
CLIPS = [(t, s, ss, d, (5.0 if 'IMG_1601' in s else g), f) for t, s, ss, d, g, f in PJ.CLIPS]

if __name__ == '__main__':
    amb = WD + '/amb_f.wav'; build_beds([], T, amb); build_clips(CLIPS, T, amb)
    sfx = WD + '/sfx_f.wav'; build_sfx(SFXE, T, sfx)
    vo = J1 + '/vo_placed2.wav'
    mix = WD + '/mix_f.wav'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', amb, '-i', sfx, '-i', vo, '-filter_complex',
                    '[1:a]volume=0.8[s];[0:a][s]amix=inputs=2:normalize=0[bg];[2:a]asplit=2[v1][v2];'
                    '[bg][v1]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=300[bgd];'
                    '[bgd][v2]amix=inputs=2:normalize=0', '-ar', '48000', '-ac', '2', mix], check=True)
    if len(sys.argv) > 1 and sys.argv[1] == 'audio': sys.exit()
    fn = gfx.make_overlay(overlay())
    n = int(round(T * FPS))
    cmd = ['ffmpeg', '-y', '-v', 'error', '-i', WD + '/base.mp4', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}',
           '-r', str(FPS), '-i', '-', '-i', mix, '-filter_complex', '[0:v][1:v]overlay=0:0:format=auto,format=yuv420p[v]',
           '-map', '[v]', '-map', '2:a', '-c:v', 'libx264', '-preset', 'slow', '-crf', '20', '-maxrate', '8500k', '-bufsize', '17M',
           '-profile:v', 'high', '-level:v', '4.1', '-g', '60', '-r', str(FPS), '-color_primaries', 'bt709',
           '-color_trc', 'bt709', '-colorspace', 'bt709', '-c:a', 'aac', '-b:a', '192k', '-ac', '2', '-ar', '48000',
           '-movflags', '+faststart', '-t', f'{T:.3f}', OUT]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(fn(i / FPS).tobytes())
        if i % 300 == 0: print('frame', i, flush=True)
    p.stdin.close(); p.wait()
    print('OK', p.returncode)
