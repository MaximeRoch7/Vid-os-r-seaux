"""Miniature (couverture) d'une partie : une image 1080x1920 pour la mosaïque du profil.

Même DA que le kit (Boussole, définie dans engine.py). Tout ce qui doit se lire
tient dans le 3:4 central (y 240 -> 1680) : c'est ce que gardent les grilles de profil
Instagram et TikTok quand elles recadrent une couverture 9:16. Dans ce 3:4, le texte évite
aussi le haut des coins (épingle, punaise : y < PIN_B) et la bande basse (nombre de vues : y > VIEWS_T).

    from cover import Cover
    c = Cover(hero='copie/IMG_1234.jpg', title='THE GAP\\nALBANY', day=5, part=1, parts=2,
              series='PERTH -> ADÉLAÏDE', place='Albany · Australie-Occidentale',
              insets=['copie/IMG_1240.jpg'], km=1022)
    c.save('J5_P1_miniature.jpg')          # la même image sert aux deux usages ci-dessous
    c.check('J5_P1_miniature_controle.jpg')  # planche de contrôle : 9:16, recadrage 3:4, taille réelle en grille
    seg_cover('seg_cover', 'J5_P1_miniature.jpg')  # PREMIER segment du montage (0,2 s) -> seg_cover.mp4

Bulle : la couverture ne se prend pas sur la première image de la vidéo, elle s'importe à part. Elle a donc sa propre
mise en page, `Cover(..., bulle=True)`, enregistrée sous JX_PY_miniature_bulle.jpg : mêmes photos, mêmes textes, même
DA, mais placés selon ce que la grille Bulle recouvre (ZONES_BULLE, mesurées sur sa capture du 22 déc. 2026).
    Cover(**args).save('JX_PY_miniature.jpg'); Cover(**args, bulle=True).save('JX_PY_miniature_bulle.jpg')
"""
from PIL import Image, ImageDraw, ImageFilter, ImageOps, ImageEnhance
from engine import W, H, font, FONT_B, FONT_M, ACCENT, DARK, load, seg_photo
from engine import WHITE, OCEAN, SAND, PAPER, SEA_LIGHT, LAND_EDGE

SAFE_T, SAFE_B = 240, 1680      # 3:4 central
MARGIN = 64
TXT_T, TXT_B = SAFE_T + 40, SAFE_B - 40   # le texte reste à 40 px des bords du recadrage
PIN_B = SAFE_T + 190    # sous l'étiquette « Épinglé » (TikTok) et la punaise (Instagram, Facebook)
VIEWS_T = SAFE_B - 210  # au-dessus du nombre de vues, en bas à gauche de chaque grille
ZONES = [(0, SAFE_T, 480, PIN_B), (860, SAFE_T, W, PIN_B), (0, VIEWS_T, 600, SAFE_B)]  # sans texte
# Grille Bulle : lecture en haut à droite, punaise rose à sa gauche (vidéo épinglée), vues + hexagone en bas à gauche
# (marge pour des vues à 4 ou 5 chiffres). Le coin haut gauche est libre. Rien n'y va, ni texte ni tirage.
ZONES_BULLE = [(615, SAFE_T, W, 490), (0, 1495, 760, SAFE_B)]


def _tw(s, f):
    b = f.getbbox(s); return b[2] - b[0]


def _fill(src, size, focus=(0.5, 0.5), crop=None):
    """Recadre l'image pour remplir size, centré sur focus (fractions x, y)."""
    im = load(src, crop) if isinstance(src, str) else src.convert('RGB')
    return ImageOps.fit(im, size, Image.LANCZOS, centering=focus)


def _grade(im, contrast=1.06, saturation=1.12):
    return ImageEnhance.Color(ImageEnhance.Contrast(im).enhance(contrast)).enhance(saturation)


def _gradient(h, a0, a1):
    """Bande nuit dont l'opacité va de a0 (haut) à a1 (bas)."""
    col = Image.new('L', (1, h))
    col.putdata([int(a0 + (a1 - a0) * (y / max(1, h - 1)) ** 1.4) for y in range(h)])
    g = Image.new('RGBA', (W, h), DARK + (0,))
    g.putalpha(col.resize((W, h)))
    return g


def _pill(text, fnt, fg, bg, pad=34, h=None):
    w = _tw(text, fnt) + 2 * pad
    asc, desc = fnt.getmetrics()
    h = h or asc + desc + 14
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), h // 2, fill=bg)
    d.text((pad, (h - asc - desc) // 2), text, font=fnt, fill=fg)
    return im


def _shadow_text(base, xy, text, fnt, fill):
    sh = Image.new('RGBA', base.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((xy[0] + 5, xy[1] + 7), text, font=fnt, fill=(0, 0, 0, 200))
    base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9)))
    ImageDraw.Draw(base).text(xy, text, font=fnt, fill=fill)


def _print(src, width, tilt, focus=(0.5, 0.5)):
    """Photo en tirage (cadre papier, ombre), comme Archive mais en couleurs."""
    ph = _grade(_fill(src, (width, int(width * 1.2)), focus))
    b = 18
    card = Image.new('RGBA', (width + 2 * b, ph.height + 2 * b), PAPER + (255,))
    card.paste(ph, (b, b))
    sh = Image.new('RGBA', (card.width + 80, card.height + 80), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle((40, 52, 40 + card.width, 52 + card.height), fill=(0, 0, 0, 170))
    sh = sh.filter(ImageFilter.GaussianBlur(16))
    sh.alpha_composite(card, (40, 40))
    return sh.rotate(tilt, expand=True, resample=Image.BICUBIC)


def _arrow(im, x, cy):
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    for d, col, o in ((ImageDraw.Draw(sh), (0, 0, 0, 200), 5), (None, ACCENT + (255,), 0)):
        if d is None:
            im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(7))); d = ImageDraw.Draw(im)
        d.line((x + 18 + o, cy + o, x + 60 + o, cy + o), fill=col, width=8)
        d.polygon([(x + 54 + o, cy - 16 + o), (x + 78 + o, cy + o), (x + 54 + o, cy + 16 + o)], fill=col)
    return x + 96


class Cover:
    """Miniature d'une partie.

    hero    : photo ou image extraite d'un rush de CETTE partie (chemin), plein cadre.
    title   : 1 ou 2 lignes ('\\n'), 4 mots au plus, en capitales. La dernière ligne est en mandarine.
    day     : numéro du jour si la série court sur plusieurs jours, sinon None.
    part, parts : 'PARTIE 1/2' si la journée a plusieurs parties (parts > 1).
    series  : nom court de la série ('PERTH -> ADÉLAÏDE'), sinon None.
    place   : lieu, en pastille sous le titre.
    insets  : 0 à 2 autres photos de la partie, en tirages inclinés.
    km      : kilomètres au compteur depuis le départ (série road trip), sinon None.
    date    : date réelle des images ('6 DÉC. 2026') : les vidéos sortent en décalé, une par jour.
    """
    def __init__(self, hero, title, day=None, part=None, parts=None, series=None, place=None,
                 insets=(), km=None, date=None, focus=(0.5, 0.5), inset_focus=None, grade=(1.06, 1.12), accent_line=-1, bulle=False):
        if len(insets) > 2:
            raise ValueError('2 tirages au plus : au-delà, la miniature est illisible en grille')
        self.zones = ZONES_BULLE if bulle else ZONES
        pin_b, views_t, ins_t = (TXT_T, 1490, 455) if bulle else (PIN_B, VIEWS_T, TXT_T)
        # 455 : le tirage a 40 px d'ombre transparente autour, son cadre commence donc sous 490
        self.boxes = []      # (nom, x0, y0, x1, y1) de chaque texte, pour le contrôle
        im = _grade(_fill(hero, (W, H), focus), *grade).convert('RGBA')
        im.alpha_composite(_gradient(760, 150, 0), (0, 0))
        im.alpha_composite(_gradient(1000, 0, 225), (0, H - 1000))

        # Zones que les grilles de profil recouvrent (mesurées sur captures TikTok, Instagram, Facebook,
        # YouTube, Snapchat, Bulle) : coin haut gauche (« Épinglé » TikTok), coin haut droit (punaise,
        # lecture, menu), bande basse gauche (nombre de vues). Aucun texte n'y va ; un tirage peut y déborder.
        # --- colonne gauche, sous l'étiquette « Épinglé » : jour, partie, série, date ---
        y, colw = pin_b, 0
        if day is not None:
            p = _pill(f'JOUR {day}', font(FONT_B, 92), DARK, ACCENT + (255,), pad=40, h=136)
            im.alpha_composite(p, (MARGIN, y)); self._box('jour', MARGIN, y, p); colw = p.width
            y += p.height + 16
        if parts and parts > 1:
            p = _pill(f'PARTIE {part}/{parts}', font(FONT_B, 46), WHITE, DARK + (215,), pad=30, h=84)
            im.alpha_composite(p, (MARGIN, y)); self._box('partie', MARGIN, y, p); colw = max(colw, p.width)
            y += p.height + 16
        if series:
            f = font(FONT_B, 46)
            x = MARGIN + 4
            for i, s in enumerate(p.strip() for p in series.replace('->', '→').split('→')):
                if i:      # la police n'a pas de glyphe flèche : elle est dessinée
                    x = _arrow(im, x, y + 36)
                _shadow_text(im, (x, y), s, f, WHITE)
                x += _tw(s, f)
            self.boxes.append(('serie', MARGIN, y, x, y + 64)); colw = max(colw, x - MARGIN)
            y += 64 + 12
        if date:
            p = _pill(date.upper(), font(FONT_B, 44), WHITE, DARK + (215,), pad=28, h=84)
            im.alpha_composite(p, (MARGIN, y)); self._box('date', MARGIN, y, p); colw = max(colw, p.width)
            y += p.height
        top_end = y

        # --- bas : pastilles au-dessus de la bande des vues, puis filet et titre au-dessus ---
        lines = [l.strip() for l in title.upper().split('\n') if l.strip()]
        if len(lines) > 2 or len(title.split()) > 4:
            raise ValueError('titre : 2 lignes et 4 mots au plus')
        size = 190
        while size > 100 and max(_tw(l, font(FONT_B, size)) for l in lines) > W - 2 * MARGIN:
            size -= 4
        f = font(FONT_B, size)
        if max(_tw(l, f) for l in lines) > W - 2 * MARGIN:
            raise ValueError('titre trop long pour rester lisible : le raccourcir')
        lh = int(size * 1.02)
        chips_h = 84 if (place or km is not None) else 0
        yc = views_t - chips_h
        yb = (yc - 34 if chips_h else views_t) - 14
        y = yb - 26 - lh * len(lines)
        if y < top_end + 30:
            raise ValueError('pas la place pour le titre sous la colonne du haut : raccourcir la série ou le titre')
        acc = accent_line % len(lines)

        # --- tirages : colonne droite, du haut du recadrage jusqu'au titre (la punaise peut en couvrir un coin) ---
        ins = list(insets)[:1] if bulle else list(insets)   # Bulle : la place sous ses icônes n'en laisse qu'un lisible
        foc = list(inset_focus or [(0.5, 0.5)] * len(ins))
        x0, z0, z1 = MARGIN + colw + 24, ins_t, y - 4
        if ins:
            room = W - 10 - x0
            if len(ins) == 1:
                wd = int(min(470, (z1 - z0 - 116) / 1.29, room - 110))
            else:
                wd = int(min(380, (z1 - z0 - 150) / 2 / 1.29 + 60, room - 110))
            if wd < 260:
                raise ValueError('pas la place pour un tirage lisible : raccourcir le titre ou retirer un tirage')
            if len(ins) == 1:
                pr = _print(ins[0], wd, 4, foc[0]); im.alpha_composite(pr, (W - pr.width - 10, z0 + (z1 - z0 - pr.height) // 2))
            else:
                pa = _print(ins[0], wd, 5, foc[0]); im.alpha_composite(pa, (W - pa.width - 10, z0))
                pb = _print(ins[1], wd, -4, foc[1]); im.alpha_composite(pb, (max(x0 - 40, W - pb.width - 150), z1 - pb.height))
        for i, l in enumerate(lines):
            top = y + i * lh + int(size * 0.90) - f.getmetrics()[0]   # ligne de base fixe, accents ou non
            _shadow_text(im, (MARGIN, top), l, f, ACCENT if (i == acc and len(lines) > 1) else WHITE)
            self.boxes.append((f'titre{i + 1}', MARGIN, y + i * lh, MARGIN + _tw(l, f), y + (i + 1) * lh))
        ImageDraw.Draw(im).rounded_rectangle((MARGIN, yb, MARGIN + 300, yb + 14), 7, fill=ACCENT + (255,))
        x = MARGIN
        if km is not None:
            p = _pill(f'{km:,}'.replace(',', ' ') + ' km', font(FONT_B, 44), DARK, ACCENT + (255,), pad=28, h=84)
            im.alpha_composite(p, (x, yc)); self._box('km', x, yc, p); x += p.width + 16
        if place:
            fp = font(FONT_M, 44)
            room = W - MARGIN - x - 60
            while _tw(place, fp) > room and fp.size > 36:
                fp = font(FONT_M, fp.size - 2)
            if _tw(place, fp) > room and ' · ' in place:   # trop long : on garde le lieu, pas la région
                place = place.split(' · ')[0]; fp = font(FONT_M, 44)
                while _tw(place, fp) > room and fp.size > 36:
                    fp = font(FONT_M, fp.size - 2)
            if _tw(place, fp) > room:
                raise ValueError('lieu trop long pour la pastille : le raccourcir')
            p = _pill(place, fp, WHITE, DARK + (215,), pad=30, h=84)
            im.alpha_composite(p, (x, yc)); self._box('lieu', x, yc, p)
        self.im = im.convert('RGB')
        self.title_size = size
        self._verify()

    def _box(self, name, x, y, p):
        self.boxes.append((name, x, y, x + p.width, y + p.height))

    def _verify(self):
        for n, x0, y0, x1, y1 in self.boxes:
            if y0 < SAFE_T or y1 > SAFE_B or x0 < 0 or x1 > W:
                raise ValueError(f'« {n} » sort du recadrage 3:4 ({x0},{y0},{x1},{y1})')
            for zx0, zy0, zx1, zy1 in self.zones:
                if x0 < zx1 and x1 > zx0 and y0 < zy1 and y1 > zy0:
                    raise ValueError(f'« {n} » tombe sous une épingle ou le nombre de vues ({x0},{y0},{x1},{y1})')

    def save(self, out, quality=92):
        """JPEG sRGB 1080x1920, sous 5 Mo (limite la plus basse relevée pour une couverture importée)."""
        self.im.save(out, 'JPEG', quality=quality, optimize=True, subsampling=0)
        import os
        while os.path.getsize(out) > 5 * 1024 * 1024 and quality > 70:
            quality -= 4
            self.im.save(out, 'JPEG', quality=quality, optimize=True)
        return out

    def check(self, out):
        """Planche de contrôle à regarder avant envoi : 9:16 complet, recadrage 3:4, vignette à la taille d'une grille."""
        crop = self.im.crop((0, SAFE_T, W, SAFE_B))
        sheet = Image.new('RGB', (1500, 1000), (30, 34, 38))
        sheet.paste(self.im.resize((540, 960), Image.LANCZOS), (20, 20))
        cz = crop.resize((540, 720), Image.LANCZOS); dz = ImageDraw.Draw(cz)
        for x0, y0, x1, y1 in self.zones:   # zones couvertes par les grilles (épingle, punaise, vues), en rouge
            dz.rectangle((x0 / 2, (y0 - SAFE_T) / 2, x1 / 2, (y1 - SAFE_T) / 2), outline=(255, 40, 40), width=3)
        sheet.paste(cz, (580, 20))
        tile = crop.resize((124, 165), Image.LANCZOS)      # ~ une case d'une grille à 3 colonnes sur téléphone
        for i in range(3):
            sheet.paste(tile, (580 + i * 128, 780))
        sheet.paste(tile.resize((372, 495), Image.NEAREST), (1130, 20))  # la même, grossie x3 : ce qui survit vraiment
        sheet.save(out, 'JPEG', quality=90)
        return out


def seg_cover(out, cover_path, dur=0.2):
    """La miniature en PREMIER plan du montage, très courte (0,2 s = 6 images, fixe), pour les
    applications qui n'acceptent qu'une image choisie DANS la vidéo comme couverture et ne laissent
    pas aller jusqu'à la fin (Snapchat Spotlight). Elle devient aussi l'image par défaut des
    plateformes qui prennent la première image. Enchaîner vers le hook avec le fondu minimal de
    0,12 s ; la voix du hook démarre après la miniature (t >= 0,3 s). Jamais 1 seule image :
    introuvable dans un sélecteur et casse l'assemblage."""
    assert dur >= 0.2, 'miniature trop courte : 0,2 s minimum (6 images)'
    return seg_photo(out, cover_path, dur, move='in', amount=0.0)
