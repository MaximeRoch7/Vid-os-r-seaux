"""Nouveaux éléments du kit (jour 11) :
- PairTags : deux étiquettes reliées à deux zones d'une même image (ex. deux recettes d'huîtres sur un plateau).
  Chaque étiquette se révèle au moment où la voix dit son nom : point qui pulse sur la zone, trait mandarine qui se trace,
  pastille encre avec le nom en mandarine et une ligne de détail en blanc.
- MapJ11 : carte du jour 11 (Coffin Bay -> Point Avoid -> Golden Island -> Yangie Bay -> Port Lincoln),
  pointe sud de l'Eyre Peninsula, avec les eaux de Coffin Bay et de Boston Bay.
Même DA que le kit (Boussole, définie dans engine.py)."""
import math
from PIL import Image, ImageDraw
from engine import W, H, font, FONT_B, FONT_M, ACCENT, DARK, ease_out, ease_io
from engine import WHITE, OCEAN, SAND, PAPER, SEA_LIGHT, LAND_EDGE
from gfx import _alpha_in_out, _text_w, _paste, WHITE
from gfx4 import RouteMap



class PairTags:
    """tags : [(t, (x, y) point visé, (lx, ly) coin haut-gauche de la pastille, 'NOM', 'détail')].
    Chaque étiquette apparaît à son temps t et reste jusqu'à t1."""
    def __init__(self, t0, t1, tags):
        self.t0, self.t1, self.tags = t0, t1, tags

    def draw(self, base, t):
        a = _alpha_in_out(t, self.t0, self.t1, 0.2, 0.3)
        if a <= 0:
            return
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        fn, fd = font(FONT_B, 54), font(FONT_M, 36)
        for (ts, (px, py), (lx, ly), name, detail) in self.tags:
            k = ease_out((t - ts) / 0.35)
            if k <= 0:
                continue
            # point qui pulse
            ph = ((t - ts) % 1.2) / 1.2
            rr = 18 + 34 * ph
            d.ellipse((px - rr, py - rr, px + rr, py + rr), outline=ACCENT + (int(220 * (1 - ph)),), width=5)
            d.ellipse((px - 16, py - 16, px + 16, py + 16), fill=ACCENT + (255,), outline=DARK + (255,), width=4)
            # pastille
            nw, dw = _text_w(d, name, fn), _text_w(d, detail, fd) if detail else 0
            pw = max(nw, dw) + 64; ph_ = 92 + (56 if detail else 0)
            # trait du point vers le bord le plus proche de la pastille
            ax = min(max(px, lx), lx + pw); ay = ly + ph_ if py > ly + ph_ else ly
            k2 = ease_out((t - ts) / 0.45)
            ex, ey = px + (ax - px) * k2, py + (ay - py) * k2
            d.line((px, py, ex, ey), fill=ACCENT + (255,), width=7)
            k3 = ease_out((t - ts - 0.25) / 0.4)
            if k3 > 0:
                pill = Image.new('RGBA', (pw, ph_), (0, 0, 0, 0)); pd = ImageDraw.Draw(pill)
                pd.rounded_rectangle((0, 0, pw - 1, ph_ - 1), 36, fill=DARK + (230,))
                pd.rounded_rectangle((0, 0, 14, ph_ - 1), 7, fill=ACCENT + (255,))
                pd.text((36, 10), name, font=fn, fill=ACCENT)
                if detail:
                    pd.text((36, 88), detail, font=fd, fill=WHITE)
                _paste(lay, pill, lx, ly + 24 * (1 - k3), k3)
        _paste(base, lay, 0, 0, a)


# Carte du jour 11 : pointe sud de l'Eyre Peninsula, coordonnées approximatives.
J11_BOUNDS = (135.12, 136.02, -34.42, -35.00)
J11_COAST = [(135.12, -34.63), (135.20, -34.655), (135.27, -34.675), (135.31, -34.685), (135.36, -34.70),
             (135.42, -34.725), (135.49, -34.76), (135.55, -34.81), (135.61, -34.86), (135.67, -34.91),
             (135.73, -34.94), (135.79, -34.93), (135.84, -34.89), (135.90, -34.85), (135.96, -34.80),
             (135.93, -34.78), (135.88, -34.75), (135.86, -34.72), (135.875, -34.68), (135.92, -34.63),
             (136.02, -34.57)]
# eaux intérieures de Coffin Bay (ouvertes au nord-ouest)
J11_BAY = [(135.12, -34.42), (135.20, -34.42), (135.30, -34.48), (135.40, -34.54), (135.47, -34.59),
           (135.51, -34.625), (135.46, -34.64), (135.38, -34.63), (135.31, -34.605), (135.24, -34.585),
           (135.12, -34.57)]
J11_PLACES = {'Coffin Bay': (135.465, -34.625, 24, -12), 'Point Avoid': (135.31, -34.685, -24, 14),
              'Golden Island': (135.37, -34.705, 22, 12), 'Yangie Bay': (135.29, -34.60, -10, -54),
              'Port Lincoln': (135.865, -34.725, -34, -56)}
J11_ROUTE = ['Coffin Bay', 'Point Avoid', 'Golden Island', 'Yangie Bay', 'Port Lincoln']


def MapJ11(t0, t1, p_from=0, p_to=1, show_upto=1, subtitle='Coffin Bay – Port Lincoln'):
    m = RouteMap(t0, t1, p_from, p_to, show_upto, J11_BOUNDS, J11_COAST, J11_PLACES, J11_ROUTE,
                 title='JOUR 11', subtitle=subtitle, sea='Océan Austral', sea_at=(135.20, -34.86))
    st = m.static; d = ImageDraw.Draw(st)
    bx, by, bw, bh = m.bx, m.by, m.bw, m.bh
    # baie intérieure, découpée au cadre
    bay = Image.new('L', (W, H), 0); ImageDraw.Draw(bay).polygon([m.xy(*p) for p in J11_BAY], fill=255)
    box = Image.new('L', (W, H), 0); ImageDraw.Draw(box).rounded_rectangle((bx - 20, by - 110, bx + bw + 20, by + bh + 20), 36, fill=255)
    from PIL import ImageChops
    bay = ImageChops.multiply(bay, box)
    st.paste(Image.new('RGBA', (W, H), OCEAN + (255,)), (0, 0), bay)
    d.line([m.xy(*p) for p in J11_BAY[1:-1]], fill=(255, 255, 255, 200), width=4)
    d.text(m.xy(135.30, -34.535), 'Coffin Bay', font=font(FONT_M, 28), fill=SEA_LIGHT)
    d.text(m.xy(135.90, -34.765), 'Boston\nBay', font=font(FONT_M, 26), fill=SEA_LIGHT)
    # bandeau de titre redessiné (comme MapJ10)
    d.rounded_rectangle((bx - 20, by - 110, bx + bw + 20, by - 10), 36, fill=DARK + (245,))
    d.rectangle((bx - 20, by - 50, bx + bw + 20, by - 10), fill=DARK + (245,))
    d.text((bx + 10, by - 95), 'JOUR 11', font=font(FONT_B, 54), fill=ACCENT)
    tw = _text_w(d, 'JOUR 11', font(FONT_B, 54))
    d.text((bx + 40 + tw, by - 82), subtitle, font=font(FONT_M, 36), fill=WHITE)
    return m
