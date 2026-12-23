"""Rendu final d'une partie : voix réelle posée sur le montage (place_fixed2), image recalée sur la voix,
sous-titres mot à mot placés plan par plan, nappes, bruitages, -14 LUFS (fixaudio), contrôles.
Exemple complet : exemple_j8_p2_final.py. Réglages par variables d'environnement : MAXGAP, MINGAP, TAIL, REUSE, DRY."""
import sys, os, json, subprocess, importlib
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rendu_lib import *
import gfx, gfx4, gfx8, gfx9, gfx10, gfx18, voicecut as vc, subplace
import sfxcheck


def word_time(words, text, after=0.0):
    """Début du premier mot `text` dit après `after` (« arche » trouve aussi « l'arche »)."""
    t = text.lower()
    for w in words:
        x = w['w'].strip('.,;:!?…«»"').lower().replace('’', "'")
        if w['t0'] >= after and (x == t or x.split("'")[-1] == t):
            return w['t0']
    raise KeyError(text)


LEAD = 0.12   # le plan est plein écran 0,12 s avant le mot qui le désigne


def mot_anchors(mod, words, R0=lambda t: t):
    """Coupe sur le mot : chaque plan qui a `mot` ('arche' ou ('arche', après_s)) commence, transition finie,
    LEAD s avant que la voix dise ce mot. Rend [(temps_prévu, temps_réel)] à ajouter aux ancres."""
    out = []
    for i, s in enumerate(mod.segs):
        if 'mot' not in s: continue
        text, after = (s['mot'], None) if isinstance(s['mot'], str) else s['mot']
        if after is None: after = max(0.0, R0(mod.targets[i]) - 4.0)   # l'occurrence la plus proche du plan prévu
        tt = mod.trans[i - 1] if i else ('cut', 0)
        d = 1 / FPS if tt[0] == 'cut' else tt[1]
        out.append((mod.targets[i], word_time(words, text, after) - LEAD - d))
    return out


def check_mots(mod, segs, starts, words, mp4, out_jpg):
    """Contrôle « l'image montre ce que dit la voix » : pour chaque plan, ce qu'il montre (`montre`) et les mots
    dits pendant qu'il est à l'écran ; pour chaque `mot`, l'image du MP4 à l'instant où il est dit, sur une planche
    à regarder. Échec si un mot ancré tombe hors de son plan."""
    from PIL import Image, ImageDraw
    ends = starts[1:] + [10 ** 6]; bad, ims = [], []
    for i, (s, a, b) in enumerate(zip(segs, starts, ends)):
        said = ' '.join(w['w'] for w in words if a <= w['t0'] < b)
        print(f"PLAN {i:02d} {a:6.2f}-{min(b, 9999):7.2f} | {s.get('montre', '?')} | « {said} »")
        if 'mot' not in s: continue
        text, after = (s['mot'], max(0.0, a - 4.0)) if isinstance(s['mot'], str) else s['mot']
        t = word_time(words, text, after)
        tt = mod.trans[i - 1] if i else ('cut', 0)
        full = a + (1 / FPS if tt[0] == 'cut' else tt[1])   # plan entièrement à l'écran (transition finie)
        if not (full <= t - LEAD + 0.02 and t < b): bad.append((i, text, round(t, 2), round(full, 2)))
        f = os.path.join(os.path.dirname(out_jpg), f'_mot_{i:02d}.jpg')
        run(['ffmpeg', '-y', '-v', 'error', '-ss', f'{t:.3f}', '-i', mp4, '-frames:v', '1', '-vf', 'scale=270:480', f])
        im = Image.open(f); d = ImageDraw.Draw(im)
        d.rectangle((0, 0, 270, 58), fill=(0, 0, 0)); d.text((6, 4), f'« {text} » {t:.2f} s', fill=(255, 122, 61))
        d.text((6, 24), str(s.get('montre', '?'))[:40], fill=(255, 255, 255)); ims.append(im)
    if ims:
        cols = min(6, len(ims)); rows = (len(ims) + cols - 1) // cols
        sheet = Image.new('RGB', (270 * cols, 480 * rows), 'white')
        for k, im in enumerate(ims): sheet.paste(im, ((k % cols) * 270, (k // cols) * 480))
        sheet.save(out_jpg)
    return not bad, bad


def remap_elements(els, R):
    for e in els:
        if hasattr(e, 't0'):
            e.t0, e.t1 = R(e.t0), R(e.t1)
        if isinstance(e, gfx8.StampCard):
            e.holes = [h[:4] + (R(h[4]),) for h in e.holes]
        if isinstance(e, gfx10.StampCardBonus):
            ev = []
            for x in e.ev:
                ev.append(x[:3] + (R(x[3]),) if x[0] == 'stamp' else (x[0], x[1], R(x[2])))
            big = {}
            for x, y in zip(e.ev, ev):
                if x[0] == 'stamp': big[y[1], y[3]] = e.big[x[1], x[3]]
            e.ev, e.big = ev, big
            e.notes = [(R(a), R(b), t) for a, b, t in e.notes]
        if isinstance(e, gfx9.Timeline):
            e.ev = [(R(t), y, l) for t, y, l in e.ev]
        if isinstance(e, gfx10.BlowholeDiagram):
            e.steps = [(R(t), x) for t, x in e.steps]
    return els


def boxes_of(els):
    out = []
    for e in els:
        if not hasattr(e, 't0'): continue
        n = type(e).__name__
        if n == 'Banner': b = (0, e.y, 950, e.y + 175)
        elif n == 'Fact': b = (90, e.y - 170, 990, e.y + 170)
        elif n == 'Caption': b = (90, e.y - 10, 990, e.y + 170)
        elif n == 'Title': b = (90, e.y, 990, e.y + 100 + 118 * (e.title.count('\n') + 1) + 40)
        elif n == 'StampCard': b = (e.x, e.y, e.x + e.pw, e.y + e.ph + 520)
        elif n == 'RouteMap': b = (e.bx - 20, e.by - 110, e.bx + e.bw + 20, e.by + e.bh + 20)
        elif n == 'Odometer': b = (0, e.y - 100, W, e.y + 340)
        elif n == 'EndCard': b = (0, e.y, W, e.y + 320)
        elif n == 'StampCardBonus': b = (e.x, e.y, e.x + e.pw, e.y + e.ph + 520)
        elif n == 'BlowholeDiagram': b = (e.bx, e.y, e.bx + e.bw, e.y + e.bh)
        elif n == 'Timeline': b = (e.x - 40, e.y0 - 150, W, e.y1 + 120)
        elif n == 'Archive': b = (60, e.y, 1020, e.y + e.im.height)
        elif n == 'NameOrigin': b = (60, e.y, 1020, e.y + 450)
        elif n == 'ShipTour': b = (60, e.y - 50, 1020, e.y + e.h)          # jour 14
        elif n == 'AnimalCard': b = (60, getattr(e, 'y', 330), 1020, getattr(e, 'y', 330) + 700)
        elif n == 'Spotlight': b = (e.x - e.r - 20, min(e.y - e.r, e.ly - 90) - 20, e.x + e.r + 20, max(e.y + e.r, e.ly) + 20)
        else: continue
        out.append((e.t0, e.t1, b))
    return lambda t: [b for a, z, b in out if a <= t <= z]


def run_part(mod, take, workdir, out, word_anchors, extras, fixes, beds=(), drop_phrase_anchors=(), only_audio=False,
             sub_overrides=None, script=None):
    os.makedirs(workdir, exist_ok=True)
    vo_placed = os.path.join(workdir, 'vo_placed.wav')
    prise = vc.sans_echo(take, os.path.join(workdir, 'prise_sans_echo.wav'))   # écho de la pièce enlevé avant toute découpe
    if script:   # voix posée sur les timecodes du montage (la vidéo ne s'allonge que là où la voix déborde)
        from place_fixed import place_fixed2
        starts, words, end, rep, bad, n = place_fixed2(prise, script, take + '.words.json', vo_placed, 200.0, max_gap=float(os.environ.get('MAXGAP', 0.45)), min_gap=float(os.environ.get('MINGAP', 0.2)))
        for r in rep: print('PLACE', r)
        print('MORCEAUX', n, 'COUPES DANS LA PAROLE', bad)
        from place_fixed import ecarts
        for t, prevu, dit in ecarts(script, json.load(open(take + '.words.json'))):   # -> carnet/ma_voix.md
            print(f'ECART {t:6.2f} | prévu : {prevu} | dit : {dit}')
        assert not bad, bad
        tg = [t for t, _ in script]
    else:
        ph = json.load(open(take + '.ph.json'))
        starts, words, end = vc.place_natural(prise, ph, vo_placed, start=0.45, extra=extras)
        tg = [p['t_target'] for p in ph]
    anchors = [(0.0, 0.0), (0.2, 0.2)]
    for k, (p, s) in enumerate(zip(tg, starts)):
        if k in drop_phrase_anchors: continue
        anchors.append((p, s))
    for planned, text, after in word_anchors:
        anchors.append((planned, word_time(words, text, after) - LEAD))
    ph = sorted(anchors); P0, A0 = [a for a, b in ph], [b for a, b in ph]
    anchors = sorted(anchors + mot_anchors(mod, words, lambda t: float(np.interp(t, P0, A0))))
    for (a, x), (b, y) in zip(anchors, anchors[1:]):
        assert y > x, ('ancres non monotones', a, x, b, y)
    total = round(end + float(os.environ.get('TAIL', 0.8)), 2)
    if script:   # recoupe la piste voix posée à la durée finale
        run(['ffmpeg', '-y', '-v', 'error', '-i', vo_placed, '-af', f'apad=whole_dur={total:.3f}', '-t', f'{total:.3f}',
             vo_placed + '.t.wav']); os.replace(vo_placed + '.t.wav', vo_placed)
    P_, A_ = [a for a, b in anchors], [b for a, b in anchors]
    def R(t):
        if t >= P_[-1]: return min(total, A_[-1] + (t - P_[-1]) * (total - A_[-1]) / max(0.1, mod.TOTAL - P_[-1]))
        return float(np.interp(t, P_, A_))
    targets = [0, 0.2] + [round(R(t), 3) for t in mod.targets[2:]]
    durs = [b - a for a, b in zip(targets, targets[1:] + [total])]
    print('TOTAL', total, 'durées plans', [round(d, 2) for d in durs])
    assert min(durs[1:]) >= 0.85, 'plan trop court'
    segs = [dict(s) for s in mod.segs]
    tr = plan(segs, mod.trans, targets, total)
    for s in segs:                                   # rush trop court : léger ralenti plutôt que de couper
        if s['kind'] == 'v':
            have = vc._dur(s['src']) - 0.05
            if s.get('ss', 0) + s['dur'] * s.get('speed', 1) > have:
                s['speed'] = round((have - s.get('ss', 0)) / s['dur'], 3); print('ralenti', s['src'], s['speed'])
                assert s['speed'] >= 0.7
    # --- sous-titres : texte corrigé, calage mot à mot sur la piste posée, contrôle
    words = vc.fix_words(words, fixes)
    words = vc.align_words(words, vo_placed)
    ok, rep = vc.check_sync(vo_placed, words)
    print('CHECK_SYNC', ok, rep)
    json.dump(words, open(os.path.join(workdir, 'mots.json'), 'w'), ensure_ascii=False)
    if os.environ.get('DRY'):
        print('stamps', [(type(e).__name__, round(e.t0, 2), [round(h[4], 2) for h in e.holes]) for e in remap_elements(mod.overlay(), R) if isinstance(e, gfx8.StampCard)])
        return
    # --- images
    if not only_audio:
        for i, s in enumerate(segs):
            s['name'] = f's{i:02d}'; o = os.path.join(workdir, s['name']); k = s['kind']
            s['audio'] = False
            if os.environ.get('REUSE') and k != 'stamp' and os.path.exists(o + '.mp4') and abs(vc._dur(o + '.mp4') - s['dur']) < 0.04:
                continue
            if k == 'cover': seg_cover(o, s['src'], s['dur'])
            elif k == 'v':
                seg_video(o, s['src'], s.get('ss', 0), s['dur'], s.get('speed', 1), 1.0, True, s.get('eq'),
                          s.get('focus', 0.5), s.get('zoom', 1.0), s.get('focusy', 0.5))
            elif k == 'p':
                seg_photo(o, s['src'], s['dur'], s.get('move', 'in'), s.get('crop'), s.get('amount', 0.12),
                          s.get('pfocus', (0.5, 0.5)))
            elif k == 'pano': seg_pano(o, s['src'], s['dur'], s.get('dir', 1), s.get('crop'))
            elif k == 'stamp': seg_stamp(o, s['src'], s['dur'], s.get('tilt', -2.0))
            elif k == 'card': seg_card(o, s['src'], s['dur'], s.get('crop'), s.get('tilt', -2.5), s.get('bg'))
            s['audio'] = False
        st, tot = assemble(segs, tr, workdir, os.path.join(workdir, 'base.mp4'))
        json.dump(st, open(os.path.join(workdir, 'starts.json'), 'w'))
    st = json.load(open(os.path.join(workdir, 'starts.json')))
    els = remap_elements(mod.overlay(), R)
    manque = gfx18.cale(els, words, LEAD)   # appels à l'engagement : animation calée là où il le dit, quelle que soit la tournure
    if manque: print('APPELS NON DITS (animation laissée au temps prévu, à signaler) :', manque)
    sd = [b - a for a, b in zip(st, st[1:] + [total])]
    pos = subplace.plan_positions(os.path.join(workdir, 'base.mp4'), st, sd, overlay_boxes=boxes_of(els),
                                  overrides=sub_overrides)
    subplace.contact_sheet(os.path.join(workdir, 'base.mp4'), pos, os.path.join(workdir, 'sous_titres.jpg'))
    json.dump(pos, open(os.path.join(workdir, 'pos.json'), 'w'))
    yfn = lambda t: next((y for a, b, y in pos if a <= t < b), 960)
    class _SubsAfterCover(gfx.Subs):        # rien sur la miniature (premier plan, 0,2 s)
        def draw(self, base, t):
            if t >= 0.2: super().draw(base, t)
    els.append(_SubsAfterCover(words, yfn))
    # --- son : voix traitée (rallongée de 5 s avant loudnorm), nappes réelles baissées sous la voix, bruitages
    vo = os.path.join(workdir, 'vo_proc.wav')
    run(['ffmpeg', '-y', '-v', 'error', '-i', vo_placed, '-af',
         'highpass=f=80,afftdn=nr=20:nf=-40:tn=1,agate=threshold=0.012:ratio=4:attack=8:release=300:range=0.02,'
         'acompressor=threshold=-22dB:ratio=3:attack=5:release=120:makeup=2,'   # jour 14 : débruitage plus fort + porte : aucun fond hors parole
         'apad=pad_dur=5,loudnorm=I=-16:TP=-2:LRA=11', '-ar', '48000', '-ac', '2', '-t', f'{total:.3f}', vo])
    ins, fc = [], []
    if not beds:   # base sonore = silence (aucune nappe par défaut)
        ins += ['-f', 'lavfi', '-t', f'{total:.3f}', '-i', 'anullsrc=r=48000:cl=stereo']
        fc.append('[0:a]anull[amb]')
    for k, (src, a, b, g, seek) in enumerate(beds):
        a, b = R(a), min(R(b), total); d = b - a; ms = int(a * 1000)
        ins += ['-stream_loop', '-1', '-i', src]
        fc.append(f'[{k}:a]atrim={seek}:{seek + d:.3f},asetpts=PTS-STARTPTS,aresample=48000,'
                  f'aformat=channel_layouts=stereo,volume={g},afade=t=in:d=0.6,'
                  f'afade=t=out:st={max(0, d - 0.8):.3f}:d=0.8,adelay={ms}|{ms}[b{k}]')
    nb = max(1, len(beds))
    if beds:
        fc.append(''.join(f'[b{k}]' for k in range(nb)) + f'amix=inputs={nb}:normalize=0,apad=whole_dur={total:.3f}[amb]')
    sfx = os.path.join(workdir, 'sfx.wav')
    ev = [(R(t), i, g, os.path.basename(str(i))) for t, i, g in mod.SFXE] + \
         [(t, f, g, e.kind + ':' + os.path.basename(f)) for e in els if isinstance(e, gfx18.Engage) for t, f, g in e.sfx()]
    ins += ['-i', vo, '-i', sfx]
    fc.append(f'[{nb}:a]asplit=2[v][sc];[amb][sc]sidechaincompress=threshold=0.02:ratio=8:attack=20:release=400[ambd];'
              f'[{nb + 1}:a]volume=0.55[s];[v][ambd][s]amix=inputs=3:normalize=0[o]')
    mix = os.path.join(workdir, 'mix.wav')
    def make_mix(up):   # up[i] : dB ajoutés au bruitage i par le contrôle sfxcheck
        build_sfx(sfxcheck.plafonne([(t, f, g * 10 ** (up[k] / 20)) for k, (t, f, g, _) in enumerate(ev)], vo, 0.55), total, sfx)
        run(['ffmpeg', '-y', '-v', 'error'] + ins + ['-filter_complex', ';'.join(fc), '-map', '[o]', '-ar', '48000',
                                                     '-ac', '2', '-t', f'{total:.3f}', mix])
        sfxcheck.pre_norm(mix)
    up = [0.0] * len(ev); make_mix(up)
    run(['ffmpeg', '-y', '-v', 'error', '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo', '-t', f'{total:.3f}',
         os.path.join(workdir, 'amb.wav')])
    sil = os.path.join(workdir, 'sil.wav'); run(['cp', os.path.join(workdir, 'amb.wav'), sil])
    finalize_preview(workdir, gfx.make_overlay(els), total, out, sil)
    print(fixaudio.fix(out, mix, total))
    # bruitages et sons des appels mesurés dans le MP4 livré (bug du J2 P1 Melbourne-Sydney) : remontés s'ils manquent
    for _ in range(3):
        sfxcheck._cache.clear(); ok, rows = sfxcheck.check_sfx(out, [(t, n, vc._dur(sfx_path(f))) for t, f, _, n in ev], os.path.join(workdir, 'sfxcheck'), stems=(vo, sfx, 0.55))
        print('BRUITAGES', 'OK' if ok else 'À REMONTER', *sfxcheck.lignes(rows), sep='\n  ')
        if ok: break
        up = [min(18.0, u + (x['manque'] + 2 if not x['etat'].startswith('OK') else 0)) for u, x in zip(up, rows)]
        make_mix(up); print(fixaudio.fix(out, mix, total))
    assert ok, 'bruitages encore absents ou noyés sous la voix après 3 essais : lire les lignes BRUITAGES'
    print('VOIX', vc.check_voice_intact(vo, out, total))
    st = json.load(open(os.path.join(workdir, 'starts.json')))
    ok, bad = check_mots(mod, segs, st, words, out, os.path.join(workdir, 'mots_images.jpg'))
    print('CHECK_MOTS', ok, bad, '-> planche', os.path.join(workdir, 'mots_images.jpg'))
    return total, R, words, pos
