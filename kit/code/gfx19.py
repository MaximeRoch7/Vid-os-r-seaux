"""Nouvel élément du kit (Melbourne-Sydney, jour 3) :
- SwingBridge : pont tournant vu de dessus ; le tablier pivote sur sa pile centrale, un bateau passe, le tablier se referme.
Schéma de principe, sans échelle. Même DA que le kit (Boussole, définie dans engine.py)."""
import math
from PIL import Image, ImageDraw
from engine import W, font, FONT_B, ACCENT, DARK, WHITE, OCEAN, SAND, LAND_EDGE, ease_out, ease_io
from gfx import _alpha_in_out, _text_w, _paste

S = 2                      # dessin en 2x puis réduit : bords lisses


class SwingBridge:
    """t_open : début de la rotation ; le bateau passe ensuite, le pont se referme avant t1 si la durée le permet."""
    def __init__(self, t0, t1, t_open, title='VU D\'EN HAUT', y=340, turn=1.2, boat=1.8):
        self.t0, self.t1, self.to, self.y, self.turn, self.boat = t0, t1, t_open, y, turn, boat
        self.w, self.h = 940, 600
        w, h = self.w * S, self.h * S
        self.st = Image.new('RGBA', (w, h), SAND + (255,)); d = ImageDraw.Draw(self.st)
        self.r0, self.r1, self.cy = 250 * S, 690 * S, 340 * S        # berges, axe de la route
        d.rectangle((self.r0, 0, self.r1, h), fill=OCEAN + (255,))
        for x in (self.r0, self.r1): d.line((x, 0, x, h), fill=LAND_EDGE + (255,), width=6 * S)
        for a, b in ((0, self.r0), (self.r1, w)):                    # route sur les berges
            d.rectangle((a, self.cy - 34 * S, b, self.cy + 34 * S), fill=DARK + (255,))
            for x in range(a + 14 * S, b - 30 * S, 56 * S):
                d.line((x, self.cy, x + 28 * S, self.cy), fill=WHITE + (255,), width=5 * S)
        d.rectangle((0, 0, w, 64 * S), fill=ACCENT + (255,))
        d.text((36 * S, 12 * S), title, font=font(FONT_B, 34 * S), fill=DARK)
        self.mask = Image.new('L', (w, h), 0)
        ImageDraw.Draw(self.mask).rounded_rectangle((0, 0, w - 1, h - 1), 36 * S, fill=255)

    def angle(self, t):
        """0 = route ouverte aux voitures, 90 = passage ouvert aux bateaux."""
        k = ease_io((t - self.to) / self.turn) - ease_io((t - self.to - self.turn - self.boat) / self.turn)
        return 90 * k

    def draw(self, base, t):
        a = _alpha_in_out(t, self.t0, self.t1, 0.3, 0.3)
        if a <= 0: return
        lay = self.st.copy(); d = ImageDraw.Draw(lay)
        cx, cy = (self.r0 + self.r1) / 2, self.cy
        # bateau : attend en bas, passe à droite de la pile pendant que le tablier est ouvert
        q = ease_io((t - self.to - self.turn * 0.8) / (self.boat + 0.2 * self.turn))
        bx, by = cx + 120 * S, (self.h + 10) * S - q * (self.h + 60) * S
        d.polygon([(bx, by - 70 * S), (bx + 32 * S, by - 25 * S), (bx + 32 * S, by + 60 * S), (bx - 32 * S, by + 60 * S),
                   (bx - 32 * S, by - 25 * S)], fill=WHITE + (255,), outline=DARK + (255,), width=4 * S)
        d.rounded_rectangle((bx - 17 * S, by - 12 * S, bx + 17 * S, by + 42 * S), 6 * S, fill=ACCENT + (255,))
        d.rectangle((0, 0, self.w * S, 64 * S), fill=None)
        # pile centrale et tablier qui pivote
        d.ellipse((cx - 58 * S, cy - 58 * S, cx + 58 * S, cy + 58 * S), fill=LAND_EDGE + (255,), outline=DARK + (255,), width=5 * S)
        th = math.radians(self.angle(t)); L, B = (self.r1 - self.r0) / 2, 34 * S
        rot = lambda x, y: (cx + x * math.cos(th) - y * math.sin(th), cy + x * math.sin(th) + y * math.cos(th))
        d.polygon([rot(-L, -B), rot(L, -B), rot(L, B), rot(-L, B)], fill=WHITE + (255,), outline=DARK + (255,), width=5 * S)
        n = 8
        for i in range(n):                                           # treillis en croix
            x0, x1 = -L + 2 * L * i / n, -L + 2 * L * (i + 1) / n
            d.line([rot(x0, -B), rot(x1, B)], fill=DARK + (255,), width=3 * S)
            d.line([rot(x0, B), rot(x1, -B)], fill=DARK + (255,), width=3 * S)
        d.ellipse((cx - 16 * S, cy - 16 * S, cx + 16 * S, cy + 16 * S), fill=ACCENT + (255,), outline=DARK + (255,), width=4 * S)
        lay.paste(self.st.crop((0, 0, self.w * S, 64 * S)), (0, 0))   # bandeau au-dessus du bateau
        lay.putalpha(self.mask)
        _paste(base, lay.resize((self.w, self.h), Image.LANCZOS), (W - self.w) / 2, self.y + 40 * (1 - ease_out((t - self.t0) / 0.4)), a)


if __name__ == '__main__':   # contrôle : fermé, ouvert pendant le passage, refermé
    b = SwingBridge(0, 6, 0.5)
    assert [round(b.angle(t)) for t in (0, 2.0, 3.4, 5.0)] == [0, 90, 90, 0]
