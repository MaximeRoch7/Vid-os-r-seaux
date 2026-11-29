"""Sons Openverse en CC0 / domaine public uniquement : recherche et téléchargement.

  python3 openverse.py search "ocean waves" [--n 20] [--min 5] [--max 120]
  python3 openverse.py get "ocean waves" DOSSIER [--n 5] [--min 5] [--max 120]

Chaque fichier téléchargé a un .json à côté (titre, auteur, licence, page source).
Ne jamais faire confiance au titre : écouter avec `earshot describe FICHIER` avant usage.
"""
import json, os, re, sys, urllib.parse, urllib.request

API = 'https://api.openverse.org/v1/audio/'
OK = {'cc0', 'pdm'}   # rien qui oblige à créditer


def search(q, n=20, dmin=0, dmax=600):
    url = API + '?' + urllib.parse.urlencode({'q': q, 'license': ','.join(OK), 'page_size': 20})  # shortcut: 20 = plafond sans clé API (401 au-delà), paginer si besoin de plus
    with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'kit-montage'}), timeout=30) as r:
        res = json.load(r)['results']
    out = []
    for x in res:
        d = (x.get('duration') or 0) / 1000
        if x.get('license') in OK and dmin <= d <= dmax and x.get('url'):   # l'API filtre, on revérifie
            out.append(dict(id=x['id'], title=x.get('title'), creator=x.get('creator'), license=x['license'],
                            source=x.get('source'), duration_s=round(d, 1), url=x['url'],
                            page=x.get('foreign_landing_url'), filetype=x.get('filetype') or 'mp3'))
    return out[:n]


def slug(s):
    return re.sub(r'[^a-z0-9]+', '_', (s or 'son').lower()).strip('_')[:40] or 'son'


def get(q, folder, n=5, dmin=0, dmax=600):
    os.makedirs(folder, exist_ok=True)
    got = []
    for x in search(q, n, dmin, dmax):
        base = os.path.join(folder, f"{slug(x['title'])}_{x['id'][:8]}_{x['license']}")
        path = f"{base}.{x['filetype']}"
        req = urllib.request.Request(x['url'], headers={'User-Agent': 'kit-montage'})
        try:
            with urllib.request.urlopen(req, timeout=120) as r, open(path, 'wb') as f:
                f.write(r.read())
        except Exception as e:
            print('échec', x['url'], e); continue
        json.dump(x, open(base + '.json', 'w'), ensure_ascii=False, indent=1)
        got.append(path); print(path, f"{x['duration_s']} s", x['license'], x['page'])
    return got


if __name__ == '__main__':
    a = sys.argv[1:]
    opt = lambda k, d: float(a[a.index(k) + 1]) if k in a else d
    n, dmin, dmax = int(opt('--n', 20 if a[0] == 'search' else 5)), opt('--min', 0), opt('--max', 600)
    if a[0] == 'search':
        for x in search(a[1], n, dmin, dmax):
            print(f"{x['duration_s']:>6} s  {x['license']:4} {x['source']:10} {x['title']}  {x['page']}")
    elif a[0] == 'get':
        get(a[1], a[2], n, dmin, dmax)
    else:
        sys.exit(__doc__)
