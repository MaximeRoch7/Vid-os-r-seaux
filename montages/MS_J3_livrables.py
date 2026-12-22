# Script lisible (.md) et prompteur karaoké de chaque partie du jour 3, à partir de montages/MS_J3_PX/script.py.
import importlib.util, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'kit', 'code'))
import prompteur

MODES = {'FACE': 'face caméra, plein écran', 'CAM': 'face cam en bas à gauche', 'VO': 'voix seule, face cam cachée (incrustation ou plan à voir en entier)'}
OUT = os.path.join(ROOT, 'travail', 'ms_j3', 'out')


def load(p):
    sp = importlib.util.spec_from_file_location(p, os.path.join(ROOT, 'montages', p, 'script.py'))
    m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


def tc(t):
    return f'{int(t // 60)}:{t % 60:04.1f}'


PARTS = [('MS_J3_P1', 'Le pont qui tourne')]
for p, titre in [x for x in PARTS if os.path.exists(os.path.join(ROOT, 'montages', x[0], 'script.py')) and (len(sys.argv) < 2 or x[0] in sys.argv or 'md' in sys.argv)]:
    m = load(p)
    md = [f'# Melbourne – Sydney, jour 3 · {titre}', '', f'**Hook (0:00.3)** : « {m.HOOK[0]} »', '', m.HOOK[1], '',
          '| Temps | Où | Texte |', '|---|---|---|']
    md += [f'| {tc(t)} | {MODES[mo]} | {tx} |' for t, mo, tx in m.S]
    md += ['', '**Silences voulus**', ''] + [f'- {tc(a)} à {tc(b)} : {why}' for (a, b), why in m.SILENCES.items()]
    md += ['', m.LIBRE, '', "Enregistre tout d'une traite, dans l'ordre, avec le prompteur : je cale chaque phrase sur son plan au montage."]
    open(os.path.join(ROOT, 'montages', p, 'script.md'), 'w').write('\n'.join(md) + '\n')
    if 'md' not in sys.argv:
        os.makedirs(OUT, exist_ok=True)
        prompteur.make_prompter([tx for _, _, tx in m.S], os.path.join(OUT, f'{p}_prompteur.mp4'),
                                video=os.path.join(OUT, f'{p}_rendu1.mp4'), tcs=[t for t, _, _ in m.S])
