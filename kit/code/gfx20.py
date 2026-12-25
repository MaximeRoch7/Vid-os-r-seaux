"""Nouvel élément du kit (Melbourne-Sydney, jour 4) :
- TrestleWreck : train sur un pont à tréteaux ; des wagons déraillent et tombent.
Schéma de principe, sans échelle. Même DA que le kit (Boussole, définie dans engine.py)."""
from PIL import Image, ImageDraw
from engine import W, font, FONT_B, FONT_M, ACCENT, DARK, WHITE, SAND, ease_out
from gfx import _alpha_in_out, _paste

S = 2                      # dessin en 2x puis réduit : bords lisses


class TrestleWreck:
    """t_fall : instant de la chute ; wagons : total déraillé ; fall : indices (0 = derrière la loco) qui tombent."""
    def __init__(self, t0, t1, t_fall, title, caption, wagons=11, fall=(4, 5, 6), y=340):
        self.t0, self.t1, self.tf, self.n, self.fall, self.y = t0, t1, t_fall, wagons, tuple(fall), y
        self.w, self.h = 940, 560
        w, h = self.w * S, self.h * S
        self.deck, self.ground = 230 * S, 455 * S
        im = self.st = Image.new('RGBA', (w, h), SAND + (255,)); d = ImageDraw.Draw(im)
        d.rectangle((0, 0, w, 64 * S), fill=ACCENT + (255,))
        d.text((36 * S, 12 * S), title, font=font(FONT_B, 34 * S), fill=DARK)
        for x in range(30 * S, w, 80 * S):                              # tréteaux
            for dx in (-22, 22):
                d.line((x + dx * S // 3, self.deck, x + dx * S, self.ground), fill=DARK + (255,), width=6 * S)
            d.line((x - 14 * S, self.deck + 110 * S, x + 14 * S, self.deck + 110 * S), fill=DARK + (255,), width=5 * S)
        d.rectangle((0, self.deck, w, self.deck + 12 * S), fill=DARK + (255,))
        d.rectangle((0, self.ground, w, h), fill=DARK + (255,))
        f = font(FONT_M, 36 * S)
        d.text(((w - d.textlength(caption, font=f)) / 2, self.ground + 26 * S), caption, font=f, fill=WHITE)
        self.mask = Image.new('L', (w, h), 0)
        ImageDraw.Draw(self.mask).rounded_rectangle((0, 0, w - 1, h - 1), 36 * S, fill=255)

    def _car(self, w, h, col):
        im = Image.new('RGBA', (w + 8 * S, h + 14 * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((4 * S, 0, w + 4 * S, h), 6 * S, fill=col + (255,), outline=DARK + (255,), width=3 * S)
        for x in (w // 4, 3 * w // 4):
            d.ellipse((x - 3 * S, h - 4 * S, x + 11 * S, h + 10 * S), fill=DARK + (255,))
        return im

    def draw(self, base, t):
        a = _alpha_in_out(t, self.t0, self.t1, 0.3, 0.3)
        if a <= 0: return
        im = self.st.copy()
        off = -260 * S * (1 - ease_out((t - self.t0) / max(0.1, self.tf - self.t0)))    # le train arrive et s'arrête à t_fall
        step, x0 = 68 * S, 98 * S
        cars = [(24 * S, 62 * S, 50 * S, DARK, None)] + \
               [(x0 + i * step, 56 * S, 38 * S, ACCENT, i) for i in range(self.n)] + \
               [(x0 + self.n * step, 50 * S, 46 * S, WHITE, None)]
        for x, w, h, col, i in cars:
            c = self._car(w, h, col); y = self.deck - h - 9 * S
            if i in self.fall:
                k = min(1, max(0, (t - self.tf - 0.15 * self.fall.index(i)) / 0.6)) ** 2
                side = self.fall.index(i) - (len(self.fall) - 1) / 2
                y += (self.ground - self.deck) * k; x += side * 26 * S * k
                c = c.rotate(-(24 + 14 * side) * k, expand=True, resample=Image.BICUBIC)
            im.alpha_composite(c, (int(max(0, x + off)), int(y))) if x + off >= 0 else None
        im.putalpha(self.mask)
        im = im.resize((self.w, self.h), Image.LANCZOS)
        _paste(base, im, (W - self.w) / 2, self.y + 40 * (1 - ease_out((t - self.t0) / 0.4)), a)
