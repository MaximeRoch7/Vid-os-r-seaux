"""Voix off enregistrée d'une seule traite -> phrases découpées et posées au bon timecode.

L'utilisateur lit le script d'un trait, sans respecter silences ni timecodes, et adapte certains
passages. Ce module :
  1. transcrit la prise avec Whisper (mots horodatés) ;
  2. la coupe en phrases sur la ponctuation et les vraies pauses (silencedetect) ;
  3. associe chaque phrase enregistrée à la phrase du script la plus proche (ordre conservé,
     texte adapté toléré) ;
  4. pose chaque phrase à son timecode prévu, avec les silences voulus, sans jamais la chevaucher
     avec la précédente (décalage automatique, signalé) ;
  5. renvoie la piste voix recomposée, les débuts réels (-> targets de engine.plan) et les mots
     recalés (-> sous-titres du rendu final).

    from voicecut import transcribe, phrases, match, place
    words = transcribe('vo/prise.m4a', 'ggml-small-q8_0.bin')
    ph = phrases(words, 'vo/prise.m4a')
    ph = match(ph, SCRIPT)          # SCRIPT = [(t_prevu, 'texte de la phrase'), ...]
    starts, words2 = place('vo/prise.m4a', ph, 'work/vo_calee.wav', total=TOTAL)
    # report() imprime le tableau phrase par phrase
    ok, rep = check_sync('work/vo_calee.wav', words2, 'ggml-small-q8_0.bin')   # avant tout envoi
"""
import re, json, subprocess, difflib, os

PAD_IN, PAD_OUT = 0.06, 0.12      # marge gardée autour de chaque phrase (attaque, souffle de fin)
MIN_GAP = 0.15                    # silence minimal entre deux phrases posées


def _dur(p):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p],
                                capture_output=True, text=True).stdout)


def _wav16(src):
    out = os.path.splitext(src)[0] + '_16k.wav'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', src, '-ac', '1', '-ar', '16000', out], check=True)
    return out


def _model(model):
    import _pywhispercpp as pw
    from pywhispercpp.model import Model
    # DTW : horodatage calé sur l'attention du modèle, bien plus juste que les timestamps de jetons
    # (qui répartissent le texte à peu près uniformément). Exige flash_attn=False.
    return Model(model, print_progress=False, print_realtime=False,
                 context_params={'dtw_token_timestamps': True,
                                 'dtw_aheads_preset': pw.WHISPER_AHEADS_LARGE_V3_TURBO if 'turbo' in str(model)
                                 else pw.WHISPER_AHEADS_SMALL,   # le preset doit correspondre au modèle
                                 'flash_attn': False})


def transcribe(src, model, prompt=''):
    """Mots horodatés (secondes). Début de chaque mot = DTW du premier jeton, recalé sur l'attaque
    réelle mesurée (début de plage de parole) quand elle est à moins de 0,15 s ; fin = début du mot
    suivant, coupée au silence mesuré."""
    import _pywhispercpp as pw
    m = _model(model) if isinstance(model, str) else model
    wav = _wav16(src)
    m.transcribe(wav, language='fr', token_timestamps=True, initial_prompt=prompt)
    ctx, toks = m._ctx, []
    for i in range(pw.whisper_full_n_segments(ctx)):
        seg_end = pw.whisper_full_get_segment_t1(ctx, i) / 100
        for j in range(pw.whisper_full_n_tokens(ctx, i)):
            t = pw.whisper_full_get_token_text(ctx, i, j)
            if t.startswith('[_') or not t: continue
            d = pw.whisper_full_get_token_data(ctx, i, j)
            toks.append((t, (d.t_dtw if d.t_dtw >= 0 else d.t0) / 100, seg_end))
    words = []
    for t, td, se in toks:
        if t.startswith(' ') or not words or (words[-1]['w'] and not t[0].isalnum() and t[0] not in "'-"):
            if not t.startswith(' ') and words and not t[0].isalnum():
                words[-1]['w'] += t; continue          # ponctuation collée au mot
            words.append({'w': t.strip(), 't0': td, 'seg_end': se})
        else:
            words[-1]['w'] += t
    words = [w for w in words if w['w']]
    chunks = _speech(wav)
    for k, w in enumerate(words):
        near = [a for a, b in chunks if abs(a - w['t0']) <= 0.15]
        if near: w['t0'] = min(near, key=lambda a: abs(a - w['t0']))
    for k in range(1, len(words)):              # ordre strict : 2 mots ne s'affichent jamais ensemble
        words[k]['t0'] = max(words[k]['t0'], words[k - 1]['t0'] + 0.06)
    for k, w in enumerate(words):
        nxt = words[k + 1]['t0'] if k + 1 < len(words) else w['seg_end']
        end = nxt
        for a, b in chunks:                      # fin du mot = fin de la plage de parole qui le contient
            if a - 0.05 <= w['t0'] <= b: end = min(nxt, b); break
        w['t1'] = round(max(end, w['t0'] + 0.08), 3); w['t0'] = round(w['t0'], 3); w.pop('seg_end')
    return words


def _speech(src, noise='-38dB', d=0.12):
    sil = _silences(src, noise, d); total = _dur(src); out, t = [], 0.0
    for a, b in sil:
        if a - t > 0.06: out.append((t, a))
        t = b
    if total - t > 0.06: out.append((t, total))
    return out


def _silences(src, noise='-38dB', d=0.30):
    err = subprocess.run(['ffmpeg', '-i', src, '-af', f'highpass=f=100,silencedetect=noise={noise}:d={d}',
                          '-f', 'null', '-'], capture_output=True, text=True).stderr
    ev = re.findall(r'silence_(start|end): ([0-9.]+)', err)
    out, cur = [], None
    for k, v in ev:
        if k == 'start': cur = float(v)
        elif cur is not None: out.append((cur, float(v))); cur = None
    return out


def phrases(words, src, pause=0.30):
    """Morceaux de prise coupés UNIQUEMENT dans les vrais silences mesurés (>= pause s) :
    une coupe ne tombe jamais au milieu d'un mot, quelle que soit la précision de Whisper.
    Les mots sont rattachés au morceau le plus proche de leur début (le DTW peut avoir
    ~0,3 s de retard : un mot qui tombe dans un silence revient au morceau précédent)."""
    total = _dur(src)
    chunks = [c for c in _speech(src, d=pause) if c[1] - c[0] > 0.12]
    def assign(ws):
        res = [{'t0': a, 't1': b, 'words': []} for a, b in chunks]
        for w in ws:
            best, bd = None, 9
            for i, (a, b) in enumerate(chunks):
                d = 0 if a - 0.05 <= w['t0'] <= b else (w['t0'] - b if w['t0'] > b else (a - w['t0']) * 1.5)
                if d < bd: best, bd = i, d
            if best is not None: res[best]['words'].append(w)
        return res
    # (Le DTW de Whisper, avec flash_attn=False, est juste à ~0,1 s près : on ne le décale pas.
    #  Une respiration ou un claquement de lèvres avant la phrase fait partie du morceau.)
    out = assign(words)
    out = [p for p in out if p['words']]
    for p in out:
        p['text'] = ' '.join(w['w'] for w in p['words'])
        p['t0'] = max(0.0, p['t0'] - PAD_IN); p['t1'] = min(total, p['t1'] + PAD_OUT)
    for a, b in zip(out, out[1:]):          # pas de chevauchement entre deux morceaux
        if a['t1'] > b['t0']:
            m = (a['t1'] - PAD_OUT + b['t0'] + PAD_IN) / 2; a['t1'] = m; b['t0'] = m
    return out


def _norm(s):
    return re.sub(r'[^a-zà-ÿ0-9 ]', ' ', s.lower())


def match(ph, script):
    """script : [(t_prevu, texte)]. Fusionne/associe les phrases enregistrées aux phrases du script
    dans l'ordre (programmation dynamique sur la similarité). Une phrase enregistrée sans équivalent
    (ajout de l'utilisateur) est rattachée à la précédente. Retourne la liste des phrases posables,
    chacune avec 't_target' et 'script'."""
    n, m = len(ph), len(script)
    sim = lambda a, b: difflib.SequenceMatcher(None, _norm(a), _norm(b)).ratio()
    INF = -1e9
    dp = [[INF] * (m + 1) for _ in range(n + 1)]; bk = [[None] * (m + 1) for _ in range(n + 1)]
    dp[0][0] = 0
    for i in range(n + 1):
        for j in range(m + 1):
            if dp[i][j] == INF: continue
            for k in range(1, 7):            # 1 à 6 morceaux enregistrés -> 1 phrase du script
                if i + k > n or j + 1 > m: break
                txt = ' '.join(p['text'] for p in ph[i:i + k])
                v = dp[i][j] + sim(txt, script[j][1]) - 0.05 * (k - 1)
                if v > dp[i + k][j + 1]: dp[i + k][j + 1] = v; bk[i + k][j + 1] = (i, j, 'm')
            if j + 1 <= m and dp[i][j] - 0.3 > dp[i][j + 1]:      # phrase du script non dite
                dp[i][j + 1] = dp[i][j] - 0.3; bk[i][j + 1] = (i, j, 's')
            if i + 1 <= n and dp[i][j] - 0.4 > dp[i + 1][j]:      # ajout improvisé
                dp[i + 1][j] = dp[i][j] - 0.4; bk[i + 1][j] = (i, j, 'x')
    i, j, steps = n, m, []
    while (i, j) != (0, 0):
        pi, pj, kind = bk[i][j]; steps.append((pi, i, pj, j, kind)); i, j = pi, pj
    out = []
    for pi, i, pj, j, kind in reversed(steps):
        if kind == 's': continue
        grp = ph[pi:i]
        item = {'t0': grp[0]['t0'], 't1': grp[-1]['t1'], 'text': ' '.join(p['text'] for p in grp),
                'words': [w for p in grp for w in p['words']]}
        if kind == 'm':
            item['t_target'], item['script'] = script[pj][0], script[pj][1]
            item['score'] = round(sim(item['text'], script[pj][1]), 2); out.append(item)
        elif out:          # ajout : collé à la phrase précédente, prise continue conservée
            p = out[-1]; p['t1'] = item['t1']; p['text'] += ' ' + item['text']; p['words'] += item['words']
        else:
            item.update(t_target=0.3, script='(ajout en ouverture)', score=0.0); out.append(item)
    return out


def place(src, ph, out, total=None, min_gap=MIN_GAP):
    """Pose chaque phrase à son t_target (décalée si elle chevaucherait la précédente).
    Écrit une piste voix 48 kHz stéréo. Retourne (débuts réels, mots recalés)."""
    t, starts, words, fc, ins = 0.0, [], [], [], []
    for k, p in enumerate(ph):
        st = max(p['t_target'], t + min_gap if k else p['t_target'])
        p['t_start'] = round(st, 3); p['shift'] = round(st - p['t_target'], 2)
        d = p['t1'] - p['t0']; t = st + d; starts.append(st)
        for w in p['words']:
            words.append({'w': w['w'], 't0': round(w['t0'] - p['t0'] + st, 3), 't1': round(w['t1'] - p['t0'] + st, 3)})
        ms = int(st * 1000)
        fc.append(f"[0:a]atrim={p['t0']:.3f}:{p['t1']:.3f},asetpts=PTS-STARTPTS,"
                  f"afade=t=in:d=0.02,afade=t=out:st={max(0, d - 0.04):.3f}:d=0.04,adelay={ms}|{ms}[p{k}]")
    end = max(total or 0, t + 0.2)
    fc.append(''.join(f'[p{k}]' for k in range(len(ph))) +
              f'amix=inputs={len(ph)}:normalize=0,apad=whole_dur={end:.3f}[o]')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', src, '-filter_complex', ';'.join(fc), '-map', '[o]',
                    '-ar', '48000', '-ac', '2', out], check=True)
    json.dump(words, open(os.path.splitext(out)[0] + '_mots.json', 'w'), ensure_ascii=False)
    return starts, words


def report(ph):
    for p in ph:
        flag = '  <- décalée' if p.get('shift', 0) > 0.05 else ''
        low = '  <- texte très adapté, à vérifier' if p.get('score', 1) < 0.45 else ''
        print(f"{p['t_target']:6.2f} -> {p.get('t_start', 0):6.2f}  [{p['t0']:.2f}-{p['t1']:.2f} prise]  "
              f"{p['text'][:70]}{flag}{low}")


def check_sync(voice_track, sub_words, model=None, tol=0.10):
    """Contrôle du calage des sous-titres sur la piste voix posée (même timeline que le MP4).
    Vérité terrain = le son : chaque attaque après une pause (début de plage de parole mesuré,
    pause >= 0,12 s) doit coïncider avec le début d'un sous-titre à tol près (0,10 s = 3 images),
    et aucun sous-titre ne doit démarrer pendant un silence. (Le DTW de Whisper n'est pas une
    référence : il a lui-même un retard variable.) Retourne (ok, rapport)."""
    import statistics
    ons = [(a, b) for a, b in _speech(voice_track, noise='-32dB', d=0.12) if b - a > 0.10]
    starts = sorted(w['t0'] for w in sub_words)
    errs, miss = [], []
    for a, b in ons:
        near = min(starts, key=lambda t: abs(t - a))
        if abs(near - a) > tol: miss.append((round(a, 2), round(near, 2)))
        else: errs.append(abs(near - a))
    voiced = _speech(voice_track, noise='-38dB', d=0.12)      # vrai silence = sous -38 dB
    in_sil = []
    for t in starts:
        if not any(a - tol <= t <= b for a, b in voiced): in_sil.append(round(t, 2))
    med = statistics.median(errs) if errs else 9
    rep = (f"{len(ons)} attaques mesurées, {len(errs)} calées à 3 images près (écart médian {med*1000:.0f} ms), "
           f"{len(miss)} hors tolérance, {len(in_sil)} sous-titres qui démarrent dans un silence")
    for m in miss[:20]: rep += f"\n  attaque à {m[0]} s : sous-titre le plus proche à {m[1]} s"
    for t in in_sil[:20]: rep += f"\n  sous-titre à {t} s dans un silence"
    ok = len(errs) >= 0.9 * len(ons) and med <= 0.05 and not in_sil and len(miss) <= max(1, len(ons) // 20)
    return ok, rep


def place_natural(src, ph, out, start=0.35, min_gap=0.20, max_gap=0.70, extra=None, tail=0.0):
    """Placement NATUREL de la prise (règle : le découpage doit sonner naturel).
    - Les phrases restent dans l'ordre et gardent leur débit : aucune accélération ni étirement.
    - Entre deux phrases, on garde la vraie pause de l'utilisateur, ramenée entre min_gap et max_gap
      (les hésitations trop longues sont raccourcies, les enchaînements trop serrés aérés).
    - La pause gardée contient le vrai son de la pièce (souffle, ambiance), pas un silence numérique ;
      seules les pauses VOULUES (extra = {index_phrase: secondes ajoutées après elle}) ajoutent du vide,
      à placer sur des plans qui ont leur propre son (vagues, drone…).
    - Fondus de 15 ms à chaque raccord pour éviter les clics.
    Retourne (débuts des phrases sur la nouvelle piste, mots recalés, fin de la voix)."""
    extra = extra or {}
    _protect_edges(src, ph)
    t, starts, words, fc = start, [], [], []
    for k, p in enumerate(ph):
        nxt = ph[k + 1]['t0'] if k + 1 < len(ph) else None
        g0 = (nxt - p['t1']) if nxt is not None else 0.0
        g = min(max(g0, min_gap), max_gap) if nxt is not None else tail
        keep = max(0.0, min(g0, g))                     # vraie pause conservée (son de la pièce)
        a, b = p['t0'], p['t1'] + keep
        starts.append(round(t, 3)); p['t_start'] = round(t, 3)
        lag = 0.0
        for w in p['words']:
            words.append({'w': w['w'], 't0': round(w['t0'] - p['t0'] + t - lag, 3),
                          't1': round(min(w['t1'], p['t1']) - p['t0'] + t - lag, 3), 'first': w is p['words'][0]})
        d = b - a; ms = int(t * 1000)
        fc.append(f"[0:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.015,"
                  f"afade=t=out:st={max(0, d - 0.015):.3f}:d=0.015,adelay={ms}|{ms}[p{k}]")
        t += (p['t1'] - p['t0']) + g + extra.get(k, 0.0)
    end = t
    fc.append(''.join(f'[p{k}]' for k in range(len(ph))) +
              f'amix=inputs={len(ph)}:normalize=0,apad=whole_dur={end + 0.05:.3f}[o]')
    # NB : jamais « apad,atrim » après adelay+amix : atrim recale sur les horodatages et avance
    # toute la piste du retard du premier morceau. apad=whole_dur + -t à la sortie.
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', src, '-filter_complex', ';'.join(fc), '-map', '[o]',
                    '-ar', '48000', '-ac', '2', '-t', f'{end + 0.05:.3f}', out], check=True)
    words = snap_words(words, out)
    return starts, words, end


def snap_words(words, track, win=(0.30, 0.10)):
    """Dans une phrase, chaque mot qui suit une micro-pause est recalé sur l'attaque mesurée la plus
    proche (fenêtre : 0,30 s avant, 0,10 s après) ; ordre strict, fin = début du mot suivant."""
    ons = [a for a, b in _speech(track, noise='-32dB', d=0.08) if b - a > 0.06]
    for w in words:
        if w.get('first'): continue
        c = [o for o in ons if w['t0'] - win[0] <= o <= w['t0'] + win[1]]
        if c: w['t0'] = round(min(c, key=lambda o: abs(o - w['t0'])), 3)
    for k in range(1, len(words)):
        words[k]['t0'] = max(words[k]['t0'], words[k - 1]['t0'] + 0.06)
    for k, w in enumerate(words):
        nx = words[k + 1]['t0'] if k + 1 < len(words) else w['t1']
        w['t1'] = round(max(w['t0'] + 0.08, min(w['t1'], nx)), 3)
        w.pop('first', None)
    return words


def fix_words(words, fixes):
    """Corrige le texte des mots (erreurs de Whisper) sans toucher au calage :
    fixes = [('mot1|mot2', 'rempl1|rempl2|rempl3')] ; le temps de la séquence d'origine est
    réparti sur les mots de remplacement au prorata de leur longueur. La ponctuation isolée
    ('?', '!') est recollée au mot précédent."""
    ws = []
    for w in words:
        if ws and w['w'] in ('?', '!', ':', ';'):
            ws[-1] = dict(ws[-1], w=ws[-1]['w'] + ' ' + w['w'], t1=max(ws[-1]['t1'], w['t1'])); continue
        if ws and w['w'][:1] in ('?', '!') and len(w['w']) > 1:
            ws[-1] = dict(ws[-1], w=ws[-1]['w'] + ' ' + w['w'][0]); w = dict(w, w=w['w'][1:].strip())
        ws.append(dict(w))
    out, i = [], 0
    while i < len(ws):
        for key, rep in fixes:
            ks = key.split('|')
            if [x['w'] for x in ws[i:i + len(ks)]] == ks:
                span = ws[i:i + len(ks)]; t0, t1 = span[0]['t0'], span[-1]['t1']
                reps = [r for r in rep.split('|') if r]
                tot = sum(len(r) for r in reps); t = t0
                for r in reps:
                    dt = (t1 - t0) * len(r) / tot
                    out.append({'w': r, 't0': round(t, 3), 't1': round(t + dt, 3)}); t += dt
                i += len(ks); break
        else:
            out.append(ws[i]); i += 1
    return out


def align_words(words, track, wa=10.0, snap=0.25):
    """Calage final mot à mot sur la piste voix posée :
    1. align.align (kit) répartit les mots sur les vraies plages de parole au prorata des syllabes,
       guidé par les temps Whisper (DTW, retard déjà retiré) ;
    2. chaque attaque mesurée après une pause attire le début de mot le plus proche (<= 0,25 s).
    C'est ce qui donne un calage à 3 images près ; vérifier ensuite avec check_sync."""
    import align, re
    merged = []   # ponctuation française espacée (« ! », « : ») : collée au mot d'avant, jamais seule à l'écran
    for w in words:
        if merged and re.fullmatch(r'[!?:;…–»]+', w['w'].strip()):
            merged[-1] = dict(merged[-1], w=merged[-1]['w'] + ' ' + w['w'].strip(), t1=w.get('t1', merged[-1].get('t1')))
        else: merged.append(w)
    words = merged
    texts = [w['w'] for w in words]
    al = align.align(texts, track, anchors=[w['t0'] - 0.4 for w in words], wa=wa)
    al = [a if a else dict(w) for a, w in zip(al, words)]
    ons = [a for a, b in _speech(track, noise='-32dB', d=0.12) if b - a > 0.10]
    for o in ons:
        k = min(range(len(al)), key=lambda i: abs(al[i]['t0'] - o))
        # une attaque AVANT le mot est souvent une respiration : on ne recule un mot que de 0,12 s
        if 0 < (al[k]['t0'] - o) <= 0.12 or 0 < (o - al[k]['t0']) <= snap:
            lo = al[k - 1]['t0'] + 0.06 if k else 0
            hi = al[k + 1]['t0'] - 0.06 if k + 1 < len(al) else 9e9
            if lo <= o <= hi: al[k]['t0'] = round(o, 3)
    for k, w in enumerate(al):
        nx = al[k + 1]['t0'] if k + 1 < len(al) else w['t1']
        w['t1'] = round(max(w['t0'] + 0.08, min(w['t1'], nx)), 3)
    return al


def _env(src, hop=0.05):
    import numpy as np, soundfile as sf
    tmp = os.path.splitext(src)[0] + '_env48.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-ac', '1', '-ar', '48000', tmp], check=True)
    x, sr = sf.read(tmp); n = int(hop * sr)
    e = np.array([np.sqrt(np.mean(x[i:i + n] ** 2) + 1e-12) for i in range(0, len(x) - n, n)])
    return 20 * np.log10(e + 1e-9), hop


def _protect_edges(src, ph, margin_db=8.0, max_ext=0.5):
    """Règle : la voix n'est coupée nulle part. Chaque morceau est prolongé (fin) et avancé (début)
    tant que le son dépasse le bruit de fond de la pièce + 8 dB (fins de mots qui retombent
    doucement, consonnes finales), sans jamais mordre sur le morceau voisin."""
    import numpy as np
    db, hop = _env(src)
    floor = float(np.percentile(db, 10))
    thr = floor + margin_db
    total = len(db) * hop
    for k, p in enumerate(ph):
        nxt = ph[k + 1]['t0'] if k + 1 < len(ph) else total
        prv = ph[k - 1]['t1'] if k else 0.0
        t1 = p['t1']
        while t1 + hop <= min(nxt - 0.02, p['t1'] + max_ext) and db[min(len(db) - 1, int(t1 / hop))] > thr:
            t1 += hop
        p['t1'] = round(t1 + 0.03, 3) if t1 > p['t1'] else p['t1']
        t0 = p['t0']
        while t0 - hop >= max(prv + 0.02, p['t0'] - 0.25) and db[max(0, int((t0 - hop) / hop))] > thr:
            t0 -= hop
        p['t0'] = round(t0, 3)
    return floor


def check_intelligible(voice_track, final_media, model, prompt='', min_ratio=0.95):
    """La voix reste-t-elle compréhensible sous les bruitages ? Whisper transcrit la voix seule puis le mix
    final : les mots perdus dans le mix sont masqués. Retourne (ok, ratio, [(t, mot perdu)]).
    Test : pluie forte sous une voix -> 4 mots sur 20 retrouvés, quand un modèle d'écoute la disait « compréhensible ».
    shortcut: seuil 0,95 non calibré sur une vraie voix, à ajuster au premier montage."""
    norm = lambda ws: [w['w'].strip('.,;:!?…«»"').lower() for w in ws]
    ref_w = transcribe(voice_track, model, prompt)
    mix_w = transcribe(final_media, model, prompt)
    ref, mix = norm(ref_w), norm(mix_w)
    sm = difflib.SequenceMatcher(None, ref, mix, autojunk=False)
    found = sum(b.size for b in sm.get_matching_blocks())
    lost = [(round(ref_w[i]['t0'], 2), ref_w[i]['w']) for tag, i1, i2, _, _ in sm.get_opcodes()
            if tag in ('delete', 'replace') for i in range(i1, i2)]
    ratio = found / max(1, len(ref))
    return ratio >= min_ratio, round(ratio, 3), lost


ECHO_MAX = -28.0   # J3 : l'utilisateur entendait l'écho à -23 dB ; -32,6 après sans_echo


def check_voice_intact(voice_track, final_media, total, floor_margin=6.0):
    """Contrôle obligatoire : aucune coupure de voix dans le rendu final.
    1) la piste voix posée doit finir AVANT la fin de la vidéo (marge >= 0,5 s) ;
    2) partout où la voix posée parle (> bruit de fond + 15 dB), le son final ne doit jamais
       tomber à un quasi-silence (< -50 dB) : un trou = une coupure (filtre, limiteur, troncature).
    Retourne (ok, rapport)."""
    e = echo_db(voice_track)
    print('ECHO RESTANT', e, 'dB sous la voix')
    assert e <= ECHO_MAX, f'écho de pièce audible dans la voix ({e} dB) : passer la prise ENTIÈRE par sans_echo avant de la découper'
    import numpy as np
    dv, hop = _env(voice_track); df, _ = _env(final_media)
    live = dv[dv > -100]
    floor = float(np.percentile(live, 10)) if len(live) else -90
    speak = dv > max(floor + 15, -45)                 # la voix parle vraiment (pas un souffle)
    vend = (np.nonzero(speak)[0][-1] + 1) * hop if speak.any() else 0
    n = min(len(dv), len(df))
    # trou = la voix parle mais le son final reste sous -50 dB sur toute une fenêtre de ±0,1 s
    # (tolère le léger décalage de l'encodeur AAC) ; une vraie coupure dure plusieurs fenêtres.
    bad = [i for i in range(n) if speak[i] and df[max(0, i - 2):i + 3].max() < -50]
    runs, cur = [], []
    for i in bad:
        if cur and i != cur[-1] + 1: runs.append(cur); cur = []
        cur.append(i)
    if cur: runs.append(cur)
    holes = [(round(r[0] * hop, 2), round(len(r) * hop, 2)) for r in runs]
    ok = (total - vend) >= 0.5 and not holes and len(df) * hop >= vend
    rep = (f"voix jusqu'à {vend:.2f} s, vidéo {total:.2f} s (marge {total - vend:.2f} s), "
           f"{len(holes)} coupure(s) de voix" + (f" : {holes[:10]}" if holes else '')
           + ('' if len(df) * hop >= vend else f", SON FINAL ARRÊTÉ à {len(df) * hop:.2f} s"))
    return ok, rep


def _wpe(y):
    """y (micros, échantillons) à 48 kHz -> sans la traîne de la pièce (WPE : prédiction linéaire, aucun décalage)."""
    import numpy as np
    from nara_wpe.wpe import wpe
    from nara_wpe.utils import stft, istft
    Y = stft(y, size=2048, shift=512).transpose(2, 0, 1)
    Z = np.concatenate([wpe(Y[k:k + 32], taps=20, delay=2, iterations=3, statistics_mode='full')
                        for k in range(0, len(Y), 32)]).transpose(1, 2, 0)   # par bandes : la prise entière d'un coup sature la mémoire
    return istft(Z, size=2048, shift=512)[:, :y.shape[1]]


def _lire48(src):
    import numpy as np
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-vn', '-ac', '2', '-ar', '48000', '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).T.astype(np.float64)


def _part_echo(avant, apres):
    import numpy as np
    return float(10 * np.log10(((avant - apres) ** 2).sum() / (avant ** 2).sum() + 1e-12))


def echo_db(src):
    """Écho de pièce qui reste dans une voix, en dB sous la voix (ce que le WPE trouve encore à enlever)."""
    x = _lire48(src).mean(0)[None]
    return round(_part_echo(x, _wpe(x)), 1)


def sans_echo(src, out, durees=None):
    """Prise brute -> out (mono 48 kHz, même durée, même calage) sans l'écho de la pièce, et sur UN micro : mélanger
    les deux micros du téléphone brouille la voix. durees : durée de chaque prise si src en contient plusieurs (l'écho
    change avec la place du téléphone). À appeler sur la prise entière, avant toute découpe."""
    import numpy as np, soundfile as sf
    x = _lire48(src); n = x.shape[1]
    b = [0] + [min(n, int(round(c * 48000))) for c in np.cumsum(durees[:-1] if durees else [])] + [n]
    res = []
    for i, j in zip(b, b[1:]):
        if not np.abs(x[:, i:j]).max(): res.append(np.zeros(j - i)); continue
        y = x[:, i:j]; z = _wpe(y)
        k = min((0, 1), key=lambda c: _part_echo(y[c], z[c]) if y[c].any() else 99)   # micro le moins réverbéré
        print(f'ECHO ENLEVÉ {_part_echo(y[k], z[k]):.1f} dB sous la voix (micro {k + 1})'); res.append(z[k])
    r = np.concatenate(res); sf.write(out, r / max(1.0, np.abs(r).max() / 0.99), 48000)
    return out
