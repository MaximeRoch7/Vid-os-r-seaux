"""Nouveaux éléments du kit (jour 7) : ondes sonores qui sortent d'un point (SoundRings, ex. Whistling Rock)
et cartes du jour 7 (Esperance → Cape Le Grand, puis Esperance → Norseman). Même DA que le reste du kit."""
import math
from PIL import Image, ImageDraw
from engine import W, H, font, FONT_B, FONT_M, ACCENT, DARK, ease_out
from engine import WHITE, OCEAN, SAND, PAPER, SEA_LIGHT, LAND_EDGE
from gfx import _alpha_in_out, _text_w, _paste, WHITE
from gfx4 import RouteMap


class SoundRings:
    """Ondes sonores : arcs mandarine qui naissent d'un point (x, y) et s'élargissent en boucle, avec une pastille
    (label) posée en (lx, ly). side : 'both', 'left' ou 'right' (côté où partent les arcs)."""
    def __init__(self, t0, t1, x, y, label, lx=None, ly=None, side='both', r0=60, r1=330, period=1.1, waves=3):
        self.t0, self.t1, self.x, self.y, self.label = t0, t1, x, y, label
        self.lx = x if lx is None else lx
        self.ly = y - r1 - 40 if ly is None else ly
        self.side, self.r0, self.r1, self.period, self.waves = side, r0, r1, period, waves

    def draw(self, base, t):
        a = _alpha_in_out(t, self.t0, self.t1, 0.25, 0.3)
        if a <= 0: return
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        spans = {'both': [(-50, 50), (130, 230)], 'right': [(-50, 50)], 'left': [(130, 230)]}[self.side]
        for k in range(self.waves):
            ph = ((t - self.t0) / self.period + k / self.waves) % 1.0
            r = self.r0 + (self.r1 - self.r0) * ease_out(ph)
            al = int(255 * (1 - ph) ** 1.3)
            wd = max(4, int(14 * (1 - ph)))
            for s0, s1 in spans:
                d.arc((self.x - r, self.y - r, self.x + r, self.y + r), s0, s1, fill=ACCENT + (al,), width=wd)
        k2 = ease_out((t - self.t0 - 0.35) / 0.35)
        if k2 > 0:
            f = font(FONT_B, 52); tw = _text_w(d, self.label, f)
            pill = Image.new('RGBA', (tw + 70, 92), (0, 0, 0, 0))
            ImageDraw.Draw(pill).rounded_rectangle((0, 0, tw + 69, 91), 46, fill=DARK + (215,))
            ImageDraw.Draw(pill).text((35, 12), self.label, font=f, fill=ACCENT)
            px = min(max(40, self.lx - (tw + 70) / 2), W - tw - 110)
            _paste(lay, pill, px, self.ly - 20 * (1 - k2), k2)
        _paste(base, lay, 0, 0, a)


# Carte 1 du jour 7 : Esperance → Lucky Bay → Thistle Cove (coordonnées approximatives).
J7A_BOUNDS = (121.60, 122.50, -33.55, -34.15)
J7A_COAST = [(121.60, -33.88), (121.75, -33.87), (121.89, -33.865), (121.98, -33.875), (122.06, -33.92),
             (122.12, -33.965), (122.15, -34.02), (122.19, -34.00), (122.24, -34.005), (122.30, -33.96),
             (122.38, -33.93), (122.50, -33.92)]
J7A_PLACES = {'Esperance': (121.89, -33.84, -20, -58), 'Lucky Bay': (122.235, -33.985, 20, -56),
              'Thistle Cove': (122.185, -33.99, -24, -58)}
J7A_ROUTE = ['Esperance', 'Lucky Bay', 'Thistle Cove']


def MapJ7A(t0, t1, p_from=0, p_to=1, show_upto=1):
    return RouteMap(t0, t1, p_from, p_to, show_upto, J7A_BOUNDS, J7A_COAST, J7A_PLACES, J7A_ROUTE,
                    title='JOUR 7', subtitle='Cape Le Grand', sea_at=(121.75, -34.08))


# Carte 2 du jour 7 : Thistle Cove → Esperance → Norseman (coordonnées approximatives).
J7B_BOUNDS = (120.90, 122.90, -31.95, -34.25)
J7B_COAST = [(120.90, -33.92), (121.30, -33.89), (121.60, -33.87), (121.89, -33.86), (122.10, -33.93),
             (122.19, -34.01), (122.28, -33.97), (122.50, -33.92), (122.90, -33.90)]
J7B_PLACES = {'Thistle Cove': (122.19, -33.99, 22, 8), 'Esperance': (121.89, -33.84, -24, -50),
              'Esperance ': (121.89, -33.84, -24, -50), 'Norseman': (121.78, -32.20, 24, -20)}
J7B_ROUTE = ['Thistle Cove', 'Esperance', 'Norseman']


def MapJ7B(t0, t1, p_from=0, p_to=2, show_upto=2):
    return RouteMap(t0, t1, p_from, p_to, show_upto, J7B_BOUNDS, J7B_COAST, J7B_PLACES, J7B_ROUTE,
                    title='JOUR 7', subtitle='Esperance – Norseman', sea_at=(121.2, -34.15))
