"""Rendu d'une vidéo longue (vidéo bonus, plusieurs minutes) avec le kit : mêmes segments, transitions,
étalonnage et export que rendu_lib.render, mais
- assemblage par blocs (un seul graphe xfade de 200 entrées ne tient pas) puis raccord des blocs ;
- segments mis en cache (un segment déjà rendu avec les mêmes réglages n'est pas refait) ;
- bruitages mixés en numpy (un fichier par son, posé autant de fois que nécessaire) ;
- son d'origine gardé seulement sur les segments marqués keep_audio=True (rush désigné par l'utilisateur).
Les débuts de segments sont identiques à ceux d'engine.assemble (même calcul d'offsets xfade)."""
import os, json, subprocess, hashlib
import numpy as np
import soundfile as sf
from engine import W, H, FPS, run, seg_video, seg_photo, seg_pano, seg_card
from build2 import plan
from cover import seg_cover
import fixaudio

SR = 48000


def starts_of(segs, tr):
    st, acc = [0.0], segs[0]['dur']
    for i in range(1, len(segs)):
        td = tr[i - 1][1] if tr[i - 1][0] != 'cut' else 1 / FPS
        off = acc - td; st.append(off); acc = off + segs[i]['dur']
    return st, acc


def _key(s):
    return hashlib.md5(json.dumps({k: v for k, v in s.items() if k not in ('name', 'audio')}, sort_keys=True,
                                  default=str).encode()).hexdigest()[:12]


def _small(src, workdir, side=2400):
    """photo réduite (2400 px de grand côté, assez pour un zoom de 1,5x en 1080x1920), orientation appliquée :
    seg_photo redimensionne la source à chaque image, une photo de 36 Mpx coûte une minute par segment."""
    from engine import load
    out = os.path.join(workdir, 'ph_' + os.path.basename(src).rsplit('.', 1)[0] + f'_{side}.jpg')
    if not os.path.exists(out):
        im = load(src); im.thumbnail((side, side)); im.save(out, quality=95)
    return out


def _ok(f, dur):
    """segment en cache utilisable : présent et de la bonne durée (un rendu interrompu laisse un fichier tronqué)."""
    if not os.path.exists(f): return False
    d = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f],
                       capture_output=True, text=True).stdout.strip()
    return bool(d) and abs(float(d) - dur) < 0.1


def make_segments(segs, workdir, extra_kinds=None):
    for i, s in enumerate(segs):
        s['name'] = f's{i:03d}_{_key(s)}'; o = os.path.join(workdir, s['name']); k = s['kind']
        s['audio'] = False
        if _ok(o + '.mp4', s['dur']) and (not s.get('keep_audio') or os.path.exists(o + '.wav')):
            s['audio'] = bool(s.get('keep_audio')); continue
        if k == 'cover':
            seg_cover(o, s['src'], s['dur'])
        elif k == 'v':
            s['audio'] = seg_video(o, s['src'], s.get('ss', 0), s['dur'], s.get('speed', 1), s.get('gain', 1.0),
                                   not s.get('keep_audio'), s.get('eq'), s.get('focus', 0.5), s.get('zoom', 1.0),
                                   s.get('focusy', 0.5))
        elif k == 'p':
            seg_photo(o, _small(s['src'], workdir), s['dur'], s.get('move', 'in'), s.get('crop'), s.get('amount', 0.12),
                      s.get('pfocus', (0.5, 0.5)))
        elif k == 'pano':
            seg_pano(o, s['src'], s['dur'], s.get('dir', 1), s.get('crop'))
        elif k == 'card':
            seg_card(o, _small(s['src'], workdir), s['dur'], s.get('crop'), s.get('tilt', -2.5), s.get('bg'))
        elif extra_kinds and k in extra_kinds:
            extra_kinds[k](o, s)
        else:
            raise ValueError(k)
        print('seg', i, k, round(s['dur'], 2), flush=True)


def _xfade(files, durs, trs, out):
    ins, fc, cur, acc = [], [], '[0:v]', durs[0]
    for f in files: ins += ['-i', f]
    for i in range(1, len(files)):
        tt, td = trs[i - 1]
        if tt == 'cut': tt, td = 'fade', 1 / FPS
        off = acc - td
        fc.append(f'{cur}[{i}:v]xfade=transition={tt}:duration={td:.3f}:offset={off:.3f}[x{i}]')
        cur = f'[x{i}]'; acc = off + durs[i]
    if len(files) == 1:
        fc.append('[0:v]null[x0]'); cur = '[x0]'
    fc.append(f'{cur}format=yuv420p[vout]')
    run(['ffmpeg', '-y', '-v', 'error'] + ins + ['-filter_complex', ';'.join(fc), '-map', '[vout]',
         '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', out])
    return acc


def assemble_long(segs, tr, workdir, chunk=18):
    blocks, bdur, btr = [], [], []
    for b0 in range(0, len(segs), chunk):
        idx = list(range(b0, min(len(segs), b0 + chunk)))
        f = os.path.join(workdir, f'block{b0 // chunk:02d}.mp4')
        d = _xfade([os.path.join(workdir, segs[i]['name'] + '.mp4') for i in idx], [segs[i]['dur'] for i in idx],
                   [tr[i - 1] for i in idx[1:]], f)
        blocks.append(f); bdur.append(d)
        if b0: btr.append(tr[b0 - 1])
        print('block', len(blocks), round(d, 2), flush=True)
    return _xfade(blocks, bdur, btr, os.path.join(workdir, 'base.mp4'))


def _load(p):
    a, sr = sf.read(p, always_2d=True, dtype='float32')
    if a.shape[1] == 1: a = np.repeat(a, 2, 1)
    assert sr == SR, (p, sr)
    return a[:, :2]


def mix_audio(segs, starts, total, sfx_events, sfx_lib, out, keep_gain=1.0, sfx_gain=0.8):
    n = int(round(total * SR)); mix = np.zeros((n, 2), np.float32)
    for s, st in zip(segs, starts):
        if not s.get('audio'): continue
        a = _load(os.path.join(os.path.dirname(out), s['name'] + '.wav')) * keep_gain * s.get('audio_gain', 1.0)
        fi, fo = int(0.35 * SR), int(0.45 * SR)
        a[:fi] *= np.linspace(0, 1, fi)[:, None]; a[-fo:] *= np.linspace(1, 0, fo)[:, None]
        i0 = int(st * SR); a = a[:max(0, n - i0)]; mix[i0:i0 + len(a)] += a
    cache = {}
    for t, sid, g in sfx_events:
        if sid not in cache: cache[sid] = _load(os.path.join(sfx_lib, sid.replace('/', '_') + '.wav'))
        a = cache[sid] * g * sfx_gain; i0 = int(t * SR)
        if i0 >= n: continue
        a = a[:n - i0]; mix[i0:i0 + len(a)] += a
    sf.write(out, mix, SR, subtype='PCM_24')


def render_long(segs, trans, targets, total, overlay_fn, workdir, out, sfx_events, sfx_lib, chunk=18,
                preset='medium', extra_kinds=None, overlay_only=False):
    os.makedirs(workdir, exist_ok=True)
    tr = plan(segs, trans, targets, total)
    for i, s in enumerate(segs):
        if s['kind'] == 'v':
            need = s.get('ss', 0) + s['dur'] * s.get('speed', 1)
            have = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of',
                                         'csv=p=0', s['src']], capture_output=True, text=True).stdout)
            assert need <= have + 0.02, (i, s['src'], need, have)
    make_segments(segs, workdir, extra_kinds)
    st, tot = starts_of(segs, tr)
    assert abs(tot - total) < 0.05, (tot, total)
    if not overlay_only:
        assemble_long(segs, tr, workdir, chunk)
    bd = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0',
                               os.path.join(workdir, 'base.mp4')], capture_output=True, text=True).stdout)
    assert abs(bd - total) < 0.15, f'base.mp4 dure {bd:.2f} s au lieu de {total:.2f} s : un segment est faux'
    mix = os.path.join(workdir, 'mix.wav')
    mix_audio(segs, st, total, sfx_events, sfx_lib, mix)
    nfr = int(round(total * FPS))
    cmd = ['ffmpeg', '-y', '-v', 'error', '-i', os.path.join(workdir, 'base.mp4'),
           '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', mix,
           '-filter_complex', '[0:v][1:v]overlay=0:0:format=auto,format=yuv420p[v]', '-map', '[v]', '-map', '2:a',
           '-c:v', 'libx264', '-preset', preset, '-crf', '20', '-maxrate', '9M', '-bufsize', '18M', '-profile:v', 'high',
           '-level:v', '4.1', '-g', '60', '-r', str(FPS), '-color_primaries', 'bt709', '-color_trc', 'bt709',
           '-colorspace', 'bt709', '-c:a', 'aac', '-b:a', '192k', '-ac', '2', '-ar', '48000',
           '-movflags', '+faststart', '-t', f'{total:.3f}', out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(nfr):
        p.stdin.write(overlay_fn(i / FPS).tobytes())
        if i % 1800 == 0: print('overlay', i // FPS, 's', flush=True)
    p.stdin.close(); p.wait()
    if p.returncode: raise RuntimeError('rendu final échoué')
    print(fixaudio.fix(out, mix, total))
    return st


if __name__ == '__main__':  # auto-contrôle : starts_of == offsets d'assemble (même formule)
    segs = [dict(dur=d) for d in (3.0, 4.0, 2.5, 5.0)]
    tr = [('fade', 0.4), ('cut', 1 / FPS), ('slideleft', 0.35)]
    st, tot = starts_of(segs, tr)
    assert abs(st[1] - 2.6) < 1e-9 and abs(st[2] - (6.6 - 1 / FPS)) < 1e-9 and abs(tot - (st[3] + 5.0)) < 1e-9
    print('ok', st, tot)
