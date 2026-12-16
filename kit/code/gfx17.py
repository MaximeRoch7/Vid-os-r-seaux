"""Nouvel élément du kit (Melbourne-Sydney, jour 1) :
- VersusCard : deux colonnes face à face (ex. MANCHOT / PINGOUIN), lignes révélées une à une au temps voulu
  (calées sur la voix), colonne gagnante cochée en mandarine à la fin.
Même DA que le kit (Boussole, définie dans engine.py)."""
from PIL import Image, ImageDraw
from engine import W, font, FONT_B, FONT_M, ACCENT, DARK, WHITE, ease_out
from gfx import _alpha_in_out, _text_w, _paste


class VersusCard:
    """left, right : titres des colonnes. rows = [(t, 'LIBELLÉ', 'valeur gauche', 'valeur droite')].
    win = (t, 0 ou 1) : pastille « ✓ » sur la colonne gagnante (facultatif)."""
    def __init__(self, t0, t1, left, right, rows, kicker='NE PAS CONFONDRE', win=None, y=330):
        self.t0, self.t1, self.rows, self.win, self.y = t0, t1, rows, win, y
        self.w, self.h = 940, 300 + 150 * len(rows)
        st = Image.new('RGBA', (self.w, self.h), (0, 0, 0, 0)); d = ImageDraw.Draw(st)
        d.rounded_rectangle((0, 0, self.w - 1, self.h - 1), 36, fill=DARK + (225,))
        d.rounded_rectangle((0, 0, self.w - 1, 64), 36, fill=ACCENT + (255,))
        d.rectangle((0, 36, self.w - 1, 64), fill=ACCENT + (255,))
        d.text((36, 12), kicker, font=font(FONT_B, 30), fill=DARK)
        fh = font(FONT_B, 70)
        self.cx = (self.w * 0.27, self.w * 0.73)
        self.hw = []
        for cx, s in zip(self.cx, (left, right)):
            self.hw.append(_text_w(d, s, fh))
            d.text((cx - self.hw[-1] / 2, 96), s, font=fh, fill=WHITE)
        fv = font(FONT_B, 40)
        d.text((self.w / 2 - _text_w(d, 'VS', fv) / 2, 112), 'VS', font=fv, fill=ACCENT)
        d.line((36, 200, self.w - 36, 200), fill=(255, 255, 255, 70), width=2)
        self.static = st
        self.fl, self.fv = font(FONT_M, 32), font(FONT_B, 50)

    def draw(self, base, t):
        a = _alpha_in_out(t, self.t0, self.t1, 0.35, 0.35)
        if a <= 0: return
        lay = self.static.copy()
        for i, (tr, lab, vl, vr) in enumerate(self.rows):
            k = ease_out((t - tr) / 0.4)
            if k <= 0: continue
            row = Image.new('RGBA', (self.w, 150), (0, 0, 0, 0)); rd = ImageDraw.Draw(row)
            rd.text((self.w / 2 - _text_w(rd, lab, self.fl) / 2, 14), lab, font=self.fl, fill=(200, 210, 215))
            for cx, v in zip(self.cx, (vl, vr)):
                rd.text((cx - _text_w(rd, v, self.fv) / 2, 60), v, font=self.fv, fill=ACCENT)
            _paste(lay, row, 0, 220 + 150 * i + 30 * (1 - k), k)
        if self.win and t >= self.win[0]:
            k = ease_out((t - self.win[0]) / 0.35)
            r = 30 * (0.6 + 0.4 * k); i = self.win[1]
            x, y = self.cx[i] - self.hw[i] / 2 - 46, 140      # à gauche du titre de la colonne
            d = ImageDraw.Draw(lay)
            d.ellipse((x - r, y - r, x + r, y + r), fill=ACCENT + (255,))
            d.line([(x - r * 0.45, y), (x - r * 0.1, y + r * 0.38), (x + r * 0.5, y - r * 0.4)], fill=DARK + (255,),
                   width=7, joint='curve')
        _paste(base, lay, (W - self.w) / 2, self.y + 40 * (1 - ease_out((t - self.t0) / 0.4)), a)
