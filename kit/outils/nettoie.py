#!/usr/bin/env python3
"""Nettoie les métadonnées des fichiers livrés, sans réencoder, puis vérifie. Original gardé dans _raw/ à côté.
Usage : python3 kit/outils/nettoie.py FICHIER...        (python3 kit/outils/nettoie.py --test pour l'autocontrôle)
Un fichier qui se déclare fait par IA (C2PA, XMP, AIGC) n'est pas nettoyé : il est signalé, code de sortie 1."""
import json, os, re, shutil, subprocess, sys, tempfile, unicodedata

AV = {'.mp4', '.mov', '.m4a', '.wav', '.mp3'}
IMG = {'.jpg', '.jpeg', '.png'}
TXT = {'.txt', '.md', '.srt', '.vtt', '.html'}
IA = re.compile(rb'trainedAlgorithmicMedia|TC260:AIGC|"AIGC"|Made with Google AI', re.I)
RESTE = re.compile(r'comment|artist|author|creator|software|encoder|description|xmp|iptc|jumbf|c2pa|gps|'
                   r'(create|creation|modify|datetime).*', re.I)
# invisibles sans rôle ; l'espace insécable (typographie française) et U+FE0F (emoji) restent
INVISIBLES = re.compile('[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f\u00ad\u180e\u200b\u200c\u200e\u200f\u202a-\u202e\u2060-\u2064\u2066-\u206f\ufeff]')
JOINT = re.compile('(?<![\U0001F000-\U0001FAFF\u2190-\u2bff\ufe0f])\u200d|\u200d(?![\U0001F000-\U0001FAFF\u2190-\u2bff])')
BALISES = re.compile('(\U0001F3F4[\U000E0020-\U000E007F]+)|[\U000E0000-\U000E007F]')  # gardées dans les drapeaux régionaux


def run(*c):
    r = subprocess.run(c, capture_output=True, text=True)
    if r.returncode: raise RuntimeError(f'{c[0]} : {r.stderr.strip()[-400:]}')
    return r.stdout


def tags(f):
    d = json.loads(run('exiftool', '-j', '-G1', '-a', f))[0]
    return {k: v for k, v in d.items() if k.split(':')[0] not in ('SourceFile', 'System', 'ExifTool')}


def flux(f):
    """Empreinte des paquets de chaque piste image et son : identique avant et après = aucune perte."""
    return run('ffmpeg', '-v', 'error', '-i', f, '-map', '0:v?', '-map', '0:a?', '-c', 'copy', '-f', 'streamhash', '-')


def texte(s):
    s = BALISES.sub(lambda m: m[1] or '', JOINT.sub('', INVISIBLES.sub('', s)))
    return unicodedata.normalize('NFC', s)


def suspects(t):
    return {k: v for k, v in t.items() if RESTE.fullmatch(k.split(':')[1]) or RESTE.match(k.split(':')[0])
            if str(v) not in ('', '0000:00:00 00:00:00')}


def nettoie(f):
    ext = os.path.splitext(f)[1].lower()
    if ext not in AV | IMG | TXT | {'.pdf'}: raise ValueError(f'type non géré : {ext}')
    raw = os.path.join(os.path.dirname(os.path.abspath(f)), '_raw', os.path.basename(f))
    tmp = os.path.join(os.path.dirname(os.path.abspath(f)), '_propre_' + os.path.basename(f))
    try:
        if ext in TXT:
            avant = open(f, encoding='utf-8', newline='').read()
            apres = texte(avant)
            open(tmp, 'w', encoding='utf-8', newline='').write(apres)
            bilan = f'{len(avant) - len(apres)} caractère(s) invisible(s) retiré(s), UTF-8 sans BOM'
        else:
            t0 = tags(f)
            if IA.search(open(f, 'rb').read()) or IA.search(json.dumps(t0).encode()):
                raise ValueError('marque de provenance IA : non nettoyé, à déclarer sur la plateforme')
            if ext in AV:
                run('ffmpeg', '-v', 'error', '-y', '-i', f, '-map', '0:v?', '-map', '0:a?', '-map_metadata', '-1',
                    '-map_chapters', '-1', '-fflags', '+bitexact', '-flags:v', '+bitexact', '-flags:a', '+bitexact',
                    '-c', 'copy', *(['-movflags', '+faststart'] if ext in ('.mp4', '.mov', '.m4a') else []), tmp)
                assert flux(f) == flux(tmp), 'image ou son modifié par le nettoyage'
            elif ext in IMG:  # le profil couleur et l'orientation changent l'affichage : gardés
                shutil.copy(f, tmp)
                run('exiftool', '-q', '-all=', '--icc_profile:all', '-tagsfromfile', '@', '-orientation', '-overwrite_original', tmp)
            else:  # exiftool seul est réversible sur un PDF : qpdf réécrit le fichier sans les anciens objets
                shutil.copy(f, tmp)
                run('exiftool', '-q', '-all=', '-overwrite_original', tmp)
                run('qpdf', '--replace-input', tmp)
            t1 = tags(tmp)
            if suspects(t1): raise RuntimeError(f'tags restants : {suspects(t1)}')
            bilan = 'retirés : ' + (', '.join(sorted(k for k in t0 if k not in t1 or k in suspects(t0))) or 'rien à retirer')
            if ext in AV:
                for s in json.loads(run('ffprobe', '-v', 'error', '-show_streams', '-of', 'json', tmp))['streams']:
                    bilan += f"\n  reste : {s['codec_name']} " + (f"{s['width']}x{s['height']} {s['r_frame_rate']} i/s"
                             if s['codec_type'] == 'video' else f"{s['sample_rate']} Hz {s['channels']} canaux")
        os.makedirs(os.path.dirname(raw), exist_ok=True)
        if not os.path.exists(raw): shutil.copy2(f, raw)  # un second passage n'écrase pas l'original
        elif open(raw, 'rb').read() != open(f, 'rb').read() and open(tmp, 'rb').read() != open(f, 'rb').read():
            shutil.copy2(f, raw)  # nouveau rendu du même nom
        os.replace(tmp, f)
    finally:
        if os.path.exists(tmp): os.remove(tmp)
    return bilan


def test():
    assert texte('\ufeffa\u200bb\u00a0! 👨\u200d👩\u200d👧 ❤\ufe0f\u200d🔥 x\u200dy') == 'ab\u00a0! 👨\u200d👩\u200d👧 ❤\ufe0f\u200d🔥 xy'
    ecosse = '\U0001F3F4' + ''.join(chr(0xE0000 + ord(c)) for c in 'gbsct') + '\U000E007F'
    assert texte(ecosse + 'a\U000E0041') == ecosse + 'a'
    with tempfile.TemporaryDirectory() as d:
        p = lambda n: os.path.join(d, n)
        meta = ['-metadata', 'comment=secret', '-metadata', 'artist=moi', '-metadata', 'creation_time=2026-12-01T00:00:00Z']
        src = ['ffmpeg', '-v', 'error', '-f', 'lavfi', '-i', 'testsrc=s=108x192:d=1', '-f', 'lavfi', '-i', 'sine=d=1']
        run(*src, '-pix_fmt', 'yuv420p', *meta, p('v.mp4'))
        for n in ('a.wav', 'a.mp3'): run(*src, '-map', '1', *meta, p(n))
        for n in ('i.jpg', 'i.png'):
            run(*src, '-map', '0', '-frames:v', '1', p(n))
            run('exiftool', '-q', '-overwrite_original', '-Artist=secret', '-XMP:Creator=secret', '-Orientation#=6', p(n))
        from PIL import Image
        Image.new('RGB', (50, 50)).save(p('d.pdf'), author='secret')
        for n in ('v.mp4', 'a.wav', 'a.mp3', 'i.jpg', 'i.png', 'd.pdf'):
            print(n, nettoie(p(n)))
            assert b'secret' not in open(p(n), 'rb').read() and os.path.exists(p('_raw/' + n)), n
        assert tags(p('i.jpg'))['IFD0:Orientation'] == 'Rotate 90 CW'
        raw = open(p('_raw/v.mp4'), 'rb').read()
        nettoie(p('v.mp4')); assert open(p('_raw/v.mp4'), 'rb').read() == raw, 'original écrasé au second passage'
        shutil.copy(p('i.jpg'), p('ia.jpg'))
        run('exiftool', '-q', '-overwrite_original', '-XMP-iptcExt:DigitalSourceType=http://cv.iptc.org/newscodes/digitalsourcetype/trainedAlgorithmicMedia', p('ia.jpg'))
        avant = open(p('ia.jpg'), 'rb').read()
        try: nettoie(p('ia.jpg'))
        except ValueError: assert open(p('ia.jpg'), 'rb').read() == avant
        else: raise AssertionError('marque IA retirée')
    print('OK')


if __name__ == '__main__':
    if sys.argv[1:] == ['--test']: sys.exit(test())
    if not sys.argv[1:]: sys.exit(__doc__)
    manque = [o for o in ('ffmpeg', 'ffprobe', 'exiftool', 'qpdf') if not shutil.which(o)]
    if manque: sys.exit(f'manque {manque} : apt-get install -y ffmpeg libimage-exiftool-perl qpdf')
    ko = 0
    for f in sys.argv[1:]:
        try: print(f'{f} : {nettoie(f)}')
        except Exception as e: ko = 1; print(f'{f} : ÉCHEC, {e}')
    sys.exit(ko)
