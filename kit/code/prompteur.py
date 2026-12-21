"""Prompteur karaoké pour la voix off face caméra (méthode face cam, utilisée depuis le jour 1 Adélaïde -> Melbourne).
Vidéo paysage à afficher en écran scindé juste sous l'objectif (Samsung Fold : appli caméra en bas, prompteur en haut).
La phrase en cours s'affiche en grand, les mots s'allument au rythme à tenir (mot actif en mandarine), la phrase suivante
est annoncée en petit dessous, une barre mandarine compte le temps de respiration entre deux phrases.
Usage : make_prompter([texte, ...], 'J2_prompteur.mp4')  ou  lines=[(texte, durée_voulue_ou_None), ...]"""
import os, re, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from engine import FONT_B, FONT_M, ACCENT, DARK

WHITE, GREY, DIM = (255, 255, 255), (110, 120, 130), (70, 78, 86)


def syllables(w):
    w = w.lower()
    if re.fullmatch(r'\d+', w):                       # 1885 -> « mille huit cent quatre-vingt-cinq »
        return max(2, len(w) * 2)
    n = len(re.findall(r'[aeiouyàâäéèêëîïôöùûüœ]+', w))
    if w.endswith('e') and n > 1: n -= 1               # e muet final
    return max(1, n)


def word_times(text, dur=None, rate=5.2):
    """Durée de chaque mot : syllabes / débit + petites pauses après la ponctuation."""
    ws = text.split()
    base = [syllables(re.sub(r'[^\w\'-]', '', w) or 'a') / rate for w in ws]
    pause = [0.35 if w.endswith(('…', '...')) else 0.25 if w[-1] in ',;:' else 0.0 for w in ws]
    nat = sum(base) + sum(pause[:-1])
    k = (dur / nat) if dur else 1.0
    t, out = 0.0, []
    for w, b, p in zip(ws, base, pause):
        out.append((w, t, t + b * k)); t += (b + p) * k
    return out, t


def _wrap(d, ws, f, maxw):
    lines, cur = [], []
    for w in ws:
        test = ' '.join(x[0] for x in cur + [w])
        if cur and d.textlength(test, font=f) > maxw: lines.append(cur); cur = [w]
        else: cur.append(w)
    if cur: lines.append(cur)
    return lines


def make_prompter(lines, out, size=(1600, 720), fps=30, rate=5.2, gap=1.1, lead=3.0, tail=2.0, video=None, tcs=None):
    """video + tcs (timecode montage de chaque phrase) : le rendu passe dans un coin, calé pour que le plan de
    la phrase soit à l'écran quand il la dit (choix de l'utilisateur du 21 déc. 2026)."""
    W, H = size
    vid = _Frames(video, int(H * 0.9)) if video else None
    assert not video or (tcs and len(tcs) == len(lines)), 'video demande un timecode par phrase'
    tw = W - 160 - (int(H * 0.9 * 9 / 16) + 40 if vid else 0)          # largeur du texte, coin vidéo à droite
    cx = (tw + 160) / 2                                                 # centre de la zone de texte
    fb, fn, fs = ImageFont.truetype(FONT_B, int(H * 0.095)), ImageFont.truetype(FONT_M, int(H * 0.05)), ImageFont.truetype(FONT_M, int(H * 0.04))
    items, t = [], lead
    for x in lines:
        text, dur = (x, None) if isinstance(x, str) else x
        wt, d = word_times(text, dur, rate)
        items.append((t, d, text, [(w, t + a, t + b) for w, a, b in wt])); t += d + gap
    total = t - gap + tail
    d0 = ImageDraw.Draw(Image.new('RGB', (1, 1)))
    cmd = ['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(fps), '-i', '-',
           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(int(total * fps)):
        tt = i / fps
        im = Image.new('RGB', (W, H), DARK); d = ImageDraw.Draw(im)
        k = max([j for j, it in enumerate(items) if it[0] - gap <= tt] or [0])
        t0, dur, text, wt = items[k]
        d.text((40, 26), f'{k + 1} / {len(items)}', font=fs, fill=GREY)
        if tt < lead:                                            # décompte
            n = str(int(lead - tt) + 1)
            d.text((cx - d.textlength(n, font=fb) / 2, H * 0.12), n, font=fb, fill=ACCENT)
        if vid:
            v = vid.at(tcs[k] + tt - t0)
            im.paste(v, (W - v.width - 30, (H - v.height) // 2))
        rows = _wrap(d0, wt, fb, tw)
        lh = int(H * 0.125); y = (H * 0.36) - len(rows) * lh / 2       # texte en haut : au plus près de l'objectif
        for row in rows:
            x = cx - d.textlength(' '.join(w for w, _, _ in row), font=fb) / 2
            for w, a, b in row:
                col = ACCENT if a <= tt < b else (WHITE if tt >= a else DIM)
                d.text((x, y), w, font=fb, fill=col)
                x += d.textlength(w + ' ', font=fb)
            y += lh
        if tt < t0:                                              # respiration avant la phrase : barre qui se vide
            frac = max(0.0, min(1.0, (t0 - tt) / (gap if k else lead)))
            bw = int((tw - 160) * frac)
            d.rounded_rectangle((cx - bw / 2, H * 0.74, cx + bw / 2, H * 0.74 + 10), 5, fill=ACCENT)
        elif k + 1 < len(items):                                 # phrase suivante en petit
            nx = items[k + 1][2]
            while d.textlength(nx, font=fn) > tw: nx = nx.rsplit(' ', 1)[0] + '…'
            d.text((cx - d.textlength(nx, font=fn) / 2, H * 0.74), nx, font=fn, fill=GREY)
        p.stdin.write(im.tobytes())
    p.stdin.close(); p.wait()
    if vid: vid.close()
    return total


class _Frames:
    """Images du rendu, extraites une fois en JPEG (15 i/s, hauteur h) et lues à la demande."""
    def __init__(self, video, h, fps=15):
        import tempfile
        self.dir, self.fps = tempfile.mkdtemp(), fps
        subprocess.run(['ffmpeg', '-v', 'error', '-i', video, '-vf', f'fps={fps},scale=-2:{h}', '-q:v', '3',
                        os.path.join(self.dir, '%05d.jpg')], check=True)
        self.n = len(os.listdir(self.dir)); self.cache = (None, None)
    def at(self, t):
        i = min(self.n, max(1, int(t * self.fps) + 1))
        if self.cache[0] != i: self.cache = (i, Image.open(os.path.join(self.dir, f'{i:05d}.jpg')).convert('RGB'))
        return self.cache[1]
    def close(self):
        import shutil; shutil.rmtree(self.dir, ignore_errors=True)
