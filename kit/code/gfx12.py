"""Nouveaux éléments du kit (jour 12) :
- AnimalCard : carte d'identité d'un animal (nom, nom scientifique, 3 lignes de chiffres qui se révèlent une à une,
  pastille de statut). Fil rouge pour chaque animal rencontré (otarie d'Australie, requin blanc...).
- MapJ12 : carte du jour 12 en mer (Port Lincoln -> île des otaries -> Neptune Islands -> Port Lincoln).
- seg_vframe : rush horizontal gardé entier dans un cadre blanc, sur fond flouté du même rush (vidéo 16:9 ou 720p
  qu'un recadrage 9:16 rendrait flou ou couperait).
Même DA que le kit (Boussole, définie dans engine.py)."""
import math
from PIL import Image, ImageDraw, ImageFilter
from engine import W, H, FPS, font, FONT_B, FONT_M, FONT_R, ACCENT, DARK, ease_out, ease_io, run
from engine import WHITE, OCEAN, SAND, PAPER, SEA_LIGHT, LAND_EDGE
from gfx import _alpha_in_out, _text_w, _paste, WHITE
from gfx4 import RouteMap



class AnimalCard:
    """Carte d'identité : rows = [(t, 'LIBELLÉ', 'valeur')] révélées à leur temps t (calées sur la voix).
    status = (t, 'ESPÈCE EN DANGER') pastille mandarine qui tombe en dernier (facultatif)."""
    def __init__(self, t0, t1, name, latin, rows, status=None, y=330, kicker='CARTE D\'IDENTITÉ'):
        self.t0, self.t1, self.y, self.rows, self.status = t0, t1, y, rows, status
        self.w = 940
        self.fk, self.fn, self.fl = font(FONT_B, 30), font(FONT_B, 72), font(FONT_R, 36)
        self.flab, self.fval = font(FONT_M, 34), font(FONT_B, 50)
        d = ImageDraw.Draw(Image.new('RGBA', (1, 1)))
        self.h = 250 + 96 * len(rows) + (110 if status else 20)
        head = Image.new('RGBA', (self.w, self.h), (0, 0, 0, 0))
        hd = ImageDraw.Draw(head)
        hd.rounded_rectangle((0, 0, self.w - 1, self.h - 1), 36, fill=DARK + (215,))
        hd.rounded_rectangle((0, 0, self.w - 1, 64), 36, fill=ACCENT + (255,))
        hd.rectangle((0, 36, self.w - 1, 64), fill=ACCENT + (255,))
        hd.text((36, 12), kicker, font=self.fk, fill=DARK)
        hd.text((36, 88), name, font=self.fn, fill=WHITE)
        hd.text((38, 176), latin, font=self.fl, fill=(200, 210, 215))
        hd.line((36, 236, self.w - 36, 236), fill=(255, 255, 255, 70), width=2)
        self.head = head
        self.row_ims = []
        for _, lab, val in rows:
            r = Image.new('RGBA', (self.w - 72, 86), (0, 0, 0, 0))
            rd = ImageDraw.Draw(r)
            rd.ellipse((0, 30, 18, 48), fill=ACCENT + (255,))
            rd.text((36, 20), lab, font=self.flab, fill=(215, 222, 226))
            vw = _text_w(rd, val, self.fval)
            rd.text((self.w - 72 - vw, 10), val, font=self.fval, fill=ACCENT)
            self.row_ims.append(r)
        if status:
            fs = font(FONT_B, 40); sw = _text_w(d, status[1], fs)
            p = Image.new('RGBA', (sw + 64, 78), (0, 0, 0, 0))
            pd = ImageDraw.Draw(p)
            pd.rounded_rectangle((0, 0, sw + 63, 77), 39, fill=ACCENT + (255,))
            pd.text((32, 12), status[1], font=fs, fill=DARK)
            self.pill = p

    def draw(self, base, t):
        a = _alpha_in_out(t, self.t0, self.t1, 0.35, 0.35)
        if a <= 0: return
        lay = self.head.copy()
        for (tr, _, _), r in zip(self.rows, self.row_ims):
            k = ease_out((t - tr) / 0.4)
            if k <= 0: continue
            i = self.row_ims.index(r)
            rr = r.copy(); rr.putalpha(rr.getchannel('A').point(lambda v: int(v * k)))
            lay.alpha_composite(rr, (36 + int(60 * (1 - k)), 250 + 96 * i))
        if self.status and t >= self.status[0]:
            k = (t - self.status[0]) / 0.35
            s = 0.6 + 0.4 * ease_out(k) + (0.08 * math.sin(min(1, k) * math.pi) if k < 1 else 0)
            p = self.pill.resize((max(1, int(self.pill.width * s)), max(1, int(self.pill.height * s))), Image.BICUBIC)
            lay.alpha_composite(p, (36, self.h - 100 + (78 - p.height) // 2))
        k = ease_out((t - self.t0) / 0.5)
        _paste(base, lay, (W - self.w) / 2, self.y - 60 * (1 - k), a)


# Carte du jour 12 : sud de l'Eyre Peninsula et entrée du Spencer Gulf, coordonnées approximatives.
J12_BOUNDS = (135.40, 136.50, -34.45, -35.45)
J12_COAST = [(135.40, -34.71), (135.42, -34.725), (135.49, -34.76), (135.55, -34.81), (135.61, -34.86),
             (135.67, -34.91), (135.73, -34.94), (135.79, -34.93), (135.84, -34.89), (135.90, -34.85),
             (135.96, -34.80), (135.93, -34.78), (135.88, -34.75), (135.86, -34.72), (135.875, -34.68),
             (135.92, -34.63), (136.02, -34.57), (136.12, -34.49), (136.22, -34.42)]
J12_PLACES = {'Port Lincoln': (135.865, -34.725, -36, -58), 'Otaries': (136.04, -34.97, 26, -20),
              'Neptune Islands': (136.08, -35.28, 30, -16)}
J12_ROUTE = ['Port Lincoln', 'Otaries', 'Neptune Islands', 'Port Lincoln']
J12_ISLANDS = [(136.04, -34.97, 7), (136.065, -35.23, 6), (136.10, -35.33, 6)]


def MapJ12(t0, t1, p_from=0, p_to=1, show_upto=1, subtitle='Port Lincoln – Neptune Islands'):
    m = RouteMap(t0, t1, p_from, p_to, show_upto, J12_BOUNDS, J12_COAST, J12_PLACES, J12_ROUTE,
                 title='JOUR 12', subtitle=subtitle, sea='Océan Austral', sea_at=(135.50, -35.12))
    d = ImageDraw.Draw(m.static)
    for lon, lat, r in J12_ISLANDS:
        x, y = m.xy(lon, lat)
        d.ellipse((x - r * 2, y - r, x + r * 2, y + r), fill=SAND + (255,), outline=(255, 255, 255, 200), width=2)
    d.text(m.xy(136.22, -34.80), 'Spencer\nGulf', font=font(FONT_M, 30), fill=SEA_LIGHT)
    d.text(m.xy(135.55, -34.58), 'Eyre Peninsula', font=font(FONT_M, 30), fill=LAND_EDGE)
    # bandeau de titre redessiné sur fond nuit (la terre monte jusqu'en haut du cadre)
    bx, by, bw = m.bx, m.by, m.bw
    d.rounded_rectangle((bx - 20, by - 110, bx + bw + 20, by - 10), 36, fill=DARK + (245,))
    d.rectangle((bx - 20, by - 50, bx + bw + 20, by - 10), fill=DARK + (245,))
    d.text((bx + 10, by - 95), 'JOUR 12', font=font(FONT_B, 54), fill=ACCENT)
    tw = _text_w(d, 'JOUR 12', font(FONT_B, 54))
    d.text((bx + 40 + tw, by - 82), subtitle, font=font(FONT_M, 36), fill=WHITE)
    return m


def seg_vframe(out, src, ss, dur, eq=None, width=1000, cy=960, speed=1.0, zoom=0.04):
    """Rush horizontal entier dans un cadre blanc (bord 18 px) sur fond flouté et assombri du même rush.
    Cadre fixe (l'overlay ffmpeg n'accepte pas une taille variable)."""
    e = (eq + ',') if eq else ''
    sp = f'setpts=PTS/{speed},' if speed != 1 else ''
    fh = int(width * 9 / 16) // 2 * 2
    n = max(1, int(round(dur * FPS)))
    fc = (f'[0:v]{sp}{e}fps={FPS},split=2[a][b];'
          f'[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,gblur=sigma=28,'
          f'eq=brightness=-0.10:saturation=0.9[bg];'
          f'[b]scale={width}:{fh},pad={width + 36}:{fh + 36}:18:18:color=0xFAF8F2[fg];'
          f'[bg][fg]overlay=(W-w)/2:{cy}-h/2,format=yuv420p[v]')
    run(['ffmpeg', '-y', '-v', 'error', '-ss', str(ss), '-t', str(dur * speed), '-i', src, '-filter_complex', fc,
         '-map', '[v]', '-an', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-t', f'{dur:.3f}', out + '.mp4'])
    return False
