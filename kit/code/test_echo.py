"""python3 kit/code/test_echo.py : sans_echo enlève un écho de pièce simulé sans décaler la voix."""
import os, tempfile
import numpy as np, soundfile as sf
from scipy.signal import fftconvolve
import voicecut as vc

r = np.random.default_rng(0); sr = 48000; n = 12 * sr
env = np.repeat(r.random(n // 4800 + 1) > 0.5, 4800)[:n] * 1.0   # « syllabes » de 0,1 s
sec = r.standard_normal(n) * env * 0.05
t = np.arange(int(0.4 * sr)) / sr
rir = r.standard_normal((2, len(t))) * np.exp(-t / 0.06) * 0.02; rir[:, 0] = 1
x = np.stack([fftconvolve(sec, h)[:n] for h in rir], 1)
with tempfile.TemporaryDirectory() as d:
    a, b = d + '/a.wav', d + '/b.wav'; sf.write(a, x, sr); vc.sans_echo(a, b, [5.0, 7.0]); y, _ = sf.read(b)
err = lambda z: 10 * np.log10(((z - sec) ** 2).sum() / (sec ** 2).sum())
print('écart avec la voix sèche : avant %.1f dB, après %.1f dB' % (err(x[:, 0]), err(y)))
assert len(y) == n and err(y) < err(x[:, 0]) - 3
