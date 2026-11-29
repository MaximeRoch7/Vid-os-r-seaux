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
    g, lim = -14 - I0, 0.70
    for _ in range(10):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', mix, '-af',
                        f'volume={g}dB,alimiter=limit={lim}:level=false:attack=2:release=60,aresample=192000,'
                        f'alimiter=limit={lim}:level=false,aresample=48000', '-ac', '2', tmpw], check=True)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', F, '-i', tmpw, '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                        '-c:a', 'aac', '-b:a', '192k', '-ac', '2', '-ar', '48000', '-movflags', '+faststart',
                        '-t', str(T), '-f', 'mp4', tmpv], check=True)
        I, P = meas(tmpv); print(f'gain {g:+.1f} dB, limite {lim:.2f} -> {I} LUFS, crête {P} dB')
        if abs(I + 14) <= 0.3 and P <= -1.6: break
        if P > -1.6: lim *= 10 ** ((-1.8 - P) / 20)
        g += (-14 - I)
    os.replace(tmpv, F); os.remove(tmpw)
    return I, P


if __name__ == '__main__':
    fix(sys.argv[1], sys.argv[2], float(sys.argv[3]))
