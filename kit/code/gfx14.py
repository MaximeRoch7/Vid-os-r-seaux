"""Nouveaux éléments du kit (jour 14) :
- ShipTour : « visite à bord » d'un navire. Silhouette du bateau dans une pastille encre, compteur de pièces
  (04 / 10) et étiquette de la pièce en cours ; un point mandarine avance le long de la coque à chaque pièce
  (ordre de la visite, pas l'emplacement exact à bord). Pour le HMAS Whyalla ; réutilisable pour tout navire,
  train ou bâtiment visité pièce par pièce.
- MapJ14 : carte du jour 14 (Whyalla -> Port Augusta -> Quorn -> Hawker -> Wilpena Pound, retour par Warren
  Gorge et Quorn ; Spencer Gulf).
Même DA que le kit (Boussole, définie dans engine.py)."""
import math
from PIL import Image, ImageDraw
from engine import W, H, FPS, font, FONT_B, FONT_M, FONT_R, ACCENT, DARK, ease_out, ease_io
from engine import WHITE, OCEAN, SAND, PAPER, SEA_LIGHT, LAND_EDGE
from gfx import _alpha_in_out, _text_w, _paste, WHITE
from gfx4 import RouteMap


def _ship_shape(w, h):
    """Silhouette schématique d'une corvette, proue à droite, dans une boîte w x h."""
    s = lambda x, y: (x * w, y * h)
    hull = [s(0.02, 0.62), s(0.96, 0.62), s(1.0, 0.50), s(0.93, 0.88), s(0.10, 0.92), s(0.02, 0.80)]
    sup = [s(0.40, 0.62), s(0.40, 0.42), s(0.47, 0.42), s(0.49, 0.28), s(0.60, 0.28), s(0.62, 0.42),
           s(0.68, 0.42), s(0.68, 0.62)]
    funnel = [s(0.33, 0.62), s(0.33, 0.36), s(0.39, 0.36), s(0.39, 0.62)]
    aft = [s(0.10, 0.62), s(0.10, 0.50), s(0.24, 0.50), s(0.24, 0.62)]
    return hull, sup, funnel, aft


class ShipTour:
    """steps = [(t, 'SALLE DES MACHINES')] : à chaque t (calé sur la voix), le compteur passe à la pièce
    suivante et le point mandarine avance. name = nom du navire, affiché en petit."""
    def __init__(self, t0, t1, steps, name='HMAS WHYALLA', y=300, kicker='VISITE À BORD'):
        self.t0, self.t1, self.steps, self.y = t0, t1, steps, y
        self.w, self.h = 940, 340
        self.sw, self.sh = 760, 150
        self.sx, self.sy = (self.w - self.sw) // 2, 62
        im = Image.new('RGBA', (self.w, self.h), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, self.w - 1, self.h - 1), 36, fill=DARK + (205,))
        d.text((36, 22), kicker, font=font(FONT_B, 32), fill=ACCENT)
        kw = _text_w(d, kicker, font(FONT_B, 32))
        d.text((36 + kw + 18, 26), name, font=font(FONT_M, 28), fill=(205, 212, 216))
        hull, sup, funnel, aft = _ship_shape(self.sw, self.sh)
        off = lambda pts: [(self.sx + x, self.sy + y) for x, y in pts]
        for poly in (aft, funnel, sup):
            d.polygon(off(poly), fill=(150, 160, 166, 255))
        d.polygon(off(hull), fill=(205, 212, 216, 255))
        d.line([(self.sx + 0.50 * self.sw, self.sy + 0.28 * self.sh), (self.sx + 0.50 * self.sw, self.sy - 6)],
               fill=(150, 160, 166, 255), width=5)
        d.line([(self.sx + 0.80 * self.sw, self.sy + 0.62 * self.sh - 2), (self.sx + 0.90 * self.sw, self.sy + 0.50 * self.sh)],
               fill=(150, 160, 166, 255), width=7)
        # eau
        d.line([(self.sx - 20, self.sy + 0.86 * self.sh), (self.sx + self.sw + 20, self.sy + 0.86 * self.sh)],
               fill=SEA_LIGHT + (255,), width=3)
        self.static = im
        n = len(steps)
        self.px = [self.sx + self.sw * (0.94 - 0.88 * i / max(1, n - 1)) for i in range(n)]   # proue -> poupe
        self.py = self.sy + self.sh + 8
        self.fl = font(FONT_B, 46); self.fc = font(FONT_B, 54); self.fs = font(FONT_M, 30)

    def _cur(self, t):
        c = -1
        for i, (ts, _) in enumerate(self.steps):
            if t >= ts: c = i
        return c

    def draw(self, base, t):
        a = _alpha_in_out(t, self.t0, self.t1, 0.35, 0.35)
        if a <= 0: return
        lay = self.static.copy(); d = ImageDraw.Draw(lay)
        c = self._cur(t); n = len(self.steps)
        # rail des pièces
        d.line([(self.px[0], self.py), (self.px[-1], self.py)], fill=(255, 255, 255, 60), width=4)
        if c >= 0:
            k = ease_out((t - self.steps[c][0]) / 0.45)
            xprev = self.px[c - 1] if c > 0 else self.px[0]
            xh = xprev + (self.px[c] - xprev) * k
            d.line([(self.px[0], self.py), (xh, self.py)], fill=ACCENT + (255,), width=6)
        for i, x in enumerate(self.px):
            done = i <= c
            r = 9 if done else 6
            d.ellipse((x - r, self.py - r, x + r, self.py + r), fill=(ACCENT if done else (120, 130, 136)) + (255,),
                      outline=DARK + (255,), width=3)
        if c >= 0:
            k = ease_out((t - self.steps[c][0]) / 0.45)
            xprev = self.px[c - 1] if c > 0 else self.px[0]
            xh = xprev + (self.px[c] - xprev) * k
            pr = 16 + 5 * math.sin((t - self.steps[c][0]) * 6)
            d.ellipse((xh - pr, self.py - pr, xh + pr, self.py + pr), outline=WHITE + (255,), width=4)
            # compteur
            cnt = f'{c + 1:02d}'
            tot = f' / {n:02d}'
            tw = _text_w(d, tot, self.fs); cw = _text_w(d, cnt, self.fc)
            d.text((self.w - 36 - tw, 26), tot, font=self.fs, fill=(205, 212, 216))
            d.text((self.w - 36 - tw - cw - 4, 4), cnt, font=self.fc, fill=ACCENT)
            # étiquette de la pièce
            lab = self.steps[c][1]
            ka = ease_out((t - self.steps[c][0]) / 0.35)
            lw = _text_w(d, lab, self.fl)
            pill = Image.new('RGBA', (lw + 60, 74), (0, 0, 0, 0))
            ImageDraw.Draw(pill).rounded_rectangle((0, 0, lw + 59, 73), 37, fill=ACCENT + (255,))
            ImageDraw.Draw(pill).text((30, 6), lab, font=self.fl, fill=DARK)
            _paste(lay, pill, (self.w - pill.width) / 2, self.h - 90 + 16 * (1 - ka), ka)
        k = ease_out((t - self.t0) / 0.45)
        _paste(base, lay, (W - self.w) / 2, self.y - 50 * (1 - k), a)


# Carte du jour 14 : tête du Spencer Gulf et sud des Flinders Ranges, coordonnées approximatives.
J14_BOUNDS = (137.25, 139.00, -31.25, -33.40)
J14_COAST = [(137.25, -33.38), (137.38, -33.25), (137.48, -33.13), (137.58, -33.04), (137.62, -32.95),
             (137.68, -32.78), (137.73, -32.62), (137.77, -32.50), (137.80, -32.47), (137.82, -32.55),
             (137.86, -32.70), (137.92, -32.85), (137.97, -33.00), (138.02, -33.18), (138.06, -33.40)]
J14_PLACES = {'Whyalla': (137.58, -33.04, -24, 4), 'Port Augusta': (137.77, -32.49, -24, -40),
              'Quorn': (138.04, -32.35, 24, 0), 'Hawker': (138.42, -31.89, 24, -6),
              'Wilpena Pound': (138.60, -31.53, -40, -58), 'Warren Gorge': (138.01, -32.19, -26, -44)}
J14_ROUTE = ['Whyalla', 'Port Augusta', 'Quorn', 'Hawker', 'Wilpena Pound', 'Hawker', 'Warren Gorge', 'Quorn']


def MapJ14(t0, t1, p_from=0, p_to=7, show_upto=7, subtitle='Whyalla – Flinders Ranges'):
    m = RouteMap(t0, t1, p_from, p_to, show_upto, J14_BOUNDS, J14_COAST, J14_PLACES, J14_ROUTE,
                 title='JOUR 14', subtitle=subtitle, sea='Spencer\nGulf', sea_at=(137.66, -33.22))
    d = ImageDraw.Draw(m.static)
    d.text(m.xy(138.45, -32.55), 'Flinders\nRanges', font=font(FONT_M, 30), fill=LAND_EDGE)
    return m
