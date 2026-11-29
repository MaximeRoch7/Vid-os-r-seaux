"""Nouveaux éléments du kit (jour 5) : liste de tâches qui se coche (Checklist) et
dérive des continents Australie / Antarctique (ContinentSplit). Même DA que le reste du kit."""
import math
from PIL import Image, ImageDraw, ImageChops
from engine import W, H, FPS, font, FONT_B, FONT_M, ACCENT, DARK, ease_out, ease_io
from engine import WHITE, OCEAN, SAND, PAPER, SEA_LIGHT, LAND_EDGE
from gfx import _alpha_in_out, _text_w, _paste, WHITE



class Checklist:
    """Liste « à faire » : titre + cases qui se cochent une à une (coche mandarine qui se dessine).
    items : [(texte, t_coche ou None)]."""
    def __init__(self, t0, t1, title, items, x=70, y=470, size=50):
        self.t0, self.t1, self.title, self.items, self.x, self.y, self.size = t0, t1, title, items, x, y, size

    def draw(self, base, t):
        a = _alpha_in_out(t, self.t0, self.t1, 0.3, 0.3)
        if a <= 0: return
        fi, ft = font(FONT_B, self.size), font(FONT_B, 36)
        d0 = ImageDraw.Draw(Image.new('RGBA', (1, 1)))
        lh = int(self.size * 1.7)
        w = max([_text_w(d0, s, fi) for s, _ in self.items] + [_text_w(d0, self.title, ft)]) + 170
        h = 96 + lh * len(self.items) + 20
        lay = Image.new('RGBA', (w + 10, h + 10), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        d.rounded_rectangle((0, 0, w, h), 30, fill=DARK + (205,))
        tw = _text_w(d, self.title, ft)
        d.rounded_rectangle((30, 24, 30 + tw + 44, 82), 29, fill=ACCENT + (255,))
        d.text((52, 30), self.title, font=ft, fill=DARK)
        for i, (txt, tc) in enumerate(self.items):
            ki = ease_out((t - self.t0 - 0.25 - 0.18 * i) / 0.4)
            if ki <= 0: continue
            y = 104 + i * lh
            bx = 34
            box = (bx, y + 8, bx + 62, y + 70)
            done = tc is not None and t >= tc
            kc = ease_out((t - tc) / 0.35) if done else 0
            d.rounded_rectangle(box, 14, outline=WHITE + (int(255 * ki),), width=6,
                                fill=(ACCENT + (int(255 * kc),)) if done else None)
            if done:
                p0, p1, p2 = (bx + 14, y + 40), (bx + 27, y + 54), (bx + 50, y + 22)
                L1 = math.dist(p0, p1); L2 = math.dist(p1, p2); L = (L1 + L2) * kc
                pts = [p0]
                if L <= L1:
                    pts.append((p0[0] + (p1[0] - p0[0]) * L / L1, p0[1] + (p1[1] - p0[1]) * L / L1))
                else:
                    r = (L - L1) / L2
                    pts += [p1, (p1[0] + (p2[0] - p1[0]) * r, p1[1] + (p2[1] - p1[1]) * r)]
                d.line(pts, fill=DARK + (255,), width=9, joint='curve')
            col = (200, 200, 200) if done else WHITE
            d.text((bx + 90, y + 2), txt, font=fi, fill=col + (int(255 * ki),))
            if done:
                tw2 = _text_w(d, txt, fi)
                d.line((bx + 88, y + 42, bx + 88 + tw2 * kc, y + 42), fill=ACCENT + (255,), width=6)
        k = ease_out((t - self.t0) / 0.45)
        _paste(base, lay, self.x - 80 * (1 - k), self.y, a)


# --- contours simplifiés (lon, lat) : carte schématique ---
AUS = [(142.5, -10.7), (143.5, -14), (145.3, -15), (146, -18.5), (149, -21), (150.8, -23), (153.2, -25.5),
       (153.6, -28.2), (153, -31), (152, -32.8), (151, -34), (150, -37.5), (147.5, -38), (146.3, -39.1),
       (144.5, -38.3), (141, -38), (139.7, -37.2), (138.5, -35.7), (138, -34.3), (137.8, -33), (136, -34.8),
       (135.5, -34.6), (134, -32.5), (131, -31.5), (128, -32), (125, -32.8), (123.5, -33.9), (120, -33.9),
       (117.9, -35.1), (116, -35), (115, -34.3), (115.6, -33.3), (115.7, -31.5), (114.9, -29), (113.5, -26),
       (113.7, -22), (114.2, -21.8), (116.7, -20.6), (119, -20), (121, -19.5), (122.3, -17.2), (123.6, -16.3),
       (125, -14.5), (127, -13.9), (128.5, -14.8), (129.6, -14.9), (130.3, -12.6), (131, -12.2), (132.6, -12.1),
       (132.6, -11.3), (134.5, -12), (136, -12), (136.8, -12.3), (135.9, -13.5), (135.5, -14.9), (137.5, -16.2),
       (139.3, -17.4), (140.8, -17.4), (141.6, -15), (141.5, -12.5)]
TAS = [(144.6, -40.7), (148.3, -40.9), (148.3, -42.2), (147.3, -43.3), (146, -43.6), (145.2, -42.2)]
ANT = [(60, -67), (90, -66.5), (95, -66.3), (100, -66), (105, -66.3), (110, -66.2), (115, -66.8), (120, -66.6), (125, -66.4),
       (130, -66.2), (135, -66.1), (140, -66.7), (145, -67.5), (150, -68.5), (155, -69), (160, -69.8),
       (165, -70.5), (175, -72), (200, -73), (200, -140), (60, -140)]


class ContinentSplit:
    """Australie et Antarctique soudées, puis l'Antarctique dérive vers le sud. Point « Albany »."""
    def __init__(self, t0, t1, t_split, shift=31.5, top='AUSTRALIE + ANTARCTIQUE',
                 lab_joined="Soudées pendant ~1,3 milliard d'années",
                 lab_split="Séparées il y a 34 millions d'années", here=(117.9, -35.05), here_label='Albany'):
        self.t0, self.t1, self.ts, self.shift = t0, t1, t_split, shift
        self.top, self.lj, self.ls, self.here, self.hl = top, lab_joined, lab_split, here, here_label
        self.bx, self.by, self.bw, self.bh = 70, 440, 940, 800
        self.lon0, self.lon1, self.lat0, self.lat1 = 98, 170, -6, -82
        s = min(self.bw / ((self.lon1 - self.lon0) * 0.82), self.bh / (self.lat0 - self.lat1))
        self.s = s
        self.ox = self.bx + (self.bw - (self.lon1 - self.lon0) * 0.82 * s) / 2
        box = Image.new('L', (W, H), 0)
        ImageDraw.Draw(box).rounded_rectangle((self.bx - 20, self.by - 200, self.bx + self.bw + 20,
                                               self.by + self.bh + 20), 36, fill=255)
        self.box = box
        bg = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        bg.paste(Image.new('RGBA', (W, H), OCEAN + (242,)), (0, 0), box)
        self.bg = bg
        aus = Image.new('L', (W, H), 0); da = ImageDraw.Draw(aus)
        da.polygon([self.xy(*p) for p in AUS], fill=255); da.polygon([self.xy(*p) for p in TAS], fill=255)
        self.aus = aus

    def xy(self, lon, lat, dlat=0):
        return (self.ox + (lon - self.lon0) * 0.82 * self.s, self.by + (self.lat0 - (lat + dlat)) * self.s)

    def draw(self, base, t):
        a = _alpha_in_out(t, self.t0, self.t1, 0.35, 0.35)
        if a <= 0: return
        k = ease_io((t - self.ts) / 2.2)
        dlat = self.shift * (1 - k)
        im = self.bg.copy()
        ant = Image.new('L', (W, H), 0)
        ImageDraw.Draw(ant).polygon([self.xy(lo, la, dlat) for lo, la in ANT], fill=255)
        land = ImageChops.lighter(self.aus, ant)
        land = ImageChops.multiply(land, self.box)
        im.paste(Image.new('RGBA', (W, H), SAND + (255,)), (0, 0), land)
        d = ImageDraw.Draw(im)
        # fissure / ligne de rupture qui apparaît juste avant la séparation
        kf = ease_out((t - self.ts + 0.9) / 0.8)
        if 0 < kf and k < 0.05:
            pts = [self.xy(lo, la) for lo, la in AUS[23:31]]
            n = max(2, int(len(pts) * kf))
            d.line(pts[:n], fill=ACCENT + (255,), width=6)
        fl = font(FONT_B, 44)
        for txt, (lo, la), dd in (('AUSTRALIE', (134, -24), 0), ('ANTARCTIQUE', (134, -76), dlat)):
            x, y = self.xy(lo, la, dd)
            if y > self.by + self.bh - 30 or y < self.by: continue
            tw = _text_w(d, txt, fl)
            d.text((x - tw / 2, y - 28), txt, font=fl, fill=OCEAN + (255,))
        # point Albany
        hx, hy = self.xy(*self.here)
        pr = 14 + 6 * (0.5 + 0.5 * math.sin(t * 6))
        d.ellipse((hx - pr - 8, hy - pr - 8, hx + pr + 8, hy + pr + 8), outline=ACCENT + (180,), width=4)
        d.ellipse((hx - 13, hy - 13, hx + 13, hy + 13), fill=ACCENT + (255,), outline=DARK + (255,), width=4)
        fh = font(FONT_B, 38); hw = _text_w(d, self.hl, fh)
        d.rounded_rectangle((hx - hw - 70, hy - 34, hx - 26, hy + 30), 30, fill=DARK + (230,))
        d.text((hx - hw - 48, hy - 28), self.hl, font=fh, fill=WHITE)
        # titre
        ft = font(FONT_B, 42); tw = _text_w(d, self.top, ft)
        d.rounded_rectangle(((W - tw) / 2 - 30, self.by - 182, (W + tw) / 2 + 30, self.by - 112), 35,
                            fill=ACCENT + (255,))
        d.text(((W - tw) / 2, self.by - 174), self.top, font=ft, fill=DARK)
        # légende du bas (change à la séparation)
        lab = self.lj if t < self.ts + 0.3 else self.ls
        fs = font(FONT_B, 42); sw = _text_w(d, lab, fs)
        yb = self.by - 100
        d.rounded_rectangle(((W - sw) / 2 - 32, yb, (W + sw) / 2 + 32, yb + 78), 39, fill=DARK + (235,))
        d.text(((W - sw) / 2, yb + 10), lab, font=fs, fill=ACCENT if t >= self.ts + 0.3 else WHITE)
        s = 0.9 + 0.1 * ease_out((t - self.t0) / 0.45)
        if s < 1:
            im = im.resize((int(W * s), int(H * s)), Image.BICUBIC)
            _paste(base, im, (W - im.width) / 2, (H - im.height) / 2, a)
        else:
            _paste(base, im, 0, 0, a)


class Backdrop:
    """Pastille sombre derrière un texte posé sur une zone très claire (écume, ciel blanc)."""
    def __init__(self, t0, t1, box, alpha=150, r=40):
        self.t0, self.t1, self.box, self.al, self.r = t0, t1, box, alpha, r

    def draw(self, base, t):
        a = _alpha_in_out(t, self.t0, self.t1, 0.25, 0.3)
        if a <= 0: return
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(lay).rounded_rectangle(self.box, self.r, fill=DARK + (self.al,))
        _paste(base, lay, 0, 0, a)
