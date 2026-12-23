# Rendu final face cam, Melbourne-Sydney jour 3 (partie unique), sur le montage du premier rendu (base.mp4 inchangé).
# Usage : python3 montages/MS_J3_final.py P1 prep   (détourage MatAnyone 2 + planche fond vert + orientation tête)
#         python3 montages/MS_J3_final.py P1        (voix, sous-titres, face cam, mix, contrôles)
import os, sys, json, subprocess, importlib.util, re
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'kit', 'code'))
from engine import W, H, FPS, TRAVAIL, WHISPER, sfx_path
import sfxcheck, gfx, gfx18, facecam as fc, voicecut as vc, subplace, fixaudio
from gfx4 import build_sfx
from rendu_final import LEAD
from gfx4 import finalize_preview
from rendu_final import check_mots, boxes_of
from prompteur import syllables

# Prise filmée chez lui : cadrage décalé pour garder la casquette.
fc.CROP = 'crop=1080:1200:0:360,scale=540:600'
# Prises gardées : (début source, fin source, timecode montage = timecode du script, texte tel qu'il l'a dit).
# Bornes = phrases mesurées (voicecut.phrases). Écartés : première prise de la dernière phrase (95,96 s) et
# « Je recommence la dernière phrase » (101,16 s) : reprise à 105,82 s gardée.
CLIPS = {
'P1': [
    (3.94, 7.06, 0.3, "Ce pont, une seule personne le faisait tourner à la main."),
    (8.01, 11.27, 3.9, "Jour 3 de Melbourne – Sydney, direction Agnes Falls."),
    (12.27, 13.76, 7.6, "Une petite cascade bien sympathique."),
    (14.99, 17.80, 10.0, "Je crois que c'est une des cascades avec le plus d'eau que j'ai vues jusqu'à maintenant."),
    (19.49, 23.53, 14.2, "Elle fait 59 mètres. Et Agnes, c'est la fille d'un éleveur du coin."),
    (25.02, 26.55, 19.2, "Lâche un like si t'as envie d'aller la voir."),
    (28.11, 30.28, 22.2, "Ensuite, Port Welshpool et sa Long Jetty."),
    (31.64, 33.73, 25.4, "J'allais dire une jetée comme on en a vu plein."),
    (34.37, 38.27, 28.8, "Mais non, celle-ci est hyper longue et regarde, elle est courbée."),
    (39.62, 42.38, 33.4, "762 mètres. Moi, je ne suis pas allé au bout."),
    (44.03, 46.25, 37.4, "Et toi, est-ce que tu irais ? Dis-le en commentaire."),
    (47.51, 51.75, 40.4, "Après, Lake Guyatt, et au milieu du lac, un îlot couvert d'ibis."),
    (52.49, 54.20, 45.6, "C'est trop marrant de les voir tous rassemblés là."),
    (55.61, 57.72, 48.6, "Leur surnom ici, les poulets des poubelles."),
    (59.67, 62.99, 52.0, "Enregistre la vidéo, c'est une bonne petite pause pour se dégourdir les jambes."),
    (64.68, 66.09, 56.8, "J'ai même vu un perroquet."),
    (67.74, 71.09, 59.2, "Et voilà le pont tournant de Sale, ouvert en 1883."),
    (72.84, 76.56, 63.9, "Il pivotait pour laisser passer les bateaux, jusqu'à 25 fois par jour."),
    (78.47, 80.45, 69.0, "C'est fou de se dire qu'on tournait des ponts à la main."),
    (82.41, 84.14, 72.3, "Envoie ça à ton pote qui a la flemme de tout."),
    (85.81, 88.21, 75.2, "Un seul arrêt à faire ce jour-là ? Agnes Falls."),
    (89.32, 91.64, 78.5, "Allez, 688 bornes au compteur."),
    (92.10, 94.09, 81.35, "Abonne-toi, on continue jusqu'à Sydney."),
    (105.82, 108.15, 84.0, "Demain, un pont perdu dans la forêt."),
]}
# Face cam cachée : hook (plein écran à part) et lignes VO du script (voix seule) ; XHIDE : incrustation en bas.
def _hide(part):
    sp = importlib.util.spec_from_file_location('s', os.path.join(ROOT, 'montages', f'MS_J3_{part}', 'script.py'))
    m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    tcs = [t for t, _, _ in m.S] + [99]
    return [(0.0, 3.5)] + [(tcs[i] - 0.1, tcs[i + 1] - 0.1) for i, (_, md, _) in enumerate(m.S) if md == 'VO']
HIDE = {p: _hide(p) for p in ('P1',)}
# hors cartes, panneaux écrits, cascade, ibis, îlot, schéma, archive, compteur et voiture (regardé plan par plan)
SUBY = {'P1': [(3.6, 7.3, 1360), (9.8, 14.0, 420), (15.4, 19.0, 1340), (19.0, 22.0, 680), (25.2, 28.6, 400), (33.2, 37.2, 960),
               (40.2, 42.6, 1360), (42.6, 45.4, 1250), (45.4, 48.4, 450), (51.8, 54.0, 640), (63.7, 68.8, 1340),
               (68.8, 72.1, 440), (78.3, 80.8, 1260), (80.8, 83.7, 700)]}
XHIDE = {'P1': []}
PAD0, PAD1 = 0.08, 0.15
PART = sys.argv[1]
WD = os.path.join(TRAVAIL, 'ms_j3'); FCD = f'{WD}/fc{PART[1]}'; FACE = FCD + '/face'
WORK = f'{WD}/work_{PART.lower()}'; OUT = f'{WD}/out/MS_J3_{PART}_final.mp4'
sp = importlib.util.spec_from_file_location('plan', os.path.join(ROOT, 'montages', f'MS_J3_{PART}', 'plan.py'))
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
    build_sfx(sfxcheck.plafonne([(t, f, g * 10 ** (up[i] / 20)) for i, (t, f, g, _) in enumerate(EV)], vo, 0.85), T, sfx)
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
    sfxcheck._cache.clear(); ok, rows = sfxcheck.check_sfx(OUT, [(t, n, vc._dur(sfx_path(f))) for t, f, _, n in EV], WORK + '/sfxcheck', stems=(vo, sfx, 0.85))
    print('BRUITAGES', 'OK' if ok else 'À REMONTER', *sfxcheck.lignes(rows), sep='\n  ')
    if ok: break
    UP = [min(18.0, u + (x['manque'] + 2 if not x['etat'].startswith('OK') else 0)) for u, x in zip(UP, rows)]
    make_mix(UP); print('NIVEAU', fixaudio.fix(OUT, mix, T))
assert ok, 'bruitages encore absents ou noyés après 3 essais : regarder les lignes BRUITAGES'
print('VOIX', vc.check_voice_intact(vo, OUT, T))
print('INTELLIGIBLE', vc.check_intelligible(vo, OUT, WHISPER, 'Agnes Falls, Port Welshpool, Long Jetty, Lake Guyatt, ibis, Sale, Melbourne – Sydney'))
segs = [dict(s) for s in mod.segs]
for s, a, d in zip(segs, starts, durs): s['dur'] = d
print('CHECK_MOTS', check_mots(mod, segs, starts, wds, OUT, WORK + '/mots_images.jpg'))
