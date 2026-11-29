"""Nouveaux éléments du kit (jour 15) : citation sur carte de papier qui se tape (QuoteCard),
carte du jour 15 (Quorn -> Port Adélaïde) en format haut."""
from PIL import Image, ImageDraw, ImageFilter
from engine import W, H, font, FONT_B, FONT_M, FONT_R, ACCENT, DARK, ease_out, ease_io
from engine import WHITE, OCEAN, SAND, PAPER, SEA_LIGHT, LAND_EDGE
from gfx import _alpha_in_out, _text_w, _paste, WHITE
from gfx4 import RouteMap



def _wrap(d, text, f, maxw):
    out = []
    for para in text.split('\n'):
        line = ''
        for w in para.split():
            t = (line + ' ' + w).strip()
            if _text_w(d, t, f) <= maxw:
                line = t
            else:
                out.append(line); line = w
        out.append(line)
    return out


class QuoteCard:
    """Citation d'archive : une carte de papier sable, légèrement inclinée, se pose ;
    les guillemets mandarine apparaissent, le texte se tape lettre à lettre, puis la signature.
    Sert pour un témoignage tiré d'un panneau ou d'un livre (traduit), pas pour une phrase inventée."""
    def __init__(self, t0, t1, text, author, source='', y=360, tilt=-2.0, cps=34, size=50, width=900):
        self.t0, self.t1, self.text, self.author, self.source = t0, t1, text, author, source
        self.y, self.tilt, self.cps, self.size, self.cw = y, tilt, cps, size, width
        d = ImageDraw.Draw(Image.new('RGBA', (1, 1)))
        self.f = font(FONT_M, size)
        self.lines = _wrap(d, text, self.f, width - 130)
        self.lh = int(size * 1.32)
        self.ch = 150 + self.lh * len(self.lines) + (140 if author else 60)
        self.n = sum(len(l) for l in self.lines)

    def type_end(self):
        return self.t0 + 0.5 + self.n / self.cps

    def draw(self, base, t):
        a = _alpha_in_out(t, self.t0, self.t1, 0.3, 0.35)
        if a <= 0: return
        cw, ch = self.cw, self.ch
        card = Image.new('RGBA', (cw + 60, ch + 60), (0, 0, 0, 0))
        sh = Image.new('RGBA', card.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle((36, 40, cw + 36, ch + 40), 26, fill=(0, 0, 0, 120))
        card.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
        d = ImageDraw.Draw(card)
        d.rounded_rectangle((30, 30, cw + 30, ch + 30), 26, fill=SAND + (250,))
        d.rounded_rectangle((44, 44, cw + 16, ch + 16), 18, outline=(190, 176, 140, 255), width=3)
        fq = font(FONT_B, 170)
        kq = ease_out((t - self.t0 - 0.25) / 0.35)
        if kq > 0:
            d.text((66, -18), '“', font=fq, fill=ACCENT + (int(255 * kq),))
        shown = int(max(0, (t - self.t0 - 0.5) * self.cps))
        y = 30 + 130; left = shown
        for i, l in enumerate(self.lines):
            if left <= 0: break
            part = l[:left]; left -= len(l)
            d.text((95, y), part, font=self.f, fill=DARK)
            if left <= 0 and int(t * 2.5) % 2 == 0:       # curseur
                cx = 95 + _text_w(d, part, self.f) + 6
                d.rectangle((cx, y + 8, cx + 5, y + self.lh - 14), fill=DARK)
            y += self.lh
        ka = ease_out((t - self.type_end() - 0.15) / 0.45)
        if ka > 0 and self.author:
            ya = 30 + 130 + self.lh * len(self.lines) + 24
            d.rounded_rectangle((95, ya + 26, 95 + int(70 * ka), ya + 34), 4, fill=ACCENT + (255,))
            d.text((185, ya + 4), self.author, font=font(FONT_B, 40), fill=DARK + (int(255 * ka),))
            if self.source:
                d.text((185, ya + 56), self.source, font=font(FONT_R, 30), fill=(90, 82, 64, int(255 * ka)))
        k = ease_out((t - self.t0) / 0.45)
        rot = card.rotate(self.tilt * (1.6 - 0.6 * k), resample=Image.BICUBIC, expand=True)
        _paste(base, rot, (W - rot.width) / 2, self.y + 50 * (1 - k), a)


class TallRouteMap(RouteMap):
    """RouteMap au cadre plus haut (trajet nord-sud) ; tout reste identique (DA, animation)."""
    def __init__(self, *a, box=(110, 330, 860, 1060), **k):
        self._box = box
        super().__init__(*a, **k)

    def _static(self):
        self.bx, self.by, self.bw, self.bh = self._box
        return super()._static()


# Carte du jour 15 : des Southern Flinders Ranges à Port Adélaïde. Coordonnées approximatives.
J15_BOUNDS = (137.55, 139.15, -32.22, -35.02)
J15_COAST = [(137.74, -32.22), (137.78, -32.50), (137.90, -32.75), (138.00, -33.02), (138.02, -33.18),
             (137.97, -33.40), (137.92, -33.62), (137.70, -33.88), (137.60, -34.05), (137.48, -34.35),
             (137.40, -34.70), (137.35, -35.10), (137.70, -35.15), (137.80, -34.95), (137.88, -34.70),
             (137.93, -34.42), (138.05, -34.28), (138.15, -34.19), (138.22, -34.35), (138.30, -34.55),
             (138.42, -34.72), (138.50, -34.84), (138.48, -35.00), (138.46, -35.10)]
J15_PLACES = {'Quorn': (138.04, -32.35, 22, -18), "Hancock's Lookout": (138.03, -32.63, 22, -20),
              'Alligator Gorge': (138.06, -32.75, 22, 2), 'Wirrabara': (138.27, -33.04, 22, -18),
              'Gladstone': (138.36, -33.27, 22, -14), 'Clare': (138.60, -33.83, 22, -18),
              'Kapunda': (138.91, -34.34, -22, -46), 'Whispering Wall': (138.84, -34.62, -22, 4),
              'Gumeracha': (138.88, -34.82, -20, 16), 'Port Adélaïde': (138.50, -34.85, -20, -52)}
J15_ROUTE = ['Quorn', "Hancock's Lookout", 'Alligator Gorge', 'Wirrabara', 'Gladstone', 'Clare', 'Kapunda',
             'Whispering Wall', 'Gumeracha', 'Port Adélaïde']


def MapJ15(t0, t1, p_from=0, p_to=1, show_upto=1, subtitle='Quorn – Port Adélaïde'):
    m = TallRouteMap(t0, t1, p_from, p_to, show_upto, J15_BOUNDS, J15_COAST, J15_PLACES, J15_ROUTE,
                     title='JOUR 15', subtitle=subtitle, sea='Spencer\nGulf', sea_at=(137.62, -33.30))
    d = ImageDraw.Draw(m.static)
    d.text(m.xy(138.55, -32.40), 'Flinders\nRanges', font=font(FONT_M, 30), fill=LAND_EDGE)
    d.text(m.xy(137.98, -34.70), 'Gulf St\nVincent', font=font(FONT_M, 28), fill=SEA_LIGHT)
    return m


# Carte de tout le road trip (finale) : Perth -> Adélaïde, 15 jours. Coordonnées approximatives.
TRIP_BOUNDS = (114.6, 139.7, -31.0, -35.5)
TRIP_COAST = [(115.62, -31.0), (115.74, -31.9), (115.70, -32.5), (115.60, -33.30), (115.05, -33.55),
              (115.00, -34.30), (115.60, -34.50), (116.50, -35.00), (117.90, -35.10), (119.50, -34.40),
              (120.50, -33.95), (121.90, -33.90), (123.50, -33.90), (124.50, -33.00), (126.00, -32.30),
              (128.00, -31.95), (129.00, -31.70), (131.00, -31.50), (132.50, -32.00), (133.70, -32.15),
              (134.20, -32.90), (135.00, -33.80), (135.60, -34.80), (136.00, -34.75), (136.30, -34.00),
              (137.00, -33.20), (137.60, -33.00), (137.77, -32.50), (137.90, -32.75), (138.00, -33.20),
              (137.60, -34.00), (137.40, -35.10), (137.80, -35.10), (138.10, -34.20), (138.50, -34.85),
              (138.45, -35.50), (139.70, -35.50)]
TRIP_PLACES = {'Perth': (115.86, -31.95, 22, -20), 'Albany': (117.88, -35.02, 22, 4),
               'Esperance': (121.89, -33.86, 22, 4), 'Norseman': (121.78, -32.20, 22, -40),
               'Eucla': (128.88, -31.68, -20, -50), 'Ceduna': (133.68, -32.13, 16, -48),
               'Port Lincoln': (135.86, -34.72, -30, -52), ' ': (137.77, -32.49, 0, 0),
               'Adélaïde': (138.60, -34.93, -30, 14)}
TRIP_ROUTE = ['Perth', 'Albany', 'Esperance', 'Norseman', 'Eucla', 'Ceduna', 'Port Lincoln', ' ',
              'Adélaïde']


def TripMap(t0, t1):
    """Carte du road trip entier qui se trace d'un bout à l'autre (finale d'une série)."""
    m = TallRouteMap(t0, t1, 0, len(TRIP_ROUTE) - 1, len(TRIP_ROUTE) - 1, TRIP_BOUNDS, TRIP_COAST, TRIP_PLACES,
                     TRIP_ROUTE, title='15 JOURS', subtitle='Perth – Adélaïde', sea='Océan Austral',
                     sea_at=(124.0, -34.9), box=(70, 470, 940, 440))
    return m
