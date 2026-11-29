"""Nouveaux éléments du kit (jour 4) : carte générique d'itinéraire, jauge de hauteur,
compteur kilométrique du road trip, et rendu d'aperçu sans voix off."""
import math, os, subprocess
from PIL import Image, ImageDraw, ImageChops
from engine import W, H, FPS, font, FONT_B, FONT_M, ACCENT, DARK, ease_out, ease_io, run
from engine import WHITE, OCEAN, SAND, PAPER, SEA_LIGHT, LAND_EDGE
from gfx import _alpha_in_out, _text_w, _paste, _shadowed_text, WHITE
import osm


class RouteMap:
    """Carte d'une journée : vraie côte (OSM), tracé sur les vraies routes (OSRM) qui se dessine, lieux.
    places: {nom: (lon, lat, dx, dy)} — dx/dy = décalage de l'étiquette en px. coast : côte dessinée à la
    main, utilisée seulement si les données réelles manquent (real=False ou hors ligne sans cache).
    Données © OpenStreetMap : mettre osm.ATTRIBUTION dans la description de la publication."""
    def __init__(self, t0, t1, p_from, p_to, show_upto, bounds, coast, places, route,
                 title='JOUR 4', subtitle='', sea='Océan Austral', sea_at=None, real=True, roads=True):
        self.t0, self.t1, self.pf, self.pt, self.upto = t0, t1, p_from, p_to, show_upto
        self.LON0, self.LON1, self.LAT0, self.LAT1 = bounds
        self.coast, self.places, self.route = coast, places, route
        self.title, self.subtitle, self.sea, self.sea_at = title, subtitle, sea, sea_at
        self.real, self.roads = real, roads
        self.bx, self.by, self.bw, self.bh = 70, 330, 940, 860
        self.static = self._static()
        ll = [self.places[n][:2] for n in route]
        self.paths = []
        for i in range(len(ll) - 1):
            r = None
            if real and roads:
                try: r = osm.route(ll[i], ll[i + 1])
                except Exception as e: print('RouteMap : pas de tracé routier', route[i], '->', route[i + 1], e)
            self.paths.append([self.xy(*p) for p in (r or [ll[i], ll[i + 1]])])
        # chaque arrêt est posé là où la route passe vraiment (point accroché à la route par OSRM)
        self.pts = [p[0] for p in self.paths] + [self.paths[-1][-1]] if self.paths else [self.xy(*ll[0])]
        self.cum = [[0.0] + [sum(math.dist(p[j], p[j + 1]) for j in range(k)) for k in range(1, len(p))]
                    for p in self.paths]

    def xy(self, lon, lat):
        return (self.bx + (lon - self.LON0) / (self.LON1 - self.LON0) * self.bw,
                self.by + (lat - self.LAT0) / (self.LAT1 - self.LAT0) * self.bh)

    def _land_mask(self, box_r):
        mask = Image.new('L', (W, H), 0); d = ImageDraw.Draw(mask)
        polys = []
        if self.real:
            try: polys = osm.land((self.LON0, self.LON1, self.LAT0, self.LAT1))
            except Exception as e: print('RouteMap : pas de côte réelle', e)
        rings = []
        for g in polys:
            for pg in getattr(g, 'geoms', [g]):
                if pg.geom_type != 'Polygon': continue
                d.polygon([self.xy(*c) for c in pg.exterior.coords], fill=255)
                for hole in pg.interiors: d.polygon([self.xy(*c) for c in hole.coords], fill=0)
                rings += [pg.exterior] + list(pg.interiors)
        if not polys and self.coast:   # repli : côte dessinée à la main
            c = self.coast
            d.polygon([self.xy(*p) for p in c] + [self.xy(c[-1][0] + 1, c[-1][1]), self.xy(c[-1][0] + 1, self.LAT0 + 1),
                                                    self.xy(c[0][0] - 1, self.LAT0 + 1), self.xy(c[0][0] - 1, c[0][1])], fill=255)
            rings = [c]
        return mask, rings

    def _true_aspect(self):
        """Élargit le cadre (jamais ne le coupe) pour que 1 km fasse autant de px en largeur qu'en hauteur."""
        k = math.cos(math.radians((self.LAT0 + self.LAT1) / 2))
        w, h = abs(self.LON1 - self.LON0) * k, abs(self.LAT1 - self.LAT0)
        want = self.bw / self.bh
        if w / h < want:
            d = (h * want / k - abs(self.LON1 - self.LON0)) / 2 * (1 if self.LON1 > self.LON0 else -1)
            self.LON0, self.LON1 = self.LON0 - d, self.LON1 + d
        else:
            d = (w / want - h) / 2 * (1 if self.LAT1 > self.LAT0 else -1)
            self.LAT0, self.LAT1 = self.LAT0 - d, self.LAT1 + d

    def _static(self):
        if self.real: self._true_aspect()
        im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        box_r = (self.bx - 20, self.by - 110, self.bx + self.bw + 20, self.by + self.bh + 20)
        ImageDraw.Draw(im).rounded_rectangle(box_r, 36, fill=OCEAN + (240,))
        mask, rings = self._land_mask(box_r)
        box = Image.new('L', (W, H), 0); ImageDraw.Draw(box).rounded_rectangle(box_r, 36, fill=255)
        mask = ImageChops.multiply(mask, box)
        im.paste(Image.new('RGBA', (W, H), SAND + (255,)), (0, 0), mask)
        span_km = 111 * max(abs(self.LAT1 - self.LAT0),
                            abs(self.LON1 - self.LON0) * math.cos(math.radians((self.LAT0 + self.LAT1) / 2)))
        # shortcut: fleuves Natural Earth trop simplifiés sous 120 km de cadre (décalage visible) ; tracé exact = Overpass, bloqué ici
        if self.real and span_km >= 120:
            try: rivers, lakes = osm.water((self.LON0, self.LON1, self.LAT0, self.LAT1))
            except Exception as e: rivers, lakes = [], []; print('RouteMap : pas de fleuves ni de lacs', e)
            wl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dw = ImageDraw.Draw(wl)
            for g in lakes:
                for pg in getattr(g, 'geoms', [g]):
                    if pg.geom_type == 'Polygon': dw.polygon([self.xy(*c) for c in pg.exterior.coords], fill=OCEAN + (255,))
            for g in rivers:
                for ln in getattr(g, 'geoms', [g]):
                    if ln.geom_type == 'LineString':
                        dw.line([self.xy(*c) for c in ln.coords], fill=OCEAN + (255,), width=5, joint='curve')
            im.paste(wl, (0, 0), ImageChops.multiply(wl.getchannel('A'), box))
        cl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dc = ImageDraw.Draw(cl)
        for r in rings:
            pts = [self.xy(*c[:2]) for c in getattr(r, 'coords', r)]
            if len(pts) > 1: dc.line(pts, fill=(255, 255, 255, 200), width=3, joint='curve')
        im.paste(cl, (0, 0), ImageChops.multiply(cl.getchannel('A'), box))
        d = ImageDraw.Draw(im)
        if self.real:   # bandeau encre : titre lisible quelle que soit la côte dessous
            d.rounded_rectangle((box_r[0], box_r[1], box_r[2], self.by - 24), 36, fill=DARK + (245,))
            d.rectangle((box_r[0], self.by - 60, box_r[2], self.by - 24), fill=DARK + (245,))
        d.text((self.bx + 10, self.by - 95), self.title, font=font(FONT_B, 54), fill=ACCENT)
        tw = _text_w(d, self.title, font(FONT_B, 54))
        d.text((self.bx + 40 + tw, self.by - 82), self.subtitle, font=font(FONT_M, 36), fill=WHITE)
        if self.sea_at:
            d.text(self.xy(*self.sea_at), self.sea, font=font(FONT_M, 30), fill=SEA_LIGHT)
        return im

    def _partial(self, i, f):
        """Les f premiers (0..1) du tracé i, en longueur réelle."""
        p, c = self.paths[i], self.cum[i]
        L = c[-1] * f
        out = [p[0]]
        for j in range(1, len(p)):
            if c[j] >= L:
                seg = c[j] - c[j - 1]
                k = (L - c[j - 1]) / seg if seg else 1
                out.append((p[j - 1][0] + (p[j][0] - p[j - 1][0]) * k, p[j - 1][1] + (p[j][1] - p[j - 1][1]) * k))
                return out
            out.append(p[j])
        return out

    def draw(self, base, t):
        a = _alpha_in_out(t, self.t0, self.t1, 0.3, 0.35)
        if a <= 0: return
        k = ease_io((t - self.t0 - 0.3) / max(0.5, (self.t1 - self.t0 - 0.9)))
        prog = self.pf + (self.pt - self.pf) * k
        lay = self.static.copy(); d = ImageDraw.Draw(lay)
        for p in self.paths:
            d.line(p, fill=LAND_EDGE + (255,), width=5, joint='curve')
        head = None
        for i in range(len(self.paths)):
            if prog <= i: break
            part = self._partial(i, min(1, prog - i))
            if len(part) > 1: d.line(part, fill=ACCENT + (255,), width=10, joint='curve')
            head = part[-1]
        fl = font(FONT_B, 32)
        for j, n in enumerate(self.route[:self.upto + 1]):
            x, y = self.pts[j]; reached = prog >= j - 0.02; r = 13 if reached else 9
            d.ellipse((x - r, y - r, x + r, y + r), fill=(ACCENT if reached else WHITE) + (255,),
                      outline=DARK + (255,), width=4)
            dx, dy = self.places[n][2:4]
            tx, ty = x + dx, y + dy
            if dx < 0: tx = x + dx - _text_w(d, n, fl)
            if tx + _text_w(d, n, fl) > self.bx + self.bw + 10: tx = x - abs(dx) - _text_w(d, n, fl)  # bord droit
            tx = max(tx, self.bx - 10)
            d.text((tx + 2, ty + 2), n, font=fl, fill=(0, 0, 0, 160))
            d.text((tx, ty), n, font=fl, fill=WHITE if reached else (235, 235, 235))
        if head:
            x, y = head
            d.ellipse((x - 20, y - 20, x + 20, y + 20), fill=WHITE + (255,), outline=ACCENT + (255,), width=6)
        _paste(base, lay, 0, 40 * (1 - ease_out((t - self.t0) / 0.4)), a)


def RealMap(t0, t1, stops, title, subtitle='', p_from=0, p_to=None, show_upto=None, labels=None,
            offsets=None, sea=None, sea_at=None, pad=0.15, tall=False):
    """Carte d'itinéraire à partir des seuls noms de lieux (géocodés par Nominatim, puis tracé routier OSRM).
    stops : ['Adelaide Arcade, Adelaide', 'Murray Bridge, South Australia'] — nom précis + région.
    labels : noms affichés (défaut : avant la première virgule). offsets : {nom affiché: (dx, dy)}.
    Le cadre englobe tout le trajet réel avec une marge pad. Regarder le rendu : étiquettes à reposer
    avec offsets si elles se chevauchent. Données © OpenStreetMap (osm.ATTRIBUTION en description)."""
    ll = []
    for q in stops:
        c = osm.geocode(q)
        if not c: raise ValueError(f'lieu introuvable : {q!r} (préciser la ville, la région, le pays)')
        ll.append(c)
    names = labels or [q.split(',')[0].strip() for q in stops]
    offsets = offsets or {}
    pts = list(ll)
    for a, b in zip(ll, ll[1:]):
        pts += osm.route(a, b) or []
    lo0, lo1 = min(p[0] for p in pts), max(p[0] for p in pts)
    la0, la1 = min(p[1] for p in pts), max(p[1] for p in pts)
    m = pad * max(lo1 - lo0, la1 - la0, 0.02)
    bounds = (lo0 - m, lo1 + m, la1 + m, la0 - m)      # nord en haut
    places = {n: (c[0], c[1]) + tuple(offsets.get(n, (22, -20))) for n, c in zip(names, ll)}
    n = len(names) - 1
    cls = RouteMap
    if tall:
        from gfx15 import TallRouteMap as cls
    return cls(t0, t1, p_from, n if p_to is None else p_to, n if show_upto is None else show_upto, bounds, [],
               places, names, title=title, subtitle=subtitle, sea=sea or '', sea_at=sea_at)

# Données de la carte du jour 4 (Pemberton → Albany), coordonnées approximatives.
J4_BOUNDS = (115.90, 118.05, -34.20, -35.62)
J4_COAST = [(115.90, -34.76), (116.10, -34.86), (116.30, -34.93), (116.50, -34.99), (116.65, -35.03),
            (116.75, -35.05), (116.90, -35.05), (117.05, -35.05), (117.20, -35.03), (117.30, -35.03),
            (117.40, -35.05), (117.55, -35.08), (117.70, -35.12), (117.85, -35.13), (117.90, -35.08),
            (117.95, -35.02), (118.05, -34.98)]
J4_PLACES = {'Pemberton': (116.03, -34.44, 22, -22), 'Fernhook Falls': (116.60, -34.76, 22, -22),
             'Walpole': (116.73, -34.98, -22, 10), 'Valley of the Giants': (116.88, -34.99, -10, -58),
             'Peaceful Bay': (116.93, -35.04, -22, 18), 'Greens Pool': (117.23, -35.02, -10, 22),
             'Denmark': (117.35, -34.96, 0, -50), 'Albany': (117.88, -35.02, -40, -55)}
J4_ROUTE = ['Pemberton', 'Fernhook Falls', 'Walpole', 'Valley of the Giants', 'Peaceful Bay', 'Greens Pool',
            'Denmark', 'Albany']


def MapJ4(t0, t1, p_from, p_to, show_upto):
    return RouteMap(t0, t1, p_from, p_to, show_upto, J4_BOUNDS, J4_COAST, J4_PLACES, J4_ROUTE,
                    title='JOUR 4', subtitle='Pemberton – Albany', sea_at=(116.15, -35.35))


class HeightGauge:
    """Jauge de hauteur verticale (gauche de l'écran) : un repère mandarine monte jusqu'à la valeur,
    avec compteur. refs : [(mètres, 'étiquette')] repères fixes en pointillés."""
    def __init__(self, t0, t1, value, label, vmax=80, refs=(), x=70, ytop=470, ybot=1430):
        self.t0, self.t1, self.v, self.label, self.vmax, self.refs = t0, t1, value, label, vmax, refs
        self.x, self.ytop, self.ybot = x, ytop, ybot

    def yv(self, v):
        return self.ybot - (self.ybot - self.ytop) * v / self.vmax

    def draw(self, base, t):
        a = _alpha_in_out(t, self.t0, self.t1, 0.3, 0.3)
        if a <= 0: return
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        x = self.x
        d.rounded_rectangle((x - 18, self.ytop - 40, x + 118, self.ybot + 40), 26, fill=DARK + (170,))
        d.line((x + 20, self.ytop, x + 20, self.ybot), fill=WHITE + (230,), width=6)
        fs = font(FONT_M, 28)
        for m in range(0, self.vmax + 1, 10):
            y = self.yv(m)
            d.line((x + 20, y, x + 46, y), fill=WHITE + (230,), width=4)
            d.text((x + 52, y - 18), f'{m}', font=fs, fill=WHITE + (220,))
        for m, lab in self.refs:
            y = self.yv(m)
            for xx in range(x + 20, x + 520, 22):
                d.line((xx, y, xx + 11, y), fill=(255, 255, 255, 170), width=3)
            d.text((x + 140, y - 46), lab, font=font(FONT_M, 34), fill=WHITE)
        k = ease_out((t - self.t0 - 0.2) / 1.4)
        v = self.v * k; y = self.yv(v)
        d.rectangle((x + 14, y, x + 26, self.ybot), fill=ACCENT + (255,))
        d.ellipse((x + 4, y - 16, x + 36, y + 16), fill=ACCENT + (255,), outline=DARK + (255,), width=4)
        big = f'{int(round(v))} m'
        fb = font(FONT_B, 72)
        tw = _text_w(d, big, fb)
        d.rounded_rectangle((x + 130, y - 52, x + 170 + tw, y + 48), 30, fill=ACCENT + (255,))
        d.text((x + 150, y - 50), big, font=fb, fill=DARK)
        if self.label and k > 0.6:
            fl = font(FONT_M, 38)
            lw = _text_w(d, self.label, fl)
            d.rounded_rectangle((x + 130, y + 58, x + 170 + lw, y + 118), 28, fill=DARK + (215,))
            d.text((x + 150, y + 64), self.label, font=fl, fill=WHITE)
        _paste(base, lay, -60 * (1 - ease_out((t - self.t0) / 0.4)), 0, a)


class Odometer:
    """Compteur kilométrique du road trip : chiffres qui défilent comme un compteur mécanique."""
    def __init__(self, t0, t1, km, title='COMPTEUR DU ROAD TRIP', sub='', y=1080, digits=4, dur=2.0, start=0):
        self.t0, self.t1, self.km, self.title, self.sub, self.y = t0, t1, km, title, sub, y
        self.n, self.dur, self.start = digits, dur, start

    def draw(self, base, t):
        a = _alpha_in_out(t, self.t0, self.t1, 0.3, 0.3)
        if a <= 0: return
        k = ease_out((t - self.t0 - 0.25) / self.dur)
        v = self.start + (self.km - self.start) * max(0, k)
        cw, ch, gap = 150, 210, 14
        tot = self.n * cw + (self.n - 1) * gap
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        x0 = (W - tot - 140) / 2; y0 = self.y
        ft = font(FONT_B, 40)
        tw = _text_w(d, self.title, ft)
        d.rounded_rectangle(((W - tw) / 2 - 28, y0 - 100, (W + tw) / 2 + 28, y0 - 30), 35, fill=ACCENT + (255,))
        d.text(((W - tw) / 2, y0 - 92), self.title, font=ft, fill=DARK)
        fd = font(FONT_B, 150)
        for i in range(self.n):
            p = 10 ** (self.n - 1 - i)
            val = v / p
            dig = int(val) % 10
            frac = (val - int(val)) if i == self.n - 1 else (max(0, (v % p) - (p - 1)) if p > 1 else 0)
            frac = min(1, max(0, frac))
            cx = x0 + i * (cw + gap)
            cell = Image.new('RGBA', (cw, ch), DARK + (235,))
            cd = ImageDraw.Draw(cell)
            for j, dd in enumerate((dig, (dig + 1) % 10)):
                s = str(dd); sw = _text_w(cd, s, fd)
                cd.text(((cw - sw) / 2, -10 + (j - frac) * ch), s, font=fd, fill=WHITE)
            cd.rectangle((0, ch // 2 - 2, cw, ch // 2 + 1), fill=(0, 0, 0, 90))
            m = Image.new('L', (cw, ch), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, cw - 1, ch - 1), 22, fill=255)
            lay.paste(cell, (int(cx), int(y0)), m)
        d.text((x0 + tot + 24, y0 + 90), 'km', font=font(FONT_B, 80), fill=ACCENT)
        if self.sub:
            fs = font(FONT_M, 44); sw = _text_w(d, self.sub, fs)
            d.rounded_rectangle(((W - sw) / 2 - 30, y0 + ch + 30, (W + sw) / 2 + 30, y0 + ch + 104), 36,
                                fill=DARK + (220,))
            d.text(((W - sw) / 2, y0 + ch + 38), self.sub, font=fs, fill=WHITE)
        s = 0.85 + 0.15 * ease_out((t - self.t0) / 0.4)
        if s < 1:
            lay = lay.resize((int(W * s), int(H * s)), Image.BICUBIC)
            _paste(base, lay, (W - lay.width) / 2, (H - lay.height) / 2, a)
        else:
            _paste(base, lay, 0, 0, a)


def build_sfx(events, total, out, lib):
    """events: [(t, id, gain)] ; lib: dossier des wav rendus par earshot (id avec / remplacé par _)."""
    ins, fc = [], []
    for k, (t, sid, g) in enumerate(events):
        ins += ['-i', os.path.join(lib, sid.replace('/', '_') + '.wav')]
        ms = int(t * 1000)
        fc.append(f'[{k}:a]volume={g},adelay={ms}|{ms}[s{k}]')
    fc.append(''.join(f'[s{k}]' for k in range(len(events))) +
              f'amix=inputs={len(events)}:normalize=0,apad=whole_dur={total:.3f},atrim=0:{total:.3f}[o]')
    run(['ffmpeg', '-y', '-v', 'error'] + ins + ['-filter_complex', ';'.join(fc), '-map', '[o]', '-ar', '48000',
                                                 '-ac', '2', out])


def finalize_preview(workdir, overlay_fn, total, out, sfx_wav, amb_gain=1.0, sfx_gain=0.8):
    """Premier rendu sans voix off : ambiance des rushes + bruitages, export conforme publication."""
    n = int(round(total * FPS))
    fc = (f'[2:a]volume={amb_gain}[amb];[3:a]volume={sfx_gain}[sfx];'
          '[amb][sfx]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a];'
          '[0:v][1:v]overlay=0:0:format=auto,format=yuv420p[v]')
    cmd = ['ffmpeg', '-y', '-v', 'error', '-i', os.path.join(workdir, 'base.mp4'),
           '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
           '-i', os.path.join(workdir, 'amb.wav'), '-i', sfx_wav,
           '-filter_complex', fc, '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-preset', 'slow', '-crf', '20',
           '-maxrate', '9M', '-bufsize', '18M', '-profile:v', 'high', '-level:v', '4.1', '-g', '60', '-r', str(FPS),
           '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709',
           '-c:a', 'aac', '-b:a', '192k', '-ac', '2', '-ar', '48000', '-movflags', '+faststart',
           '-t', f'{total:.3f}', out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(overlay_fn(i / FPS).tobytes())
    p.stdin.close(); p.wait()
    if p.returncode: raise RuntimeError('finalize_preview failed')
