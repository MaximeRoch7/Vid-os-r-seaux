"""Nouveaux éléments du kit (jour 10) :
- StampCardBonus : la carte de score du golf (même aspect que StampCard) avec tampons, effacement à la gomme
  de cases déjà cochées, puis nouveau tampon sur ces cases. Le compteur suit (18/18 -> 14/18 -> 18/18).
- BlowholeDiagram : coupe schématique d'un blowhole (pluie qui creuse, vague qui s'engouffre, jet).
- MapJ10 : carte du jour 10 (Ceduna -> Smoky Bay -> Streaky Bay -> Point Labatt -> Talia -> Elliston
  -> Lake Hamilton -> Coffin Bay), côte ouest de l'Eyre Peninsula, schématique.
Même DA que le kit (Boussole, définie dans engine.py)."""
import math, random
from PIL import Image, ImageDraw, ImageFilter
from engine import W, H, font, FONT_B, FONT_M, ACCENT, DARK, ease_out, ease_io
from engine import WHITE, OCEAN, SAND, PAPER, SEA_LIGHT, LAND_EDGE
from gfx import _alpha_in_out, _text_w, _paste, WHITE
from gfx4 import RouteMap
from gfx8 import _stamp_img



class StampCardBonus:
    """Carte de score Nullarbor Links.
    before : nombre de cases pleines au début (cases 0..before-1).
    events : liste ordonnée de
       ('stamp', case, (nom, 'Par 4', '370 m', lieu), t)   -> tampon qui s'écrase, la case se remplit
       ('erase', case, t)                                  -> une gomme frotte la case, elle se vide
    notes : [(t0, t1, texte)] pastille mandarine dans la carte, à la place de la ligne du trou (ex. 'OFFICIELLEMENT : 14/18')."""
    def __init__(self, t0, t1, before, events, total=18, y=300, notes=(), title='NULLARBOR LINKS',
                 sub='le golf le plus long du monde · 1 365 km'):
        self.t0, self.t1, self.before, self.ev, self.total, self.y = t0, t1, before, events, total, y
        self.notes, self.title, self.sub = notes, title, sub
        self.cols, self.cell = 9, 96
        self.pw = self.cols * self.cell + 2 * 44
        self.ph = 2 * self.cell + 300
        self.x = (W - self.pw) // 2
        self.mini = Image.new('RGBA', (80, 80), (0, 0, 0, 0))
        ImageDraw.Draw(self.mini).ellipse((4, 4, 75, 75), fill=ACCENT + (255,))
        ImageDraw.Draw(self.mini).ellipse((16, 16, 63, 63), outline=DARK + (255,), width=4)
        self.big = {}
        for e in events:
            if e[0] == 'stamp':
                n = e[2][0]
                self.big[e[1], e[3]] = _stamp_img(n.upper().replace(' ', '\n', 1) if len(n) > 11 else n.upper(), 420)
        self.eraser = self._eraser()

    @staticmethod
    def _eraser():
        g = Image.new('RGBA', (150, 230), (0, 0, 0, 0)); d = ImageDraw.Draw(g)
        d.rounded_rectangle((10, 10, 140, 220), 26, fill=(250, 248, 242, 255), outline=DARK + (255,), width=5)
        d.rounded_rectangle((10, 10, 140, 112), 26, fill=ACCENT + (255,), outline=DARK + (255,), width=5)
        d.rectangle((15, 95, 135, 112), fill=ACCENT + (255,))
        d.line((10, 112, 140, 112), fill=DARK + (255,), width=5)
        return g.rotate(-28, expand=True, resample=Image.BICUBIC)

    def _cell_state(self, i, t):
        """1 = plein, 0 = vide, valeur intermédiaire pendant l'effacement ; renvoie aussi k du tampon."""
        full = 1.0 if i < self.before else 0.0
        kst = None
        for e in self.ev:
            if e[0] == 'stamp' and e[1] == i and t >= e[3]:
                full = 1.0; kst = ease_out((t - e[3]) / 0.18)
            if e[0] == 'erase' and e[1] == i and t >= e[2]:
                full = 1 - min(1, (t - e[2]) / 0.4); kst = None
        return full, kst

    def draw(self, base, t):
        a = _alpha_in_out(t, self.t0, self.t1, 0.3, 0.3)
        if a <= 0: return
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        x0, y0 = self.x, self.y
        shake = 0
        for e in self.ev:
            if e[0] == 'stamp':
                dt = t - e[3]
                if 0 <= dt < 0.25: shake = 10 * (1 - dt / 0.25) * math.sin(dt * 90)
        x0 += shake
        d.rounded_rectangle((x0, y0, x0 + self.pw, y0 + self.ph), 34, fill=DARK + (215,))
        d.rounded_rectangle((x0, y0, x0 + self.pw, y0 + 14), 7, fill=ACCENT + (255,))
        d.text((x0 + 44, y0 + 30), self.title, font=font(FONT_B, 52), fill=ACCENT)
        d.text((x0 + 44, y0 + 94), self.sub, font=font(FONT_M, 32), fill=WHITE)
        states = [self._cell_state(i, t) for i in range(self.total)]
        n = sum(1 for s, _ in states if s >= 0.5)
        cnt = f'{n}/{self.total}'
        fc = font(FONT_B, 60); cw = _text_w(d, cnt, fc)
        d.text((x0 + self.pw - 44 - cw, y0 + 26), cnt, font=fc, fill=ACCENT if n == self.total else WHITE)
        gy = y0 + 160
        centers = []
        for i in range(self.total):
            cx = x0 + 44 + (i % self.cols) * self.cell + self.cell / 2
            cy = gy + (i // self.cols) * self.cell + self.cell / 2
            centers.append((cx, cy))
            d.ellipse((cx - 36, cy - 36, cx + 36, cy + 36), outline=(255, 255, 255, 110), width=3)
            full, kst = states[i]
            if full <= 0: continue
            sc = 1 + 0.9 * (1 - kst) if kst is not None else 1
            if kst is not None and kst <= 0: continue
            m = self.mini.resize((int(80 * sc), int(80 * sc)), Image.BICUBIC)
            if full < 1:      # effacement : la pastille pâlit et se troue
                al = m.getchannel('A').point(lambda v: int(v * full))
                m.putalpha(al)
            lay.alpha_composite(m, (int(cx - m.width / 2), int(cy - m.height / 2)))
        # miettes et gomme
        rnd = random.Random(7)
        for e in self.ev:
            if e[0] != 'erase': continue
            dt = t - e[2]
            if -0.15 <= dt < 0.55:
                cx, cy = centers[e[1]]
                k_in = ease_out((dt + 0.15) / 0.15)
                wob = 30 * math.sin(max(0, dt) * 34)
                ex, ey = cx + wob - 20, cy - 150 * (1 - k_in) - 80
                if dt > 0.42: ey -= 220 * ease_io((dt - 0.42) / 0.13)
                _paste(lay, self.eraser, ex - 30, ey - 40, min(1, k_in) * (1 - max(0, (dt - 0.45) / 0.1)))
                if 0 <= dt < 0.55:
                    for j in range(12):
                        ang = rnd.uniform(0, 2 * math.pi); sp = rnd.uniform(40, 120)
                        px = cx + math.cos(ang) * sp * dt * 1.6; py = cy + 46 + math.sin(ang) * 30 + 260 * dt * dt
                        r = rnd.uniform(3, 7)
                        d.ellipse((px - r, py - r, px + r, py + r), fill=(250, 248, 242, int(220 * (1 - dt / 0.55))))
        # trou du moment (dernier tampon) : nom, par, distance, lieu
        cur = None
        for e in self.ev:
            if e[0] == 'stamp' and t >= e[3] - 0.05: cur = e
            if e[0] == 'erase' and t >= e[2]: cur = None
        note_on = any(_alpha_in_out(t, n0, n1, 0.25, 0.25) > 0 for n0, n1, _ in self.notes)
        if cur and not note_on:
            h = cur[2]
            k = ease_out((t - cur[3] - 0.15) / 0.35)
            if k > 0:
                ly = gy + 2 * self.cell + 18
                fn, fs = font(FONT_B, 46), font(FONT_M, 36)
                info = f'{h[1]} · {h[2]} · {h[3]}'
                tl = Image.new('RGBA', (self.pw, 120), (0, 0, 0, 0)); td = ImageDraw.Draw(tl)
                td.text((44, 0), h[0], font=fn, fill=WHITE)
                td.text((44 + _text_w(td, h[0], fn) + 24, 10), info, font=fs, fill=ACCENT)
                _paste(lay, tl, x0, ly + 20 * (1 - k), k)
        # notes sous la carte
        for (n0, n1, txt) in self.notes:
            na = _alpha_in_out(t, n0, n1, 0.25, 0.25)
            if na <= 0: continue
            f = font(FONT_B, 46); tw = _text_w(d, txt, f)
            p = Image.new('RGBA', (tw + 70, 86), (0, 0, 0, 0))
            ImageDraw.Draw(p).rounded_rectangle((0, 0, tw + 69, 85), 43, fill=ACCENT + (255,))
            ImageDraw.Draw(p).text((35, 12), txt, font=f, fill=DARK)
            k = ease_out((t - n0) / 0.35)      # dans la carte, à la place de la ligne du trou
            _paste(lay, p, x0 + 44, gy + 2 * self.cell + 14 + 20 * (1 - k), na)
        # gros tampon qui s'écrase au centre
        for e in self.ev:
            if e[0] != 'stamp': continue
            dt = t - e[3] + 0.22
            if 0 <= dt < 1.25:
                if dt < 0.22:
                    sc = 2.2 - 1.2 * ease_io(dt / 0.22); al = dt / 0.22
                else:
                    sc = 1.0; al = 1 - max(0, (dt - 0.85) / 0.4)
                im = self.big[e[1], e[3]]
                im = im.resize((int(im.width * sc), int(im.height * sc)), Image.BICUBIC)
                _paste(lay, im, (W - im.width) / 2, y0 + self.ph + 140 - im.height / 2 + 150, al)
        _paste(base, lay, 0, 40 * (1 - ease_out((t - self.t0) / 0.4)), a)


class BlowholeDiagram:
    """Coupe d'une falaise calcaire : 1) la pluie creuse une cheminée, 2) la vague s'engouffre dessous,
    3) l'air et l'eau jaillissent par le haut. steps : [(t, 'texte')] x3. Panneau en haut de l'écran."""
    def __init__(self, t0, t1, steps, y=300, title='COMMENT ÇA SOUFFLE ?'):
        self.t0, self.t1, self.steps, self.y, self.title = t0, t1, steps, y, title
        self.bw, self.bh = 940, 700
        self.bx = (W - self.bw) // 2

    def draw(self, base, t):
        a = _alpha_in_out(t, self.t0, self.t1, 0.3, 0.3)
        if a <= 0: return
        bx, by, bw, bh = self.bx, self.y, self.bw, self.bh
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        d.rounded_rectangle((bx, by, bx + bw, by + bh), 36, fill=DARK + (225,))
        d.rounded_rectangle((bx, by, bx + bw, by + 14), 7, fill=ACCENT + (255,))
        d.text((bx + 40, by + 30), self.title, font=font(FONT_B, 50), fill=ACCENT)
        # scène (coupe) : falaise calcaire à droite, mer à gauche, grotte en bas, cheminée verticale
        sx0, sx1 = bx + 40, bx + bw - 40
        rt, rb = by + 250, by + 520          # haut et bas de la roche
        sea_y = by + 440                     # surface de la mer
        cl = sx0 + 300                       # bord de la falaise
        d.rectangle((sx0, sea_y, cl + 2, rb), fill=OCEAN + (255,))
        d.rectangle((cl, rt, sx1, rb), fill=SAND + (255,))
        for yy in range(rt + 50, rb, 50):
            d.line((cl, yy, sx1, yy), fill=(196, 182, 146, 255), width=3)
        chx = sx0 + 560
        cave = [(cl, by + 405), (chx - 20, by + 395), (chx + 60, by + 420), (chx + 40, by + 495), (cl, rb)]
        d.polygon(cave, fill=OCEAN + (255,))
        s1 = self.steps[0][0]; s2 = self.steps[1][0]; s3 = self.steps[2][0]
        # 1) pluie + cheminée qui se creuse de haut en bas
        k1 = ease_io((t - s1) / 1.4)
        if t >= s1 - 0.3:
            rnd = random.Random(3)
            for j in range(26):
                rx = cl + 40 + rnd.uniform(0, sx1 - cl - 80); ph = rnd.uniform(0, 1)
                ry = by + 120 + ((t * 1.6 + ph) % 1) * 110
                d.line((rx, ry, rx - 6, ry + 22), fill=(170, 210, 235, 200 if t < s2 + 0.5 else 70), width=3)
        if k1 > 0:
            yb = rt + (by + 410 - rt) * k1
            d.rounded_rectangle((chx - 24, rt - 2, chx + 24, yb), 18, fill=(40, 46, 52, 255))
        # 2) vague qui s'engouffre dans la grotte
        if t >= s2:
            phase = (t - s2) % 2.0
            wx = sx0 + 40 + (chx - sx0 - 100) * ease_io(min(1, phase / 1.1))
            wy = by + 455
            for r, al in ((60, 255), (40, 200)):
                d.arc((wx - r, wy - r * 0.6, wx + r, wy + r * 0.6), 180, 360, fill=(255, 255, 255, al), width=9)
            d.polygon([(wx + 62, wy - 12), (wx + 100, wy), (wx + 62, wy + 12)], fill=ACCENT + (255,))
        # 3) jet par le haut de la cheminée
        if t >= s3:
            phase = (t - s3) % 2.0
            h = 130 * math.sin(min(1, phase / 1.0) * math.pi) if phase < 1.0 else 0
            if h > 2:
                for j in range(14):
                    ang = -math.pi / 2 + (j - 6.5) * 0.07
                    L = h * (0.7 + 0.3 * ((j * 37) % 10) / 10)
                    ex, ey = chx + math.cos(ang) * L, rt + math.sin(ang) * L
                    d.line((chx, rt, ex, ey), fill=(255, 255, 255, 230), width=8)
                    d.ellipse((ex - 9, ey - 9, ex + 9, ey + 9), fill=(255, 255, 255, 230))
            for r in range(3):    # ondes du sifflement
                rr = 40 + ((t - s3) * 110 + r * 45) % 130
                al = int(220 * (1 - rr / 175))
                if al > 0:
                    d.arc((chx - rr, rt - rr, chx + rr, rt + rr), 200, 340, fill=ACCENT + (al,), width=6)
        # légendes numérotées
        fy = by + bh - 168
        f = font(FONT_M, 36); fb = font(FONT_B, 36)
        for i, (ts, txt) in enumerate(self.steps):
            k = ease_out((t - ts) / 0.35)
            if k <= 0: continue
            row = Image.new('RGBA', (bw - 60, 56), (0, 0, 0, 0)); rd = ImageDraw.Draw(row)
            rd.ellipse((0, 4, 46, 50), fill=ACCENT + (255,))
            rd.text((15 if i else 17, 7), str(i + 1), font=fb, fill=DARK)
            rd.text((64, 6), txt, font=f, fill=WHITE)
            _paste(lay, row, bx + 40 + 30 * (1 - k), fy + i * 54, k)
        _paste(base, lay, 0, 40 * (1 - ease_out((t - self.t0) / 0.4)), a)


# Carte du jour 10 : côte ouest de l'Eyre Peninsula (coordonnées approximatives, côte simplifiée).
J10_BOUNDS = (133.15, 136.15, -31.80, -34.85)
J10_COAST = [(133.15, -31.98), (133.45, -32.03), (133.66, -32.12), (133.82, -32.27), (133.94, -32.40),
             (134.02, -32.58), (134.08, -32.74), (134.14, -32.92), (134.22, -33.12), (134.42, -33.20),
             (134.62, -33.22), (134.84, -33.33), (134.87, -33.55), (134.93, -33.72), (135.07, -33.92),
             (135.22, -34.15), (135.33, -34.40), (135.40, -34.62), (135.45, -34.85)]
J10_PLACES = {'Ceduna': (133.68, -32.13, 18, -60), 'Smoky Bay': (133.93, -32.38, 22, -40),
              'Streaky Bay': (134.21, -32.80, 22, -40), 'Point Labatt': (134.23, -33.13, -150, 22),
              'Talia': (134.86, -33.33, 20, -50), 'Elliston': (134.89, -33.65, 22, -30),
              'Lake Hamilton': (135.10, -33.98, 22, -30), 'Coffin Bay': (135.46, -34.62, -40, 24)}
J10_ROUTE = ['Ceduna', 'Smoky Bay', 'Streaky Bay', 'Point Labatt', 'Talia', 'Elliston', 'Lake Hamilton',
             'Coffin Bay']


def MapJ10(t0, t1, p_from=0, p_to=2, show_upto=2, subtitle='Ceduna – Coffin Bay'):
    m = RouteMap(t0, t1, p_from, p_to, show_upto, J10_BOUNDS, J10_COAST, J10_PLACES, J10_ROUTE,
                 title='JOUR 10', subtitle=subtitle, sea='Océan Austral', sea_at=(133.55, -33.90))
    st = m.static; d = ImageDraw.Draw(st)
    bx, by, bw = m.bx, m.by, m.bw
    d.rounded_rectangle((bx - 20, by - 110, bx + bw + 20, by - 10), 36, fill=DARK + (245,))
    d.rectangle((bx - 20, by - 50, bx + bw + 20, by - 10), fill=DARK + (245,))
    d.text((bx + 10, by - 95), 'JOUR 10', font=font(FONT_B, 54), fill=ACCENT)
    tw = _text_w(d, 'JOUR 10', font(FONT_B, 54))
    d.text((bx + 40 + tw, by - 82), subtitle, font=font(FONT_M, 36), fill=WHITE)
    return m
