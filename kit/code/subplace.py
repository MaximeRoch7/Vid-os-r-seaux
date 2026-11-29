"""Placement des sous-titres : jamais sur un élément important de l'image.

Règle de l'utilisateur : les sous-titres ne doivent pas cacher une écriture, un panneau, ni un
élément important du décor (sujet, animal, monument, horizon remarquable…). Ils vont dans une zone
qui a peu d'importance (ciel uni, route, bitume, végétation uniforme, eau calme).

Outils : opencv-python et rapidocr_onnxruntime (pip, gratuits, rien à télécharger d'autre).

Méthode, plan par plan (la position ne change qu'aux coupes, jamais au milieu d'un plan) :
  1. 3 images du plan SANS incrustations (base.mp4) ;
  2. pour chaque bande candidate (hauteur 170 px, x 90 à 990, dans la zone sûre y 330 à 1420),
     score d'importance = écritures probables (régions MSER alignées, contours forts) + saillance
     (résidu spectral) + chevauchement avec les incrustations du kit actives à ce moment ;
  3. on garde la bande la moins importante, avec une préférence pour le centre (y 960) puis pour
     la position du plan précédent (stabilité de lecture) ;
  4. planche de contrôle À REGARDER, OBLIGATOIRE : chaque plan avec sa bande choisie. Le calcul
     repère bien les écritures (OCR) et les zones chargées, mais PAS les sujets (un chien, un
     camion, une tour d'horloge) : tout plan où la bande touche un sujet, un panneau ou une
     écriture reçoit une position imposée (overrides), puis la planche est refaite.
     Testé sur le jour 6 : panneaux tous évités ; chien, road train et tour d'horloge à corriger
     à la main.

    from subplace import plan_positions, contact_sheet
    pos = plan_positions('work/base.mp4', starts, durs, overlay_boxes=boxes)   # [(t0, t1, y)]
    contact_sheet('work/base.mp4', pos, 'frames/sous_titres.jpg')               # à regarder
    yfn = lambda t: next((y for a, b, y in pos if a <= t < b), 960)
"""
import subprocess, numpy as np, cv2

CANDS = [430, 600, 780, 960, 1140, 1330]   # centres de bande (le kit descend aussi à 1330 sous les cartes)
BAND_H, X0, X1 = 170, 90, 990


def _frame(video, t):
    p = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', video, '-frames:v', '1',
                        '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
    return np.frombuffer(p, np.uint8).reshape(1920, 1080, 3) if len(p) == 1920 * 1080 * 3 else None


def _saliency(img):
    g = cv2.resize(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), (128, 228)).astype(np.float32)
    F = np.fft.fft2(g); la = np.log(np.abs(F) + 1e-6); ph = np.angle(F)
    sr = la - cv2.blur(la, (3, 3))
    s = np.abs(np.fft.ifft2(np.exp(sr + 1j * ph))) ** 2
    s = cv2.GaussianBlur(s, (9, 9), 2.5); s = s / (s.max() + 1e-9)
    return cv2.resize(s, (1080, 1920))


_OCR = None


def _ocr_boxes(img):
    """Vraie détection d'écritures (RapidOCR, gratuit, modèles inclus dans le paquet pip
    rapidocr_onnxruntime). Retourne [(x0, y0, x1, y1)]."""
    global _OCR
    try:
        if _OCR is None:
            from rapidocr_onnxruntime import RapidOCR
            _OCR = RapidOCR()
        r, _ = _OCR(img, use_det=True, use_cls=False, use_rec=False)
    except Exception:
        return None
    out = []
    for item in r or []:
        pts = item[0] if isinstance(item[0], list) and isinstance(item[0][0], list) else item
        xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
        out.append((int(min(xs)), int(min(ys)), int(max(xs)), int(max(ys))))
    return out


def _text_map(img):
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    m = np.zeros(g.shape, np.float32)
    boxes = _ocr_boxes(img)
    if boxes is not None:
        ocr = np.zeros(g.shape, np.float32)
        for x0, y0, x1, y1 in boxes:                 # écriture détectée + marge de 40 px
            ocr[max(0, y0 - 40):y1 + 40, max(0, x0 - 40):x1 + 40] = 1.0
    else:
        ocr = None
    mser = cv2.MSER_create(5, 60, 6000)
    regs, boxes = mser.detectRegions(g)
    for x, y, w, h in boxes:                      # formes de lettres : petites, plus hautes que larges ou carrées
        if 12 <= h <= 140 and 0.15 <= w / max(h, 1) <= 1.4:
            m[y:y + h, x:x + w] += 1
    m = cv2.boxFilter(m, -1, (61, 31))            # des lettres alignées = une écriture
    e = cv2.Canny(g, 120, 240).astype(np.float32) / 255
    e = cv2.boxFilter(e, -1, (41, 41))
    t = 0.7 * m / (m.max() + 1e-9) + 0.3 * e / (e.max() + 1e-9)
    if ocr is not None:
        t = 0.25 * t + 3.0 * ocr                      # une écriture détectée exclut la bande
    return t


def _texture(img):
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32)
    m = cv2.blur(g, (15, 15)); v = cv2.blur(g * g, (15, 15)) - m * m
    return np.sqrt(np.maximum(v, 0)) / 25.0          # ~0 ciel/eau calme, ~1 et plus : détails, bâti


def band_scores(img, boxes=()):
    sal, txt, tex = _saliency(img), _text_map(img), _texture(img)
    out = {}
    for y in CANDS:
        a, b = y - BAND_H // 2, y + BAND_H // 2
        # le pire endroit de la bande compte autant que la moyenne : une horloge ou un panneau
        # au milieu d'un ciel vide doit faire fuir la bande
        tb = tex[a:b, X0:X1]; cols = tb.mean(axis=0)
        t_score = 0.5 * float(tb.mean()) + 0.5 * float(np.percentile(cols, 95))
        tx = txt[a:b, X0:X1]
        s = (1.6 * float(tx.mean()) + 1.6 * float(np.percentile(tx, 98))   # une seule écriture suffit à exclure
             + 1.6 * float(sal[a:b, X0:X1].mean()) + 0.5 * t_score)
        for (bx0, by0, bx1, by1) in boxes:        # incrustations du kit à ce moment
            ov = max(0, min(b, by1) - max(a, by0)) * max(0, min(X1, bx1) - max(X0, bx0))
            s += 4.0 * ov / (BAND_H * (X1 - X0))
        out[y] = s
    return out


def plan_positions(video, starts, durs, overlay_boxes=None, overrides=None, prefer=960):
    """starts/durs : début et durée de chaque plan. overlay_boxes(t) -> [(x0,y0,x1,y1)] des
    incrustations actives. overrides : {index_plan: y imposé}. Retourne [(t0, t1, y)]."""
    res, prev = [], prefer
    for i, (t0, d) in enumerate(zip(starts, durs)):
        if overrides and i in overrides:
            y = overrides[i]
        else:
            tot = {y: 0.0 for y in CANDS}
            for k in (0.2, 0.5, 0.8):
                t = t0 + d * k; img = _frame(video, t)
                if img is None: continue
                sc = band_scores(img, overlay_boxes(t) if overlay_boxes else ())
                for y in CANDS: tot[y] += sc[y] / 3
            best = min(tot.values())
            # préférence : centre, puis position précédente, si elles ne sont pas nettement plus chargées
            y = min(tot, key=tot.get)
            for cand in (prefer, prev):
                if cand in tot and tot[cand] <= best + 0.05: y = cand; break   # une position imposée hors bandes (ex. 1380) est acceptée
        res.append((t0, t0 + d, y)); prev = y
    return res


def contact_sheet(video, pos, out, cols=8):
    """Planche de contrôle : une image par plan, bande des sous-titres en jaune."""
    tiles = []
    for t0, t1, y in pos:
        img = _frame(video, (t0 + t1) / 2)
        if img is None: continue
        img = img.copy()
        cv2.rectangle(img, (X0, y - BAND_H // 2), (X1, y + BAND_H // 2), (69, 200, 255), 8)
        tiles.append(cv2.resize(img, (180, 320)))
    while len(tiles) % cols: tiles.append(np.zeros((320, 180, 3), np.uint8))
    rows = [np.hstack(tiles[i:i + cols]) for i in range(0, len(tiles), cols)]
    cv2.imwrite(out, np.vstack(rows))
