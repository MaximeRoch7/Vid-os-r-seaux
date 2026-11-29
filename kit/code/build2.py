import os, sys, json
sys.path.insert(0, os.path.dirname(__file__))
from engine import *
import gfx

def plan(segs, trans, targets, total):
    """targets: début voulu de chaque segment ; calcule les durées."""
    tr = [(t, 1 / FPS if t == 'cut' else d) for t, d in trans]
    for i, s in enumerate(segs):
        end = targets[i + 1] + tr[i][1] if i + 1 < len(segs) else total
        s['dur'] = round(end - targets[i], 3)
    return tr

def fix_words(path, fixes):
    ws = json.load(open(path))
    out = []
    i = 0
    while i < len(ws):
        w = ws[i]
        hit = False
        for key, rep in fixes:
            ks = key.split('|')
            if [x['w'] for x in ws[i:i + len(ks)]] == ks:
                reps = rep.split('|')
                span = ws[i:i + len(ks)]
                for j, r in enumerate(reps):
                    src = span[min(j, len(span) - 1)]
                    t0 = src['t0'] if j < len(span) else span[-1]['t0']
                    t1 = span[-1]['t1'] if j == len(reps) - 1 else src['t1']
                    if r: out.append({'t0': t0, 't1': t1, 'w': r})
                i += len(ks); hit = True; break
        if not hit:
            out.append(w); i += 1
    # monotonie
    for a, b in zip(out, out[1:]):
        if b['t0'] < a['t0']: b['t0'] = a['t0']
    return out

def build(segs, trans, targets, total, overlay_factory, workdir, out, voice, only_overlay=False):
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
            if k == 'v':
                s['audio'] = seg_video(o, s['src'], s.get('ss', 0), s['dur'], s.get('speed', 1), s.get('gain', 1),
                                       s.get('mute', False), s.get('eq'), s.get('focus', 0.5), s.get('zoom', 1.0),
                                       s.get('focusy', 0.5))
            elif k == 'p':
                seg_photo(o, s['src'], s['dur'], s.get('move', 'in'), s.get('crop'), s.get('amount', 0.12),
                          s.get('pfocus', (0.5, 0.5)))
            elif k == 'pano':
                seg_pano(o, s['src'], s['dur'], s.get('dir', 1), s.get('crop'))
            elif k == 'card':
                seg_card(o, s['src'], s['dur'], s.get('crop'), s.get('tilt', -2.5), s.get('bg'))
            print('seg', i, k, s['dur'], flush=True)
        st, tot = assemble(segs, tr, workdir, out)
        print('assembled', [round(x, 2) for x in st], round(tot, 2), flush=True)
    els = overlay_factory()
    finalize_vo(workdir, gfx.make_overlay(els), total, out, voice)
