# Rendu final face cam, Melbourne-Sydney jour 2 (parties 1 et 2), sur le montage du premier rendu (base.mp4 inchangé).
# Usage : python3 montages/MS_J2_final.py P1|P2 prep   (détourage MatAnyone 2 + planche fond vert + orientation tête)
#         python3 montages/MS_J2_final.py P1|P2        (voix, sous-titres, face cam, mix, contrôles)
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

# Prise filmée chez lui, plus haut dans l'image que dans la voiture : cadrage décalé pour garder la casquette.
fc.CROP = 'crop=1080:1200:0:300,scale=540:600'
# Prises gardées : (début source, fin source, timecode montage = timecode du script, texte tel qu'il l'a dit).
# Bornes = phrases mesurées (voicecut.phrases). Écartés : « Merci » en fin de prise (P1, P2) ;
# P2 « Fin du jour 2. Quatre… » (79,5 s, phrase abandonnée) : reprise complète à 85,35 s gardée.
CLIPS = {
'P1': [
    (5.79, 8.15, 0.3, "Cette colonne de roche, c'est la mer qui l'a creusée."),
    (8.95, 11.98, 3.8, "Jour 2 de Melbourne – Sydney, on longe la côte."),
    (12.59, 16.19, 7.2, "Première étape, Eagles Nest, près d'Inverloch."),
    (16.87, 19.55, 11.2, "Et franchement, en arrivant, c'est grandiose, quoi."),
    (20.97, 23.84, 14.6, "Des falaises, des plateaux de roche, et des vagues partout."),
    (25.37, 26.78, 19.2, "Et là, l'aiguille."),
    (27.96, 32.18, 21.0, "C'est quand même fou de se dire que la mer creuse comme ça dans la roche, pour faire des colonnes comme ça."),
    (33.92, 35.65, 27.0, "Lâche un like si ça te met une claque à toi aussi."),
    (37.42, 42.67, 30.6, "Le truc fou, ici, en 1903, on a trouvé le premier os de dinosaure d'Australie."),
    (44.97, 47.26, 37.4, "T'aurais cherché des fossiles, toi ? Dis-le en commentaire."),
    (48.99, 50.88, 41.8, "Ensuite, direction Cape Liptrap."),
    (51.84, 54.45, 45.2, "Là, il y avait beaucoup de vent. Très très venteux."),
    (56.06, 57.90, 49.6, "Regarde la mer. Elle est déchaînée."),
    (58.85, 60.77, 52.6, "Abonne-toi pour suivre la route jusqu'à Sydney."),
    (62.71, 65.58, 56.0, "Et le phare, il éclaire la côte depuis 1913."),
    (67.00, 69.58, 60.0, "Il est quand même plutôt beau, malgré qu'il soit ancien."),
    (71.30, 73.22, 63.2, "Envoie la vidéo à ton pote qui a le mal de mer."),
    (74.48, 78.67, 66.4, "En 1870, la goélette Bertha a chaviré ici."),
    (79.96, 81.56, 70.8, "Un seul homme a atteint la rive vivant."),
    (82.66, 86.79, 73.4, "Sauvegarde la vidéo pour ton road trip. Tout ça, c'est sur la route de Wilsons Prom."),
    (88.81, 91.98, 78.6, "Et dans la partie 2, Wilsons Prom. Vu du ciel."),
    (93.00, 94.11, 82.4, "Une vue de malade mental."),
],
'P2': [
    (4.67, 7.54, 0.3, "Si tu dois faire un seul arrêt dans le coin, c'est celui-là."),
    (8.61, 11.15, 3.8, "Dernière étape du jour 2, Wilsons Promontory."),
    (12.75, 14.49, 7.4, "Le bout sud de l'Australie continentale."),
    (15.58, 18.99, 10.6, "Et franchement, c'est époustouflant. C'est un truc de dingue."),
    (20.35, 23.58, 14.6, "C'est ultra sauvage. Il n'y a pas beaucoup de villes à cet endroit-là."),
    (25.65, 27.99, 19.0, "Faire voler le drone ici, c'était extraordinaire."),
    (29.24, 30.74, 22.4, "Vraiment une vue de malade mental."),
    (32.62, 34.39, 25.6, "Lâche un cœur si toi aussi t'as les yeux qui brillent."),
    (36.06, 38.78, 29.6, "En bas, Tidal River, le camping du parc."),
    (39.85, 41.27, 33.4, "Et là, Squeaky Beach."),
    (42.14, 45.04, 35.6, "Son sable blanc couine quand tu marches dessus. C'est du quartz."),
    (46.20, 48.91, 40.6, "Tu savais que du sable pouvait chanter ? Dis-le en commentaire."),
    (50.25, 54.56, 44.8, "Le plus vieux parc national du Victoria, protégé depuis 1898."),
    (56.26, 58.59, 50.2, "Et sur la route, plein d'animaux traversent."),
    (60.06, 61.93, 52.9, "Pas le temps de les filmer, ils vont trop vite."),
    (63.44, 65.47, 55.6, "Abonne-toi pour pas rater la suite du road trip."),
    (67.02, 69.32, 59.0, "Des plages, des vagues, et personne."),
    (70.44, 73.28, 61.8, "Vraiment, Wilsons Prom, c'est à faire. C'est incroyable."),
    (74.01, 77.03, 65.4, "Envoie ça à ton pote qui croit que l'Australie, c'est que du désert."),
    (85.35, 87.86, 70.2, "Fin du jour 2. 416 bornes au compteur."),
    (88.36, 90.81, 74.0, "Enregistre la vidéo pour pas oublier Wilsons Prom."),
    (91.77, 93.98, 78.4, "Demain, une cascade au milieu de la forêt,"),
    (96.09, 98.51, 81.6, "et une ville avec un pont vraiment spécial."),
]}
# Face cam cachée : hook (plein écran à part) et lignes VO du script (voix seule) ; XHIDE : incrustation en bas.
def _hide(part):
    sp = importlib.util.spec_from_file_location('s', os.path.join(ROOT, 'montages', f'MS_J2_{part}', 'script.py'))
    m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    tcs = [t for t, _, _ in m.S] + [99]
    return [(0.0, 3.5)] + [(tcs[i] - 0.1, tcs[i + 1] - 0.1) for i, (_, md, _) in enumerate(m.S) if md == 'VO']
HIDE = {p: _hide(p) for p in ('P1', 'P2')}
SUBY = {'P1': [], 'P2': [(3.7, 10.3, 1380)]}   # P2 : sous la carte (face cam cachée)
XHIDE = {'P1': [], 'P2': [(3.7, 10.3), (36.3, 40.5)]}   # carte P2 ; anneaux « le sable qui couine » sur la zone face cam
PAD0, PAD1 = 0.08, 0.15
PART = sys.argv[1]
WD = os.path.join(TRAVAIL, 'ms_j2'); FCD = f'{WD}/fc{PART[1]}'; FACE = FCD + '/face'
WORK = f'{WD}/work_{PART.lower()}'; OUT = f'{WD}/out/MS_J2_{PART}_final.mp4'
sp = importlib.util.spec_from_file_location('plan', os.path.join(ROOT, 'montages', f'MS_J2_{PART}', 'plan.py'))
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
    def draw(self, base, t):
        if not any(a <= t < b for a, b in XHIDE[PART]): super().draw(base, t)
FCW = [(a, b) for a, b in FCW if not any(x <= a and b <= y for x, y in XHIDE[PART])]
els += [fc.FaceHook(FACE, HOOK[0], HOOK[1]), FaceCam(FACE, WIN, POSE), Subs(wds, yfn)]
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
print('INTELLIGIBLE', vc.check_intelligible(vo, OUT, WHISPER, 'Eagles Nest, Inverloch, Cape Liptrap, Bertha, Wilsons Prom, Tidal River, Squeaky Beach'))
segs = [dict(s) for s in mod.segs]
for s, a, d in zip(segs, starts, durs): s['dur'] = d
print('CHECK_MOTS', check_mots(mod, segs, starts, wds, OUT, WORK + '/mots_images.jpg'))
