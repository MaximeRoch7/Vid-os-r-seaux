"""Nouvel élément du kit (signature visuelle) :
- Engage : pastille d'appel à l'action (like, abonne-toi, commente, partage, enregistre), une icône animée par action,
  calée sur le mot dit (t0 = début du mot). Même DA que le kit (Boussole, définie dans engine.py)."""
import math, os
from PIL import Image, ImageDraw, ImageOps
from engine import KIT, load, W, font, FONT_B, FONT_M, ACCENT, DARK, WHITE, ease_out
from gfx import _alpha_in_out, _text_w, _paste

SS = 2                     # dessin en 2x puis réduit : bords lisses
# Sons propres à chaque appel, réservés à son animation (jamais réutilisés ailleurs).
# Par appel : [(fichier de kit/engage/sons, catalogue earshot, début après t0, gain)] ;
# début = instant de l'image moins le temps du coup dans le fichier (mesuré sur l'enveloppe).
# Fichiers nettoyés de leur fond de souffle (porte douce sous fond + 10 dB) : silence parfait autour.
SONS = {'like': [('like', 'sparkle/burst', 0.45, 0.7),          # cœur qui se remplit et éclate (u 0,5)
                 ('like_coeur', 'heartbeat/pulse', 0.547, 0.9)], # coups à 0,053 et 0,383 s = battements u 0,6 et 0,93
        'follow': [('follow', 'success/fifth', 0.95, 0.7)],      # audible dès 0 s : part avec la coche (u 0,95) ; notes à 0,26 et 0,43 s = fin des deux traits
        'comment': [('comment', 'type/run', 0.45, 1.0)],          # les trois points qui « écrivent » (dès u 0,45)
        'share': [('share', 'swoosh/out', 0.42, 0.6)],            # version douce (énergie, brillance, dureté -0,6, montée 0,15 s) : monte au décollage (u 0,45)
        'save': [('save', 'success/click', 0.49, 0.9),            # le signet se pose et se remplit (u 0,5)
                 ('save_cling', 'notify/mid_tine', 0.927, 0.6)]}  # « cling » des trois traits (u 0,95, coup à 0,023 s)
AVATAR = os.path.join(KIT, 'engage', 'profil.jpg')   # photo de profil des réseaux, pour « abonne-toi »
LABELS = {'like': 'LIKE', 'follow': 'ABONNE-TOI', 'comment': 'COMMENTE', 'share': 'PARTAGE', 'save': 'ENREGISTRE'}


def back(x, s=2.2):
    """Ease out avec dépassement (le « pop »)."""
    x = max(0, min(1, x)) - 1
    return 1 + (s + 1) * x ** 3 + s * x ** 2


def _heart(cx, cy, r):
    pts = []
    for i in range(60):
        a = 2 * math.pi * i / 60
        x = 16 * math.sin(a) ** 3
        y = 13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)
        pts.append((cx + x * r / 17, cy - y * r / 17 - r * 0.1))
    return pts


def _rot(pts, cx, cy, a):
    c, s = math.cos(a), math.sin(a)
    return [(cx + (x - cx) * c - (y - cy) * s, cy + (x - cx) * s + (y - cy) * c) for x, y in pts]


class Engage:
    """kind : 'like' | 'follow' | 'comment' | 'share' | 'save'. label remplace le mot affiché, sub = petite ligne mandarine
    au-dessus (ce que dit la voix, ex. « si t'as kiffé »). y : haut de la pastille (zone sûre, loin des
    sous-titres du centre et de la face cam en bas à gauche)."""
    def __init__(self, t0, t1, kind, label=None, sub='', y=400, avatar=AVATAR):
        self.t0, self.t1, self.kind, self.sub, self.y = t0, t1, kind, sub.upper(), y
        self.face = None
        if kind == 'follow' and avatar and os.path.exists(avatar):
            d = int(62 * SS * 2 * 0.92)
            im = ImageOps.fit(load(avatar), (d, d), Image.LANCZOS).convert('RGBA')
            m = Image.new('L', (d, d), 0); ImageDraw.Draw(m).ellipse((0, 0, d - 1, d - 1), fill=255)
            im.putalpha(m); self.face = im
        self.label = label or LABELS[kind]
        self.fl, self.fs = font(FONT_B, 84 * SS), font(FONT_M, 30 * SS)
        d = ImageDraw.Draw(Image.new('RGBA', (1, 1)))
        self.tw = max(_text_w(d, self.label, self.fl), _text_w(d, self.sub, self.fs) if self.sub else 0)
        self.h = 160 * SS
        self.w = min(int(self.h + 40 * SS + self.tw + 70 * SS), (W - 80) * SS)

    def sfx(self):
        """Événement son pour build_sfx : [(t, fichier, gain)], son propre à cet appel (kit/engage/sons/, hors de la bibliothèque real-sfx)."""
        return [(self.t0 + dt, os.path.join(KIT, 'engage', 'sons', f + '.wav'), g) for f, _, dt, g in SONS[self.kind]]

    def draw(self, base, t):
        a = _alpha_in_out(t, self.t0, self.t1, 0.18, 0.3)
        if a <= 0: return
        u = t - self.t0
        S, h = SS, self.h
        pad = 220 * S                                   # marge pour l'onde et les éclats
        lay = Image.new('RGBA', (self.w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        # pastille qui s'ouvre depuis l'icône
        k = ease_out(u / 0.45)
        wl = h + (self.w - h) * k
        d.rounded_rectangle((pad, pad, pad + wl, pad + h), h // 2, fill=DARK + (215,))
        cx, cy, r = pad + h / 2, pad + h / 2, 62 * S
        # texte révélé de gauche à droite
        if k > 0.3:
            txt = Image.new('RGBA', lay.size, (0, 0, 0, 0)); td = ImageDraw.Draw(txt)
            x0 = pad + h + 6 * S
            ty = pad + (h - 84 * S) / 2 - (8 * S if self.sub else 14 * S)
            if self.sub:
                td.text((x0, pad + 14 * S), self.sub, font=self.fs, fill=ACCENT)
                ty += 22 * S
            td.text((x0, ty), self.label, font=self.fl, fill=WHITE)
            m = Image.new('L', lay.size, 0)
            ImageDraw.Draw(m).rectangle((0, 0, pad + wl - 30 * S, lay.size[1]), fill=255)
            txt.putalpha(Image.composite(txt.getchannel('A'), m, m))
            lay.alpha_composite(txt)
        getattr(self, '_' + self.kind)(d, lay, u, cx, cy, r)
        sc = 0.7 + 0.3 * back(u / 0.4)                  # pop d'entrée
        out = lay.resize((int(lay.width * sc / S), int(lay.height * sc / S)), Image.LANCZOS)
        gx = (W - self.w / S) / 2 - pad / S             # centré, pivot sur l'icône
        px, py = gx + (pad + h / 2) / S * (1 - sc), self.y - pad / S + (pad + h / 2) / S * (1 - sc)
        _paste(base, out, px, py, a)

    # --- icônes -------------------------------------------------------------------------------------
    def _disc(self, d, cx, cy, r, sc=1.0):
        R = r * 1.05 * sc
        d.ellipse((cx - R, cy - R, cx + R, cy + R), fill=DARK + (255,), outline=ACCENT + (255,), width=5 * SS)

    def _like(self, d, lay, u, cx, cy, r):
        beat = 1 + 0.38 * math.sin(math.pi * min(1, max(0, (u - 0.45) / 0.3))) \
                 + 0.22 * math.sin(math.pi * min(1, max(0, (u - 0.83) / 0.2)))   # 2e battement sur le 2e coup du son
        # onde qui part du cœur
        q = (u - 0.5) / 0.55
        if 0 < q < 1:
            R = r * (1 + 1.1 * ease_out(q)); wd = max(1, int(14 * SS * (1 - q)))
            d.ellipse((cx - R, cy - R, cx + R, cy + R), outline=ACCENT + (int(255 * (1 - q)),), width=wd)
        self._disc(d, cx, cy, r)
        hr = r * 0.62 * beat
        full = u > 0.5
        d.polygon(_heart(cx, cy, hr), fill=(ACCENT if full else DARK) + (255,), outline=WHITE + (255,))
        if not full:
            d.line(_heart(cx, cy, hr) + [_heart(cx, cy, hr)[0]], fill=WHITE + (255,), width=6 * SS, joint='curve')
        # éclats
        q = (u - 0.5) / 0.6
        if 0 < q < 1:
            for i in range(8):
                ang = -math.pi / 2 + i * math.pi / 4
                dist = r * (1.15 + 0.95 * ease_out(q)); s = 11 * SS * (1 - q)
                x, y = cx + dist * math.cos(ang), cy + dist * math.sin(ang)
                col = ACCENT if i % 2 else WHITE
                if i % 2:
                    d.polygon(_heart(x, y, s * 1.6), fill=col + (255,))
                else:
                    d.ellipse((x - s, y - s, x + s, y + s), fill=col + (255,))

    def _follow(self, d, lay, u, cx, cy, r):
        self._disc(d, cx, cy, r)
        k = back((u - 0.1) / 0.4)
        if k <= 0: return
        hop = 0.1 * math.sin(math.pi * min(1, max(0, (u - 1.38) / 0.25)))  # petit saut quand la coche est finie
        if self.face:   # sa photo de profil, ronde, qui surgit dans le disque
            f = self.face.resize((max(1, int(self.face.width * k)),) * 2, Image.LANCZOS)
            lay.alpha_composite(f, (int(cx - f.width / 2), int(cy - f.height / 2 - r * hop)))
        else:           # silhouette de secours
            sx, sy = cx - r * 0.12, cy - r * hop
            hr = r * 0.24 * k
            d.ellipse((sx - hr, sy - r * 0.3 - hr, sx + hr, sy - r * 0.3 + hr), fill=WHITE + (255,))
            bw = r * 0.46 * k
            d.chord((sx - bw, sy + r * 0.05, sx + bw, sy + r * 0.05 + 2 * bw * 0.95), 180, 360, fill=WHITE + (255,))
        # badge : « + » qui surgit, puis devient une coche dessinée sur les deux notes du son (u 0,95 à 1,38)
        b = back((u - 0.45) / 0.35)
        if b <= 0: return
        bx, by, br = cx + r * 0.62, cy + r * 0.55, r * 0.36 * b
        d.ellipse((bx - br, by - br, bx + br, by + br), fill=ACCENT + (255,), outline=DARK + (255,), width=4 * SS)
        c = min(1, max(0, (u - 0.95) / 0.43))   # linéaire : chaque trait finit sur sa note
        if c < 1:
            L = br * 0.55 * (1 - min(1, c / 0.6))
            for ang in (0, math.pi / 2):
                d.line((bx - L * math.cos(ang), by - L * math.sin(ang), bx + L * math.cos(ang), by + L * math.sin(ang)),
                       fill=DARK + (255,), width=6 * SS)
        if c > 0:
            p0, p1, p2 = (bx - br * 0.45, by), (bx - br * 0.1, by + br * 0.38), (bx + br * 0.5, by - br * 0.38)
            if c < 0.6:   # premier trait jusqu'à la 1re note (0,26 s sur 0,43)
                e = c / 0.6; pts = [p0, (p0[0] + (p1[0] - p0[0]) * e, p0[1] + (p1[1] - p0[1]) * e)]
            else:
                e = (c - 0.6) / 0.4; pts = [p0, p1, (p1[0] + (p2[0] - p1[0]) * e, p1[1] + (p2[1] - p1[1]) * e)]
            d.line(pts, fill=DARK + (255,), width=6 * SS, joint='curve')

    def _comment(self, d, lay, u, cx, cy, r):
        self._disc(d, cx, cy, r)
        k = back((u - 0.15) / 0.35)
        if k <= 0: return
        bw, bh = r * 1.15 * k, r * 0.85 * k
        tilt = 0.12 * math.sin(min(1, max(0, (u - 0.15) / 0.5)) * math.pi * 2) * (1 - min(1, u))
        box = (cx - bw / 2, cy - bh / 2 - 6 * SS, cx + bw / 2, cy + bh / 2 - 6 * SS)
        b = Image.new('RGBA', lay.size, (0, 0, 0, 0)); bd = ImageDraw.Draw(b)
        bd.rounded_rectangle(box, int(bh * 0.35), fill=WHITE + (255,))
        bd.polygon([(cx - bw * 0.25, box[3] - 2), (cx - bw * 0.32, box[3] + bh * 0.35), (cx - bw * 0.02, box[3] - 2)],
                   fill=WHITE + (255,))
        lay.alpha_composite(b.rotate(math.degrees(tilt), center=(cx, cy), resample=Image.BICUBIC))
        # trois points qui « écrivent »
        for i in range(3):
            ph = (u - 0.45 - i * 0.12) / 0.36
            jump = math.sin(math.pi * (ph % 1)) if ph > 0 and u < 1.9 else 0
            x = cx + (i - 1) * bw * 0.27; y = cy - 6 * SS - jump * 12 * SS
            s = 8 * SS * k
            d.ellipse((x - s, y - s, x + s, y + s), fill=ACCENT + (255,))

    def _share(self, d, lay, u, cx, cy, r):
        self._disc(d, cx, cy, r)
        plane = [(-1, -0.55), (1.0, 0), (-1, 0.55), (-0.55, 0)]
        q = (u - 0.45) / 0.8                             # l'avion part
        if q > 0:
            q = min(1, q)
            # arc au-dessus de la pastille, de l'icône jusqu'au-delà de son bord droit
            x1, top = cx - self.h / 2 + self.w + 70 * SS, r * 0.15
            P = lambda s: (cx + (x1 - cx) * s, cy - top - max(0, math.sin(math.pi * s)) ** 0.7 * 120 * SS)
            n, fade = 18, 1 - ease_out((u - 1.2) / 0.35)   # la traînée s'efface après le départ
            for i in range(n):
                s0 = q * i / n
                x0, y0 = P(s0); xa, ya = P(s0 + q / n)
                if i % 2 == 0 and fade > 0 and math.hypot(x0 - cx, y0 - cy) > r * 1.1:   # rien dans le disque
                    d.line((x0, y0, xa, ya), fill=ACCENT + (int(230 * fade),), width=5 * SS)
            x, y = P(q); x2, y2 = P(min(1.02, q + 0.02))
            ang = math.atan2(y2 - y, x2 - x)
            sc = r * 0.5 * (1 - 0.3 * q)
            pts = _rot([(x + px * sc, y + py * sc) for px, py in plane], x, y, ang)
            d.polygon(pts, fill=WHITE + (int(255 * (1 - max(0, q - 0.8) * 5)),))
        # un nouvel avion revient dans le disque
        k = back((u - 1.05) / 0.35) if u > 1.05 else (1 if u < 0.45 else 0)
        if k > 0:
            sc = r * 0.5 * k
            pts = _rot([(cx + px * sc, cy + py * sc) for px, py in plane], cx, cy, -0.35)
            d.polygon(pts, fill=WHITE + (255,))
            d.line([pts[1], pts[3]], fill=DARK + (255,), width=4 * SS)

    def _save(self, d, lay, u, cx, cy, r):
        drop = back((u - 0.1) / 0.45) if u > 0.1 else 0
        bounce = 0.12 * math.sin(math.pi * min(1, max(0, (u - 1.0) / 0.25)))
        self._disc(d, cx, cy, r, 1 + bounce * 0.6)
        if drop <= 0: return
        bw, bh = r * 0.78, r * 1.05
        top = cy - bh / 2 - (1 - drop) * r * 1.6 + bounce * r * 0.5
        pts = [(cx - bw / 2, top), (cx + bw / 2, top), (cx + bw / 2, top + bh), (cx, top + bh * 0.72),
               (cx - bw / 2, top + bh)]
        d.polygon(pts, fill=DARK + (255,))
        # remplissage mandarine de haut en bas
        f = ease_out((u - 0.5) / 0.45)
        if f > 0:
            fill = Image.new('RGBA', lay.size, (0, 0, 0, 0)); ImageDraw.Draw(fill).polygon(pts, fill=ACCENT + (255,))
            m = Image.new('L', lay.size, 0)
            ImageDraw.Draw(m).rectangle((0, 0, lay.size[0], top + bh * f), fill=255)
            fill.putalpha(Image.composite(fill.getchannel('A'), m, m))
            lay.alpha_composite(fill)
        d.line(pts + [pts[0]], fill=WHITE + (255,), width=6 * SS, joint='curve')
        # petites étincelles quand il est plein
        q = (u - 0.95) / 0.5
        if 0 < q < 1:
            for i in range(3):
                ang = -math.pi / 2 + (i - 1) * 0.7
                d0, d1 = r * (1.2 + 0.4 * q), r * (1.45 + 0.6 * q)
                d.line((cx + d0 * math.cos(ang), cy + d0 * math.sin(ang), cx + d1 * math.cos(ang),
                        cy + d1 * math.sin(ang)), fill=ACCENT + (int(255 * (1 - q)),), width=7 * SS)


# --- Script et voix : un appel de chaque, étalés sur toute la vidéo ------------------------------------
# Tournures reconnues (texte en minuscules, mots séparés par une espace, apostrophes droites). La 1re tournure
# trouvée donne l'instant de l'animation (début de la tournure). Ajouter ici toute nouvelle tournure de l'utilisateur.
# « comment » seul (= how) n'est pas un appel ; « envoie » seul non plus : il faut un destinataire derrière.
_PTIT = r"(?:le |la |un |une |ton |ta |ce |cette )?(?:p'?tits? |petite? |gros |grosse )?"
APPELS = {
    'like': rf"\blik(?:e|es|er|ez|é)\b|\b(?:lâche|lache|laisse|mets|met|balance|donne|envoie)(?:-moi)? {_PTIT}(?:cœur|coeur)s?\b",
    'follow': r"\b(?:s'|t')?abonn(?:e|es|ez|er|ement|é)\b|\bsuis-moi\b|\bfollow\b",
    'comment': rf"\bcommentaires?\b|\bcommente(?:s|z|r)?\b|\b(?:lâche|lache|laisse|mets|balance) {_PTIT}coms?\b"
               r"|\br[ée]ponds?(?:-moi)?\b|\br[ée]pondez\b",
    'share': r"\bpartag(?:e|es|ez|er)(?:-la|-le)?\b|\benvoie(?:-la|-le)?\b.{0,30}?\b(?:à|a) (?:ton|ta|tes|un|une)\b"
             r"|\b(?:tag|tague|identifie)\b",
    'save': r"\benregistr(?:e|es|ez|er)(?:-la|-le)?\b|\bsauvegard(?:e|es|ez|er)(?:-la|-le)?\b|\ben favori",
}
DUREE = 2.6        # durée d'une animation Engage
FUSION = 4.0       # deux tournures du même appel à moins de 4 s (« like, lâche un cœur ») = un seul appel


def trouve(mots):
    """mots = [(mot, temps)] dans l'ordre. Rend {kind: [temps du début de chaque appel]}."""
    import re, bisect
    txt, deb = '', []
    for w, _ in mots:
        deb.append(len(txt)); txt += w.lower().replace('’', "'").strip('.,;:!?…«»"()') + ' '
    out = {}
    for k, rx in APPELS.items():
        for m in re.finditer(rx, txt):
            t = mots[bisect.bisect_right(deb, m.start()) - 1][1]
            if not out.get(k) or t - out[k][-1] > FUSION:
                out.setdefault(k, []).append(round(t, 2))
    return out


def appels(script, total, hook=3.0, teaser=None, gap=8.0):
    """script = [(timecode, texte)] (format de run_part). Rend {kind: t0 estimé} et la liste des problèmes :
    appel manquant ou en double, dans le hook ou le teasing, deux appels à moins de `gap` s.
    Temps estimés au débit de l'utilisateur (prompteur.word_times) ; au rendu, `cale` les remplace par les vrais."""
    from prompteur import word_times
    teaser = total if teaser is None else teaser
    trouves = trouve([(w, tc + a) for tc, txt in script for w, a, _ in word_times(txt)[0]])
    pb = []
    for k in APPELS:
        ts = trouves.get(k, [])
        if not ts: pb.append(f'{k} : absent du script')
        if len(ts) > 1: pb.append(f'{k} : {len(ts)} fois ({ts}), une seule voulue')
    t0 = {k: ts[0] for k, ts in trouves.items()}
    for k, t in t0.items():
        if t < hook: pb.append(f'{k} à {t} s : dans le hook (avant {hook} s)')
        if t + DUREE > teaser: pb.append(f'{k} à {t} s : déborde sur le teasing (dès {teaser} s)')
    seq = sorted(t0.items(), key=lambda kv: kv[1])
    for (k1, a), (k2, b) in zip(seq, seq[1:]):
        if b - a < gap: pb.append(f'{k1} ({a} s) et {k2} ({b} s) : {b - a:.1f} s d\'écart, il en faut {gap}')
    return t0, pb


def cale(els, words, lead=0.12):
    """Rendu final : chaque Engage démarre là où l'appel est vraiment dit dans la voix posée (words = mots alignés,
    dicts w/t0), quelle que soit la tournure. Rend la liste des appels prévus mais non dits (à signaler)."""
    dits = trouve([(w['w'], w['t0']) for w in words])
    manque = []
    for e in els:
        if isinstance(e, Engage):
            if dits.get(e.kind):
                d = e.t1 - e.t0; e.t0 = max(0.0, dits[e.kind][0] - lead); e.t1 = e.t0 + d
            else:
                manque.append(e.kind)
    return manque


if __name__ == '__main__':   # contrôles : tournures de l'utilisateur, ancien script du jour 8
    import re
    cas = {'share': ["Envoie la vidéo à ton pote", "partage à ton collègue", "partage-la"],
           'like': ["Like", "lâche un cœur", "le p'tit like", "laisse un petit coeur"],
           'follow': ["On s'abonne", "abonne toi", "on oublie pas le p'tit abonnement", "abonne-toi"],
           'save': ["Enregistre la vidéo", "sauvegarde pour pas oublier", "enregistre-la"],
           'comment': ["Réponds en commentaire", "lâche un com", "commente", "dis-le en commentaire"]}
    for k, phrases in cas.items():
        for ph in phrases:
            got = trouve([(w, i) for i, w in enumerate(ph.split())])
            assert list(got) == [k], (ph, got)
    for ph in ["Comment j'ai fait ?", "J'envoie un message", "au cœur du parc", "elle m'a répondu", "je likais pas"]:
        assert not trouve([(w, i) for i, w in enumerate(ph.split())]), ph
    from exemple_j8_script import S1v2
    t0, pb = appels(S1v2, 80.0, teaser=77.6)
    assert any('like' in p and 'follow' in p for p in pb) and not any('absent' in p for p in pb), pb
    bon = [(5.0, "Lâche un cœur si t'as kiffé."), (20.0, "On oublie pas le p'tit abonnement."), (35.0, "Lâche un com."),
           (50.0, "Envoie la vidéo à ton pote."), (65.0, "Sauvegarde pour pas oublier."), (75.0, "Comment j'ai fait ?")]
    assert appels(bon, 85.0)[1] == [], appels(bon, 85.0)[1]
    e = Engage(10, 12.6, 'like')
    assert cale([e], [{'w': 'lâche', 't0': 31.0}, {'w': 'un', 't0': 31.3}, {'w': 'cœur', 't0': 31.5}]) == [] and abs(e.t0 - 30.88) < 1e-6
    print('ok')
