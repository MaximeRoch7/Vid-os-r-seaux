"""Méthode face cam (méthode de la série, avec la voix off seule qui reste disponible) : l'utilisateur se filme en
lisant le prompteur karaoké (prompteur.py) ; il apparaît détouré en bas à gauche pendant sa voix off, et en plein
écran sur le hook. Exemple complet : exemple_j1_facecam.py.

Chaîne :
 1. vo_source(prises) : les fichiers de la prise (souvent 2, limite 400 Mo) -> un seul vo.mkv 30 i/s + vo.wav.
 2. Transcrire vo.wav (voicecut.transcribe), choisir à la main la bonne prise de chaque phrase (les reprises
    « non on recommence » sont écartées), bornes = plages de parole mesurées (voicecut._speech).
    CLIPS = [(src0, src1, cible_montage, texte)] : même découpe pour la voix ET l'image (synchro labiale).
 3. windows(CLIPS, HIDE) : fenêtres d'affichage de la face cam (0,5 s avant / 0,35 s après la parole, jamais de coupe
    dans la parole). HIDE = moments où il est caché (hook en plein écran, son d'origine d'un rush, carte qui occupe
    le bas, moment fort à laisser respirer).
 4. segment(...) : détourage vidéo sans fond vert. Masque de départ BiRefNet portrait (first_mask), puis MatAnyone 2
    (matte) qui suit la personne d'image en image avec une mémoire : alpha fin (cheveux) et stable, sans scintillement.
    Les couleurs des bords sont ensuite nettoyées du fond (decontaminate, pymatting). green_check : planche sur fond
    vert à regarder avant tout usage. Sur CPU (4 cœurs), mesuré : 3,8 s par image 1280x720 pour l'alpha + 1,3 s
    pour les bords ; une fenêtre 540x600 est environ 3 fois plus rapide : compter près d'une heure par minute de face cam.
 5. pose(...) : orientation tête + regard image par image (uniface : RetinaFace + HeadPose + MobileGaze). vis_alpha :
    la face cam disparaît ~0,17 s AVANT qu'il tourne la tête pour lire, et revient quand il est de nouveau face
    caméra (|lacet| > 12° tête ou regard = « regarde ailleurs »).
 6. voix_propre(...) : DeepFilterNet3 puis EQ anti « son de boîte » de la voiture : -4 dB à 250 Hz, +3 dB à 3,5 kHz,
    +3 dB au-dessus de 8 kHz, de-esser, compression douce, pas de porte de bruit.
 7. Éléments FaceCam / FaceHook dans l'overlay, sous-titres au-dessus de la face cam (jamais x < 550 et y > 1100),
    align_words + check_sync + check_voice_intact comme d'habitude.
"""
import os, json, subprocess
import numpy as np
from PIL import Image
from engine import W, H, FPS, DARK, ease_out
from gfx import _paste

PX, PY, PW, PH = 6, 1100, 540, 600          # face cam : bas gauche, tête dans la zone sûre, buste en fondu
CROP = 'crop=1080:1200:0:480,scale=540:600'  # cadrage de la prise (téléphone vertical, tête + buste)
EQ_IPH = 'eq=contrast=1.06:saturation=1.12'


def vo_source(prises, out_mkv, out_wav):
    n = len(prises); ins = sum([['-i', p] for p in prises], [])
    fc = ''.join(f'[{i}:v]fps=30,scale=1080:1920,setsar=1[v{i}];[{i}:a]aresample=48000[a{i}];' for i in range(n))
    fc += ''.join(f'[v{i}][a{i}]' for i in range(n)) + f'concat=n={n}:v=1:a=1[v][a]'
    subprocess.run(['ffmpeg', '-v', 'error', '-y'] + ins + ['-filter_complex', fc, '-map', '[v]', '-map', '[a]',
                    '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', '-c:a', 'pcm_s16le', out_mkv], check=True)
    from voicecut import sans_echo, _dur
    sans_echo(out_mkv, out_wav, [_dur(p) for p in prises])   # écho de la pièce enlevé dès la source


def windows(clips, hide, pre=0.5, post=0.35, bridge=0.9):
    out = [[tg - pre, tg + (s1 - s0) + post, s0 - tg] for s0, s1, tg, *_ in clips]
    sp = [(tg, tg + (s1 - s0)) for s0, s1, tg, *_ in clips]
    for i in range(len(out) - 1):
        if out[i][1] > out[i + 1][0]:
            m = (sp[i][1] + sp[i + 1][0]) / 2; out[i][1] = m; out[i + 1][0] = m
    res = []
    for a, b, off in out:
        for h0, h1 in hide:
            if a < h1 and b > h0:
                if a >= h0 and b <= h1: a = b = None; break
                if a < h0: b = min(b, h0)
                else: a = max(a, h1)
        if a is not None and b - a > 0.3: res.append([a, b, off])
    for i in range(len(res) - 1):
        if res[i + 1][0] - res[i][1] < bridge: res[i][1] = res[i + 1][0]
    return res


def _frames(src_mkv, ss, n, vf, w, h):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{ss:.3f}', '-i', src_mkv, '-frames:v', str(n), '-vf', vf,
                          '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    return [np.frombuffer(raw[i * w * h * 3:(i + 1) * w * h * 3], np.uint8).reshape(h, w, 3) for i in range(len(raw) // (w * h * 3))]


def first_mask(rgb):
    """Masque de départ (image 0) : BiRefNet portrait via rembg, binaire 0/255."""
    from rembg import new_session, remove
    m = remove(Image.fromarray(rgb), session=new_session('birefnet-portrait'), only_mask=True)
    return np.where(np.array(m) > 127, 255, 0).astype(np.uint8)


def matte(frames, max_size=720, warmup=10, mask=None):
    """Alpha (0..1, float32) de chaque image avec MatAnyone 2 : mémoire temporelle (bords stables d'une image
    à l'autre, pas de scintillement), cheveux et contours fins gardés. Masque de départ (0/255, taille de l'image) :
    mask, sinon first_mask(frames[0]) ; un masque corrigé à la main se passe ici."""
    import torch, torch.nn.functional as F
    from matanyone2 import MatAnyone2, InferenceCore
    from matanyone2.utils.inference_utils import gen_dilate, gen_erosion
    torch.set_num_threads(os.cpu_count() or 4)
    proc = InferenceCore(MatAnyone2.from_pretrained('PeiqingYang/MatAnyone2'), device='cpu')
    h, w = frames[0].shape[:2]; sc = min(1.0, max_size / min(h, w)); nh, nw = int(h * sc), int(w * sc)
    def tens(rgb):
        t = torch.from_numpy(np.ascontiguousarray(rgb)).permute(2, 0, 1).float()[None]
        return (F.interpolate(t, size=(nh, nw), mode='area')[0] if sc < 1 else t[0]) / 255.0
    m = gen_erosion(gen_dilate(first_mask(frames[0]) if mask is None else mask, 10, 10), 10, 10)
    m = torch.from_numpy(m).float()
    m = F.interpolate(m[None, None], size=(nh, nw), mode='nearest')[0, 0]
    out = []
    with torch.inference_mode():
        x0 = tens(frames[0])
        proc.step(x0, m, objects=[1]); proc.step(x0, first_frame_pred=True)
        for _ in range(warmup):                      # l'image 0 répétée stabilise la mémoire (comme process_video)
            proc.step(x0, first_frame_pred=True)
        for i, f in enumerate(frames):
            p = proc.step(x0 if i == 0 else tens(f), first_frame_pred=(i == 0))
            a = proc.output_prob_to_mask(p)
            a = F.interpolate(a[None, None].float(), size=(h, w), mode='bilinear', align_corners=False)[0, 0]
            out.append(a.clamp(0, 1).numpy().astype(np.float32))
    return out


def decontaminate(rgb, alpha):
    """Couleur du premier plan sans le fond qui bave sur les bords (cheveux, épaules) : pymatting, multi-niveaux."""
    from pymatting import estimate_foreground_ml
    fg = estimate_foreground_ml(rgb.astype(np.float64) / 255.0, alpha.astype(np.float64))
    return (np.clip(fg, 0, 1) * 255).astype(np.uint8)


def segment(src_mkv, facedir, wins, hook=None, method='matanyone2'):
    """Images RGBA détourées : facedir/wKK/NNNN.png (540x600) et facedir/hook/NNNN.png (1080x1920).
    method='matanyone2' (par défaut : alpha vidéo + couleurs des bords nettoyées) ; 'rembg' : ancien détourage
    u2net image par image, de secours seulement (bords moins propres, scintillement possible)."""
    if method == 'rembg':
        from rembg import new_session, remove
        sess = new_session('u2net_human_seg')
        def mask(rgb, size):
            im = Image.fromarray(rgb).resize(size)
            return np.array(remove(im, session=sess, only_mask=True).resize((rgb.shape[1], rgb.shape[0]), Image.BILINEAR), np.float32)
    def job(name, ss, n, vf, w, h, msize):
        d = f'{facedir}/{name}'; os.makedirs(d, exist_ok=True)
        if os.path.exists(d + '/done'): return
        fr = _frames(src_mkv, ss, n, vf, w, h)
        if method == 'rembg':
            ms = {i: mask(fr[i], msize) for i in range(0, len(fr), 2)}
            ms.setdefault(len(fr) - 1, mask(fr[-1], msize))
            for i, f in enumerate(fr):
                m = ms[i] if i in ms else (ms[i - 1] + ms[min(k for k in ms if k > i)]) / 2
                Image.fromarray(np.dstack([f, m.astype(np.uint8)])).save(f'{d}/{i:04d}.png', compress_level=1)
        else:
            for i, (f, a) in enumerate(zip(fr, matte(fr, max_size=max(msize)))):
                a8 = (a * 255).round().astype(np.uint8)
                Image.fromarray(np.dstack([decontaminate(f, a), a8])).save(f'{d}/{i:04d}.png', compress_level=1)
        open(d + '/done', 'w').write(str(len(fr)))
    if hook:   # (t0, t1, src_du_debut)
        job('hook', hook[2], round((hook[1] - hook[0]) * 30) + 2, f'fps=30,{EQ_IPH}', 1080, 1920, (540, 960))
    for k, (a, b, off) in enumerate(wins):
        job(f'w{k:02d}', a + off, round((b - a) * 30) + 2, f'fps=30,{EQ_IPH},{CROP}', 540, 600, (540, 600))


def green_check(facedir, out_jpg, every=15):
    """Planche de contrôle : images détourées sur fond vert vif (un résidu de fond, de siège ou de sac s'y voit)."""
    import glob
    ims = []
    for d in sorted(glob.glob(facedir + '/*/')):
        for p in sorted(glob.glob(d + '*.png'))[::every]:
            im = Image.open(p).convert('RGBA'); im.thumbnail((270, 480))
            g = Image.new('RGB', im.size, (0, 255, 0)); g.paste(im, (0, 0), im); ims.append(g)
    cw, ch = max(i.width for i in ims), max(i.height for i in ims)
    cols = min(8, len(ims)); rows = (len(ims) + cols - 1) // cols
    sheet = Image.new('RGB', (cw * cols, ch * rows), 'white')
    for i, im in enumerate(ims): sheet.paste(im, ((i % cols) * cw, (i // cols) * ch))
    sheet.save(out_jpg, quality=85)
    return out_jpg


def pose(facedir, out_json):
    """Lacet de la tête et du regard (degrés) par image : (yaw_tête, pitch_tête, yaw_regard, pitch_regard)."""
    import cv2, glob, uniface
    det, hp, gz = uniface.RetinaFace(), uniface.HeadPose(), uniface.MobileGaze()
    res = {}
    for d in sorted(glob.glob(facedir + '/*')):
        rows = []
        for p in sorted(glob.glob(d + '/*.png')):
            im = cv2.imread(p, cv2.IMREAD_UNCHANGED)[..., :3]
            if im.shape[0] > 1000: im = cv2.resize(im, (540, 960))
            fs = det.detect(im)
            if not fs: rows.append(None); continue
            x1, y1, x2, y2 = map(int, fs[0].bbox[:4]); c = im[max(0, y1):y2, max(0, x1):x2]
            a, g = hp.estimate(c), gz.estimate(c)
            rows.append((a.yaw, a.pitch, float(g.yaw) * 57.3, float(g.pitch) * 57.3))
        res[os.path.basename(d)] = rows
    json.dump(res, open(out_json, 'w'))
    return res


def away_flags(rows, lim=12):
    a = [r is None or abs(r[0]) > lim or abs(r[2]) > lim for r in rows]
    out, i = a[:], 0
    while i < len(a):                      # 1 ou 2 images isolées = bruit de mesure
        if a[i]:
            j = i
            while j < len(a) and a[j]: j += 1
            if j - i < 3: out[i:j] = [False] * (j - i)
            i = j
        else: i += 1
    return out


def vis_alpha(rows, before=5, after=2, fade=4):
    aw = away_flags(rows); n = len(aw)
    vis = [not any(aw[max(0, i - after):min(n, i + before + 1)]) for i in range(n)]
    al = []
    for i in range(n):
        if not vis[i]: al.append(0.0); continue
        d = min([abs(i - j) for j in range(max(0, i - fade), min(n, i + fade + 1)) if not vis[j]] or [fade])
        al.append(min(1.0, d / fade))
    return al


def voix_propre(raw_wav, out_wav, total, dfn_dir='/root/dfmodels/DeepFilterNet3'):
    """raw_wav : la voix déjà posée (morceaux aux bons timecodes), 48 kHz."""
    import soundfile as sf, torch
    from df.enhance import enhance, init_df
    m, st, _ = init_df(model_base_dir=dfn_dir)
    x, sr = sf.read(raw_wav); x = x if x.ndim == 1 else x.mean(1)
    e = enhance(m, st, torch.from_numpy(x.astype(np.float32))[None])
    tmp = out_wav + '.df.wav'; sf.write(tmp, e[0].numpy(), sr)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-af',
                    'highpass=f=90,equalizer=f=250:t=o:w=1.3:g=-4,equalizer=f=3500:t=o:w=1.2:g=3,highshelf=f=8000:g=3,'
                    'deesser=i=0.4,acompressor=threshold=-22dB:ratio=2.5:attack=8:release=120:makeup=2,apad=pad_dur=5,'
                    'loudnorm=I=-16:TP=-2:LRA=9', '-ar', '48000', '-ac', '2', tmp + '2.wav'], check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp + '2.wav', '-t', f'{total:.3f}', out_wav], check=True)


class FaceCam:
    """Face cam détourée en bas à gauche ; disparaît quand il regarde ailleurs (pose)."""
    def __init__(self, facedir, wins, posed):
        self.dir, self.win = facedir, wins
        self.cont = {k for k in range(1, len(wins)) if abs(wins[k][0] - wins[k - 1][1]) < 1e-6}
        self.al = {f'w{k:02d}': vis_alpha(posed[f'w{k:02d}']) for k in range(len(wins))}
        m = np.ones((PH, PW), np.float32); m[PH - 150:, :] *= np.linspace(1, 0, 150)[:, None]; self.fade = m

    def draw(self, base, t):
        for k, (a, b, _) in enumerate(self.win):
            if a <= t < b: break
        else: return
        name = f'w{k:02d}'; i = int(round((t - a) * FPS)); p = f'{self.dir}/{name}/{i:04d}.png'
        if not os.path.exists(p):
            n = len([f for f in os.listdir(f'{self.dir}/{name}') if f.endswith('.png')]); p = f'{self.dir}/{name}/{n - 1:04d}.png'
        arr = np.array(Image.open(p).convert('RGBA'), np.float32); arr[..., 3] *= self.fade
        fin = 1.0 if k in self.cont else min(1, (t - a) / 0.2)
        fout = 1.0 if (k + 1) in self.cont else min(1, (b - t) / 0.2)
        va = self.al[name]; al = max(0, min(fin, fout)) * va[min(i, len(va) - 1)]
        if al <= 0: return
        dy = 0 if k in self.cont else int(30 * (1 - ease_out(min(1, (t - a) / 0.25))))
        _paste(base, Image.fromarray(arr.astype(np.uint8)), PX, PY + dy, al)


class FaceHook:
    """Hook : lui en plein écran, détouré, sur le rush assombri (zoom avant léger). freeze = dernière image face caméra."""
    def __init__(self, facedir, t0, t1, freeze=None):
        self.dir, self.t0, self.t1, self.freeze = facedir, t0, t1, freeze

    def draw(self, base, t):
        if not (self.t0 <= t < self.t1): return
        a = min(1, (self.t1 - t) / 0.15)
        n = len([f for f in os.listdir(f'{self.dir}/hook') if f.endswith('.png')])
        i = min(int(round((t - self.t0) * FPS)), self.freeze if self.freeze is not None else n - 1, n - 1)
        im = Image.open(f'{self.dir}/hook/{i:04d}.png').convert('RGBA')
        s = 1.0 + 0.05 * (t - self.t0) / (self.t1 - self.t0)
        im = im.resize((int(W * s), int(H * s)), Image.BILINEAR)
        _paste(base, Image.new('RGBA', (W, H), DARK + (175,)), 0, 0, a)
        _paste(base, im, (W - im.width) / 2, H - im.height + 40, a)
