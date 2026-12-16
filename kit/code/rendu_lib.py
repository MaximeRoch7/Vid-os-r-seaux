"""Premier rendu d'une partie (sans voix ni sous-titres) : segments -> assemblage -> nappes et sons réels du kit
(son des rushes coupé) -> bruitages earshot -> export conforme -> -14 LUFS (fixaudio). Exemple : exemple_j8_p2_plan.py."""
import os, sys, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engine import *
import gfx
from gfx4 import build_sfx, finalize_preview
from cover import seg_cover
import fixaudio

# étalonnage imposé (ne pas changer en cours de série)
IPH = 'eq=contrast=1.06:saturation=1.12'                                # iPhone HLG 10 bits
DJI = 'eq=contrast=1.08:saturation=1.15'                                # drone DJI
DJI_COUVERT = 'eq=contrast=1.08:saturation=1.15:gamma=1.12:brightness=0.02'   # drone, ciel couvert


def build_beds(beds, total, out):
    """beds : [(t0, t1, 'vagues_plage', gain)] -> nappe stéréo 48 kHz de la durée totale."""
    if not beds:
        run(['ffmpeg', '-y', '-v', 'error', '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo', '-t', f'{total:.3f}', out])
        return
    ins, fc = [], []
    for k, (t0, t1, name, g) in enumerate(beds):
        d = t1 - t0
        ins += ['-stream_loop', '-1', '-i', os.path.join(SONS, name + '_cc0.mp3')]
        ms = int(t0 * 1000)
        fc.append(f'[{k}:a]atrim=0:{d:.3f},asetpts=PTS-STARTPTS,aformat=sample_rates=48000:channel_layouts=stereo,'
                  f'volume={g},afade=t=in:d=0.6,afade=t=out:st={max(0, d - 0.8):.3f}:d=0.8,adelay={ms}|{ms}[b{k}]')
    fc.append(''.join(f'[b{k}]' for k in range(len(beds))) +
              f'amix=inputs={len(beds)}:normalize=0,apad=whole_dur={total:.3f}[o]')
    run(['ffmpeg', '-y', '-v', 'error'] + ins + ['-filter_complex', ';'.join(fc), '-map', '[o]', '-t', f'{total:.3f}',
                                                 '-ar', '48000', '-ac', '2', out])


def render(segs, trans, targets, total, overlay_factory, workdir, out, sfx_events, beds=(), only_overlay=False, clips=()):
    os.makedirs(workdir, exist_ok=True)
    tr = plan(segs, trans, targets, total)
    for i, s in enumerate(segs):
        if s['kind'] == 'v':
            need = s.get('ss', 0) + s['dur'] * s.get('speed', 1)
            have = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of',
                                         'csv=p=0', s['src']], capture_output=True, text=True).stdout)
            assert need <= have + 0.02, (i, s['src'], need, have)
    if not only_overlay:
        for i, s in enumerate(segs):
            s['name'] = f's{i:02d}'; o = os.path.join(workdir, s['name']); k = s['kind']
            # clé = tout ce qui change l'image (source, ss, crop, zoom…) : changer de rush refait le morceau
            key = repr(sorted((a, b) for a, b in s.items() if a not in ('name', 'montre', 'mot', 'audio')))
            kf = o + '.key'
            if os.path.exists(o + '.mp4') and s.get('cache', True) and abs(_dur(o + '.mp4') - s['dur']) < 0.05 \
                    and os.path.exists(kf) and open(kf).read() == key:
                s['audio'] = False; continue
            if os.path.exists(o + '.mp4'): os.remove(o + '.mp4')
            open(kf, 'w').write(key)
            if k == 'cover':
                seg_cover(o, s['src'], s['dur'])
            elif k == 'v':
                seg_video(o, s['src'], s.get('ss', 0), s['dur'], s.get('speed', 1), 1.0, True, s.get('eq'),
                          s.get('focus', 0.5), s.get('zoom', 1.0), s.get('focusy', 0.5))
            elif k == 'p':
                seg_photo(o, s['src'], s['dur'], s.get('move', 'in'), s.get('crop'), s.get('amount', 0.12),
                          s.get('pfocus', (0.5, 0.5)))
            elif k == 'pano':
                seg_pano(o, s['src'], s['dur'], s.get('dir', 1), s.get('crop'))
            elif k == 'stamp':
                seg_stamp(o, s['src'], s['dur'], s.get('tilt', -2.0))
            elif k == 'card':
                seg_card(o, s['src'], s['dur'], s.get('crop'), s.get('tilt', -2.5), s.get('bg'))
            s['audio'] = False
            print('seg', i, k, s['dur'], flush=True)
        for s in segs: s['audio'] = False
        st, tot = assemble(segs, tr, workdir, out)
        print('starts', [round(x, 2) for x in st], round(tot, 2), flush=True)
    amb = os.path.join(workdir, 'amb.wav')
    build_beds(beds, total, amb)
    if clips:
        build_clips(clips, total, amb)
    sfx = os.path.join(workdir, 'sfx.wav')
    build_sfx(sfx_events, total, sfx)
    finalize_preview(workdir, gfx.make_overlay(overlay_factory()), total, out, sfx, amb_gain=1.0, sfx_gain=0.8)
    mix = os.path.join(workdir, 'mix.wav')
    run(['ffmpeg', '-y', '-v', 'error', '-i', amb, '-i', sfx, '-filter_complex',
         '[1:a]volume=0.8[s];[0:a][s]amix=inputs=2:normalize=0', '-ar', '48000', '-ac', '2', mix])
    print(fixaudio.fix(out, mix, total))


def _dur(p):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p],
                                capture_output=True, text=True).stdout or 0)


def sheet(mp4, out, every=2.5, cols=6):
    """Planche d'images du rendu (contrôle)."""
    from PIL import Image, ImageDraw
    T = _dur(mp4); ims = []; t = 0.1
    while t < T:
        f = f'/tmp/_sh_{t:06.2f}.jpg'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{t:.2f}', '-i', mp4, '-frames:v', '1', '-vf',
                        'scale=216:384', f])
        im = Image.open(f); ImageDraw.Draw(im).text((4, 4), f'{t:.1f}', fill=(255, 220, 0)); ims.append(im)
        t += every
    rows = (len(ims) + cols - 1) // cols
    s = Image.new('RGB', (216 * cols, 384 * rows), 'white')
    for i, im in enumerate(ims): s.paste(im, ((i % cols) * 216, (i // cols) * 384))
    s.save(out)


def build_clips(clips, total, amb):
    """Sons réels posés sur la nappe : [(t, fichier, ss, durée, gain, filtres)].
    Ex. le son d'origine d'un rush (cris d'otaries) nettoyé du grondement du vent par un passe-haut."""
    ins = ['-i', amb]; fc = []
    for k, (t, src, ss, d, g, filt) in enumerate(clips, start=1):
        ins += ['-ss', f'{ss:.3f}', '-t', f'{d:.3f}', '-i', src]
        ms = int(t * 1000)
        f = (filt + ',') if filt else ''
        fc.append(f'[{k}:a]{f}aformat=sample_rates=48000:channel_layouts=stereo,volume={g},afade=t=in:d=0.15,'
                  f'afade=t=out:st={max(0, d - 0.35):.3f}:d=0.35,adelay={ms}|{ms}[c{k}]')
    fc.append('[0:a]' + ''.join(f'[c{k}]' for k in range(1, len(clips) + 1)) +
              f'amix=inputs={len(clips) + 1}:normalize=0,apad=whole_dur={total:.3f}[o]')
    tmp = amb + '.tmp.wav'
    run(['ffmpeg', '-y', '-v', 'error'] + ins + ['-filter_complex', ';'.join(fc), '-map', '[o]', '-t', f'{total:.3f}',
                                                 '-ar', '48000', '-ac', '2', tmp])
    os.replace(tmp, amb)


def stamp_sfx(t):
    return [(t - 0.02, 'cut_hit/punch', 0.9), (t, 'knock/wood', 0.7)]


def seg_stamp(out, src, dur, tilt=-2.0, cy=1210, cw=880):
    """Photo d'un tampon (horizontale) en tirage blanc, posée sous la carte de score (StampCard en haut)."""
    from PIL import ImageFilter, ImageDraw
    im = load(src); bg = load(src)
    bw, bh = bg.size; sc = max(W / bw, H / bh)
    bg = bg.resize((int(bw * sc) + 1, int(bh * sc) + 1)).crop((0, 0, W, H)).filter(ImageFilter.GaussianBlur(40))
    bg = Image.blend(bg, Image.new('RGB', (W, H), (0, 0, 0)), 0.4)
    iw, ih = im.size; chh = int(cw * ih / iw)
    card = Image.new('RGB', (cw + 30, chh + 30), (250, 248, 242)); card.paste(im.resize((cw, chh), Image.LANCZOS), (15, 15))
    n = int(round(dur * FPS))
    def frame(i):
        x = ease_out(min(1, i / (0.45 * FPS))); y = i / max(1, n - 1)
        z = 0.94 + 0.06 * x + 0.03 * y
        c = card.resize((int(card.width * z), int(card.height * z)), Image.BICUBIC).convert('RGBA')
        c = c.rotate(tilt * (1 - 0.4 * y), expand=True, resample=Image.BICUBIC)
        f = bg.copy(); f.paste(c, ((W - c.width) // 2, int(cy - c.height / 2 + 40 * (1 - x))), c)
        return f
    from engine import _pipe
    _pipe(out, frame, n)
