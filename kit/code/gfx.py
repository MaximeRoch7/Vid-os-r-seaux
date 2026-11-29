"""Motion design dessiné image par image (PIL, RGBA)."""
import math
from PIL import Image, ImageDraw, ImageFilter, ImageOps
from engine import W, H, FPS, font, FONT_B, FONT_M, FONT_R, ACCENT, DARK, ease_out, ease_io, load
from engine import WHITE, OCEAN, SAND, PAPER, SEA_LIGHT, LAND_EDGE



def _alpha_in_out(t, t0, t1, fin=0.35, fout=0.3):
    if t < t0 or t > t1: return 0.0
    a = min(1, (t - t0) / fin) if fin else 1
    b = min(1, (t1 - t) / fout) if fout else 1
    return max(0, min(a, b))


def _text_w(d, s, f):
    b = d.textbbox((0, 0), s, font=f); return b[2] - b[0]


def _paste(base, layer, x, y, alpha):
    if alpha <= 0: return
    if alpha < 1:
        a = layer.getchannel('A').point(lambda v: int(v * alpha))
        layer = layer.copy(); layer.putalpha(a)
    base.alpha_composite(layer, (int(x), int(y)))


def _shadowed_text(size, text, fnt, fill=WHITE, stroke=0):
    tmp = Image.new('RGBA', size, (0, 0, 0, 0))
    d = ImageDraw.Draw(tmp)
    d.text((6, 6), text, font=fnt, fill=(0, 0, 0, 170))
    sh = tmp.filter(ImageFilter.GaussianBlur(6))
    d = ImageDraw.Draw(sh)
    d.text((0, 0), text, font=fnt, fill=fill)
    return sh


class Banner:
    """Bandeau de lieu : barre mandarine + nom + sous-titre, entre depuis la gauche."""
    def __init__(self, t0, t1, title, sub='', y=300):
        self.t0, self.t1, self.y = t0, t1, y
        f1, f2 = font(FONT_B, 76), font(FONT_M, 38)
        d = ImageDraw.Draw(Image.new('RGBA', (1, 1)))
        w = max(_text_w(d, title, f1), _text_w(d, sub, f2) if sub else 0) + 90
        h = 150 if sub else 112
        im = Image.new('RGBA', (w + 20, h + 20), (0, 0, 0, 0))
        dr = ImageDraw.Draw(im)
        dr.rounded_rectangle((0, 0, w, h), 22, fill=DARK + (205,))
        dr.rounded_rectangle((0, 0, 14, h), 7, fill=ACCENT + (255,))
        dr.text((40, 8), title, font=f1, fill=WHITE)
        if sub: dr.text((42, 96), sub, font=f2, fill=ACCENT)
        self.im = im

    def draw(self, base, t):
        a = _alpha_in_out(t, self.t0, self.t1, 0.3, 0.3)
        if a <= 0: return
        k = ease_out((t - self.t0) / 0.45)
        kout = ease_io((t - (self.t1 - 0.35)) / 0.35) if t > self.t1 - 0.35 else 0
        x = -self.im.width + (70 + self.im.width) * k - 300 * kout
        _paste(base, self.im, x, self.y, a)


class Fact:
    """Grosse info centrale : chiffre ou mot + légende. Pop + léger rebond."""
    def __init__(self, t0, t1, big, small='', y=1180, big_size=150, count=None, fmt='{:d}'):
        self.t0, self.t1, self.y, self.big, self.small = t0, t1, y, big, small
        self.fb, self.fs, self.count, self.fmt = font(FONT_B, big_size), font(FONT_M, 46), count, fmt

    def draw(self, base, t):
        a = _alpha_in_out(t, self.t0, self.t1, 0.25, 0.3)
        if a <= 0: return
        big = self.big
        if self.count is not None:
            k = ease_out((t - self.t0) / 1.1)
            big = self.fmt.format(int(round(self.count * k)) if '{:d}' in self.fmt else self.count * k) + self.big
        d = ImageDraw.Draw(Image.new('RGBA', (1, 1)))
        bw = _text_w(d, big, self.fb); sw = _text_w(d, self.small, self.fs) if self.small else 0
        lw = max(bw, sw) + 60
        im = Image.new('RGBA', (lw + 40, 330), (0, 0, 0, 0))
        tb = _shadowed_text((lw + 40, 230), big, self.fb, ACCENT)
        im.alpha_composite(tb, ((lw + 40 - bw) // 2 - 4, 0))
        if self.small:
            pad = 26
            pill = Image.new('RGBA', (sw + 2 * pad, 72), (0, 0, 0, 0))
            ImageDraw.Draw(pill).rounded_rectangle((0, 0, sw + 2 * pad - 1, 71), 36, fill=DARK + (215,))
            ImageDraw.Draw(pill).text((pad, 8), self.small, font=self.fs, fill=WHITE)
            im.alpha_composite(pill, ((lw + 40 - pill.width) // 2, 220))
        k = (t - self.t0) / 0.35
        s = 0.6 + 0.4 * ease_out(k) + 0.06 * math.sin(min(1, k) * math.pi) if k < 1 else 1
        if s != 1:
            im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BICUBIC)
        _paste(base, im, (W - im.width) / 2, self.y - im.height / 2 + 100 * (1 - s), a)


class Caption:
    """Phrase courte à l'écran (pas des sous-titres) : pastille sombre."""
    def __init__(self, t0, t1, text, y=1380, size=50, color=WHITE, maxw=900):
        self.t0, self.t1, self.y = t0, t1, y
        f = font(FONT_B, size)
        d = ImageDraw.Draw(Image.new('RGBA', (1, 1)))
        words, lines, cur = text.split(' '), [], ''
        for w_ in words:
            tst = (cur + ' ' + w_).strip()
            if _text_w(d, tst, f) > maxw and cur:
                lines.append(cur); cur = w_
            else:
                cur = tst
        lines.append(cur)
        lh = int(size * 1.35)
        mw = max(_text_w(d, l, f) for l in lines) + 70
        im = Image.new('RGBA', (mw, lh * len(lines) + 40), (0, 0, 0, 0))
        dr = ImageDraw.Draw(im)
        dr.rounded_rectangle((0, 0, mw - 1, im.height - 1), 30, fill=DARK + (210,))
        for i, l in enumerate(lines):
            dr.text(((mw - _text_w(d, l, f)) // 2, 16 + i * lh), l, font=f, fill=color)
        self.im = im

    def draw(self, base, t):
        a = _alpha_in_out(t, self.t0, self.t1, 0.25, 0.25)
        if a <= 0: return
        k = ease_out((t - self.t0) / 0.35)
        _paste(base, self.im, (W - self.im.width) / 2, self.y + 40 * (1 - k), a)


class Archive:
    """Photo dans un cadre type tirage, glisse depuis la droite, étiquette."""
    def __init__(self, t0, t1, src, crop, label, y=330, width=820, tilt=4):
        self.t0, self.t1, self.y = t0, t1, y
        im = load(src, crop)
        im = ImageOps.grayscale(im).convert('RGB')
        im = im.resize((width, int(width * im.height / im.width)), Image.LANCZOS)
        card = Image.new('RGBA', (width + 40, im.height + 120), (246, 241, 230, 255))
        card.paste(im, (20, 20))
        ImageDraw.Draw(card).text((24, im.height + 38), label, font=font(FONT_M, 40), fill=(40, 40, 40))
        sh = Image.new('RGBA', (card.width + 60, card.height + 60), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rectangle((30, 40, 30 + card.width, 40 + card.height), fill=(0, 0, 0, 160))
        sh = sh.filter(ImageFilter.GaussianBlur(14))
        sh.alpha_composite(card, (30, 30))
        self.im = sh.rotate(tilt, expand=True, resample=Image.BICUBIC)

    def draw(self, base, t):
        a = _alpha_in_out(t, self.t0, self.t1, 0.2, 0.3)
        if a <= 0: return
        k = ease_out((t - self.t0) / 0.55)
        x = W + 40 - (W + 40 - (W - self.im.width) / 2) * k
        _paste(base, self.im, x, self.y, a)


class Title:
    """Carton d'ouverture : petit label + titre, révélé ligne par ligne."""
    def __init__(self, t0, t1, label, title, y=250):
        self.t0, self.t1, self.y, self.label, self.title = t0, t1, y, label, title

    def draw(self, base, t):
        a = _alpha_in_out(t, self.t0, self.t1, 0.2, 0.35)
        if a <= 0: return
        fl, ft = font(FONT_B, 40), font(FONT_B, 96)
        d = ImageDraw.Draw(Image.new('RGBA', (1, 1)))
        lw = _text_w(d, self.label, fl) + 50
        lab = Image.new('RGBA', (lw, 70), (0, 0, 0, 0))
        ImageDraw.Draw(lab).rounded_rectangle((0, 0, lw - 1, 69), 35, fill=ACCENT + (255,))
        ImageDraw.Draw(lab).text((25, 10), self.label, font=fl, fill=DARK)
        k1 = ease_out((t - self.t0) / 0.4)
        _paste(base, lab, (W - lw) / 2, self.y + 30 * (1 - k1), a * k1)
        y = self.y + 100
        for i, line in enumerate(self.title.split('\n')):
            k = ease_out((t - self.t0 - 0.15 - 0.12 * i) / 0.45)
            if k <= 0: continue
            tw = _text_w(d, line, ft)
            im = _shadowed_text((tw + 30, 150), line, ft)
            _paste(base, im, (W - tw) / 2, y + 50 * (1 - k), a * k)
            y += 118


class MapAnim:
    """Carte schématique du jour : côte, villes, tracé qui se dessine."""
    LON0, LON1, LAT0, LAT1 = 114.80, 116.30, -33.80, -34.80
    COAST = [(115.00, -33.52), (115.02, -33.62), (115.05, -33.80), (115.00, -33.95), (115.00, -34.10),
             (115.03, -34.22), (115.05, -34.30), (115.14, -34.37), (115.17, -34.32), (115.28, -34.33),
             (115.55, -34.42), (115.80, -34.60), (116.00, -34.83), (116.30, -34.95)]
    PLACES = {'Margaret River': (115.075, -33.955), 'Bride Cave': (115.035, -34.05),
              'Boranup': (115.05, -34.15), 'Hamelin Bay': (115.03, -34.22), 'Jewel Cave': (115.10, -34.27),
              'Nannup': (115.765, -33.98), 'Beedelup Falls': (115.86, -34.41), 'Pemberton': (116.03, -34.44)}
    ROUTE = ['Margaret River', 'Bride Cave', 'Boranup', 'Hamelin Bay', 'Jewel Cave', 'Nannup',
             'Beedelup Falls', 'Pemberton']

    def __init__(self, t0, t1, p_from, p_to, show_upto, title='JOUR 3'):
        self.t0, self.t1, self.pf, self.pt, self.upto, self.title = t0, t1, p_from, p_to, show_upto, title
        self.bx, self.by, self.bw, self.bh = 70, 330, 940, 860
        self.static = self._static()
        pts = [self.xy(*self.PLACES[n]) for n in self.ROUTE]
        self.pts = pts
        self.seglen = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]

    def xy(self, lon, lat):
        x = self.bx + (lon - self.LON0) / (self.LON1 - self.LON0) * self.bw
        y = self.by + (lat - self.LAT0) / (self.LAT1 - self.LAT0) * self.bh
        return (x, y)

    def _static(self):
        im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((self.bx - 20, self.by - 110, self.bx + self.bw + 20, self.by + self.bh + 20), 36,
                            fill=OCEAN + (240,))
        land = [self.xy(*p) for p in self.COAST] + [self.xy(116.4, -34.95), self.xy(116.4, -33.4),
                                                      self.xy(115.0, -33.4)]
        mask = Image.new('L', (W, H), 0)
        ImageDraw.Draw(mask).polygon(land, fill=255)
        box = Image.new('L', (W, H), 0)
        ImageDraw.Draw(box).rounded_rectangle((self.bx - 20, self.by - 110, self.bx + self.bw + 20,
                                               self.by + self.bh + 20), 36, fill=255)
        from PIL import ImageChops
        mask = ImageChops.multiply(mask, box)
        landc = Image.new('RGBA', (W, H), SAND + (255,))
        im.paste(landc, (0, 0), mask)
        cl = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(cl).line([self.xy(*p) for p in self.COAST], fill=(255, 255, 255, 200), width=4)
        im.paste(cl, (0, 0), ImageChops.multiply(cl.getchannel('A'), box))
        d = ImageDraw.Draw(im)
        d.text((self.bx + 10, self.by - 95), self.title, font=font(FONT_B, 54), fill=ACCENT)
        d.text((self.bx + 300, self.by - 82), 'Margaret River – Pemberton', font=font(FONT_M, 36), fill=WHITE)
        d.text(self.xy(114.86, -34.62), 'Océan Indien', font=font(FONT_M, 30), fill=SEA_LIGHT)
        return im

    def draw(self, base, t):
        a = _alpha_in_out(t, self.t0, self.t1, 0.3, 0.35)
        if a <= 0: return
        k = ease_io((t - self.t0 - 0.3) / max(0.5, (self.t1 - self.t0 - 0.9)))
        prog = self.pf + (self.pt - self.pf) * k  # en nb de segments
        lay = self.static.copy()
        d = ImageDraw.Draw(lay)
        # tracé complet en pointillés pâles
        for i in range(len(self.pts) - 1):
            d.line([self.pts[i], self.pts[i + 1]], fill=LAND_EDGE + (255,), width=5)
        # tracé parcouru
        done = []
        for i in range(len(self.pts) - 1):
            if prog <= i: break
            f = min(1, prog - i)
            p0, p1 = self.pts[i], self.pts[i + 1]
            done.append((p0, (p0[0] + (p1[0] - p0[0]) * f, p0[1] + (p1[1] - p0[1]) * f)))
        for p0, p1 in done:
            d.line([p0, p1], fill=ACCENT + (255,), width=10)
        fl = font(FONT_B, 32)
        for j, n in enumerate(self.ROUTE[:self.upto + 1]):
            x, y = self.pts[j]
            reached = prog >= j - 0.02
            r = 13 if reached else 9
            d.ellipse((x - r, y - r, x + r, y + r), fill=(ACCENT if reached else (255, 255, 255)) + (255,),
                      outline=DARK + (255,), width=4)
            tw = _text_w(d, n, fl)
            tx = x + 22 if x < 700 or n == 'Nannup' else x - tw - 22
            if n == 'Pemberton': tx = x - tw / 2; ty = y + 18
            elif n == 'Beedelup Falls': tx = x - tw - 20; ty = y - 20
            else: ty = y - 22
            d.text((tx + 2, ty + 2), n, font=fl, fill=(0, 0, 0, 160))
            d.text((tx, ty), n, font=fl, fill=WHITE if reached else (235, 235, 235))
        if done:
            x, y = done[-1][1]
            d.ellipse((x - 20, y - 20, x + 20, y + 20), fill=WHITE + (255,), outline=ACCENT + (255,), width=6)
        _paste(base, lay, 0, 40 * (1 - ease_out((t - self.t0) / 0.4)), a)


class EndCard:
    """Teasing de fin : 'PARTIE 2' qui se révèle + flèche."""
    def __init__(self, t0, t1, big, small, y=820):
        self.t0, self.t1, self.big, self.small, self.y = t0, t1, big, small, y

    def draw(self, base, t):
        a = _alpha_in_out(t, self.t0, self.t1, 0.3, 0.01)
        if a <= 0: return
        fb, fs = font(FONT_B, 130), font(FONT_M, 46)
        d = ImageDraw.Draw(Image.new('RGBA', (1, 1)))
        k = ease_out((t - self.t0) / 0.6)
        dim = Image.new('RGBA', (W, H), (0, 0, 0, int(110 * ease_out((t - self.t0) / 0.5))))
        base.alpha_composite(dim)
        bw = _text_w(d, self.big, fb)
        im = _shadowed_text((bw + 30, 200), self.big, fb, WHITE)
        _paste(base, im, (W - bw) / 2, self.y + 60 * (1 - k), a * k)
        bar_w = int(bw * ease_out((t - self.t0 - 0.3) / 0.6))
        if bar_w > 0:
            bar = Image.new('RGBA', (bar_w, 14), ACCENT + (255,))
            _paste(base, bar, (W - bw) / 2, self.y + 185, a)
        k2 = ease_out((t - self.t0 - 0.5) / 0.5)
        sw = _text_w(d, self.small, fs)
        im2 = Image.new('RGBA', (sw + 60, 80), (0, 0, 0, 0))
        ImageDraw.Draw(im2).rounded_rectangle((0, 0, sw + 59, 79), 40, fill=DARK + (225,))
        ImageDraw.Draw(im2).text((30, 10), self.small, font=fs, fill=ACCENT)
        _paste(base, im2, (W - sw - 60) / 2, self.y + 225 + 30 * (1 - k2), a * k2)


class Vignette:
    """Assombrit légèrement les bords pour la lisibilité des textes."""
    def __init__(self):
        g = Image.new('L', (1, H))
        for y in range(H):
            v = 0
            if y < 520: v = int(120 * (1 - y / 520) ** 1.6)
            if y > 1300: v = int(110 * ((y - 1300) / 620) ** 1.6)
            g.putpixel((0, y), v)
        g = g.resize((W, H))
        self.im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); self.im.putalpha(g)

    def draw(self, base, t):
        base.alpha_composite(self.im)


def make_overlay(elements):
    def fn(t):
        base = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        for e in elements:
            e.draw(base, t)
        return base
    return fn


class Subs:
    """Sous-titres mot à mot : groupes de 1 à 3 mots, mot actif en mandarine."""
    def __init__(self, words, yfn, size=66):
        self.f = font(FONT_B, size); self.yfn = yfn
        groups, cur = [], []
        for i, w in enumerate(words):
            cur.append(w)
            nxt = words[i + 1] if i + 1 < len(words) else None
            gap = (nxt['t0'] - w['t1']) if nxt else 9
            if len(cur) >= 3 or w['w'][-1] in '.,?!:' or gap > 0.35 or len(' '.join(x['w'] for x in cur)) > 16:
                groups.append(cur); cur = []
        if cur: groups.append(cur)
        self.groups = []
        for j, g in enumerate(groups):
            t0 = g[0]['t0']
            nt = groups[j + 1][0]['t0'] if j + 1 < len(groups) else g[-1]['t1'] + 0.4
            t1 = min(nt, g[-1]['t1'] + 0.6)
            self.groups.append((t0, max(t1, t0 + 0.25), g))

    def draw(self, base, t):
        for t0, t1, g in self.groups:
            if not (t0 <= t < t1): continue
            d = ImageDraw.Draw(Image.new('RGBA', (1, 1)))
            sp = _text_w(d, ' ', self.f)
            ws = [_text_w(d, w['w'], self.f) for w in g]
            tw = sum(ws) + sp * (len(g) - 1)
            im = Image.new('RGBA', (tw + 40, 120), (0, 0, 0, 0))
            dr = ImageDraw.Draw(im)
            x = 20
            for w, ww in zip(g, ws):
                act = w['t0'] <= t
                dr.text((x, 10), w['w'], font=self.f, fill=ACCENT if (act and t < w['t1'] + 0.05) else WHITE,
                        stroke_width=7, stroke_fill=DARK)
                x += ww + sp
            k = ease_out((t - t0) / 0.12)
            s = 0.9 + 0.1 * k
            if s < 1: im = im.resize((int(im.width * s), int(im.height * s)), Image.BICUBIC)
            _paste(base, im, (W - im.width) / 2, self.yfn(t) - im.height / 2, 1)
            return
