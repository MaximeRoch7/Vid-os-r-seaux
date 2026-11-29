"""Calage mot à mot : répartit les mots sur les plages de parole réelles (silencedetect)
par programmation dynamique, puis à l'intérieur de chaque plage selon le nombre de syllabes."""
import re, subprocess

NUM = {'30': 2, '1905': 4, '1882': 6, '1957': 6, '540': 4, '25': 2, '000': 1, '42': 3, '12': 1, '50': 2,
       '3': 1, '2': 1, '5': 1, '40': 1, 'km/h': 4}


def syl(w):
    core = re.sub(r"[^\wà-ÿ/']", '', w.lower())
    if core in NUM: return NUM[core]
    if core.isdigit(): return max(1, len(core))
    core = core.replace("'", ' ')
    n = 0
    for part in core.split():
        g = re.findall(r'[aeiouyàâäéèêëîïôöùûü]+', part)
        k = len(g)
        if k > 1 and re.search(r'(e|es|ent)$', part) and not part.endswith(('ée', 'ées')):
            k -= 1
        n += max(1, k) if g else 1
    return max(1, n)


def speech_chunks(wav, noise='-38dB', d=0.12):
    out = subprocess.run(['ffmpeg', '-i', wav, '-af', f'highpass=f=100,silencedetect=noise={noise}:d={d}', '-f',
                          'null', '-'], capture_output=True, text=True).stderr
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', wav],
                               capture_output=True, text=True).stdout)
    ev = re.findall(r'silence_(start|end): ([0-9.]+)', out)
    sil = []; cur = None
    for k, v in ev:
        v = float(v)
        if k == 'start': cur = v
        else: sil.append((cur, v)); cur = None
    if cur is not None: sil.append((cur, dur))
    chunks = []; t = 0.0
    for a, b in sil:
        if a - t > 0.06: chunks.append((t, a))
        t = b
    if dur - t > 0.06: chunks.append((t, dur))
    return chunks


def align(words, wav, anchors=None, wa=0.5):
    """words : liste de textes. Retourne [{'w','t0','t1'}]."""
    ch = speech_chunks(wav)
    S = [syl(w) for w in words]
    total_sp = sum(b - a for a, b in ch)
    r = total_sp / sum(S)
    n, m = len(words), len(ch)
    INF = 1e18
    dp = [[INF] * (m + 1) for _ in range(n + 1)]
    bk = [[None] * (m + 1) for _ in range(n + 1)]
    dp[0][0] = 0
    pref = [0]
    for s in S: pref.append(pref[-1] + s)
    end_p = [bool(re.search(r'[.?!,:]$', w)) for w in words]
    strong = [bool(re.search(r'[.?!]$', w)) for w in words]
    for j in range(1, m + 1):
        d = ch[j - 1][1] - ch[j - 1][0]
        for i in range(0, n + 1):
            # chunk vide (bruit, respiration)
            if dp[i][j - 1] < INF:
                c = dp[i][j - 1] + (0.3 + 4 * d if d < 0.5 else 50)
                if c < dp[i][j]: dp[i][j] = c; bk[i][j] = (i, 0)
            for k in range(1, 31):
                i0 = i - k
                if i0 < 0: break
                if dp[i0][j - 1] >= INF: continue
                exp = (pref[i] - pref[i0]) * r
                import math
                c = 3.0 * math.log(max(d, 0.05) / exp) ** 2
                inner = sum(1 for q in range(i0, i - 1) if strong[q])
                c += 8.0 * inner + 0.4 * sum(1 for q in range(i0, i - 1) if end_p[q] and not strong[q])
                if not end_p[i - 1] and j < m: c += 0.15
                if anchors:
                    off = ch[j - 1][0] - anchors[i0]
                    off = off - 0.4  # whisper part un peu en avance
                    c += wa * min(off * off, 6.0)
                c += dp[i0][j - 1]
                if c < dp[i][j]: dp[i][j] = c; bk[i][j] = (i0, k)
    out = [None] * n
    i, j = n, m
    while j > 0:
        i0, k = bk[i][j]
        if k:
            a, b = ch[j - 1]
            tot = pref[i] - pref[i0]
            t = a
            for q in range(i0, i):
                dt = (b - a) * S[q] / tot
                out[q] = {'w': words[q], 't0': round(t, 3), 't1': round(t + dt, 3)}
                t += dt
        i, j = i0, j - 1
    return out
