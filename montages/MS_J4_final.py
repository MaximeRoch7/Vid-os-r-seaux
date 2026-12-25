# Rendu final face cam, Melbourne-Sydney jour 4 (partie unique), sur le montage du premier rendu (base.mp4 inchangé).
# Usage : python3 montages/MS_J4_final.py P1 prep   (détourage MatAnyone 2 + planche fond vert + orientation tête)
#         python3 montages/MS_J4_final.py P1        (voix, sous-titres, face cam, mix, contrôles)
import os, sys, json, subprocess, importlib.util, re
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'kit', 'code'))
from engine import W, H, FPS, TRAVAIL, WHISPER
import sfxcheck, gfx, gfx18, facecam as fc, voicecut as vc, subplace, fixaudio
from gfx4 import build_sfx
from rendu_final import LEAD
from gfx4 import finalize_preview
from rendu_final import check_mots, boxes_of
from prompteur import syllables

# Une seule prise, sans reprise : (début source, fin source, timecode montage, texte tel qu'il l'a dit).
# Bornes = phrases mesurées (voicecut.phrases).
CLIPS = {
'P1': [
    (2.90, 5.70, 0.3, "De l'eau à droite, de l'eau à gauche et moi au milieu !"),
    (6.61, 10.15, 3.8, "Jour 4 de Melbourne – Sydney, direction les silt jetties."),
    (11.10, 14.38, 7.6, "Quand j'ai vu la route se rétrécir, je me suis dit : il faut que je sorte le drone."),
    (17.12, 20.54, 12.6, "C'est la rivière qui a déposé toute cette terre, sur environ 8 kilomètres."),
    (22.29, 24.58, 17.4, "C'était ouf de rouler sur un petit lopin de terre comme ça."),
    (26.65, 28.65, 21.0, "Lâche un like si toi aussi, t'aurais sorti le drone."),
    (30.63, 31.84, 24.2, "Allez, on reprend la route."),
    (32.99, 36.00, 26.7, "Lakes Entrance, c'est juste une belle vue, mais ça vaut l'arrêt."),
    (37.14, 39.61, 30.4, "Et ce passage vers la mer, il a été creusé par l'homme."),
    (41.40, 44.86, 33.8, "Après, j'avais vu un petit pont sur Google. Bah go, j'y vais !"),
    (45.75, 49.59, 37.75, "Le voilà, le pont perdu dans la forêt. 247 mètres de long !"),
    (51.19, 56.52, 42.4, "En 1964, un train déraille ici. Trois wagons tombent et aucun blessé."),
    (57.85, 61.93, 48.1, "Passer le drone entre les poteaux ? Tranquille, je sais maîtriser mon drone."),
    (62.98, 65.02, 53.1, "Et toi, tu oserais ? Dis-le en commentaire."),
    (66.46, 68.06, 56.2, "On repart, direction la côte."),
    (69.19, 74.43, 58.59, "Cape Conran, c'est beau, hein ? Mais bon, des rochers, des vagues, c'est la côte, et voilà quoi."),
    (75.52, 77.30, 64.1, "Enregistre la vidéo si tu prépares ton road trip."),
    (79.14, 80.78, 67.0, "Dernier arrêt, juste à côté."),
    (82.11, 87.15, 69.51, "Sailors Grave, la tombe des marins. J'ai vu que le panneau, et personne n'est sûr de l'histoire."),
    (88.27, 89.94, 74.9, "Envoie ça à un pote qui aime les mystères."),
    (91.78, 94.08, 77.05, "Si t'as un seul arrêt à faire, les silt jetties."),
    (95.08, 97.00, 79.7, "Et ça y est, on a passé les mille bornes."),
    (98.40, 100.79, 82.6, "Abonne-toi, on continue jusqu'à Sydney."),
    (102.27, 103.80, 85.4, "Demain, on change d'État."),
]}
# Face cam cachée : hook (plein écran à part) et lignes VO du script (voix seule) ; XHIDE : incrustation en bas.
def _hide(part):
    sp = importlib.util.spec_from_file_location('s', os.path.join(ROOT, 'montages', f'MS_J4_{part}', 'script.py'))
    m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    tcs = [t for t, _, _ in m.S] + [99]
    return [(0.0, 3.5)] + [(tcs[i] - 0.1, tcs[i + 1] - 0.1) for i, (_, md, _) in enumerate(m.S) if md == 'VO']
HIDE = {p: _hide(p) for p in ('P1',)}
# hors carte, panneaux, cadre orange, schéma, compteur, voiture et lui (regardé plan par plan)
SUBY = {'P1': [(3.6, 7.3, 1360), (7.3, 10.0, 640), (10.0, 17.2, 400), (17.2, 20.7, 560), (20.7, 24.0, 740), (24.0, 26.2, 1300),
               (26.2, 30.1, 1360), (30.1, 37.3, 480), (37.3, 42.2, 760), (42.2, 47.9, 1060), (56.0, 58.3, 1300), (58.3, 63.8, 1360),
               (63.8, 66.8, 1030), (66.8, 69.0, 1300), (69.0, 71.6, 560), (71.6, 74.2, 500), (74.2, 76.8, 680), (76.8, 79.5, 690),
               (79.5, 82.4, 1360), (82.4, 85.1, 700), (85.1, 87.1, 1360)]}
XHIDE = {'P1': []}
PAD0, PAD1 = 0.08, 0.15
PART = sys.argv[1]
WD = os.path.join(TRAVAIL, 'ms_j4'); FCD = f'{WD}/fc{PART[1]}'; FACE = FCD + '/face'
WORK = f'{WD}/work_{PART.lower()}'; OUT = f'{WD}/out/MS_J4_{PART}_final.mp4'
sp = importlib.util.spec_from_file_location('plan', os.path.join(ROOT, 'montages', f'MS_J4_{PART}', 'plan.py'))
mod = importlib.util.module_from_spec(sp); sp.loader.exec_module(mod)
T = mod.TOTAL
C = [(s0 - PAD0, s1 + PAD1, tg - PAD0, tx) for s0, s1, tg, tx in CLIPS[PART]]
for a, b in zip(C, C[1:]):
    assert a[2] + a[1] - a[0] <= b[2] + 0.05, ('phrases qui se chevauchent au montage', a[3], b[3])
assert C[-1][2] + C[-1][1] - C[-1][0] <= T - 0.5, 'la dernière phrase finit trop près de la fin'
WIN = fc.windows(C, HIDE[PART])
HOOK = (0.2, C[0][2] + C[0][1] - C[0][0] + 0.25)

if 'prep' in sys.argv:
    fc.segment(FCD + '/vo.mkv', FACE, WIN, hook=(HOOK[0], HOOK[1], C[0][0] - (C[0][2] - HOOK[0])))
    print(fc.green_check(FACE, FCD + '/fond_vert.jpg'))
    fc.pose(FACE, FCD + '/pose.json')
    sys.exit()


def voice():
    """Voix posée : chaque prise à son timecode (même découpe que l'image), puis voix_propre."""
    raw = WORK + '/vo_raw.wav'
    ins, fl = [], []
    for k, (s0, s1, tg, _) in enumerate(C):
        ins += ['-ss', f'{s0:.3f}', '-t', f'{s1 - s0:.3f}', '-i', FCD + '/vo.wav']
        ms = int(round(tg * 1000)); fl.append(f'[{k}:a]afade=t=in:d=0.03,afade=t=out:st={s1 - s0 - 0.04:.3f}:d=0.04,adelay={ms}[a{k}]')
    fl.append(''.join(f'[a{k}]' for k in range(len(C))) + f'amix=inputs={len(C)}:normalize=0,apad=whole_dur={T:.3f}')
    subprocess.run(['ffmpeg', '-v', 'error', '-y'] + ins + ['-filter_complex', ';'.join(fl), '-ar', '48000', '-ac', '1',
                    '-t', f'{T:.3f}', raw], check=True)
    out = WORK + '/vo_final.wav'; fc.voix_propre(raw, out, T)
    return out


def words(track):
    """Texte propre de chaque prise, réparti sur les mots Whisper de la prise, puis calé sur la parole mesurée."""
    wj = json.load(open(FCD + '/words.json')); res = []
    for s0, s1, tg, tx in C:
        toks = []
        for t in tx.split():   # ponctuation française espacée (« ! », « : ») : collée au mot d'avant, jamais seule à l'écran
            if re.fullmatch(r'[!?:;…–]+', t) and toks: toks[-1] += ' ' + t
            else: toks.append(t)
        ws = [w for w in wj if s0 <= w['t0'] < s1]
        if len(ws) == len(toks):
            tt = [(w['t0'] - s0 + tg, w['t1'] - s0 + tg) for w in ws]
        else:      # nombre de mots différent : répartition par syllabes sur la plage de la prise
            a, b = (ws[0]['t0'], ws[-1]['t1']) if ws else (s0 + PAD0, s1 - PAD1)
            sy = [syllables(re.sub(r"[^\w'-]", '', t) or 'a') for t in toks]; acc = np.cumsum([0] + sy) / sum(sy)
            tt = [(a + (b - a) * acc[i] - s0 + tg, a + (b - a) * acc[i + 1] - s0 + tg) for i in range(len(toks))]
        res += [dict(w=t, t0=round(x, 3), t1=round(y, 3)) for t, (x, y) in zip(toks, tt)]
    return vc.align_words(res, track)


vo = voice()
wds = words(vo)
ok, rep = vc.check_sync(vo, wds); print('CHECK_SYNC', ok, rep)
json.dump(wds, open(WORK + '/mots_final.json', 'w'), ensure_ascii=False)
POSE = json.load(open(FCD + '/pose.json'))
els = mod.overlay()
manque = gfx18.cale(els, wds, LEAD)   # chaque appel démarre là où il est vraiment dit
print('APPELS NON DITS', manque)
# sous-titres au centre pendant chaque appel animé (en haut) : jamais sur l'icône ni sur sa légende
SUBY[PART] = SUBY[PART] + [(e.t0, e.t1 + 0.2, 960) for e in els if type(e).__name__ == 'Engage']
# sous-titres : au-dessus de la face cam (jamais sur lui), sinon au centre
FCW = [(a, b) for a, b, _ in WIN]
starts = [0, 0.2] + list(mod.targets[2:]); durs = [b - a for a, b in zip(starts, starts[1:] + [T])]
pos = subplace.plan_positions(WORK + '/base.mp4', starts, durs, overlay_boxes=boxes_of(els))
json.dump(pos, open(WORK + '/pos_final.json', 'w'))
def yfn(t):
    for a, b, y in SUBY[PART]:
        if a <= t < b: return y
    y = next((y for a, b, y in pos if a <= t < b), 960)
    return min(y, 960) if any(a <= t < b for a, b in FCW) else y
class Subs(gfx.Subs):
    def draw(self, base, t):
        if t >= HOOK[1] + 0.05 or t < 0.2: super().draw(base, t)   # hook : il parle en plein écran, sous-titres après
class FaceCam(fc.FaceCam):
    def __init__(self, *a):
        super().__init__(*a)   # épaules coupées par le bord de la prise : fondu sur les côtés
        self.fade[:, -70:] *= np.linspace(1, 0, 70); self.fade[:, :20] *= np.linspace(0, 1, 20)
    def draw(self, base, t):
        if not any(a <= t < b for a, b in XHIDE[PART]): super().draw(base, t)
FCW = [(a, b) for a, b in FCW if not any(x <= a and b <= y for x, y in XHIDE[PART])]
titre = [e for e in els if type(e).__name__ == 'Title']; els = [e for e in els if e not in titre]   # titre devant lui, pas derrière sa casquette
els += [fc.FaceHook(FACE, HOOK[0], HOOK[1]), *titre, FaceCam(FACE, WIN, POSE), Subs(wds, yfn)]
# son : nappes du premier rendu (amb.wav) baissées sous la voix ; bruitages (SFXE + son propre de chaque appel,
# comme run_part) jamais baissés sous la voix, sinon ils disparaissent (J2 P1 : appels inaudibles).
sfx = WORK + '/sfx_final.wav'
BOOST = {'follow': 1.8, 'share': 1.8}   # leurs fichiers sont ~10 dB plus faibles que ceux du like et du save
EV = [(t, f, g, os.path.basename(str(f))) for t, f, g in mod.SFXE] + \
     [(t, f, g * BOOST.get(e.kind, 1), e.kind + ':' + os.path.basename(f)) for e in els if isinstance(e, gfx18.Engage) for t, f, g in e.sfx()]
mix = WORK + '/mix_final.wav'
from sfxcheck import pre_norm
def make_mix(up):
    """up[i] = dB ajoutés au bruitage i (contrôle sfxcheck) ; plafond 0 dBFS par son géré par fixaudio ensuite."""
    build_sfx([(t, f, g * 10 ** (up[i] / 20)) for i, (t, f, g, _) in enumerate(EV)], T, sfx)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', WORK + '/amb.wav', '-i', vo, '-i', sfx, '-filter_complex',
                    '[0:a]volume=0.8[bg];[1:a]asplit=2[v1][v2];[bg][v1]sidechaincompress=threshold=0.02:ratio=8:attack=20:release=400[bgd];'
                    '[2:a]volume=0.85[s];[bgd][v2][s]amix=inputs=3:normalize=0', '-ar', '48000', '-ac', '2', '-t', f'{T:.3f}', mix], check=True)
    pre_norm(mix)
UP = [0.0] * len(EV)
make_mix(UP)
sil = WORK + '/sil.wav'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo', '-t', f'{T:.3f}', sil], check=True)
if not ('son' in sys.argv and os.path.exists(OUT)):   # « son » : refaire seulement le mix sur l'image déjà rendue
    finalize_preview(WORK, gfx.make_overlay(els), T, OUT, sil)
print('NIVEAU', fixaudio.fix(OUT, mix, T))
# bruitages mesurés dans le MP4 livré (voix séparée par Demucs) : un son absent ou noyé est remonté, puis on remesure
for essai in range(3):
    sfxcheck._cache.clear(); ok, rows = sfxcheck.check_sfx(OUT, [(t, n) for t, _, _, n in EV], WORK + '/sfxcheck', stems=(vo, sfx, 0.85))
    print('BRUITAGES', 'OK' if ok else 'À REMONTER', *sfxcheck.lignes(rows), sep='\n  ')
    if ok: break
    UP = [min(18.0, u + (x['manque'] + 2 if not x['etat'].startswith('OK') else 0)) for u, x in zip(UP, rows)]
    make_mix(UP); print('NIVEAU', fixaudio.fix(OUT, mix, T))
assert ok, 'bruitages encore absents ou noyés après 3 essais : regarder les lignes BRUITAGES'
print('VOIX', vc.check_voice_intact(vo, OUT, T))
print('INTELLIGIBLE', vc.check_intelligible(vo, OUT, WHISPER, 'Silt jetties, Lakes Entrance, Cape Conran, Sailors Grave, Melbourne – Sydney'))
segs = [dict(s) for s in mod.segs]
for s, a, d in zip(segs, starts, durs): s['dur'] = d
print('CHECK_MOTS', check_mots(mod, segs, starts, wds, OUT, WORK + '/mots_images.jpg'))
