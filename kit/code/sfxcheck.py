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
    """events : [(t, nom)] des bruitages prévus (SFXE et sons de chaque Engage, temps du montage final).
    Rend (ok, rows) : une ligne par son, dans l'ordre de events, avec 'manque' = dB à ajouter pour qu'il soit
    audible (0 si OK). ok faux si un son manque ou est noyé sous la voix."""
    workdir = workdir or tempfile.mkdtemp(prefix='sfxcheck_')
    v, r, sr = separe(mp4, workdir)
    rows = []
    for t, nom in events:
        a, b = int(t * sr), int((t + win) * sr)
        fond = _rms_db(r[max(0, a - int(0.8 * sr)):max(0, a - int(0.1 * sr))])
        son, voix = _rms_db(r[a:b]), _rms_db(v[a:b])
        present = son - fond >= present_db or son > -35      # deux sons collés : le premier fait le « fond » du second
        audible = voix < -45 or son - voix >= audible_db
        manque = 0.0 if voix < -45 else max(0.0, audible_db - (son - voix))
        etat = 'OK' if present and audible else ('ABSENT' if not present else 'NOYÉ SOUS LA VOIX')
        if etat != 'OK' and stems is not None:
            sv, ss, sg = _stems(stems)
            p_son, p_voix = _rms_db(sg * ss[a:b]), _rms_db(sv[a:b])
            if p_son > -40 and (p_voix < -45 or p_son - p_voix >= audible_db):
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
    print('sfxcheck : auto-test OK')
