"""Nouveaux éléments du kit (jour 13) :
- EarthClock : « si l'histoire de la Terre tenait en 24 h » ; cadran qui tourne, repères qui se posent
  à l'heure voulue (ex. roches de Port Neill, 1 850 millions d'années -> 14 h 13).
- DossierCard : fiche d'archive tapée à la machine (lignes qui s'écrivent une à une) et tampon jaune
  qui tombe à la fin. Pour une page d'histoire (batterie antiaérienne de Hummock Hill, 1942).
- MapJ13 : carte du jour 13 (Port Lincoln -> Tumby Bay -> Port Neill -> Whyalla, Spencer Gulf).
Même DA que le kit : jaune soleil, nuit, blanc, océan, sable, Poppins."""
import math
from PIL import Image, ImageDraw, ImageFilter
from engine import W, H, FPS, font, FONT_B, FONT_M, FONT_R, ACCENT, DARK, ease_out, ease_io
from gfx import _alpha_in_out, _text_w, _paste, WHITE
from gfx4 import RouteMap

OCEAN = (16, 52, 74)
SAND = (226, 214, 180)
PAPER = (250, 248, 242)


class EarthClock:
    """marks = [(t, heure décimale, 'LIBELLÉ', 'valeur')] : l'aiguille tourne jusqu'à l'heure du repère
    au temps t (calé sur la voix), puis le repère et son étiquette restent."""
    def __init__(self, t0, t1, marks, title="SI L'HISTOIRE DE LA TERRE\nTENAIT EN 24 HEURES", y=330):
        self.t0, self.t1, self.marks, self.y = t0, t1, marks, y
        self.w, self.h = 940, 560 + 120 * len(marks) + 240
        self.cx, self.cy, self.r = self.w // 2, 180 + 300, 250
        st = Image.new('RGBA', (self.w, self.h), (0, 0, 0, 0))
        d = ImageDraw.Draw(st)
        d.rounded_rectangle((0, 0, self.w - 1, self.h - 1), 36, fill=DARK + (238,))
        ft = font(FONT_B, 46)
        for i, l in enumerate(title.split('\n')):
            d.text(((self.w - _text_w(d, l, ft)) // 2, 34 + i * 60), l, font=ft, fill=WHITE)
        cx, cy, r = self.cx, self.cy, self.r
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=OCEAN + (255,), outline=(255, 255, 255, 220), width=6)
        fh = font(FONT_B, 34)
        for hh in range(24):
            a = hh / 24 * 2 * math.pi - math.pi / 2
            r0 = r - (30 if hh % 6 == 0 else 16)
            d.line((cx + r0 * math.cos(a), cy + r0 * math.sin(a), cx + (r - 6) * math.cos(a), cy + (r - 6) * math.sin(a)),
                   fill=(255, 255, 255, 230), width=6 if hh % 6 == 0 else 3)
            if hh % 6 == 0:
                lab = f'{hh} h'; lw = _text_w(d, lab, fh)
                d.text((cx + (r - 72) * math.cos(a) - lw / 2, cy + (r - 72) * math.sin(a) - 22), lab, font=fh, fill=WHITE)
        self.static = st
        self.fl, self.fv = font(FONT_M, 36), font(FONT_B, 50)

    def _hour_at(self, t):
        h = 0.0; prev_t, prev_h = self.t0 + 0.3, 0.0
        for tm, hv, _, _ in self.marks:
            if t >= tm:
                prev_t, prev_h = tm, hv; h = hv; continue
            k = ease_io((t - prev_t) / max(0.3, tm - prev_t))
            return prev_h + (hv - prev_h) * max(0, min(1, k))
        return h

    def draw(self, base, t):
        a = _alpha_in_out(t, self.t0, self.t1, 0.35, 0.35)
        if a <= 0: return
        lay = self.static.copy(); d = ImageDraw.Draw(lay)
        cx, cy, r = self.cx, self.cy, self.r
        hv = self._hour_at(t)
        # secteur parcouru
        if hv > 0.01:
            pie = Image.new('RGBA', lay.size, (0, 0, 0, 0))
            ImageDraw.Draw(pie).pieslice((cx - r + 10, cy - r + 10, cx + r - 10, cy + r - 10), -90,
                                         -90 + hv / 24 * 360, fill=ACCENT + (80,))
            lay.alpha_composite(pie); d = ImageDraw.Draw(lay)
        for tm, mh, lab, val in self.marks:
            if t < tm: continue
            ang = mh / 24 * 2 * math.pi - math.pi / 2
            k = ease_out((t - tm) / 0.35)
            rr = 16 * k
            px, py = cx + (r - 2) * math.cos(ang), cy + (r - 2) * math.sin(ang)
            d.ellipse((px - rr, py - rr, px + rr, py + rr), fill=ACCENT + (255,), outline=DARK + (255,), width=4)
        ang = hv / 24 * 2 * math.pi - math.pi / 2
        d.line((cx, cy, cx + (r - 40) * math.cos(ang), cy + (r - 40) * math.sin(ang)), fill=ACCENT + (255,), width=12)
        d.ellipse((cx - 18, cy - 18, cx + 18, cy + 18), fill=ACCENT + (255,), outline=DARK + (255,), width=5)
        y = cy + r + 50
        for tm, mh, lab, val in self.marks:
            k = ease_out((t - tm) / 0.4)
            if k <= 0:
                y += 120; continue
            row = Image.new('RGBA', (self.w - 72, 110), (0, 0, 0, 0)); rd = ImageDraw.Draw(row)
            rd.ellipse((0, 40, 22, 62), fill=ACCENT + (255,))
            rd.text((40, 30), lab, font=self.fl, fill=(215, 222, 226))
            vw = _text_w(rd, val, self.fv); rd.text((self.w - 72 - vw, 22), val, font=self.fv, fill=ACCENT)
            _paste(lay, row, 36 + 30 * (1 - k), y, k)
            y += 120
        _paste(base, lay, (W - self.w) / 2, self.y + 40 * (1 - ease_out((t - self.t0) / 0.4)), a)


class DossierCard:
    """lines = [(t, 'texte')] tapées à ~28 caractères/s à partir de t ; stamp = (t, 'TEXTE') tampon jaune final."""
    def __init__(self, t0, t1, header, lines, stamp=None, y=360, cps=28):
        self.t0, self.t1, self.header, self.lines, self.stamp, self.y, self.cps = t0, t1, header, lines, stamp, y, cps
        self.w = 940
        self.fh, self.fl = font(FONT_B, 40), font(FONT_M, 42)
        self.lh = 74
        self.h = 130 + self.lh * len(lines) + 170
        card = Image.new('RGBA', (self.w, self.h), (0, 0, 0, 0)); d = ImageDraw.Draw(card)
        d.rounded_rectangle((0, 0, self.w - 1, self.h - 1), 24, fill=PAPER + (250,))
        d.rounded_rectangle((0, 0, self.w - 1, 96), 24, fill=DARK + (255,))
        d.rectangle((0, 60, self.w - 1, 96), fill=DARK + (255,))
        d.text((40, 24), header, font=self.fh, fill=ACCENT)
        for i in range(len(lines)):
            yy = 130 + i * self.lh + self.lh - 8
            d.line((40, yy, self.w - 40, yy), fill=(200, 195, 180, 255), width=2)
        sh = Image.new('RGBA', (self.w + 80, self.h + 80), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle((40, 52, 40 + self.w, 52 + self.h), 24, fill=(0, 0, 0, 140))
        self.shadow = sh.filter(ImageFilter.GaussianBlur(16))
        self.card = card
        if stamp:
            fs = font(FONT_B, 58); s = stamp[1]
            dd = ImageDraw.Draw(Image.new('RGBA', (1, 1))); sw = _text_w(dd, s, fs)
            st = Image.new('RGBA', (sw + 90, 130), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
            sd.rounded_rectangle((4, 4, sw + 85, 125), 18, outline=ACCENT + (255,), width=9)
            sd.text((45, 24), s, font=fs, fill=ACCENT)
            self.stamp_im = st.rotate(-9, expand=True, resample=Image.BICUBIC)

    def draw(self, base, t):
        a = _alpha_in_out(t, self.t0, self.t1, 0.35, 0.35)
        if a <= 0: return
        lay = Image.new('RGBA', (self.w + 80, self.h + 80), (0, 0, 0, 0))
        lay.alpha_composite(self.shadow)
        c = self.card.copy(); d = ImageDraw.Draw(c)
        for i, (tl, txt) in enumerate(self.lines):
            n = int(max(0, (t - tl)) * self.cps)
            if n <= 0: continue
            s = txt[:n]
            d.text((40, 130 + i * self.lh), s, font=self.fl, fill=DARK)
            if n < len(txt) and int(t * 4) % 2 == 0:
                cx = 40 + _text_w(d, s, self.fl) + 4
                d.rectangle((cx, 130 + i * self.lh + 8, cx + 4, 130 + i * self.lh + 52), fill=DARK)
        if self.stamp and t >= self.stamp[0]:
            k = min(1, (t - self.stamp[0]) / 0.18)
            z = 1.6 - 0.6 * ease_out(k)
            st = self.stamp_im.resize((int(self.stamp_im.width * z), int(self.stamp_im.height * z)), Image.BICUBIC)
            _paste(c, st, self.w - 60 - st.width + (z - 1) * 60, self.h - st.height - 20 + (z - 1) * 40, min(1, k * 1.5))
        lay.alpha_composite(c, (40, 40))
        k = ease_out((t - self.t0) / 0.45)
        _paste(base, lay, (W - lay.width) / 2, self.y - 40 + 60 * (1 - k), a)


# Données de la carte du jour 13, coordonnées approximatives (côte est de l'Eyre Peninsula et Spencer Gulf).
J13_BOUNDS = (135.55, 138.15, -32.80, -34.95)
J13_COAST = [(135.55, -34.78), (135.75, -34.80), (135.87, -34.74), (135.92, -34.62), (136.02, -34.50),
             (136.10, -34.37), (136.20, -34.25), (136.35, -34.12), (136.47, -34.00), (136.57, -33.91),
             (136.75, -33.80), (136.92, -33.70), (137.10, -33.52), (137.30, -33.30), (137.45, -33.14),
             (137.58, -33.04), (137.62, -32.95), (137.68, -32.70), (137.88, -32.70), (137.95, -32.98),
             (138.02, -33.18), (137.96, -33.45), (137.90, -33.62), (137.70, -33.85), (137.60, -34.00),
             (137.52, -34.30), (137.50, -34.60), (137.45, -35.05)]
J13_PLACES = {'Port Lincoln': (135.87, -34.72, 22, -2), 'Tumby Bay': (136.10, -34.37, -30, -20),
              'Port Neill': (136.35, -34.12, -30, -20), 'Whyalla': (137.58, -33.04, -30, -20)}
J13_ROUTE = ['Port Lincoln', 'Tumby Bay', 'Port Neill', 'Whyalla']


def MapJ13(t0, t1, p_from=0, p_to=3, show_upto=3, subtitle='Port Lincoln – Whyalla'):
    m = RouteMap(t0, t1, p_from, p_to, show_upto, J13_BOUNDS, J13_COAST, J13_PLACES, J13_ROUTE,
                 title='JOUR 13', subtitle=subtitle, sea='Spencer\nGulf', sea_at=(136.85, -34.35))
    d = ImageDraw.Draw(m.static)
    d.text(m.xy(135.62, -33.45), 'Eyre\nPeninsula', font=font(FONT_M, 30), fill=(120, 105, 75))
    d.text(m.xy(137.62, -34.45), 'Yorke\nPen.', font=font(FONT_M, 28), fill=(120, 105, 75))
    bx, by, bw = m.bx, m.by, m.bw
    d.rounded_rectangle((bx - 20, by - 110, bx + bw + 20, by - 10), 36, fill=DARK + (245,))
    d.rectangle((bx - 20, by - 50, bx + bw + 20, by - 10), fill=DARK + (245,))
    d.text((bx + 10, by - 95), 'JOUR 13', font=font(FONT_B, 54), fill=ACCENT)
    tw = _text_w(d, 'JOUR 13', font(FONT_B, 54))
    d.text((bx + 40 + tw, by - 82), subtitle, font=font(FONT_M, 36), fill=WHITE)
    return m
