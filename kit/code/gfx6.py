"""Nouveaux éléments du kit (jour 6) : comparaison de longueurs, origine d'un nom,
cercle qui désigne un détail, carte du jour 6 (Albany → Esperance)."""
import math
from PIL import Image, ImageDraw
from engine import W, H, font, FONT_B, FONT_M, ACCENT, DARK, ease_out, ease_io
from engine import WHITE, OCEAN, SAND, PAPER, SEA_LIGHT, LAND_EDGE
from gfx import _alpha_in_out, _text_w, _paste, _shadowed_text, WHITE
from gfx4 import RouteMap


class LengthCompare:
    """Deux barres horizontales qui se remplissent à l'échelle (ex. road train vs semi français).
    items : [(valeur, 'libellé', mis_en_avant)] ; la plus grande valeur prend toute la largeur."""
    def __init__(self, t0, t1, items, title='', unit=' m', y=1060, x=70, width=940, dec=1):
        self.t0, self.t1, self.items, self.title, self.unit = t0, t1, items, title, unit
        self.y, self.x, self.w, self.dec = y, x, width, dec
        self.vmax = max(v for v, _, _ in items)

    def draw(self, base, t):
        a = _alpha_in_out(t, self.t0, self.t1, 0.25, 0.3)
        if a <= 0: return
        rows = len(self.items)
        h = 110 + rows * 150
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        d.rounded_rectangle((self.x - 30, self.y - 30, self.x + self.w + 30, self.y + h), 36, fill=DARK + (215,))
        if self.title:
            d.text((self.x, self.y - 12), self.title, font=font(FONT_B, 44), fill=WHITE)
        fv, fl = font(FONT_B, 58), font(FONT_M, 36)
        for i, (v, lab, hi) in enumerate(self.items):
            yy = self.y + 70 + i * 150
            k = ease_out((t - self.t0 - 0.25 - 0.35 * i) / 1.0)
            bw = max(0, int((self.w - 20) * v / self.vmax * k))
            col = ACCENT if hi else (235, 235, 235)
            d.rounded_rectangle((self.x, yy, self.x + self.w - 20, yy + 46), 23, fill=(255, 255, 255, 40))
            if bw > 46:
                d.rounded_rectangle((self.x, yy, self.x + bw, yy + 46), 23, fill=col + (255,))
            val = f'{v * k:.{self.dec}f}'.replace('.', ',') + self.unit
            d.text((self.x, yy + 54), val, font=fv, fill=col)
            d.text((self.x + _text_w(d, val, fv) + 24, yy + 70), lab, font=fl, fill=WHITE)
        _paste(base, lay, 0, 40 * (1 - ease_out((t - self.t0) / 0.4)), a)


class NameOrigin:
    """Origine d'un nom : le nom actuel s'écrit lettre à lettre, une ligne mandarine se trace
    et révèle d'où il vient (ex. ESPERANCE ← le navire L'Espérance, 1792)."""
    def __init__(self, t0, t1, name, origin, detail='', y=360):
        self.t0, self.t1, self.name, self.origin, self.detail, self.y = t0, t1, name, origin, detail, y

    def draw(self, base, t):
        a = _alpha_in_out(t, self.t0, self.t1, 0.2, 0.35)
        if a <= 0: return
        fb, fo, fd = font(FONT_B, 118), font(FONT_B, 58), font(FONT_M, 40)
        d0 = ImageDraw.Draw(Image.new('RGBA', (1, 1)))
        n = len(self.name); shown = int(min(n, max(0, (t - self.t0) / 0.06)))
        txt = self.name[:shown]
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        nw = _text_w(d0, self.name, fb)
        if txt:
            im = _shadowed_text((nw + 40, 170), txt, fb, WHITE)
            lay.alpha_composite(im, (int((W - nw) / 2), self.y))
        k = ease_io((t - self.t0 - 0.06 * n - 0.1) / 0.5)
        d = ImageDraw.Draw(lay)
        if k > 0:
            lw = int(nw * k)
            d.rounded_rectangle(((W - nw) / 2, self.y + 160, (W - nw) / 2 + lw, self.y + 172), 6, fill=ACCENT + (255,))
            # petite flèche qui descend vers l'origine
            cx = W / 2; y0 = self.y + 185
            if k > 0.6:
                kk = (k - 0.6) / 0.4
                d.line((cx, y0, cx, y0 + 50 * kk), fill=ACCENT + (255,), width=8)
                if kk > 0.95:
                    d.polygon([(cx - 18, y0 + 40), (cx + 18, y0 + 40), (cx, y0 + 64)], fill=ACCENT + (255,))
        k2 = ease_out((t - self.t0 - 0.06 * n - 0.55) / 0.45)
        if k2 > 0:
            ow = _text_w(d0, self.origin, fo)
            pill = Image.new('RGBA', (ow + 70, 96), (0, 0, 0, 0))
            ImageDraw.Draw(pill).rounded_rectangle((0, 0, ow + 69, 95), 48, fill=ACCENT + (255,))
            ImageDraw.Draw(pill).text((35, 10), self.origin, font=fo, fill=DARK)
            _paste(lay, pill, (W - pill.width) / 2, self.y + 262 + 30 * (1 - k2), k2)
            if self.detail:
                dw = _text_w(d0, self.detail, fd)
                p2 = Image.new('RGBA', (dw + 56, 70), (0, 0, 0, 0))
                ImageDraw.Draw(p2).rounded_rectangle((0, 0, dw + 55, 69), 35, fill=DARK + (215,))
                ImageDraw.Draw(p2).text((28, 9), self.detail, font=fd, fill=WHITE)
                _paste(lay, p2, (W - p2.width) / 2, self.y + 380 + 30 * (1 - k2), k2)
        _paste(base, lay, 0, 0, a)


class Spotlight:
    """Cercle mandarine qui se trace autour d'un détail de l'image (x, y en px de l'écran),
    avec une étiquette reliée par un trait. Le reste de l'image s'assombrit légèrement."""
    def __init__(self, t0, t1, x, y, r, label, lx=None, ly=None):
        self.t0, self.t1, self.x, self.y, self.r, self.label = t0, t1, x, y, r, label
        self.lx = lx if lx is not None else min(W - 80, x + r + 60)
        self.ly = ly if ly is not None else y - r - 160

    def draw(self, base, t):
        a = _alpha_in_out(t, self.t0, self.t1, 0.2, 0.3)
        if a <= 0: return
        k = ease_io((t - self.t0) / 0.7)
        lay = Image.new('RGBA', (W, H), (0, 0, 0, int(90 * k)))
        hole = Image.new('L', (W, H), 0)
        ImageDraw.Draw(hole).ellipse((self.x - self.r, self.y - self.r, self.x + self.r, self.y + self.r), fill=255)
        alpha = lay.getchannel('A'); alpha.paste(0, mask=hole); lay.putalpha(alpha)
        d = ImageDraw.Draw(lay)
        ext = 360 * k
        if ext > 1:
            d.arc((self.x - self.r, self.y - self.r, self.x + self.r, self.y + self.r), -90, -90 + ext,
                  fill=ACCENT + (255,), width=10)
        k2 = ease_out((t - self.t0 - 0.6) / 0.4)
        if k2 > 0:
            ang = math.atan2(self.ly - self.y, self.lx - self.x)
            sx, sy = self.x + self.r * math.cos(ang), self.y + self.r * math.sin(ang)
            ex, ey = sx + (self.lx - sx) * k2, sy + (self.ly - sy) * k2
            d.line((sx, sy, ex, ey), fill=ACCENT + (255,), width=6)
            f = font(FONT_B, 46); tw = _text_w(d, self.label, f)
            px = min(max(40, self.lx - tw / 2 - 30), W - tw - 100)
            pill = Image.new('RGBA', (tw + 60, 80), (0, 0, 0, 0))
            ImageDraw.Draw(pill).rounded_rectangle((0, 0, tw + 59, 79), 40, fill=DARK + (225,))
            ImageDraw.Draw(pill).text((30, 10), self.label, font=f, fill=ACCENT)
            _paste(lay, pill, px, self.ly - 80, k2)
        _paste(base, lay, 0, 0, a)


# Carte du jour 6 (Albany → Esperance), coordonnées approximatives.
J6_BOUNDS = (117.55, 122.35, -32.95, -36.05)
J6_COAST = [(117.55, -35.10), (117.90, -35.06), (118.20, -34.98), (118.55, -34.80), (118.85, -34.62),
            (119.15, -34.48), (119.40, -34.42), (119.65, -34.22), (119.90, -34.05), (120.13, -33.95),
            (120.45, -33.93), (120.80, -33.90), (121.15, -33.88), (121.50, -33.86), (121.80, -33.86),
            (122.00, -33.90), (122.35, -33.98)]
J6_PLACES = {'Albany': (117.88, -35.02, 24, -10), 'Jerramungup': (118.92, -33.94, -20, -56),
             'Ravensthorpe': (120.05, -33.58, -110, -58), 'Esperance': (121.89, -33.86, -140, 24)}
J6_ROUTE = ['Albany', 'Jerramungup', 'Ravensthorpe', 'Esperance']


def MapJ6(t0, t1, p_from=0, p_to=3, show_upto=3):
    return RouteMap(t0, t1, p_from, p_to, show_upto, J6_BOUNDS, J6_COAST, J6_PLACES, J6_ROUTE,
                    title='JOUR 6', subtitle='Albany – Esperance', sea_at=(118.6, -35.55))
