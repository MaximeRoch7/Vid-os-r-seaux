"""Nouveaux éléments du kit (jour 8) : carte de score du golf qui se remplit à coups de tampon (StampCard)
et carte du jour 8 (Norseman → Mundrabilla, Eyre Highway). Même DA que le reste du kit."""
import math, random
from PIL import Image, ImageDraw, ImageFilter
from engine import W, H, font, FONT_B, FONT_M, FONT_R, ACCENT, DARK, ease_out, ease_io
from engine import WHITE, OCEAN, SAND, PAPER, SEA_LIGHT, LAND_EDGE
from gfx import _alpha_in_out, _text_w, _paste, WHITE
from gfx4 import RouteMap


def _stamp_img(text, size=150, color=ACCENT, sub=None):
    """Tampon encreur : double cercle + texte, encre irrégulière (grain), légèrement incliné."""
    s = size
    im = Image.new('RGBA', (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((4, 4, s - 5, s - 5), outline=color + (255,), width=max(5, s // 22))
    d.ellipse((s * 0.13, s * 0.13, s * 0.87, s * 0.87), outline=color + (255,), width=max(2, s // 60))
    lines = text.split('\n')
    f = font(FONT_B, int(s * (0.19 if len(lines) == 1 else 0.16)))
    while max(_text_w(d, l, f) for l in lines) > s * 0.66: f = font(FONT_B, f.size - 2)
    lh = int(f.size * 1.02); y = s / 2 - lh * len(lines) / 2
    for l in lines:
        tw = _text_w(d, l, f); d.text(((s - tw) / 2, y - f.size * 0.12), l, font=f, fill=color + (255,)); y += lh
    rnd = random.Random(hash(text) & 0xffff)
    a = im.getchannel('A'); px = a.load()
    for _ in range(s * s // 9):      # grain d'encre
        x, yy = rnd.randrange(s), rnd.randrange(s)
        px[x, yy] = int(px[x, yy] * rnd.uniform(0.35, 0.8))
    im.putalpha(a)
    return im.rotate(rnd.uniform(-14, 14), resample=Image.BICUBIC)


class StampCard:
    """Carte de score du golf (Nullarbor Links) : 18 cases ; les trous déjà tamponnés sont pleins,
    le trou du moment s'écrase en tampon (rebond + secousse) puis son nom, son par et sa distance s'affichent.
    holes : [(nom, 'Par 3', '175 m', lieu, t_tampon)] — trous tamponnés pendant cet affichage, dans l'ordre.
    before : nombre de trous déjà tamponnés avant cet affichage.  y : haut du panneau."""
    def __init__(self, t0, t1, holes, before=0, total=18, y=300, title='NULLARBOR LINKS',
                 sub='le golf le plus long du monde · 1 365 km'):
        self.t0, self.t1, self.holes, self.before, self.total, self.y = t0, t1, holes, before, total, y
        self.title, self.sub = title, sub
        self.cols, self.cell = 9, 96
        self.pw = self.cols * self.cell + 2 * 44
        self.ph = 2 * self.cell + 300
        self.x = (W - self.pw) // 2
        self.mini = Image.new('RGBA', (80, 80), (0, 0, 0, 0))
        ImageDraw.Draw(self.mini).ellipse((4, 4, 75, 75), fill=ACCENT + (255,))
        ImageDraw.Draw(self.mini).ellipse((16, 16, 63, 63), outline=DARK + (255,), width=4)
        self.big = [_stamp_img(h[0].upper().replace(' ', '\n', 1) if len(h[0]) > 11 else h[0].upper(), 420)
                    for h in holes]

    def _n_done(self, t):
        return self.before + sum(1 for h in self.holes if t >= h[4])

    def draw(self, base, t):
        a = _alpha_in_out(t, self.t0, self.t1, 0.3, 0.3)
        if a <= 0: return
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        x0, y0 = self.x, self.y
        # secousse au moment d'un tampon
        shake = 0
        for h in self.holes:
            dt = t - h[4]
            if 0 <= dt < 0.25: shake = 10 * (1 - dt / 0.25) * math.sin(dt * 90)
        x0 += shake
        d.rounded_rectangle((x0, y0, x0 + self.pw, y0 + self.ph), 34, fill=DARK + (215,))
        d.rounded_rectangle((x0, y0, x0 + self.pw, y0 + 14), 7, fill=ACCENT + (255,))
        d.text((x0 + 44, y0 + 30), self.title, font=font(FONT_B, 52), fill=ACCENT)
        d.text((x0 + 44, y0 + 94), self.sub, font=font(FONT_M, 32), fill=WHITE)
        n = self._n_done(t)
        cnt = f'{n}/{self.total}'
        fc = font(FONT_B, 60); cw = _text_w(d, cnt, fc)
        d.text((x0 + self.pw - 44 - cw, y0 + 26), cnt, font=fc, fill=WHITE)
        gy = y0 + 160
        for i in range(self.total):
            cx = x0 + 44 + (i % self.cols) * self.cell + self.cell / 2
            cy = gy + (i // self.cols) * self.cell + self.cell / 2
            d.ellipse((cx - 36, cy - 36, cx + 36, cy + 36), outline=(255, 255, 255, 110), width=3)
            if i < n:
                k = 1
                for j, h in enumerate(self.holes):
                    if self.before + j == i: k = ease_out((t - h[4]) / 0.18)
                if k > 0:
                    sc = 1 + 0.9 * (1 - k)
                    m = self.mini.resize((int(80 * sc), int(80 * sc)), Image.BICUBIC)
                    lay.alpha_composite(m, (int(cx - m.width / 2), int(cy - m.height / 2)))
        # trou du moment : nom, par, distance, lieu
        cur = None
        for h in self.holes:
            if t >= h[4] - 0.05: cur = h
        if cur:
            k = ease_out((t - cur[4] - 0.15) / 0.35)
            if k > 0:
                ly = gy + 2 * self.cell + 18
                fn, fs = font(FONT_B, 46), font(FONT_M, 36)
                txt = cur[0]; info = f'{cur[1]} · {cur[2]} · {cur[3]}'
                tl = Image.new('RGBA', (self.pw, 120), (0, 0, 0, 0)); td = ImageDraw.Draw(tl)
                td.text((44, 0), txt, font=fn, fill=WHITE)
                td.text((44 + _text_w(td, txt, fn) + 24, 10), info, font=fs, fill=ACCENT)
                _paste(lay, tl, x0, ly + 20 * (1 - k), k)
        # gros tampon qui s'écrase au centre de l'écran, puis s'efface
        for j, h in enumerate(self.holes):
            dt = t - h[4] + 0.22
            if 0 <= dt < 1.25:
                if dt < 0.22:
                    sc = 2.2 - 1.2 * ease_io(dt / 0.22); al = dt / 0.22
                else:
                    sc = 1.0; al = 1 - max(0, (dt - 0.85) / 0.4)
                im = self.big[j]
                im = im.resize((int(im.width * sc), int(im.height * sc)), Image.BICUBIC)
                _paste(lay, im, (W - im.width) / 2, y0 + self.ph + 140 - im.height / 2 + 150, al)
        _paste(base, lay, 0, 40 * (1 - ease_out((t - self.t0) / 0.4)), a)


# Carte du jour 8 : Norseman → Balladonia → Caiguna → Cocklebiddy → Madura → Mundrabilla (approximative).
J8_BOUNDS = (121.30, 128.70, -30.40, -34.30)
J8_COAST = [(121.30, -33.86), (121.90, -33.86), (122.40, -33.95), (122.90, -33.92), (123.50, -34.00),
            (123.85, -33.65), (124.30, -33.35), (124.75, -32.95), (125.20, -32.62), (125.60, -32.45),
            (126.00, -32.30), (126.40, -32.25), (126.90, -32.12), (127.40, -32.02), (127.80, -31.93),
            (128.20, -31.80), (128.70, -31.70)]
J8_PLACES = {'Norseman': (121.78, -32.20, 18, -62), 'Balladonia': (123.62, -32.35, 16, 26),
             'Caiguna': (125.49, -32.27, -20, -64), 'Cocklebiddy': (126.10, -32.04, 16, 26),
             'Madura': (127.02, -31.90, -16, -66), 'Mundrabilla': (128.23, -31.83, -20, -100)}
J8_ROUTE = ['Norseman', 'Balladonia', 'Caiguna', 'Cocklebiddy', 'Madura', 'Mundrabilla']


def MapJ8(t0, t1, p_from=0, p_to=2, show_upto=2, subtitle='Norseman – Mundrabilla'):
    m = RouteMap(t0, t1, p_from, p_to, show_upto, J8_BOUNDS, J8_COAST, J8_PLACES, J8_ROUTE,
                 title='JOUR 8', subtitle=subtitle, sea='Grande Baie australienne', sea_at=(123.6, -33.55))
    # bandeau de titre sur fond nuit (la terre remplit le haut de cette carte)
    from PIL import ImageDraw as _D
    st = m.static; d = _D.Draw(st)
    bx, by, bw = m.bx, m.by, m.bw
    d.rounded_rectangle((bx - 20, by - 110, bx + bw + 20, by - 10), 36, fill=DARK + (245,))
    d.rectangle((bx - 20, by - 50, bx + bw + 20, by - 10), fill=DARK + (245,))
    d.text((bx + 10, by - 95), 'JOUR 8', font=font(FONT_B, 54), fill=ACCENT)
    tw = _text_w(d, 'JOUR 8', font(FONT_B, 54))
    d.text((bx + 40 + tw, by - 82), subtitle, font=font(FONT_M, 36), fill=WHITE)
    return m
