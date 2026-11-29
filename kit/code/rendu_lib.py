"""Jour 8 : rendu des parties (premier rendu sans voix ni sous-titres) avec le kit."""
import os, sys, subprocess
sys.path.insert(0, '/root/kit/code')
from engine import *
from build2 import plan
import gfx
from gfx4 import build_sfx, finalize_preview
from cover import seg_cover
import fixaudio

R = '/root/rushes/j8/'
IPH = 'eq=contrast=1.06:saturation=1.12'
DJI = 'eq=contrast=1.08:saturation=1.15:gamma=1.12:brightness=0.02'
SFX = '/home/claude/sfx'


def P(n):
    return R + f'photo_{n}.jpg'


def render(segs, trans, targets, total, overlay_factory, workdir, out, sfx_events, only_overlay=False):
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
        st, tot = assemble(segs, tr, workdir, out)
        print('starts', [round(x, 2) for x in st], round(tot, 2), flush=True)
    # son des rushes coupé : ambiance silencieuse (les sons réels d'Openverse arrivent au rendu final)
    run(['ffmpeg', '-y', '-v', 'error', '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo', '-t', f'{total:.3f}',
         os.path.join(workdir, 'amb.wav')])
    sfx = os.path.join(workdir, 'sfx.wav')
    build_sfx(sfx_events, total, sfx, SFX)
    finalize_preview(workdir, gfx.make_overlay(overlay_factory()), total, out, sfx, amb_gain=1.0, sfx_gain=0.8)
    mix = os.path.join(workdir, 'mix.wav')
    run(['ffmpeg', '-y', '-v', 'error', '-i', os.path.join(workdir, 'amb.wav'), '-i', sfx, '-filter_complex',
         '[1:a]volume=0.8[s];[0:a][s]amix=inputs=2:normalize=0', '-ar', '48000', '-ac', '2', mix])
    print(fixaudio.fix(out, mix, total))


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
