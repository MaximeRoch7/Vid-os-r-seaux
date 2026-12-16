# Rendu final face cam, Melbourne-Sydney jour 1 (parties 1 et 2), sur le montage du premier rendu (base.mp4 inchangé).
# Usage : python3 montages/MS_J1_final.py P1|P2 prep   (détourage MatAnyone 2 + planche fond vert + orientation tête)
#         python3 montages/MS_J1_final.py P1|P2        (voix, sous-titres, face cam, mix, contrôles)
import os, sys, json, subprocess, importlib.util, re
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'kit', 'code'))
from engine import W, H, FPS, TRAVAIL, WHISPER
import gfx, facecam as fc, voicecut as vc, subplace, fixaudio
from gfx4 import finalize_preview
from rendu_final import check_mots, boxes_of
from prompteur import syllables

# Prises gardées : (début source, fin source, timecode montage, texte tel qu'il l'a dit, écrit proprement).
# Bornes = phrases mesurées (voicecut.phrases) ; écarté : « Et un petit peu de pingouins » (fin de P1, hors script).
CLIPS = {
'P1': [
    (2.53, 4.96, 0.30, "Des koalas en liberté, juste au-dessus de ma tête !"),
    (6.63, 10.42, 3.70, "Dernière partie de ma longue route : Melbourne – Sydney, avant les fêtes."),
    (11.40, 14.51, 8.60, "Jour 1 : Phillip Island et sa réserve de koalas."),
    (16.12, 17.74, 12.40, "En arrivant, c'est incroyable."),
    (18.77, 21.88, 14.40, "Je m'attendais à des enclos… mais non, ils sont en liberté !"),
    (23.74, 26.28, 19.40, "Avec les passerelles dans les arbres, on les approche de près."),
    (28.51, 30.65, 23.80, "Et la plupart du temps… ils dorment."),
    (31.94, 34.95, 26.25, "Ceux qui dorment, c'est pas fameux, mais en vrai, c'est toujours mignon."),
    (36.72, 38.94, 30.50, "Normal : il dort près de 20 heures par jour."),
    (41.18, 42.65, 33.80, "T'as vu la marque bleue à son oreille ?"),
    (43.97, 45.98, 36.00, "Si tu sais ce que c'est, dis-le en commentaire."),
    (47.47, 49.51, 38.80, "Mais le plus impressionnant, c'est quand ils bougent !"),
    (51.27, 54.87, 41.80, "Les voir grimper, passer d'une branche à l'autre, c'est trop bien, c'est incroyable."),
    (56.03, 57.94, 47.60, "Like la vidéo si toi aussi t'es fan des koalas."),
    (59.46, 61.93, 54.80, "Et celui-là… il me regarde droit dans les yeux."),
    (63.49, 65.31, 58.00, "Abonne-toi pour suivre la route jusqu'à Sydney."),
    (67.05, 69.74, 61.20, "Ensuite, Cowes, la ville principale de l'île."),
    (70.60, 72.55, 64.40, "Petite jetée normale, comme j'en ai déjà vu."),
    (74.22, 76.34, 67.60, "Envoie cette vidéo à quelqu'un qui rêve de voir les koalas."),
    (78.28, 81.28, 70.80, "Et dans la partie 2, des vagues qui sautent très haut,"),
    (82.53, 85.23, 74.20, "et une parade de manchots. Pas de pingouins !"),
    (86.37, 88.63, 77.20, "Enregistre la vidéo pour ton futur road trip en Australie."),
],
'P2': [
    (3.88, 5.63, 0.30, "Des vagues qui sautent plus haut que les rochers…"),
    (7.24, 9.76, 3.10, "et des petits manchots qui passent juste devant moi."),
    (11.03, 13.92, 6.00, "Partie 2 du jour 1 : direction The Nobbies."),
    (15.02, 17.62, 10.90, "Des bonnes vagues, des petites îles, des cailloux,"),
    (19.65, 20.75, 14.40, "et c'est quand même beau à voir."),
    (21.87, 24.04, 17.00, "Et là, des oiseaux gris un peu bizarres,"),
    (25.26, 26.81, 19.70, "j'avais aucune idée de ce que c'était."),
    (28.32, 31.70, 21.80, "Des oies de Cape Barren, presque disparues dans les années 50."),
    (32.93, 35.59, 26.00, "Encore aujourd'hui, une des oies les plus rares au monde."),
    (37.53, 39.16, 30.80, "Mais le plus beau, c'est les vagues."),
    (40.22, 44.40, 32.80, "Les voir s'écraser contre les rochers et sauter très haut, c'est incroyable, c'est trop beau."),
    (50.74, 53.75, 37.60, "À ton avis, c'est quoi qui fait les vagues ? Le vent ou la Lune ?"),
    (54.74, 57.20, 41.40, "Eh bien c'est le vent. La Lune, elle, s'occupe des marées."),
    (57.74, 60.98, 44.30, "Mais c'est quand même une dinguerie que ce soit la Lune qui fasse bouger l'océan."),
    (64.22, 65.61, 47.90, "Partage à quelqu'un qui ne le savait pas !"),
    (66.92, 69.67, 50.90, "Et qu'est-ce que serait Phillip Island sans la parade des manchots ?"),
    (71.10, 74.97, 54.60, "Une partie des images vient du parc, il donne un QR code pour télécharger les images."),
    (75.94, 77.94, 58.90, "Environ 40 000 manchots vivent sur l'île."),
    (80.14, 81.95, 61.40, "Incroyable de les voir passer juste devant nous."),
    (83.35, 85.01, 64.30, "C'est pas des pingouins, c'est des manchots !"),
    (86.62, 91.31, 66.40, "Le manchot vit au sud, il ne vole pas. Le pingouin, au nord, et il vole."),
    (92.26, 96.56, 71.40, "Quand il marche dans les cailloux, il se vautre par terre : ils n'ont pas de mains pour se retenir !"),
    (98.68, 100.70, 76.80, "Jour 1 : 186 km."),
    (102.64, 104.76, 79.20, "Like, abonne-toi et enregistre la vidéo."),
    (106.26, 107.77, 81.80, "Demain, un rocher géant,"),
    (108.84, 110.11, 83.60, "un phare au bout du monde…"),
    (111.65, 112.75, 85.20, "et je sors le drone !"),
]}
# Face cam cachée : hook (plein écran à part), phrases en voix seule (incrustation en bas, moment fort, teasing).
HIDE = {'P1': [(0.0, 3.5), (8.4, 12.2), (19.2, 22.5), (30.3, 33.6), (41.6, 47.4), (61.0, 64.2), (70.6, 76.9)],
        'P2': [(0.0, 5.8), (21.6, 28.9), (41.2, 44.1), (50.7, 53.9), (58.7, 62.0), (66.2, 71.2), (76.6, 79.0), (81.6, 99)]}
# Sous-titres forcés là où une incrustation occupe le centre (planche du 16 déc.) ; face cam masquée sous la carte.
SUBY = {'P1': [], 'P2': [(6.4, 10.8, 1380), (64.4, 70.4, 1010), (77.4, 81.6, 600)]}
XHIDE = {'P1': [], 'P2': [(6.5, 10.8)]}
PAD0, PAD1 = 0.08, 0.15
PART = sys.argv[1]
WD = os.path.join(TRAVAIL, 'ms_j1'); FCD = f'{WD}/fc{PART[1]}'; FACE = FCD + '/face'
WORK = f'{WD}/work_{PART.lower()}'; OUT = f'{WD}/out/MS_J1_{PART}_final.mp4'
sp = importlib.util.spec_from_file_location('plan', os.path.join(ROOT, 'montages', f'MS_J1_{PART}', 'plan.py'))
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
if PART == 'P2':     # questions-réponses sur les vagues et compteur décalés sur la voix réelle
    for e in els:
        if type(e).__name__ == 'Caption': e.t0, e.t1 = 41.5, 44.3
        if type(e).__name__ == 'Fact': e.t0, e.t1 = 58.9, 61.8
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
# son : nappes + bruitages du premier rendu (mix.wav, mêmes timecodes), baissés sous la voix
mix = WORK + '/mix_final.wav'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', WORK + '/mix.wav', '-i', vo, '-filter_complex',
                '[0:a]volume=0.55[bg];[1:a]asplit=2[v1][v2];[bg][v1]sidechaincompress=threshold=0.02:ratio=8:attack=20:release=400[bgd];'
                '[bgd][v2]amix=inputs=2:normalize=0', '-ar', '48000', '-ac', '2', '-t', f'{T:.3f}', mix], check=True)
sil = WORK + '/sil.wav'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo', '-t', f'{T:.3f}', sil], check=True)
finalize_preview(WORK, gfx.make_overlay(els), T, OUT, sil)
print('NIVEAU', fixaudio.fix(OUT, mix, T))
print('VOIX', vc.check_voice_intact(vo, OUT, T))
print('INTELLIGIBLE', vc.check_intelligible(vo, OUT, WHISPER, 'Phillip Island, Cowes, Nobbies, Cape Barren, koalas, manchots'))
segs = [dict(s) for s in mod.segs]
for s, a, d in zip(segs, starts, durs): s['dur'] = d
print('CHECK_MOTS', check_mots(mod, segs, starts, wds, OUT, WORK + '/mots_images.jpg'))
