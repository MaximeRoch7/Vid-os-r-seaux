"""Nouveaux éléments du kit (jour 9) : ligne du temps qui se trace (Timeline) et carte du jour 9
(Mundrabilla → Eucla → Border Village → Nullarbor → Head of Bight → Nundroo → Penong → lac MacDonnell).
Même DA que le kit (Boussole, définie dans engine.py)."""
from PIL import Image, ImageDraw
from engine import W, H, font, FONT_B, FONT_M, ACCENT, DARK, ease_out, ease_io
from engine import WHITE, OCEAN, SAND, PAPER, SEA_LIGHT, LAND_EDGE
from gfx import _alpha_in_out, _text_w, _paste, WHITE
from gfx4 import RouteMap


class Timeline:
    """Ligne du temps verticale : un trait mandarine descend, chaque date s'allume à son tour (pastille + année
    en mandarine + légende en blanc sur pastille encre). events : [(t_apparition, 'ANNÉE', 'légende')].
    x : abscisse du trait ; y0/y1 : haut et bas du trait."""
    def __init__(self, t0, t1, events, title='', x=150, y0=470, y1=1330):
        self.t0, self.t1, self.ev, self.title, self.x, self.y0, self.y1 = t0, t1, events, title, x, y0, y1
        n = len(events)
        self.ys = [y0 + (y1 - y0) * (i / max(1, n - 1)) for i in range(n)]

    def draw(self, base, t):
        a = _alpha_in_out(t, self.t0, self.t1, 0.3, 0.35)
        if a <= 0: return
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        x = self.x
        if self.title:
            ft = font(FONT_B, 40); tw = _text_w(d, self.title, ft)
            d.rounded_rectangle((x - 40, self.y0 - 150, x - 40 + tw + 56, self.y0 - 80), 35, fill=ACCENT + (255,))
            d.text((x - 12, self.y0 - 142), self.title, font=ft, fill=DARK)
        # trait de fond puis trait mandarine jusqu'au dernier événement atteint (+ progression vers le suivant)
        d.line((x, self.y0, x, self.y1), fill=(255, 255, 255, 120), width=6)
        reach = self.y0
        for i, (te, _, _) in enumerate(self.ev):
            if t >= te:
                reach = self.ys[i - 1] + (self.ys[i] - self.ys[i - 1]) * ease_out((t - te) / 0.35) if i else self.ys[0]
        d.line((x, self.y0, x, reach), fill=ACCENT + (255,), width=10)
        fy, fl = font(FONT_B, 66), font(FONT_M, 38)
        for i, (te, year, lab) in enumerate(self.ev):
            y = self.ys[i]
            k = ease_out((t - te) / 0.35)
            on = k > 0
            r = 18 if on else 12
            d.ellipse((x - r, y - r, x + r, y + r), fill=(ACCENT if on else WHITE) + (255,), outline=DARK + (255,),
                      width=5)
            if not on: continue
            row = Image.new('RGBA', (W - x - 40, 170), (0, 0, 0, 0)); rd = ImageDraw.Draw(row)
            yw = _text_w(rd, year, fy)
            rd.text((4, 4), year, font=fy, fill=(0, 0, 0, 150))
            rd.text((0, 0), year, font=fy, fill=ACCENT)
            lw = min(_text_w(rd, lab, fl), W - x - 140)
            rd.rounded_rectangle((0, 86, lw + 44, 150), 32, fill=DARK + (215,))
            rd.text((22, 92), lab, font=fl, fill=WHITE)
            _paste(lay, row, x + 46 + 40 * (1 - k), y - 46, k)
        _paste(base, lay, -50 * (1 - ease_out((t - self.t0) / 0.4)), 0, a)


# Carte du jour 9 (coordonnées approximatives, côte de la Grande Baie australienne simplifiée).
J9_BOUNDS = (127.90, 134.10, -30.95, -32.75)
J9_COAST = [(127.90, -32.02), (128.30, -31.90), (128.70, -31.76), (128.90, -31.72), (129.20, -31.68),
            (129.60, -31.64), (130.00, -31.60), (130.50, -31.57), (131.00, -31.53), (131.15, -31.50),
            (131.40, -31.58), (131.70, -31.70), (132.00, -31.86), (132.30, -31.97), (132.60, -32.02),
            (132.85, -32.06), (132.98, -32.13), (133.15, -32.10), (133.40, -32.08), (133.65, -32.15),
            (133.90, -32.25), (134.10, -32.40)]
J9_PLACES = {'Mundrabilla': (128.23, -31.83, 16, 14), 'Eucla': (128.88, -31.68, -14, -64),
             'Border Village': (129.00, -31.64, 6, 24), 'Nullarbor': (130.90, -31.45, -40, -64),
             'Head of Bight': (131.16, -31.48, 4, 24), 'Nundroo': (132.24, -31.79, -16, 18),
             'Penong': (133.01, -31.93, 18, -54), 'Lac MacDonnell': (133.00, -32.04, -22, 10)}
J9_ROUTE = ['Mundrabilla', 'Eucla', 'Border Village', 'Nullarbor', 'Head of Bight', 'Nundroo', 'Penong',
            'Lac MacDonnell']


def MapJ9(t0, t1, p_from=0, p_to=2, show_upto=2, subtitle='Mundrabilla – Penong'):
    m = RouteMap(t0, t1, p_from, p_to, show_upto, J9_BOUNDS, J9_COAST, J9_PLACES, J9_ROUTE,
                 title='JOUR 9', subtitle=subtitle, sea='Grande Baie australienne', sea_at=(129.6, -32.35))
    # la terre remplit le haut de la carte : bandeau de titre sur fond nuit (comme la carte du jour 8)
    st = m.static; d = ImageDraw.Draw(st)
    bx, by, bw = m.bx, m.by, m.bw
    d.rounded_rectangle((bx - 20, by - 110, bx + bw + 20, by - 10), 36, fill=DARK + (245,))
    d.rectangle((bx - 20, by - 50, bx + bw + 20, by - 10), fill=DARK + (245,))
    d.text((bx + 10, by - 95), 'JOUR 9', font=font(FONT_B, 54), fill=ACCENT)
    tw = _text_w(d, 'JOUR 9', font(FONT_B, 54))
    d.text((bx + 40 + tw, by - 82), subtitle, font=font(FONT_M, 36), fill=WHITE)
    # frontière WA / SA (129° E) en pointillés
    x = m.xy(129.0, 0)[0]
    for yy in range(int(by - 10), int(by + m.bh + 20), 26):
        d.line((x, yy, x, yy + 13), fill=(255, 255, 255, 150), width=3)
    d.text((x - 62, by + 6), 'WA', font=font(FONT_M, 28), fill=(255, 255, 255, 200))
    d.text((x + 14, by + 6), 'SA', font=font(FONT_M, 28), fill=(255, 255, 255, 200))
    return m
