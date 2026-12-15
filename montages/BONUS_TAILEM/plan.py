"""Vidéo bonus Old Tailem Town : construit le montage à partir d'arrets.py.
Durée de chaque arrêt = temps de lecture de sa voix off (2,6 mots/s + respiration), jamais moins que ses plans.
Les passages vidéo sont choisis sur la netteté mesurée (sharp.json, 4 mesures/s) : fenêtre la plus nette et la
moins bougée. Usage : python3 plan.py            -> premier rendu (sans voix ni sous-titres)
                       python3 plan.py --script -> script.md seul (timecodes)
                       python3 plan.py --overlay -> refait seulement l'incrustation"""
import os, sys, json, re, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'kit', 'code'))
sys.path.insert(0, HERE)
from engine import FPS, RUSHES
import gfx, gfx16
from cover import Cover
from rendu_long import render_long
import arrets as A

R = os.path.join(RUSHES, 'tailem') + '/'
INV = os.path.join(RUSHES, 'inv') + '/'      # ffprobe de chaque rush (IMG_NNNN.json)
WORK = os.path.join(RUSHES, 'work_bonus')
OUT = os.path.join(RUSHES, 'out')
IPH = 'eq=contrast=1.06:saturation=1.12'
DARKFIX = 'eq=contrast=1.06:saturation=1.12:brightness=0.05:gamma=1.3'  # IMG_1643, IMG_1645 trop sombres
MUSIC_GAIN = {'1795': 6.0, '1796': 2.5, '1805': 1.5}  # mesurés : -40, -34, -28 LUFS à l'origine
WPS = 2.45          # débit de lecture visé (mots par seconde)
TR_IN, TR_OUT = ('fade', 0.3), ('slideleft', 0.35)
SHARP = json.load(open(os.path.join(HERE, 'sharp.json'))) if os.path.exists(os.path.join(HERE, 'sharp.json')) else {}


def vlen(n):
    return float(json.load(open(f'{INV}IMG_{n}.json'))['format']['duration'])


def words(t):
    return len(re.findall(r"[\wÀ-ÿ'’-]+", t))


def best_ss(n, dur):
    """début de la fenêtre la plus nette (netteté moyenne, pénalité de mouvement), en évitant 0,3 s à chaque bout."""
    L = vlen(n); room = L - dur - 0.6
    if room <= 0: return 0.3 if L - dur >= 0.3 else 0.0
    m = SHARP.get(f'IMG_{n}')
    if not m: return 0.3 + room * 0.3
    sh, mo = m['sharp'], m['motion']
    k = max(1, int(dur * 4)); best, bs = 0.3, -1e9
    for i in range(int(0.3 * 4), int((0.3 + room) * 4) + 1):
        w = sh[i:i + k]; v = mo[i:i + k]
        if len(w) < k: break
        s = sum(w) / k - 4.0 * sum(v) / k
        if s > bs: bs, best = s, i / 4
    return best


def clip_spec(c):
    kind, rest = c[0], c[1:]
    keep = '!' in rest; rest = rest.replace('!', '')
    num, _, cap = rest.partition(':')
    return kind, num, (float(cap) if cap else None), keep


def allocate(stop):
    """durées affichées des plans d'un arrêt, total >= temps de voix."""
    specs = [clip_spec(c) for c in stop['clips']]
    need = words(stop['vo']) / WPS + 2.2 + (4.0 if stop.get('music') else 0)  # 2,2 s : respiration + regard
    d = []
    for k, n, cap, keep in specs:
        if k == 'f': d.append(2.2)
        elif k == 'p': d.append(3.0)
        else: d.append(min(2.5, (cap or vlen(n) - 0.6)))
    caps = [((cap or 99) if k == 'v' else 0) for k, n, cap, keep in specs]
    caps = [min(c, vlen(n) - 0.6) if k == 'v' else c for c, (k, n, _, _) in zip(caps, specs)]
    speed = 1.0
    for _ in range(200):                       # on rallonge les vidéos d'abord, puis photos, puis fiches
        if sum(d) >= need: break
        grow = [i for i, (k, *_) in enumerate(specs) if k == 'v' and d[i] < caps[i] - 0.05]
        if not grow:
            grow = [i for i, (k, *_) in enumerate(specs) if k == 'p' and d[i] < 5.0]
        if not grow:
            grow = [i for i, (k, *_) in enumerate(specs) if k == 'f' and d[i] < 4.5]
        if not grow and speed == 1.0 and any(k == 'v' for k, *_ in specs):   # ralenti léger (60 i/s d'origine)
            speed = 0.8; caps = [c / speed if specs[i][0] == 'v' else c for i, c in enumerate(caps)]; continue
        if not grow:
            print('  ! voix plus longue que les plans :', stop['lot'], round(need - sum(d), 1), 's'); break
        step = (need - sum(d)) / len(grow)
        for i in grow:
            lim = caps[i] if specs[i][0] == 'v' else (5.0 if specs[i][0] == 'p' else 4.5)
            d[i] = min(lim, d[i] + max(0.05, step))
    return specs, d, need, speed


def build():
    segs, targets, trans, ov, sfx, script = [], [], [], [gfx.Vignette()], [], []
    t = 0.0

    def add(seg, dur, tr):
        nonlocal t
        if segs: trans.append(tr)
        segs.append(seg); targets.append(round(t, 3)); t += dur

    # --- miniature ---
    os.makedirs(OUT, exist_ok=True)
    inset = f'{OUT}/inset_1680.jpg'  # image du cottage en bouse de vache, tirée du rush
    if not os.path.exists(inset):
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', '6', '-i', R + 'IMG_1680.MOV', '-frames:v', '1', '-vf', IPH, inset], check=True)
    cov = Cover(hero=R + 'IMG_1633.HEIC', title='OLD TAILEM\nTOWN', day=2, series='ADÉLAÏDE -> MELBOURNE',
                place='Vidéo bonus · Tailem Bend', insets=[],
                focus=(0.5, 0.45))
    cov.save(f'{OUT}/BONUS_TAILEM_miniature_bulle.jpg'); cov.check(f'{OUT}/BONUS_TAILEM_miniature_check.jpg')
    add(dict(kind='cover', src=f'{OUT}/BONUS_TAILEM_miniature_bulle.jpg', v=os.path.getmtime(f'{OUT}/BONUS_TAILEM_miniature_bulle.jpg')), 0.2, None)  # v : refaire si la miniature change

    # --- hook : trois aperçus (montrés en entier plus loin) ---
    h0 = t
    HK = [('1680', 3.6, 'UNE MAISON EN BOUSE DE VACHE'), ('1714', 4.0, 'UN RAMEUR DES JO DE 1924'),
          ('1658', 5.2, '70 TOMBES, PERSONNE DESSOUS')]   # calé sur les trois morceaux de la phrase du hook
    for j, (n, dj, cap) in enumerate(HK):
        add(dict(kind='v', src=f'{R}IMG_{n}.MOV', ss=best_ss(n, dj + 0.5), eq=IPH), dj, ('fade', 0.12 if j == 0 else 0.2))
        ov.append(gfx.Caption(t - dj + 0.25, t - 0.25, cap, y=1300))
        sfx.append((t - dj + 0.05, ('swish/soft', 'whoosh_fast/crisp', 'whoosh_fast/crisp')[j], 0.6))
    sfx.append((t - 0.1, 'whoosh_big/gust', 0.7))
    script.append(('HOOK', h0 + 0.1, A.HOOK, 'Face caméra non : voix off sur les trois aperçus.'))

    # --- intro ---
    i0 = t
    n_in = words(A.INTRO) / WPS + 1.0
    add(dict(kind='p', src=R + 'IMG_1633.HEIC', move='in', amount=0.10), n_in * 0.4, ('fadeblack', 0.35))
    add(dict(kind='p', src=R + 'IMG_1634.HEIC', move='right', amount=0.12), n_in * 0.3, TR_IN)
    add(dict(kind='p', src=R + 'IMG_1635.HEIC', move='in', amount=0.10, pfocus=(0.5, 0.4)), n_in * 0.3, TR_IN)
    ov.append(gfx.Title(i0 + 0.4, i0 + 4.6, 'VIDÉO BONUS · JOUR 2', 'OLD TAILEM\nTOWN', y=330))
    sfx += [(i0 + 0.4, 'swish/soft', 0.6)]
    script.append(('INTRO', i0 + 0.2, A.INTRO, ''))

    seen, n_ch = [], 0
    for st in A.TOUR:
        if st['type'] == 'map':
            lots = [l for l in st['lots'] if l in gfx16.TAILEM_LOTS]
            step = 0.3
            dur = max(words(st['vo']) / WPS + 1.4, 1.6 + step * len(lots) + 0.8)
            m0 = t + 0.4  # après le fondu au noir
            add(dict(kind='dark', color='181614'), dur, ('fadeblack', 0.4))
            ov.append(gfx16.TailemMap(m0 - 0.4, t + 0.3, [(1.2, lots)], seen=list(seen), sub=st['sub'], step=step))
            sfx.append((m0 - 0.4, 'whoosh_big/gust', 0.6))
            sfx += [(m0 - 0.4 + 1.2 + step * j, 'hover_tick/mid', 0.5) for j in range(len(lots))]
            script.append((f"CARTE · {st['sub']}", m0, st['vo'], 'Voix off sur la carte animée.'))
            seen += lots; n_ch += 1
            first = True
            continue
        specs, d, need, speed = allocate(st)
        s0 = t
        for j, ((k, n, cap, keep), dj) in enumerate(zip(specs, d)):
            tr = ('fadeblack', 0.4) if (j == 0 and first) else (TR_OUT if j == 0 else TR_IN)
            if k == 'v':
                eq = DARKFIX if n in ('1643', '1645') else IPH
                seg = dict(kind='v', src=f'{R}IMG_{n}.MOV', ss=round(best_ss(n, (dj + 0.5) * speed), 2), eq=eq)
                if speed != 1.0: seg['speed'] = speed
                if keep: seg['keep_audio'] = True; seg['audio_gain'] = MUSIC_GAIN.get(n, 1.0)
            else:
                seg = dict(kind='p', src=f'{R}IMG_{n}.HEIC', move='in' if k == 'f' else ('in', 'up', 'out')[j % 3],
                           amount=0.06 if k == 'f' else 0.12)
            add(seg, dj, tr)
        first = False
        dur = t - s0
        ov.append(gfx16.LotTag(s0 + 0.35, s0 + min(5.0, dur - 0.4), st['lot'], st['name'], st['info']))
        sfx += [(s0 - 0.05, ('swish/soft', 'whoosh_fast/crisp')[len(script) % 2], 0.5), (s0 + 0.35, 'pro_pop_in/round', 0.6)]
        script.append((f"{st['lot']} · {st['name']}", s0 + 0.4, st['vo'],
                       'Musique d\'origine gardée : laisser 4 s sans voix après la phrase.' if st.get('music') else ''))

    # --- fin ---
    e0 = t
    n_out = words(A.OUTRO) / WPS + 1.5
    add(dict(kind='card', src=R + 'IMG_1824.HEIC', tilt=-2.0), n_out * 0.55, ('fadeblack', 0.4))  # photos horizontales : en tirage
    add(dict(kind='card', src=R + 'IMG_1823.HEIC', tilt=2.0), n_out * 0.45 + 1.0, TR_IN)
    ov.append(gfx.EndCard(t - 4.5, t, 'ROAD TRIP', 'la suite vers Melbourne', y=620))
    sfx += [(t - 4.8, 'riser/air', 0.6)]
    script.append(('FIN', e0 + 0.3, A.OUTRO, ''))
    total = round(t + 0.3, 3)
    return segs, trans, targets, total, ov, sfx, script


def make_dark(o, s):
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'lavfi', '-i', f"color=c=0x{s['color']}:s=1080x1920:r={FPS}",
                    '-t', f"{s['dur']:.3f}", '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-pix_fmt', 'yuv420p',
                    o + '.mp4'], check=True)


def tc(x):
    return f'{int(x // 60):02d}:{x % 60:05.2f}'


def write_script(script, total):
    L = ['# Old Tailem Town — vidéo bonus : script de voix off', '',
         f'Durée : {tc(total)}. Débit visé : {WPS} mots/s (lecture posée). Lis d\'une traite, sans te soucier des '
         'timecodes : la voix est recalée phrase par phrase sur le montage.', '',
         '**Hook (3 premières secondes)** : « Dans ce village, il y a une maison en bouse de vache... » — ton de '
         'confidence, sourire audible, une respiration avant « et un cimetière », puis ralentir sur « où personne '
         'n\'est enterré ». Test : enregistre-le deux fois, réécoute sans l\'image ; garde la prise où tu as envie '
         'd\'entendre la suite.', '',
         'Tout est en voix off (pas de face caméra) : la visite se regarde, et la carte et les étiquettes portent '
         'déjà le repère visuel.', '']
    for name, t0, txt, note in script:
        L.append(f'**{tc(t0)} · {name}**  ')
        L.append(txt + (f'  \n_{note}_' if note else ''))
        L.append('')
    L += ['Silences voulus : 4 s après la phrase du hall (76) et de la radio (80), pour laisser entendre la musique '
          'd\'origine que tu as captée.', '']
    open(os.path.join(HERE, 'script.md'), 'w').write('\n'.join(L))


if __name__ == '__main__':
    segs, trans, targets, total, ov, sfx, script = build()
    write_script(script, total)
    print('segments', len(segs), 'durée', tc(total), 'mots', sum(words(s[2]) for s in script))
    if '--script' in sys.argv: sys.exit()
    out = f'{OUT}/BONUS_TAILEM_rendu1.mp4'
    if '--test' in sys.argv:   # premiers N segments seulement, pour tester la chaîne
        N = int(sys.argv[sys.argv.index('--test') + 1]); total = targets[N]
        segs, targets, trans = segs[:N], targets[:N], trans[:N - 1]
        sfx = [e for e in sfx if e[0] < total - 0.5]; out = f'{OUT}/test.mp4'
    os.makedirs(WORK, exist_ok=True)
    render_long(segs, trans, targets, total, gfx.make_overlay(ov), WORK, out, sfx,
                extra_kinds={'dark': make_dark}, overlay_only='--overlay' in sys.argv)
