"""Corrige le niveau sonore d'un rendu : -14 LUFS (±0,3) et crête vraie <= -1,6 dB, mesurés sur le MP4 final
(après encodage AAC). Usage : python3 fixaudio.py rendu.mp4 mix.wav durée
mix.wav = ambiance + bruitages (+ voix) déjà mixés ; la vidéo est copiée sans réencodage."""
import subprocess, re, sys, os


def meas(p):
    o = subprocess.run(['ffmpeg', '-nostats', '-i', p, '-af', 'ebur128=peak=true', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    return (float(re.findall(r'I:\s+(-?[\d.]+) LUFS', o)[-1]), float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', o)[-1]))


def fix(F, mix, T):
    tmpw, tmpv = mix + '.fix.wav', F + '.tmp.mp4'
    I0, _ = meas(mix)
    g, lim, best, prev = -14 - I0, 0.70, None, None
    for _ in range(14):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', mix, '-af',
                        f'volume={g}dB,alimiter=limit={lim}:level=false:attack=2:release=60,aresample=192000,'
                        f'alimiter=limit={lim}:level=false,aresample=48000', '-ac', '2', tmpw], check=True)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', F, '-i', tmpw, '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                        '-c:a', 'aac', '-b:a', '192k', '-ac', '2', '-ar', '48000', '-movflags', '+faststart',
                        '-t', str(T), '-f', 'mp4', tmpv], check=True)
        I, P = meas(tmpv); print(f'gain {g:+.1f} dB, limite {lim:.2f} -> {I} LUFS, crête {P} dB')
        if P <= -1.5 and (best is None or abs(I + 14) < abs(best[0] + 14)):
            best = (I, P); os.replace(tmpv, F + '.best.mp4')
        if abs(I + 14) <= 0.3 and P <= -1.6: break
        if P > -1.6: lim *= 10 ** ((-1.8 - P) / 20)
        elif P < -2.5: lim = min(0.84, lim * 10 ** ((-2.0 - P) / 20))  # un mix clairsemé (bruitages seuls) a besoin de remonter
        # sécante : sous un limiteur, 1 dB de gain ne donne parfois que 0,3 LU ; pas amorti à 0,8 contre les oscillations
        slope = min(1.0, max(0.25, (I - prev[1]) / (g - prev[0]))) if prev and g != prev[0] else 1.0
        prev = (g, I)
        g += 0.8 * (-14 - I) / slope
    if best is None: raise RuntimeError(f'fixaudio : aucune version avec crête <= -1,5 dB ({I} LUFS, {P} dB)')
    os.replace(F + '.best.mp4', F); os.remove(tmpw)
    if os.path.exists(tmpv): os.remove(tmpv)
    return best


if __name__ == '__main__':
    fix(sys.argv[1], sys.argv[2], float(sys.argv[3]))
