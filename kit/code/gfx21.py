"""Nouvel élément du kit (Melbourne-Sydney, jour 5) :
- OrcaHunt : des orques poussent une baleine vers la barque des baleiniers.
Schéma de principe, sans échelle. Même DA que le kit (Boussole, définie dans engine.py)."""
import math
from PIL import Image, ImageDraw
from engine import W, font, FONT_B, FONT_M, ACCENT, DARK, WHITE, SAND, OCEAN, SEA_LIGHT, ease_io, ease_out
from gfx import _alpha_in_out, _paste

S = 2                      # dessin en 2x puis réduit : bords lisses


def _smooth(pts, n=10):
    """Contour fermé lissé (Catmull-Rom) passant par les points."""
    out, m = [], len(pts)
    for i in range(m):
        p0, p1, p2, p3 = (pts[(i + k - 1) % m] for k in range(4))
        for j in range(n):
            t = j / n
            out.append(tuple(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)
                             for a, b, c, d in zip(p0, p1, p2, p3)))
    return out


def _animal(w, h, body, belly, fins, col, bcol, eye, patch=None):
    """Animal de profil, tête à droite ; coordonnées de 0 à 1 dans une boîte w x h."""
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    P = lambda pts: [(x * w, y * h) for x, y in pts]
    for f in fins: d.polygon(P(f), fill=col + (255,))
    d.polygon(_smooth(P(body)), fill=col + (255,))
    d.polygon(_smooth(P(belly)), fill=bcol + (255,))
    if patch: d.ellipse(P(patch)[0] + P(patch)[1], fill=bcol + (255,))
    x, y = P([eye])[0]; r = 3 * S
    d.ellipse((x - r, y - r, x + r, y + r), fill=(WHITE if patch is None else bcol) + (255,))
    return im


def _orca(w):
    return _animal(w, int(w * 0.46), [(0.10, 0.56), (0.35, 0.38), (0.65, 0.34), (0.90, 0.46), (0.98, 0.58), (0.85, 0.72), (0.55, 0.76), (0.28, 0.66)],
                   [(0.45, 0.72), (0.70, 0.68), (0.93, 0.62), (0.84, 0.72), (0.62, 0.77)],
                   [[(0.46, 0.40), (0.50, 0.02), (0.62, 0.38)], [(0.14, 0.56), (0.0, 0.34), (0.04, 0.56), (0.0, 0.76)],
                    [(0.62, 0.70), (0.56, 0.98), (0.74, 0.72)]], DARK, WHITE, (0.89, 0.56), patch=[(0.76, 0.44), (0.86, 0.54)])


def _whale(w):
    return _animal(w, int(w * 0.36), [(0.10, 0.44), (0.35, 0.26), (0.62, 0.18), (0.88, 0.26), (0.99, 0.46), (0.90, 0.72), (0.62, 0.86), (0.30, 0.66)],
                   [(0.55, 0.78), (0.76, 0.62), (0.97, 0.52), (0.89, 0.72), (0.70, 0.84)],
                   [[(0.13, 0.46), (0.0, 0.14), (0.05, 0.42), (0.0, 0.70)], [(0.60, 0.74), (0.44, 1.0), (0.72, 0.80)],
                    [(0.30, 0.32), (0.33, 0.18), (0.40, 0.28)]], OCEAN, SEA_LIGHT, (0.84, 0.50))


class OrcaHunt:
    """t_swap : instant où la légende passe de `caption` à `caption2`."""
    def __init__(self, t0, t1, t_swap, title, caption, caption2, y=340):
        self.t0, self.t1, self.ts, self.y, self.caps = t0, t1, t_swap, y, (caption, caption2)
        self.w, self.h = 940, 560
        w, h = self.w * S, self.h * S
        self.sea, self.floor = 190 * S, 455 * S
        im = self.st = Image.new('RGBA', (w, h), SAND + (255,)); d = ImageDraw.Draw(im)
        d.rectangle((0, 0, w, 64 * S), fill=ACCENT + (255,))
        d.text((36 * S, 12 * S), title, font=font(FONT_B, 34 * S), fill=DARK)
        self.f = font(FONT_M, 36 * S)
        assert all(d.textlength(c, font=self.f) < w - 40 * S for c in self.caps), 'légende trop longue'
        self.whale, self.orca = _whale(330 * S), _orca(150 * S)
        self.boat = self._boat()
        self.mask = Image.new('L', (w, h), 0)
        ImageDraw.Draw(self.mask).rounded_rectangle((0, 0, w - 1, h - 1), 36 * S, fill=255)

    def _boat(self):
        im = Image.new('RGBA', (240 * S, 130 * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        for i, x in enumerate((70, 115, 160, 200)):                      # harponneur debout à l'avant (gauche), rameurs assis
            top = 22 if i == 0 else 50
            d.line((x * S, (top + 14) * S, x * S, 92 * S), fill=DARK + (255,), width=13 * S)
            d.ellipse(((x - 9) * S, (top - 8) * S, (x + 9) * S, (top + 10) * S), fill=DARK + (255,))
            if i: d.line(((x + 2) * S, 74 * S, (x - 24) * S, 122 * S), fill=DARK + (255,), width=4 * S)
        d.line((18 * S, 62 * S, 98 * S, 34 * S), fill=DARK + (255,), width=4 * S)          # harpon
        d.polygon([(8 * S, 66 * S), (24 * S, 53 * S), (27 * S, 65 * S)], fill=DARK + (255,))
        d.polygon([(30 * S, 80 * S), (232 * S, 80 * S), (210 * S, 112 * S), (54 * S, 112 * S)], fill=ACCENT + (255,), outline=DARK + (255,))
        return im

    def draw(self, base, t):
        a = _alpha_in_out(t, self.t0, self.t1, 0.3, 0.3)
        if a <= 0: return
        im = self.st.copy(); d = ImageDraw.Draw(im); w, h = im.size; u = t - self.t0
        wave = [(x, self.sea + 6 * S * math.sin(x / (46 * S) + 2.2 * u)) for x in range(0, w + 8 * S, 8 * S)]
        d.polygon(wave + [(w, self.floor), (0, self.floor)], fill=tuple((o + s) // 2 for o, s in zip(OCEAN, SEA_LIGHT)) + (255,))
        k = ease_io(min(1, u / max(0.1, self.ts - self.t0)))             # la poursuite finit quand la légende change
        x = (-60 + 330 * k) * S
        bob = lambda p, amp=7: int(amp * S * math.sin(2.4 * u + p))
        im.alpha_composite(self.boat, (680 * S, self.sea - 98 * S + bob(0, 4)))
        for i, (dx, y) in enumerate(((-90, 215), (-150, 275), (-70, 335))):
            self._put(im, self.orca, x + dx * S, y * S + bob(i * 1.7))
        self._put(im, self.whale, x + 75 * S, 230 * S + bob(4))
        d.rectangle((0, self.floor, w, h), fill=DARK + (255,))
        cap = self.caps[t >= self.ts]
        d.text(((w - d.textlength(cap, font=self.f)) / 2, self.floor + 26 * S), cap, font=self.f, fill=ACCENT if t >= self.ts else WHITE)
        im.putalpha(self.mask)
        im = im.resize((self.w, self.h), Image.LANCZOS)
        _paste(base, im, (W - self.w) / 2, self.y + 40 * (1 - ease_out(u / 0.4)), a)

    @staticmethod
    def _put(im, spr, x, y):
        """Collage qui accepte un x négatif (animal qui entre par la gauche)."""
        x = int(x); cut = max(0, -x)
        if cut < spr.width: im.alpha_composite(spr.crop((cut, 0, spr.width, spr.height)), (x + cut, int(y)))
