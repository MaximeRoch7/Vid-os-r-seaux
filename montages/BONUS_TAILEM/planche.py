"""Planche de contrôle d'un rendu : une image toutes les PAS secondes, 12 par ligne, pages de 4 lignes.
Usage : python3 planche.py rendu.mp4 PAS préfixe [début fin]"""
import sys, subprocess
from PIL import Image, ImageDraw
f, pas, pre = sys.argv[1], float(sys.argv[2]), sys.argv[3]
d = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f],
                         capture_output=True, text=True).stdout)
a, b = (float(sys.argv[4]), float(sys.argv[5])) if len(sys.argv) > 5 else (0, d)
ts = [a + i * pas for i in range(int((b - a) / pas) + 1) if a + i * pas < d - 0.05]
w, h, per = 160, 284, 48
for p in range(0, len(ts), per):
    pg = Image.new('RGB', (w * 12, h * 4), (20, 20, 20))
    for k, t in enumerate(ts[p:p + per]):
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.2f}', '-i', f, '-frames:v', '1', '-vf',
                              f'scale={w}:{h}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
        if len(raw) < w * h * 3: continue
        im = Image.frombytes('RGB', (w, h), raw[:w * h * 3])
        ImageDraw.Draw(im).text((4, 4), f'{int(t // 60)}:{t % 60:04.1f}', fill=(255, 255, 0))
        pg.paste(im, ((k % 12) * w, (k // 12) * h))
    pg.save(f'{pre}_{p // per:02d}.jpg', quality=80); print(f'{pre}_{p // per:02d}.jpg')
