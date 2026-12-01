"""Nouveaux éléments du kit (vidéo bonus Old Tailem Town) :
- LotTag : étiquette de bâtiment numérotée (numéro de la carte du village), fil rouge d'une visite ;
- VillageMap : plan schématique d'un village (rues, lots), redessiné dans la DA ; la caméra glisse
  de lot en lot, les bâtiments déjà visités restent allumés, un compteur « X / N » avance.
- TailemMap : VillageMap avec le plan d'Old Tailem Town (relevé sur le plan papier remis à l'entrée)."""
import math
from PIL import Image, ImageDraw, ImageFilter
from engine import W, H, font, FONT_B, FONT_M, FONT_R, ACCENT, DARK, WHITE, SAND, PAPER, LAND_EDGE, ease_out, ease_io
from gfx import _alpha_in_out, _text_w, _paste


class LotTag:
    """Étiquette d'un bâtiment : carré mandarine avec le numéro, pastille encre avec le nom,
    ligne d'info dessous (date, provenance). Glisse depuis la gauche, reste, ressort."""
    def __init__(self, t0, t1, num, name, info='', y=340):
        self.t0, self.t1, self.num, self.name, self.info, self.y = t0, t1, str(num), name.upper(), info, y
        self.fn, self.fname, self.finfo = font(FONT_B, 92), font(FONT_B, 70), font(FONT_M, 38)

    def draw(self, base, t):
        a = _alpha_in_out(t, self.t0, self.t1, 0.35, 0.3)
        if a <= 0: return
        d0 = ImageDraw.Draw(Image.new('RGBA', (1, 1)))
        wn = max(130, _text_w(d0, self.num, self.fn) + 50)
        wname = _text_w(d0, self.name, self.fname) + 60
        winfo = _text_w(d0, self.info, self.finfo) + 50 if self.info else 0
        w = wn + max(wname, winfo - wn + 40) + 20; h = 190 if self.info else 140
        lay = Image.new('RGBA', (w + 40, h + 40), (0, 0, 0, 0))
        sh = Image.new('RGBA', lay.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle((14, 18, wn + wname + 14, 140 + 18), 18, fill=(0, 0, 0, 110))
        lay.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
        d = ImageDraw.Draw(lay)
        d.rounded_rectangle((wn - 20, 10, wn + wname, 130), 18, fill=DARK + (205,))
        k = ease_out((t - self.t0) / 0.45)
        s = 0.6 + 0.4 * k
        sq = Image.new('RGBA', (wn, 140), (0, 0, 0, 0)); ds = ImageDraw.Draw(sq)
        ds.rounded_rectangle((0, 0, wn - 1, 139), 18, fill=ACCENT + (255,))
        tw = _text_w(ds, self.num, self.fn); ds.text(((wn - tw) // 2, 8), self.num, font=self.fn, fill=DARK)
        sq = sq.resize((int(wn * s), int(140 * s)), Image.BICUBIC)
        lay.alpha_composite(sq, (int((wn - sq.width) / 2), int(5 + (140 - sq.height) / 2)))
        d.text((wn + 18, 26), self.name, font=self.fname, fill=WHITE)
        if self.info:
            d.rounded_rectangle((wn - 4, 128, wn + winfo, 186), 14, fill=PAPER + (235,))
            d.text((wn + 18, 134), self.info, font=self.finfo, fill=DARK)
        x = 40 - (1 - ease_out((t - self.t0) / 0.4)) * 120
        _paste(base, lay, x, self.y, a)


class VillageMap:
    """Plan de village dans la DA. streets : polylignes (et ellipses ('ell', cx, cy, rx, ry)) en coordonnées
    du plan ; lots : {numéro: (x, y)}. stops : [(t, [numéros allumés à t])] dans l'ordre de la visite.
    La caméra cadre les lots du moment (zoom), les lots déjà vus restent mandarine, le dernier pulse.
    Panneau plein écran (fond encre) entre y 300 et 1450 ; titre et compteur dans la zone sûre."""
    S = 3  # suréchantillonnage du plan en cache

    def __init__(self, t0, t1, streets, lots, stops, seen=(), total_label='100+', title='OLD TAILEM TOWN',
                 sub='', zoom=2.0, rails=(), count_from=None, step=0.45):
        self.t0, self.t1, self.lots, self.stops, self.seen = t0, t1, lots, stops, list(seen)
        self.step = step
        self.title, self.sub, self.zoom, self.total_label = title, sub, zoom, total_label
        xs = [p[0] for p in lots.values()]; ys = [p[1] for p in lots.values()]
        pad = 40
        self.bx0, self.by0, self.bx1, self.by1 = min(xs) - pad, min(ys) - pad, max(xs) + pad, max(ys) + pad
        S = self.S
        self.cw, self.ch = int((self.bx1 - self.bx0) * S), int((self.by1 - self.by0) * S)
        cv = Image.new('RGB', (self.cw, self.ch), SAND)
        d = ImageDraw.Draw(cv)
        P = lambda x, y: ((x - self.bx0) * S, (y - self.by0) * S)
        for r in rails:
            pts = [P(*p) for p in r]
            d.line(pts, fill=LAND_EDGE, width=4 * S)
            for (ax, ay), (bx, by) in zip(pts, pts[1:]):
                n = int(math.hypot(bx - ax, by - ay) / (14 * S))
                for i in range(n + 1):
                    x = ax + (bx - ax) * i / max(1, n); y = ay + (by - ay) * i / max(1, n)
                    d.line((x, y - 7 * S, x, y + 7 * S), fill=LAND_EDGE, width=2 * S)
        for pass_, col, wd in ((0, LAND_EDGE, 30), (1, WHITE, 22)):
            for s in streets:
                if s[0] == 'ell':
                    _, cx, cy, rx, ry = s
                    (x0, y0), (x1, y1) = P(cx - rx, cy - ry), P(cx + rx, cy + ry)
                    d.ellipse((x0, y0, x1, y1), outline=col, width=wd * S)
                else:
                    pts = [P(*p) for p in s]
                    d.line(pts, fill=col, width=wd * S, joint='curve')
                    for p in (pts[0], pts[-1]):
                        r = wd * S / 2; d.ellipse((p[0] - r, p[1] - r, p[0] + r, p[1] + r), fill=col)
        self.canvas = cv
        self.VY0, self.VY1 = 470, 1330  # fenêtre du plan à l'écran
        self.fn = font(FONT_B, 30); self.ft = font(FONT_B, 84); self.fs = font(FONT_M, 40); self.fc = font(FONT_B, 64)
        self.count_from = len(set(self.seen)) if count_from is None else count_from

    def _lit(self, t):
        lit, last = list(self.seen), None
        for ts, nums in self.stops:
            for j, n in enumerate(nums):
                tt = self.t0 + ts + self.step * j
                if t >= tt:
                    lit.append((n, tt)); last = (n, tt)
        return lit, last

    def _view(self, t):
        """centre et zoom de la caméra : plan entier au début, puis cadre sur les lots de l'arrêt courant."""
        full = ((self.bx0 + self.bx1) / 2, (self.by0 + self.by1) / 2, 1.0)
        views = [(0.0, full)]
        mw, vh_ratio = self.bx1 - self.bx0, (self.VY1 - self.VY0) / W
        for ts, nums in self.stops:
            pts = [self.lots[n] for n in nums if n in self.lots]
            if not pts: continue
            x0, x1 = min(p[0] for p in pts) - 60, max(p[0] for p in pts) + 60
            y0, y1 = min(p[1] for p in pts) - 60, max(p[1] for p in pts) + 60
            z = min(self.zoom, mw / (x1 - x0), mw * vh_ratio / (y1 - y0))  # tous les lots de l'arrêt dans le cadre
            views.append((ts - 0.2, ((x0 + x1) / 2, (y0 + y1) / 2, max(1.0, z))))
        tt = t - self.t0
        cur = views[0][1]
        for i, (ts, v) in enumerate(views):
            if tt >= ts:
                prev = views[i - 1][1] if i else v
                k = ease_io(min(1, (tt - ts) / 1.0)) if i else 1
                cur = tuple(a + (b - a) * k for a, b in zip(prev, v))
        return cur

    def draw(self, base, t):
        a = _alpha_in_out(t, self.t0, self.t1, 0.4, 0.4)
        if a <= 0: return
        lay = Image.new('RGBA', (W, H), DARK + (240,))
        cx, cy, z = self._view(t)
        vw, vh = W, self.VY1 - self.VY0
        mw = self.bx1 - self.bx0
        sc = vw / mw * z  # pixels écran par unité de plan
        # garder le cadre dans le plan
        hw, hh = vw / sc / 2, vh / sc / 2
        cx = min(max(cx, self.bx0 + hw), self.bx1 - hw) if 2 * hw < mw else (self.bx0 + self.bx1) / 2
        cy = min(max(cy, self.by0 + hh), self.by1 - hh) if 2 * hh < (self.by1 - self.by0) else (self.by0 + self.by1) / 2
        S = self.S
        box = ((cx - hw - self.bx0) * S, (cy - hh - self.by0) * S, (cx + hw - self.bx0) * S, (cy + hh - self.by0) * S)
        view = Image.new('RGB', (vw, vh), DARK)
        crop = self.canvas.crop(tuple(int(round(v)) for v in box)).resize((vw, vh), Image.BILINEAR)
        view.paste(crop)
        vd = ImageDraw.Draw(view)
        X = lambda x: (x - (cx - hw)) * sc; Y = lambda y: (y - (cy - hh)) * sc
        lit, last = self._lit(t)
        litset = {n if isinstance(n, str) else n[0] for n in lit}
        half = max(7, 13 * sc)
        fn = font(FONT_B, int(max(14, 20 * sc)))
        # trajet pointillé entre lots visités dans l'ordre
        order = [n if isinstance(n, str) else n[0] for n in lit][max(0, len(self.seen) - 1):]  # trajet de cet arrêt seulement
        pts =[(X(self.lots[n][0]), Y(self.lots[n][1])) for n in order if n in self.lots]
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            dist = math.hypot(bx - ax, by - ay); m = int(dist / 14)
            for i in range(0, m, 2):
                vd.line((ax + (bx - ax) * i / m, ay + (by - ay) * i / m, ax + (bx - ax) * (i + 1) / m,
                         ay + (by - ay) * (i + 1) / m), fill=ACCENT, width=max(2, int(3 * sc / 2)))
        for n, (x, y) in self.lots.items():
            px, py = X(x), Y(y)
            if px < -40 or px > vw + 40 or py < -40 or py > vh + 40: continue
            on = n in litset
            k = 1.0
            for e in lit:
                if not isinstance(e, str) and e[0] == n:
                    k = ease_out((t - e[1]) / 0.35)
            hh_ = half * (0.6 + 0.4 * k if on else 1)
            vd.rounded_rectangle((px - hh_, py - hh_, px + hh_, py + hh_), max(2, int(hh_ / 4)),
                                 fill=ACCENT if on else PAPER, outline=DARK, width=max(1, int(sc)))
            if sc > 1.3:
                tw = _text_w(vd, n, fn); vd.text((px - tw / 2, py - fn.size * 0.62), n, font=fn, fill=DARK)
        if last and last[0] in self.lots:
            px, py = X(self.lots[last[0]][0]), Y(self.lots[last[0]][1])
            ph = ((t - last[1]) % 1.2) / 1.2
            r = half + 10 + 40 * ph
            vd.ellipse((px - r, py - r, px + r, py + r), outline=ACCENT, width=max(3, int(5 * (1 - ph))))
        vm = Image.new('L', (vw, vh), 0)
        ImageDraw.Draw(vm).rounded_rectangle((24, 0, vw - 25, vh - 1), 34, fill=255)
        lay.paste(view, (0, self.VY0), vm)
        d = ImageDraw.Draw(lay)
        tw = _text_w(d, self.title, self.ft); d.text(((W - tw) / 2, 330), self.title, font=self.ft, fill=WHITE)
        if self.sub:
            tw = _text_w(d, self.sub, self.fs); d.text(((W - tw) / 2, 420 - 6), self.sub, font=self.fs, fill=SAND)
        cnt = len(litset)
        if cnt:
            s = f'{cnt}'; s2 = f' / {self.total_label} bâtiments'
            w1 = _text_w(d, s, self.fc); w2 = _text_w(d, s2, self.fs)
            x = (W - w1 - w2) / 2
            d.text((x, 1350), s, font=self.fc, fill=ACCENT)
            d.text((x + w1, 1368), s2, font=self.fs, fill=WHITE)
        _paste(base, lay, 0, 0, a)


# --- Old Tailem Town : relevé du plan papier (photo IMG_1824 réduite à 2000 x 1125) ---
def _D(pts):  # relevé fait sur un agrandissement x1,5 du recadrage (360, 60)
    return [(360 + x / 1.5, 60 + y / 1.5) for x, y in pts]


TAILEM_STREETS = [
    _D([(110, 40), (760, 70), (1000, 60), (1300, 45), (1740, 40)]),                       # Hewson Street
    _D([(1640, 50), (1600, 170), (1590, 400), (1585, 700), (1575, 990), (1540, 1050)]),   # Jaensch Street
    _D([(760, 800), (850, 960), (1000, 1050), (1200, 1080), (1400, 1070), (1540, 1050)]),  # Donaldson Street
    _D([(760, 800), (820, 740), (900, 640), (950, 520), (940, 420), (920, 330), (980, 245), (1100, 212),
        (1350, 228), (1500, 255), (1600, 230)]),                                          # Drew / Squires Street
    _D([(940, 450), (1150, 525), (1400, 560), (1530, 620), (1585, 660)]),                 # Head Street
    _D([(1110, 300), (1250, 360), (1400, 430), (1585, 500)]),                             # Judith Ave
    ('ell',) + tuple(_D([(1215, 325)])[0]) + (110 / 1.5, 40 / 1.5),                       # boucle de Judith Ave
    _D([(800, 760), (950, 745), (1100, 790), (1190, 825)]),                               # Simpson Street
    ('ell',) + tuple(_D([(1340, 845)])[0]) + (165 / 1.5, 85 / 1.5),                       # boucle de Simpson Street
    _D([(620, 650), (720, 570), (820, 480), (900, 445), (960, 440)]),                     # Lewis Lane
    _D([(270, 720), (400, 670), (560, 650), (660, 665), (760, 740), (800, 780)]),         # Scott Squires Mw
    _D([(460, 650), (510, 520), (565, 420), (615, 330)]),                                 # Krauss Street
    _D([(615, 330), (700, 230), (790, 110), (800, 60)]),                                  # Magor Street
    _D([(130, 170), (300, 210), (450, 290), (615, 330), (760, 430), (860, 450), (940, 430)]),  # Shepherds Drive
    _D([(120, 400), (300, 425), (390, 375), (460, 320), (540, 305), (615, 330)]),         # Eats Street
    _D([(1110, 1080), (1110, 1300)]),                                                     # allée d'entrée
    ('ell',) + tuple(_D([(1020, 1250)])[0]) + (95 / 1.5, 75 / 1.5),
    ('ell',) + tuple(_D([(1225, 1250)])[0]) + (115 / 1.5, 75 / 1.5),
    ('ell',) + tuple(_D([(265, 295)])[0]) + (92 / 1.5, 75 / 1.5),                         # Oval
]
TAILEM_RAILS = [_D([(190, 115), (1740, 118)])]
TAILEM_LOTS = {
    '1': (1103, 812), '2': (1354, 734), '3': (1270, 737), '4': (1200, 741), '5': (1135, 747), '6': (1059, 736),
    '7': (991, 720), '8': (912, 677), '9': (868, 626), '10': (890, 599), '11': (920, 568), '12': (956, 584),
    '13': (816, 632), '14': (747, 656), '15': (781, 561), '16': (871, 511), '17': (922, 478), '18': (954, 432),
    '19': (958, 408), '20': (964, 383), '21': (941, 377), '22': (941, 350), '23': (855, 437), '24': (735, 451),
    '25': (527, 535), '26': (420, 541), '27': (455, 469), '28': (601, 471), '29': (799, 388), '29A': (777, 344),
    '30': (810, 293), '31': (755, 245), '32': (718, 231), '32A': (665, 166), '33': (540, 241), '34': (681, 211),
    '35': (872, 348), '36': (916, 258), '37': (955, 216), '38': (1019, 185), '39': (1104, 180), '40': (1159, 181),
    '41': (1391, 213), '41A': (1292, 186), '42': (1337, 100), '43': (1235, 99), '44': (1179, 103), '45': (1287, 98),
    '46': (1127, 104), '47': (1368, 295), '48': (1331, 270), '49': (1253, 281), '50': (1226, 254), '50A': (1160, 240),
    '51': (1047, 252), '51A': (1083, 240), '52': (1005, 280), '52A': (1081, 272), '53': (978, 327), '54': (996, 356),
    '55': (1026, 372), '56': (1061, 379), '57': (1116, 387), '57A': (1148, 354), '58': (1172, 389), '59': (1229, 396),
    '60': (1287, 399), '60A': (1318, 382), '61': (1339, 413), '62': (1382, 430), '63': (1389, 390), '64': (1358, 537),
    '65': (1433, 653), '66': (1436, 709), '67': (1009, 609), '68': (1004, 490), '68A': (1003, 530), '69': (1016, 453),
    '70': (1220, 465), '71': (1104, 864), '72': (1469, 675), '73': (1460, 545), '74': (486, 469), '75': (722, 298),
    '75A': (689, 340), '76': (1307, 691), '77': (1296, 535), '78': (1222, 525), '79': (1150, 538), '80': (1091, 645),
    '81': (698, 545), '82': (522, 477), '83': (439, 592), '84': (481, 374), '85': (682, 284), '86': (788, 170),
    '87': (842, 317), '88': (916, 296), '89': (543, 150), '90': (1098, 934), '91': (845, 250), '92': (1240, 824),
    '92A': (1275, 858), '93': (1282, 816), '94': (1328, 818), '94A': (1377, 822), '97': (386, 469), '98': (396, 516),
    '99': (427, 469), '100': (561, 590), '101': (577, 627), '102': (612, 657),
}


def TailemMap(t0, t1, stops, seen=(), sub='', zoom=2.0, step=0.45):
    return VillageMap(t0, t1, TAILEM_STREETS, TAILEM_LOTS, stops, seen=seen, sub=sub, zoom=zoom, rails=TAILEM_RAILS,
                      step=step)
