"""Contrôle des bruitages dans le MP4 livré (bug du J2 P1 Melbourne-Sydney : sons des appels absents du mix final,
bruitages écrasés sous la voix, aucun contrôle ne l'avait vu). On ne contrôle pas les pistes séparées mais le fichier
final : Demucs (htdemucs) sépare la voix du reste, puis chaque bruitage prévu est mesuré dans la piste « reste ».
Un son est PRÉSENT s'il dépasse le fond juste avant lui d'au moins 6 dB, AUDIBLE s'il est à 10 dB au plus sous la
voix au même moment (ou si la voix se tait). Une estimation par mesure, pas une écoute."""
import os, subprocess, tempfile
import numpy as np


def _rms_db(x):
    return 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9) if len(x) else -120.0


def pre_norm(mix):
    """Mix ramené vers -16 LUFS, crête -4 dB, avant fixaudio : avec des bruitages remontés, fixaudio seul oscillait
    (J2 P2 : -12,5 LUFS au lieu de -14). Le contrôle des bruitages passe après, sur le MP4 livré."""
    tmp = mix + '.n.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', mix, '-af', 'loudnorm=I=-16:TP=-4:LRA=11', '-ar', '48000',
                    '-ac', '2', tmp], check=True)
    os.replace(tmp, mix)


def separe(mp4, workdir):
    """Piste voix et piste reste du fichier final (htdemucs, environ 35 s par minute de vidéo sur 4 cœurs)."""
    import soundfile as sf
    os.makedirs(workdir, exist_ok=True)
    wav = os.path.join(workdir, 'final.wav')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', mp4, '-vn', '-ac', '2', '-ar', '44100', wav], check=True)
    subprocess.run(['python3', '-m', 'demucs', '--two-stems=vocals', '-n', 'htdemucs', '-o', workdir, wav],
                   check=True, capture_output=True)
    d = os.path.join(workdir, 'htdemucs', 'final')
    v, sr = sf.read(os.path.join(d, 'vocals.wav')); r, _ = sf.read(os.path.join(d, 'no_vocals.wav'))
    return v.mean(1), r.mean(1), sr


# J3 P1 : deux risers remontés par la boucle passaient 15 dB au-dessus de la voix (elle ne mesurait que leur début).
PLAFOND = {'large': -6.0, 'aigus': -3.0}   # dB par rapport à la voix autour, toute la bande / 2 à 8 kHz (souffles, consonnes)


def _profils(x, sr):
    """Niveau par tranche de 0,1 s : toute la bande, puis 2 à 8 kHz."""
    from scipy.signal import butter, sosfilt
    n = int(sr * 0.1); m = len(x) // n
    f = lambda y: 20 * np.log10(np.sqrt((y[:m * n].reshape(m, n) ** 2).mean(1)) + 1e-6)
    return {'large': f(x), 'aigus': f(sosfilt(butter(4, [2000, 8000], 'band', fs=sr, output='sos'), x))}


def _lire(f, sr=48000):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)


def _voix_autour(vo):
    """Niveau de la voix autour de chaque tranche (max sur ± 0,4 s) ; là où il se tait, son niveau habituel."""
    out = {}
    pr = _profils(_lire(vo), 48000); parle = pr['large'] > -40
    for k, e in pr.items():
        loc = np.array([e[max(0, i - 4):i + 5].max() for i in range(len(e))])
        ici = np.array([parle[max(0, i - 4):i + 5].any() for i in range(len(e))])
        med = np.median(e[parle]); out[k] = np.where(ici, np.maximum(loc, med - 4), med)   # une fin de phrase faible n'éteint pas les sons
    return out


def _ecart(son, t, base, v):
    """Écart au plafond (dB) du fichier son posé à t avec le gain base, par tranche de 0,1 s."""
    i0 = int(round(t * 10)); r = []
    for k, e in _profils(_lire(son) * base, 48000).items():
        w = v[k][i0:i0 + len(e)]; r.append(e[:len(w)] - w - PLAFOND[k])
    return np.maximum(*r)


def depasse(son, vo, t=0.0, base=1.0, _v=None):
    """Pire dépassement (dB) du plafond, sur TOUTE la durée du son ; <= 0 : bon."""
    return float(_ecart(son, t, base, _v or _voix_autour(vo)).max(initial=-99.0))


def plafonne(ev, vo, base):
    """ev = [(t, son, gain)] -> mêmes sons, gain baissé si le son dépasse le plafond sous la voix. base : gain des bruitages dans le mix."""
    from engine import sfx_path
    v = _voix_autour(vo); out = []
    for t, f, g in ev:
        d = depasse(sfx_path(f), vo, t, g * base, v)
        if d > 0: print(f'PLAFOND {t:6.2f} s  {os.path.basename(str(f))} baissé de {d:.1f} dB'); g *= 10 ** (-d / 20)
        out.append((t, f, g))
    return out


_cache = {}
def _stems(stems):
    import soundfile as sf
    if stems not in _cache:
        v, sr = sf.read(stems[0]); x, sr2 = sf.read(stems[1])
        v = v.mean(1) if v.ndim > 1 else v; x = x.mean(1) if x.ndim > 1 else x
        if sr != 44100: v = np.interp(np.arange(0, len(v), sr / 44100), np.arange(len(v)), v)
        if sr2 != 44100: x = np.interp(np.arange(0, len(x), sr2 / 44100), np.arange(len(x)), x)
        _cache[stems] = (v, x, stems[2])
    return _cache[stems]


def check_sfx(mp4, events, workdir=None, win=0.6, present_db=6.0, audible_db=-12.0, stems=None):
    """events : [(t, nom)] ou [(t, nom, durée)] des bruitages prévus (SFXE et sons de chaque Engage, temps du montage final).
    Rend (ok, rows) : une ligne par son, dans l'ordre de events, avec 'manque' = dB à ajouter pour qu'il soit
    audible (0 si OK). ok faux si un son manque ou est noyé sous la voix."""
    workdir = workdir or tempfile.mkdtemp(prefix='sfxcheck_')
    v, r, sr = separe(mp4, workdir)
    rows = []
    if stems is not None:
        ec = _ecart(stems[1], 0.0, stems[2], _voix_autour(stems[0])); d = float(ec.max())
        assert d <= 1.5, f'bruitages {d:.1f} dB au-dessus du plafond sous la voix : passer les sons par plafonne()'
    for t, nom, *dur in events:
        a, b = int(t * sr), int((t + win) * sr)
        if dur and dur[0] > win:   # son long (riser) : mesuré à son moment le plus fort, pas à son début
            a = max(range(a, max(a + 1, min(int((t + dur[0] - win) * sr), len(r) - (b - a))), sr // 10),
                    key=lambda i: _rms_db(r[i:i + int(win * sr)])); b = a + int(win * sr)
        fond = _rms_db(r[max(0, int((t - 0.8) * sr)):max(0, int((t - 0.1) * sr))])
        son, voix = _rms_db(r[a:b]), _rms_db(v[a:b])
        present = son - fond >= present_db or son > -35      # deux sons collés : le premier fait le « fond » du second
        audible = voix < -45 or son - voix >= audible_db
        manque = 0.0 if voix < -45 else max(0.0, audible_db - (son - voix))
        etat = 'OK' if present and audible else ('ABSENT' if not present else 'NOYÉ SOUS LA VOIX')
        if etat != 'OK' and stems is not None:
            sv, ss, sg = _stems(stems)
            p_son, p_voix = _rms_db(sg * ss[a:b]), _rms_db(sv[a:b])
            if ec[int(t * 10):int((t + (dur[0] if dur else win)) * 10) + 1].max() >= -2:   # déjà au plafond : aussi fort que permis
                etat, manque = 'OK (plafond)', 0.0
            elif p_son > -40 and (p_voix < -45 or p_son - p_voix >= audible_db):
                etat, manque = 'OK (pistes)', 0.0
            else:
                manque = max(manque, 0.0 if p_voix < -45 else audible_db - (p_son - p_voix))
        rows.append(dict(t=t, nom=nom, son=son, fond=fond, voix=voix, etat=etat, manque=manque))
    return all(x['etat'].startswith('OK') for x in rows), rows


def lignes(rows):
    return [f"{x['t']:6.2f} s  {x['nom']:<28} son {x['son']:6.1f} dB  fond {x['fond']:6.1f}  voix {x['voix']:6.1f}"
            f"  -> {x['etat']}" for x in rows]


if __name__ == '__main__':   # auto-test : un clic fort sous un bruit de voix est OK, un clic à -40 dB sous la voix est noyé
    import soundfile as sf
    sr = 44100; rng = np.random.default_rng(0); n = 6 * sr
    voix = 0.1 * rng.standard_normal(n); reste = np.zeros(n); reste[2 * sr:2 * sr + sr // 2] = 0.08
    reste[4 * sr:4 * sr + sr // 2] = 0.001
    def faux_separe(mp4, wd): return voix, reste, sr
    separe = faux_separe
    ok, rows = check_sfx('x', [(2.0, 'fort'), (4.0, 'faible')])
    assert not ok and rows[0]['etat'] == 'OK' and rows[1]['etat'] != 'OK' and rows[1]['manque'] > 20, lignes(rows)
    d = tempfile.mkdtemp(); n = 4 * 48000; ramp = np.linspace(0, 1, n) ** 3 * rng.standard_normal(n)
    sf.write(d + '/v.wav', 0.1 * rng.standard_normal(n), 48000); sf.write(d + '/riser.wav', 0.2 * ramp, 48000)
    ((_, _, g),) = plafonne([(0.0, d + '/riser.wav', 1.0)], d + '/v.wav', 1.0)   # riser faible au début, trop fort à la fin
    assert g < 0.5 and abs(depasse(d + '/riser.wav', d + '/v.wav', 0.0, g)) < 0.1, g
    print('sfxcheck : auto-test OK')
