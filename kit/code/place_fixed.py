"""Placement de la voix SUR le montage existant (la vidéo ne bouge pas) :
découpe de la prise phrase par phrase (alignement script ↔ mots Whisper), coupes dans les vrais silences,
chaque phrase posée à son timecode prévu (jamais avant la fin de la précédente + 0,2 s), débit d'origine."""
import os, sys, json, re, difflib, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import voicecut as vc


def toks(s):
    s = s.lower().replace('’', "'")
    return [t for t in re.split(r"[^\w']+", s) if t]


def split_lines(words, script):
    wt = [toks(w['w']) for w in words]
    flat, owner = [], []
    for i, t in enumerate(wt):
        for x in t: flat.append(x); owner.append(i)
    st, lstart = [], []
    for k, (_, line) in enumerate(script):
        lstart.append(len(st)); st += toks(line)
    sm = difflib.SequenceMatcher(None, st, flat, autojunk=False)
    m = {}
    for a, b, n in sm.get_matching_blocks():
        for j in range(n): m[a + j] = b + j
    idx = []
    for k, s0 in enumerate(lstart):
        end = lstart[k + 1] if k + 1 < len(lstart) else len(st)
        cand = [m[j] for j in range(s0, end) if j in m]
        assert cand, ('ligne introuvable', script[k][1])
        # premier mot de la ligne : premier token apparié, reculé du nombre de tokens non appariés avant lui
        j0 = next(j for j in range(s0, end) if j in m)
        idx.append(max(0, owner[m[j0]] - (j0 - s0)) if j0 > s0 else owner[m[j0]])
    for k in range(1, len(idx)):
        idx[k] = max(idx[k], idx[k - 1] + 1)
    return idx


def ecarts(script, words, seuil=0.9):
    """Phrases que l'utilisateur a dites autrement que le script : [(timecode, prévu, dit)]. Ses propres tournures,
    à recopier telles quelles dans carnet/ma_voix.md (section « Tournures à l'enregistrement »)."""
    idx = split_lines(words, script); idx[0] = 0; out = []   # un « bah » avant la 1re phrase compte aussi
    for k, i0 in enumerate(idx):
        i1 = idx[k + 1] if k + 1 < len(idx) else len(words)
        dit = ' '.join(w['w'] for w in words[i0:i1])
        if difflib.SequenceMatcher(None, toks(script[k][1]), toks(dit), autojunk=False).ratio() < seuil:
            out.append((script[k][0], script[k][1], dit))
    return out


def chunks(src, words, idx):
    sil = vc._silences(src, '-38dB', 0.06)
    out = []
    for k, i0 in enumerate(idx):
        i1 = idx[k + 1] if k + 1 < len(idx) else len(words)
        ws = words[i0:i1]
        out.append({'words': ws, 't0': ws[0]['t0'], 't1': ws[-1]['t1']})
    # bornes de coupe : dans le silence mesuré entre deux lignes (sinon au milieu du blanc entre les mots)
    for k in range(len(out) - 1):
        a, b = out[k]['t1'], out[k + 1]['t0']
        s = [(x, y) for x, y in sil if y > a - 0.15 and x < b + 0.15]
        cut = ((max(a, s[0][0]) + min(b, s[0][1])) / 2) if s else (a + b) / 2
        out[k]['cut1'] = cut; out[k + 1]['cut0'] = cut
    out[0]['cut0'] = max(0, out[0]['t0'] - 0.12); out[-1]['cut1'] = out[-1]['t1'] + 0.35
    return out


def place_fixed(src, script, words_json, out, total, lead=0.0, min_gap=0.2, forced=None):
    """forced = {index_ligne: début voulu} (sinon le timecode du script)."""
    words = json.load(open(words_json))
    idx = split_lines(words, script)
    ch = chunks(src, words, idx)
    forced = forced or {}
    t_prev, starts, placed, fc, rep = 0.0, [], [], [], []
    for k, c in enumerate(ch):
        want = forced.get(k, script[k][0])
        off = c['t0'] - c['cut0']                       # avance du début audio sur le 1er mot
        st = max(want - off, t_prev + min_gap - 0.0)
        a, b = c['cut0'], c['cut1']; d = b - a
        ms = int(st * 1000)
        fc.append(f"[0:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,"
                  f"afade=t=out:st={max(0, d - 0.03):.3f}:d=0.03,adelay={ms}|{ms}[p{k}]")
        for w in c['words']:
            placed.append({'w': w['w'], 't0': round(w['t0'] - a + st, 3), 't1': round(w['t1'] - a + st, 3)})
        first = c['t0'] - a + st
        rep.append((k, script[k][0], round(first, 2), round(first - script[k][0], 2), script[k][1][:50]))
        starts.append(first); t_prev = c['t1'] - a + st
    assert t_prev <= total - 0.5, ('voix trop longue', t_prev, total)
    fc.append(''.join(f'[p{k}]' for k in range(len(ch))) + f'amix=inputs={len(ch)}:normalize=0,apad=whole_dur={total:.3f}[o]')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', src, '-filter_complex', ';'.join(fc), '-map', '[o]',
                    '-ar', '48000', '-ac', '2', '-t', f'{total:.3f}', out], check=True)
    placed = vc.snap_words(placed, out)
    return starts, placed, t_prev, rep


def place_fixed2(src, script, words_json, out, total, min_gap=0.2, max_gap=0.7):
    """Version sans coupe dans la parole : morceaux = vrais silences (>= 0,25 s) protégés (fins de mots),
    une ligne du script qui n'a pas de silence avant elle reste collée à la précédente (aucune coupe).
    Nappe de son de la pièce (extrait le plus calme de la prise, en boucle) sous toute la piste."""
    import numpy as np
    words = json.load(open(words_json))
    idx = split_lines(words, script)
    line_of = {}
    for k, i0 in enumerate(idx):
        line_of[i0] = k
    import os as _os
    ph = vc.phrases(words, src, pause=float(_os.environ.get('PAUSE', 0.25)))
    floor = vc._protect_edges(src, ph)
    # deux morceaux qui se touchent après protection = parole continue : on ne coupe pas, on fusionne
    db, hop = vc._env(src)
    def loud(t): return db[max(0, min(len(db) - 1, int(t / hop)))] > floor + 10
    merged = [ph[0]]
    for p in ph[1:]:
        q = merged[-1]
        if p['t0'] - q['t1'] < float(_os.environ.get('MERGE', 0.12)) or loud(q['t1']) or loud(p['t0']):
            q['t1'] = p['t1']; q['words'] = q['words'] + p['words']
        else:
            merged.append(p)
    ph = merged
    if loud(ph[0]['t0']): ph[0]['t0'] = max(0.0, ph[0]['t0'] - 0.3)
    wid = {id(w): i for i, w in enumerate(words)}
    # le morceau commence-t-il une ligne ? (son 1er mot, ou un mot très proche, est le 1er mot d'une ligne)
    plan, prev_end, prev_src_end, rep, starts_line = [], 0.0, None, [], {}
    for k, p in enumerate(ph):
        wi = [wid[id(w)] for w in p['words']]
        lines_here = [line_of[i] for i in wi if i in line_of]
        first_line = lines_here[0] if lines_here and line_of.get(wi[0]) is not None else None
        g_nat = (p['t0'] - prev_src_end) if prev_src_end is not None else 0.0
        g_nat = min(max(g_nat, min_gap), max_gap)
        if first_line is not None:
            off = p['words'][0]['t0'] - p['t0']
            st = max(script[first_line][0] - off, prev_end + min_gap if k else 0.0)
        else:
            st = prev_end + g_nat
        for i in wi:
            if i in line_of:
                starts_line[line_of[i]] = words[i]['t0'] - p['t0'] + st
        plan.append((p['t0'], p['t1'], st))
        prev_end = st + (p['t1'] - p['t0']); prev_src_end = p['t1']
    assert len(starts_line) == len(script), ('lignes sans début', set(range(len(script))) - set(starts_line))
    starts = [starts_line[k] for k in range(len(script))]
    for k in range(len(script)):
        rep.append((k, script[k][0], round(starts[k], 2), round(starts[k] - script[k][0], 2), script[k][1][:45]))
    end = prev_end
    # son de la pièce : 0,6 s les plus calmes de la prise. aresample=48000 AVANT aloop (size=28800 = 0,6 s
    # à 48 kHz) : une prise en 44,1 kHz donnait un clic à chaque boucle, toutes les 0,6 s (jour 13, partie 2).
    n = int(0.6 / hop)
    e = np.convolve(db, np.ones(n) / n, mode='valid')
    # (option RT_STRICT=1) la fenêtre la plus calme contenait un clic de bouche, répété à chaque boucle (« toc toc »
    # tout le long). On écarte toute fenêtre dont un instant dépasse sa moyenne de plus de 6 dB.
    from numpy.lib.stride_tricks import sliding_window_view as _sw
    mx = _sw(db, n).max(1)[:len(e)]
    if os.environ.get("RT_STRICT", "0") == "1":
        e = np.where(mx - e > 6, np.inf, e)
    i = int(np.argmin(e[int(1 / hop):])) + int(1 / hop)
    rt0 = i * hop
    # choix robuste (jour 13) : trames de 10 ms sur l'échantillon brut ; fenêtre de 0,6 s la plus calme
    # SANS aucun choc (aucune trame à plus de 4 dB au-dessus de la moyenne de la fenêtre).
    _raw = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-ac', '1', '-ar', '48000', '-f', 's16le', '-'],
                                        capture_output=True).stdout, np.int16).astype(float) / 32768
    _fr = 20 * np.log10(np.sqrt((_raw[:len(_raw) // 480 * 480].reshape(-1, 480) ** 2).mean(1)) + 1e-9)
    from numpy.lib.stride_tricks import sliding_window_view as _sw
    _w = _sw(_fr, 60); _m = _w.mean(1); _x = _w.max(1)
    _sc = np.where((_x - _m < 4) & (_m > -90), _m, np.inf); _sc[:100] = np.inf
    if np.isfinite(_sc).any():
        rt0 = int(np.argmin(_sc)) * 0.01
    fc = [f"[0:a]atrim={rt0:.3f}:{rt0 + 0.6:.3f},asetpts=PTS-STARTPTS,aresample=48000,afade=t=in:d=0.1,afade=t=out:st=0.5:d=0.1,"
          f"aloop=loop=-1:size=28800,atrim=0:{total:.3f},volume={1 if os.environ.get('ROOMTONE', '0') == '1' else 0}[rt]"]
    # jour 14 : PAS de son de la pièce par défaut (l'utilisateur entendait ce fond en boucle sur toute la vidéo) :
    # les blancs entre les phrases restent silencieux. ROOMTONE=1 pour le réactiver.
    placed = []
    for k, (a, b, st) in enumerate(plan):
        d = b - a; ms = int(st * 1000)
        fc.append(f"[0:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.03,"
                  f"afade=t=out:st={max(0, d - 0.04):.3f}:d=0.04,adelay={ms}|{ms}[p{k}]")
        for w in ph[k]['words']:
            placed.append({'w': w['w'], 't0': round(w['t0'] - a + st, 3), 't1': round(min(w['t1'], b) - a + st, 3)})
    fc.append('[rt]' + ''.join(f'[p{k}]' for k in range(len(plan))) +
              f'amix=inputs={len(plan) + 1}:normalize=0,apad=whole_dur={total:.3f}[o]')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', src, '-filter_complex', ';'.join(fc), '-map', '[o]',
                    '-ar', '48000', '-ac', '2', '-t', f'{total:.3f}', out], check=True)
    placed = vc.snap_words(placed, out)
    # contrôle : chaque coupe tombe dans le bruit de fond de la prise (jamais dans la parole)
    cuts = [x for a, b, _ in plan for x in (a, b)]
    bad = [round(c, 2) for c in cuts if c > 0.05 and db[min(len(db) - 1, int(c / hop))] > floor + 10]
    return starts, placed, end, rep, bad, len(plan)
