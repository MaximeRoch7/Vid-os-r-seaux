"""Moteur de montage local : ffmpeg + PIL. 1080x1920, 30 fps."""
import subprocess, os, math, json, random
from PIL import Image, ImageOps, ImageDraw, ImageFont, ImageFilter
try:   # photos iPhone en HEIC : lisibles par tout le kit (PIL) dès qu'engine est importé
    import pillow_heif; pillow_heif.register_heif_opener()
except ImportError:
    pass

W, H, FPS = 1080, 1920, 30
# Chemins : tout part de l'emplacement du repo, sauf ce qu'installe installer.sh (/root/...)
KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # kit/
REPO = os.path.dirname(KIT)
SONS = os.path.join(KIT, 'sons')                    # sons réels CC0 du kit
TRAVAIL = os.path.join(REPO, 'travail')             # copies de travail, hors git
RUSHES = os.path.join(REPO, 'rushes')               # rushes téléchargés, hors git
SFX = os.path.join(TRAVAIL, 'sfx')                  # bruitages earshot rendus à la demande (sfx_path)
WHISPER = '/root/models/ggml-large-v3-turbo-q8_0.bin'
WHISPER_SMALL = '/root/models/ggml-small-q8_0.bin'
# DA « Boussole » : toutes les couleurs et polices du kit viennent d'ici
_FD = '/usr/share/fonts/truetype/google-fonts/'
FONT_B = _FD + 'BarlowCondensed-ExtraBold.ttf'   # titres, chiffres, sous-titres
FONT_M = _FD + 'Barlow-SemiBold.ttf'             # libellés, pastilles
FONT_R = _FD + 'Barlow-Regular.ttf'
ACCENT = (255, 122, 61)    # mandarine #FF7A3D : mot actif, chiffres, accents
DARK = (24, 22, 20)        # encre #181614 : pastilles (80 %), contours
WHITE = (255, 250, 242)    # coquille #FFFAF2 : titres, sous-titres
OCEAN = (19, 78, 94)       # lagon #134E5E : mer des cartes
SAND = (205, 214, 184)     # eucalyptus pâle #CDD6B8 : terres
PAPER = (247, 241, 231)    # papier #F7F1E7 : cartes, tirages
SEA_LIGHT = (150, 200, 205)   # étiquettes de mer, reflets
LAND_EDGE = (118, 130, 98)    # contour des terres
_fc = {}


def font(path, size):
    k = (path, size)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(path, size)
    return _fc[k]


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(' '.join(cmd)[:400] + '\n' + r.stderr[-2000:])


def sfx_path(sid, lib=SFX):
    """Wav d'un son de la banque earshot ('cut_hit/punch') ; rendu par `earshot sfx render` s'il manque.
    Un chemin de fichier existant (son propre à un élément, ex. Engage.sfx) est rendu tel quel."""
    if os.path.isfile(sid):
        return sid
    p = os.path.join(lib, sid.replace('/', '_') + '.wav')
    if not os.path.exists(p):
        os.makedirs(lib, exist_ok=True)
        run(['earshot', 'sfx', 'render', sid, '-o', p])
    return p


def plan(segs, trans, targets, total):
    """targets : début voulu de chaque segment ; fixe s['dur'] et rend les transitions [(type, durée)]."""
    tr = [(t, 1 / FPS if t == 'cut' else d) for t, d in trans]
    for i, s in enumerate(segs):
        end = targets[i + 1] + tr[i][1] if i + 1 < len(segs) else total
        s['dur'] = round(end - targets[i], 3)
    return tr


def ease_out(x):
    x = max(0, min(1, x)); return 1 - (1 - x) ** 3


def ease_io(x):
    x = max(0, min(1, x)); return 3 * x * x - 2 * x * x * x


def load(path, crop=None):
    im = ImageOps.exif_transpose(Image.open(path)).convert('RGB')
    if crop:  # fractions l,t,r,b
        w, h = im.size
        im = im.crop((int(crop[0] * w), int(crop[1] * h), int(crop[2] * w), int(crop[3] * h)))
    return im


# ---------------- segments de base ----------------

def seg_video(out, src, ss, dur, speed=1.0, gain=1.0, mute=False, eq=None, focus=0.5, zoom=1.0, focusy=0.5):
    vf = [f"setpts=PTS/{speed}" if speed != 1 else None,
          f"scale={int(1080*zoom)//2*2}:{int(1920*zoom)//2*2}:force_original_aspect_ratio=increase",
          f"crop=1080:1920:(iw-1080)*{focus}:(ih-1920)*{focusy}",
          eq, f"fps={FPS}", "format=yuv420p"]
    vf = ','.join(x for x in vf if x)
    has_audio = bool(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'a', '-show_entries',
                                     'stream=index', '-of', 'csv=p=0', src], capture_output=True, text=True).stdout.strip())
    run(['ffmpeg', '-y', '-v', 'error', '-ss', str(ss), '-t', str(dur * speed), '-i', src, '-vf', vf,
         '-an', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', out + '.mp4'])
    if has_audio and not mute:
        af = []
        t = speed
        while t > 2.0:
            af.append('atempo=2.0'); t /= 2
        if t != 1:
            af.append(f'atempo={t}')
        af.append(f'volume={gain}')
        run(['ffmpeg', '-y', '-v', 'error', '-ss', str(ss), '-t', str(dur * speed), '-i', src, '-vn',
             '-af', ','.join(af), '-ac', '2', '-ar', '48000', out + '.wav'])
        return True
    return False


def _pipe(out, frames_iter, n):
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                          '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17',
                          '-pix_fmt', 'yuv420p', out + '.mp4'], stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(frames_iter(i).tobytes())
    p.stdin.close(); p.wait()


def seg_photo(out, src, dur, move='in', crop=None, amount=0.12, focus=(0.5, 0.5)):
    """Photo verticale plein cadre, mouvement de caméra lent."""
    im = load(src, crop)
    iw, ih = im.size
    # cadre de base au ratio 9:16 qui couvre l'image
    r = W / H
    if iw / ih > r:
        bh = ih; bw = ih * r
    else:
        bw = iw; bh = iw / r
    n = int(round(dur * FPS))

    def frame(i):
        x = ease_io(i / max(1, n - 1))
        if move == 'in':
            z = 1 + amount * x; dx = dy = 0
        elif move == 'out':
            z = 1 + amount * (1 - x); dx = dy = 0
        elif move == 'up':
            z = 1 + amount; dx = 0; dy = (0.5 - x)
        elif move == 'down':
            z = 1 + amount; dx = 0; dy = (x - 0.5)
        elif move == 'left':
            z = 1 + amount; dx = (0.5 - x); dy = 0
        else:  # right
            z = 1 + amount; dx = (x - 0.5); dy = 0
        cw, ch = bw / z, bh / z
        cx = iw * focus[0] + dx * (bw - cw); cy = ih * focus[1] + dy * (bh - ch)
        cx = min(max(cx, cw / 2), iw - cw / 2); cy = min(max(cy, ch / 2), ih - ch / 2)
        return im.resize((W, H), Image.BICUBIC, box=(cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2))
    _pipe(out, frame, n)
    return False


def seg_pano(out, src, dur, direction=1, crop=None):
    """Photo horizontale : traversée de gauche à droite en plein cadre vertical."""
    im = load(src, crop)
    iw, ih = im.size
    ch = ih; cw = ih * W / H
    n = int(round(dur * FPS))

    def frame(i):
        x = ease_io(i / max(1, n - 1))
        if direction < 0: x = 1 - x
        x0 = x * (iw - cw)
        return im.resize((W, H), Image.BICUBIC, box=(x0, 0, x0 + cw, ch))
    _pipe(out, frame, n)
    return False


def seg_card(out, src, dur, crop=None, tilt=-2.5, bg_src=None):
    """Photo horizontale dans un cadre blanc, sur fond flouté, léger zoom."""
    im = load(src, crop)
    bg = load(bg_src or src)
    bw, bh = bg.size
    s = max(W / bw, H / bh)
    bg = bg.resize((int(bw * s) + 1, int(bh * s) + 1)).crop((0, 0, W, H))
    bg = bg.filter(ImageFilter.GaussianBlur(40))
    bg = Image.blend(bg, Image.new('RGB', (W, H), (0, 0, 0)), 0.35)
    iw, ih = im.size
    cw = 940; chh = int(cw * ih / iw)
    card = Image.new('RGB', (cw + 36, chh + 36), (250, 248, 242))
    card.paste(im.resize((cw, chh), Image.LANCZOS), (18, 18))
    shadow = Image.new('RGBA', (card.width + 80, card.height + 80), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rectangle((40, 50, 40 + card.width, 50 + card.height), fill=(0, 0, 0, 150))
    shadow = shadow.filter(ImageFilter.GaussianBlur(18))
    n = int(round(dur * FPS))

    def frame(i):
        x = ease_out(min(1, i / (0.5 * FPS)))
        y = i / max(1, n - 1)
        z = 0.92 + 0.08 * x + 0.04 * y
        c = card.resize((int(card.width * z), int(card.height * z)), Image.BICUBIC).convert('RGBA')
        c = c.rotate(tilt * (1 - 0.4 * y), expand=True, resample=Image.BICUBIC)
        f = bg.copy()
        sh = shadow.resize((int(shadow.width * z), int(shadow.height * z)))
        f.paste(sh, ((W - sh.width) // 2, (H - sh.height) // 2 + 10), sh)
        f.paste(c, ((W - c.width) // 2, (H - c.height) // 2 - int(30 * (1 - x))), c)
        return f
    _pipe(out, frame, n)
    return False


# ---------------- assemblage ----------------

def assemble(segs, trans, workdir, out):
    """segs: liste de dict(name, dur, audio, afade). trans: liste (type, durée) entre segments."""
    inputs = []
    for s in segs:
        inputs += ['-i', os.path.join(workdir, s['name'] + '.mp4')]
    fc = []
    starts = [0.0]
    cur = '[0:v]'
    acc = segs[0]['dur']
    for i in range(1, len(segs)):
        tt, td = trans[i - 1]
        off = acc - td
        starts.append(off)
        lab = f'[x{i}]'
        if tt == 'cut':
            td = 1 / FPS; off = acc - td; starts[-1] = off
            tt = 'fade'
        fc.append(f'{cur}[{i}:v]xfade=transition={tt}:duration={td:.3f}:offset={off:.3f}{lab}')
        cur = lab
        acc = off + segs[i]['dur']
    total = acc
    fc.append(f'{cur}format=yuv420p[vout]')
    run(['ffmpeg', '-y', '-v', 'error'] + inputs + ['-filter_complex', ';'.join(fc), '-map', '[vout]',
         '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', os.path.join(workdir, 'base.mp4')])
    # audio d'ambiance
    ain = []; af = []; k = 0
    for s, st in zip(segs, starts):
        wav = os.path.join(workdir, s['name'] + '.wav')
        if s.get('audio') and os.path.exists(wav):
            ain += ['-i', wav]
            d = s['dur']
            af.append(f'[{k}:a]afade=t=in:d=0.35,afade=t=out:st={max(0, d - 0.45):.3f}:d=0.45,'
                      f'adelay={int(st * 1000)}|{int(st * 1000)}[a{k}]')
            k += 1
    if k:
        af.append(''.join(f'[a{j}]' for j in range(k)) + f'amix=inputs={k}:normalize=0,'
                  f'apad=whole_dur={total:.3f},atrim=0:{total:.3f}[aout]')
        run(['ffmpeg', '-y', '-v', 'error'] + ain + ['-filter_complex', ';'.join(af), '-map', '[aout]',
             '-ar', '48000', '-ac', '2', os.path.join(workdir, 'amb.wav')])
    else:
        run(['ffmpeg', '-y', '-v', 'error', '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo', '-t', str(total),
             os.path.join(workdir, 'amb.wav')])
    return starts, total


def finalize(workdir, overlay_fn, total, out, extra_audio=None):
    n = int(round(total * FPS))
    cmd = ['ffmpeg', '-y', '-v', 'error', '-i', os.path.join(workdir, 'base.mp4'),
           '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
           '-i', os.path.join(workdir, 'amb.wav'),
           '-filter_complex', '[0:v][1:v]overlay=0:0:format=auto,format=yuv420p[v];'
           '[2:a]loudnorm=I=-20:TP=-2:LRA=11[a]',
           '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18',
           '-profile:v', 'high', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-t', f'{total:.3f}', out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(overlay_fn(i / FPS).tobytes())
    p.stdin.close(); p.wait()
    if p.returncode:
        raise RuntimeError('finalize failed')


def finalize_vo(workdir, overlay_fn, total, out, voice, amb_gain=0.8):
    n = int(round(total * FPS))
    fc = ('[3:a]highpass=f=80,afftdn=nf=-25,acompressor=threshold=-22dB:ratio=3:attack=5:release=120:makeup=2,'
          f'loudnorm=I=-16:TP=-2,apad=whole_dur={total:.3f},atrim=0:{total:.3f},asplit=2[vo][sc];'
          f'[2:a]volume={amb_gain}[amb];[amb][sc]sidechaincompress=threshold=0.02:ratio=8:attack=20:release=400[ambd];'
          '[vo][ambd]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[a];'
          '[0:v][1:v]overlay=0:0:format=auto,format=yuv420p[v]')
    cmd = ['ffmpeg', '-y', '-v', 'error', '-i', os.path.join(workdir, 'base.mp4'),
           '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
           '-i', os.path.join(workdir, 'amb.wav'), '-i', voice,
           '-filter_complex', fc, '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-preset', 'slow', '-crf', '20',
           '-maxrate', '8500k', '-bufsize', '17M', '-profile:v', 'high', '-level:v', '4.1', '-g', '60',
           '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709',
           '-c:a', 'aac', '-b:a', '192k', '-ac', '2', '-ar', '48000', '-movflags', '+faststart',
           '-t', f'{total:.3f}', out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(overlay_fn(i / FPS).tobytes())
    p.stdin.close(); p.wait()
    if p.returncode: raise RuntimeError('finalize_vo failed')
