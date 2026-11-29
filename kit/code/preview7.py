"""Premier rendu (sans voix ni sous-titres) d'une partie du jour 7 : segments -> assemblage -> ambiance des sons
du kit (sons des rushes coupés) -> bruitages earshot -> export conforme -> -14 LUFS (fixaudio)."""
import os, sys, subprocess
sys.path.insert(0, os.path.dirname(__file__))
from engine import *
from build2 import plan
import gfx
from gfx4 import build_sfx, finalize_preview
from cover import seg_cover
import fixaudio


def amb_bed(beds, total, out):
    """beds: [(fichier, t_debut, t_fin, gain)] -> wav stéréo 48 kHz de la durée totale, fondus 0,5 s."""
    ins, fc = [], []
    for k, (src, a, b, g) in enumerate(beds):
        ins += ['-stream_loop', '-1', '-i', src]
        d = b - a; ms = int(a * 1000)
        fc.append(f'[{k}:a]atrim=0:{d:.3f},asetpts=PTS-STARTPTS,aformat=sample_rates=48000:channel_layouts=stereo,'
                  f'volume={g},afade=t=in:d=0.5,afade=t=out:st={max(0, d - 0.6):.3f}:d=0.6,adelay={ms}|{ms}[b{k}]')
    fc.append(''.join(f'[b{k}]' for k in range(len(beds))) +
              f'amix=inputs={len(beds)}:normalize=0,apad=whole_dur={total:.3f}[o]')
    run(['ffmpeg', '-y', '-v', 'error'] + ins + ['-filter_complex', ';'.join(fc), '-map', '[o]', '-t', f'{total:.3f}',
                                                 '-ar', '48000', '-ac', '2', out])


def render(segs, trans, targets, total, overlay_factory, workdir, out, beds, sfx_events, only_overlay=False):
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
            elif k == 'card':
                seg_card(o, s['src'], s['dur'], s.get('crop'), s.get('tilt', -2.5), s.get('bg'))
            s['audio'] = False
        st, tot = assemble(segs, tr, workdir, out)
        print('starts', [round(x, 2) for x in st], round(tot, 2), flush=True)
    amb_bed(beds, total, os.path.join(workdir, 'amb.wav'))
    sfx = os.path.join(workdir, 'sfx.wav')
    build_sfx(sfx_events, total, sfx, '/home/claude/sfx')
    finalize_preview(workdir, gfx.make_overlay(overlay_factory()), total, out, sfx, amb_gain=1.0, sfx_gain=0.8)
    mix = os.path.join(workdir, 'mix.wav')
    run(['ffmpeg', '-y', '-v', 'error', '-i', os.path.join(workdir, 'amb.wav'), '-i', sfx, '-filter_complex',
         '[1:a]volume=0.8[s];[0:a][s]amix=inputs=2:normalize=0', '-ar', '48000', '-ac', '2', mix])
    print(fixaudio.fix(out, mix, total))
