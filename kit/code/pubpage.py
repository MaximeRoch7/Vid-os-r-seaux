"""Page de publication d'une partie : champs dans l'ordre de publication, bouton Copier sur chacun.

Bulle (6 et 7) : titre 100 caractères, description 3 000 caractères avec 10 hashtags à la fin
(limites données par l'utilisateur, absentes de docs.bulle.media : à confirmer dans l'application).
Bulle n'utilise pas la première image : la miniature est un fichier à part (Cover.save), affiché
dans la carte Bulle de la page (cover=) et envoyé avec le MP4.

    check(d)    # erreur si un champ dépasse sa limite, est sous 90 % ou n'a pas le bon nombre de hashtags
    page(title, sub, d, cover='J5_P1_miniature_bulle.jpg')
"""
import base64, html, json, re, sys
sys.path.insert(0, '.')

ORDER = [('tiktok', 'TikTok', 'Légende', 4000), ('meta', 'Instagram · Facebook · Threads', 'Description (option Meta)', 500),
         ('snap', 'Snapchat Spotlight', 'Description', 160), ('yt_title', 'YouTube Shorts', 'Titre', 100),
         ('yt_desc', 'YouTube Shorts', 'Description', 5000),
         ('bulle_title', 'Bulle', 'Titre (affiché dans la notification aux abonnés)', 100),
         ('bulle_desc', 'Bulle', 'Description, 10 hashtags à la fin', 3000)]

# hashtags (min, max) par champ ; YouTube : 15 au plus pour titre + description réunis
TAGS = {'tiktok': (3, 5), 'meta': (0, 5), 'snap': (2, 5), 'yt_title': (1, 2), 'bulle_title': (0, 0), 'bulle_desc': (10, 10)}


def n_chars(v):
    return len(v.encode('utf-16-le')) // 2      # un emoji compte 2


def n_tags(v):
    return len(re.findall(r'(?<![\w#])#\w+', v))


def check(d):
    errs = []
    for k, plat, field, lim in ORDER:
        n = n_chars(d[k])
        if n > lim: errs.append(f'{plat} {field} : {n} > {lim}')
        if n < 0.9 * lim: errs.append(f'{plat} {field} : {n} < 90 % de {lim}')
        lo, hi = TAGS.get(k, (0, 99)); t = n_tags(d[k])
        if not lo <= t <= hi: errs.append(f'{plat} {field} : {t} hashtags (attendu {lo} à {hi})')
    if n_tags(d['yt_title']) + n_tags(d['yt_desc']) > 15: errs.append('YouTube : plus de 15 hashtags (titre + description)')
    if errs: raise ValueError('page de publication refusée :\n' + '\n'.join(errs))
    return True


def page(title, sub, d, cover=None):
    """cover : miniature Bulle (JPEG), affichée dans la carte du titre Bulle ; appui long pour l'enregistrer."""
    check(d)
    cards = []
    for i, (k, plat, field, lim) in enumerate(ORDER, 1):
        v = d[k]; n = n_chars(v)
        img = ''
        if k == 'bulle_title' and cover:
            b64 = base64.b64encode(open(cover, 'rb').read()).decode()
            img = f'<figure class="thumb"><img src="data:image/jpeg;base64,{b64}" alt="Miniature Bulle"><figcaption>Miniature Bulle : fichier à part, aussi envoyé avec le MP4. Appui long pour l\'enregistrer.</figcaption></figure>'
        cards.append(f'''<article class="card"><header><span class="n">{i}</span><div><h2>{plat}</h2><p>{field} · <b>{n}</b> / {lim} caractères</p></div>
<button type="button" data-k="{k}">Copier</button></header>{img}<pre id="t-{k}">{html.escape(v)}</pre></article>''')
    data = json.dumps({k: d[k] for k, *_ in ORDER}, ensure_ascii=False).replace('</', '<\\/')
    return f'''<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@800&family=Barlow:wght@400;600&display=swap">
<style>
/* VOICE: outil de publication rapide, sobre ; IDEA: la pile de cartes postales du road trip, une par réseau, dans l'ordre de publication ;
   PICTURE: les cartes elles-mêmes, bouton Copier bien visible ; COLOUR & TYPE: DA du kit Boussole (encre, mandarine, Barlow) ;
   LAYOUT: une colonne, numéro d'ordre à gauche, texte complet sous chaque titre */
:root{{color-scheme:light dark;--bg:light-dark(#f7f1e7,#181614);--card:light-dark(#fff,#221f1c);--ink:light-dark(#181614,#eef0f2);--mut:light-dark(#5d6268,#9aa1a8);--line:light-dark(#e2dccd,#2a3138);--acc:#FF7A3D}}
:root[data-theme=light]{{color-scheme:light}}:root[data-theme=dark]{{color-scheme:dark}}
*{{box-sizing:border-box;min-width:0}}
body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 Barlow,system-ui,sans-serif;overflow-x:clip}}
.wrap{{max-width:760px;margin:0 auto;padding:28px max(16px,4vw) 64px;display:flex;flex-direction:column;gap:18px}}
.top{{background:#181614;color:#fff;border-radius:20px;padding:22px 22px 20px;border-top:8px solid var(--acc)}}
.top h1{{margin:0;font-size:clamp(24px,6vw,34px);line-height:1.1;text-wrap:balance}}.top p{{margin:6px 0 0;color:#c9cdd2;font-size:15px}}
.card{{background:var(--card);border:1px solid var(--line);border-radius:18px;overflow:hidden}}
.card header{{display:flex;align-items:center;gap:14px;padding:14px 14px 12px 16px;border-bottom:1px solid var(--line)}}
.n{{flex:none;width:36px;height:36px;border-radius:50%;background:var(--acc);color:#181614;font-weight:700;display:grid;place-items:center}}
.card header div{{flex:1}}h2{{margin:0;font-size:18px;line-height:1.2}}.card header p{{margin:2px 0 0;color:var(--mut);font-size:13px}}
button{{flex:none;min-height:44px;padding:0 18px;border:0;border-radius:12px;background:#181614;color:#fff;font:700 15px Barlow,sans-serif;cursor:pointer}}
:root[data-theme=dark] button{{background:var(--acc);color:#181614}}
@media(prefers-color-scheme:dark){{:root:not([data-theme=light]) button{{background:var(--acc);color:#181614}}}}
button.ok{{background:#2e9e5b!important;color:#fff!important}}button:focus-visible{{outline:3px solid var(--acc);outline-offset:2px}}
.thumb{{margin:0;padding:14px 16px 0;display:flex;gap:14px;align-items:flex-end}}.thumb img{{width:120px;aspect-ratio:9/16;object-fit:cover;border-radius:10px}}.thumb figcaption{{color:var(--mut);font-size:13px}}
pre{{margin:0;padding:14px 16px 16px;white-space:pre-wrap;overflow-wrap:anywhere;font:15px/1.55 Barlow,system-ui,sans-serif;max-height:340px;overflow-y:auto}}
@media(max-width:600px){{.card header{{flex-wrap:wrap}}button{{width:100%}}}}
</style></head><body><div class="wrap">
<section class="top"><h1>{html.escape(title)}</h1><p>{html.escape(sub)}</p></section>
{''.join(cards)}
</div>
<script>{{
const D = {data};
function fallback(t){{const a=document.createElement('textarea');a.value=t;a.setAttribute('readonly','');a.style.position='fixed';a.style.opacity='0';document.body.appendChild(a);a.select();a.setSelectionRange(0,t.length);let ok=false;try{{ok=document.execCommand('copy')}}catch(e){{}}a.remove();return ok}}
document.querySelectorAll('button[data-k]').forEach(b=>b.addEventListener('click',async()=>{{
  const t=D[b.dataset.k];let ok=false;
  try{{await navigator.clipboard.writeText(t);ok=true}}catch(e){{ok=fallback(t)}}
  if(!ok){{const r=document.createRange();r.selectNodeContents(document.getElementById('t-'+b.dataset.k));const s=getSelection();s.removeAllRanges();s.addRange(r)}}
  b.textContent=ok?'Copié ✓':'Texte sélectionné';b.classList.toggle('ok',ok);setTimeout(()=>{{b.textContent='Copier';b.classList.remove('ok')}},2200);
}}));
}}</script></body></html>'''


if __name__ == '__main__':
    from pub2 import T
    open('/home/claude/kitpub/J8_P1_publication.html', 'w').write(page('Jour 8 · Partie 1/2', 'Skylab est tombé ici · ordre de publication : TikTok, Meta, Snapchat, YouTube', T['P1']))
    open('/home/claude/kitpub/J8_P2_publication.html', 'w').write(page('Jour 8 · Partie 2/2', 'Le sol qui respire · ordre de publication : TikTok, Meta, Snapchat, YouTube', T['P2']))
    print('ok')
