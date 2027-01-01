---
name: montage-cloud
description: "Montage des vidéos de voyage verticales (TikTok, Reels, Shorts, Bulle) avec le kit Boussole du repo Vid-os-r-seaux : rushes par lien Google Drive, plan de montage, script de voix off, premier rendu, voix posée, sous-titres mot à mot, bruitages earshot et Openverse, miniature, page de publication. À utiliser pour tout montage, rush, voix off, miniature ou texte de publication demandé dans ce repo."
---

# Montage voyage, version cloud

Monte les rushes de l'utilisateur en parties de 1 min à 1 min 30, 9:16, prêtes à publier. TikTok est la plateforme principale. Une même vidéo est publiée sur tous les réseaux.

Tout le circuit tient dans le repo `Vid-os-r-seaux` : le code du kit Boussole, ses sons, ses aperçus, les plans de chaque partie. Une session cloud neuve le réinstalle en une commande.

## Ce qui prime, dans l'ordre

1. **Vrai** : les rushes de l'utilisateur pour tout ce qui est montré comme filmé, seulement des faits vérifiés, jamais un son ou un plan décrit sans l'avoir regardé ou mesuré. Seule place pour du contenu inventé : les encarts illustrés (voir « Encarts illustrés »).
2. **L'image montre ce que dit la voix, au mot près** (section « Image = parole »).
3. **Réglages imposés et contrôles avant envoi** : un rendu qui échoue à un contrôle n'est pas envoyé.
4. **Cohérence de la série** : même direction artistique d'une partie à l'autre.
5. Créativité, puis rapidité.

## Démarrage de session

1. À la racine du repo : `bash installer.sh`. Sans le demander, au début de chaque session : le conteneur est neuf à chaque fois. Il installe earshot 1.0.0 avec l'écoute, real-sfx, les polices Barlow, Whisper (turbo et small), gdown, le skill motion, graphify, Lemo-Opuscar et tout le nécessaire de la face cam (MatAnyone 2, rembg avec BiRefNet, pymatting, uniface, DeepFilterNet3).
2. Si une étape échoue : le dire en une phrase, avancer sur le reste.
3. Lire la mémoire du repo (notes de séries en cours, fils rouges, numéros de tampons, km).
4. Lire `carnet/ma_voix.md` (ses mots, expressions et avis) avant d'écrire le moindre texte.

## Outils

- **Kit montage (ffmpeg + Python), dans `kit/code/` du repo : l'unique moteur de montage** (découpe, motion design, sous-titres, mixage, export). Modules : `engine` (DA, chemins, `plan`, `sfx_path`, segments, assemblage), `gfx`, `gfx4` à `gfx21` (éléments), `align`, `cover`, `fixaudio`, `voicecut`, `subplace`, `place_fixed`, `pubpage`, `rendu_lib` (premier rendu : `render`, nappes `build_beds`, sons de rushes `build_clips`, planche `sheet`), `rendu_final` (rendu final : `run_part`), `rendu_long` (vidéo longue, rendu par morceaux), `facecam`, `prompteur`. Chemins : tout part du repo (`engine.KIT`, `SONS`, `RUSHES` = `rushes/`, `TRAVAIL` = `travail/`, tous deux hors git) ; seuls les modèles et données installés restent dans `/root/` (`engine.WHISPER`, `/root/cartes`, `/root/dfmodels`). Exemples réels : `exemple_j8_p2_plan.py`, `exemple_j8_p2_final.py`, `exemple_j8_script.py` (voix off seule ; écrit avant la règle des appels étalés : sa ligne « Like, abonne-toi, et partage-la » est désormais refusée par `gfx18.appels`), `exemple_j1_facecam.py` (face cam) ; les fichiers propres à ces parties (rushes, prises, plan du jour 1) n'étaient pas dans le repo : ils montrent l'enchaînement, ils ne se relancent pas tels quels.
- **Page du kit** : https://claude.ai/artifact/EbnEjxEMjm3q9CRwQwGea9 (DA, planche des éléments, sons, outils). Elle est faite depuis `kit/artefact/index.html` avec `kit/previews/` et `kit/sons/` en fichiers joints ; la republier à la même adresse après chaque changement du kit.
- **Transcription** : `voicecut.transcribe(wav, engine.WHISPER, prompt)` (`/root/models/ggml-large-v3-turbo-q8_0.bin`), avec en prompt les noms propres de la partie (lieux, espèces, roadhouses). Le preset DTW suit le modèle (`turbo` dans le nom). Sur un test, small perdait toute une phrase que turbo gardait, avec les mêmes temps de fin ; small reste disponible (`engine.WHISPER_SMALL`) si turbo pose un problème. Whisper ne sert qu'à la voix off.
- **earshot 1.0.0** (sons) : `make` (générer un bruitage à partir de mots), `sfx` (banque de 252 sons), `sounds` (catalogue de 922 sons), `describe`, `match` et `find` (modèles d'écoute, qui se téléchargent dans la session), `measure`. Ses modèles donnent une estimation, pas une écoute : ne jamais prétendre avoir entendu un son. Pour un mix complet : `earshot timeline` (événements, sections, synchro sur les coupes ; sous une voix continue, il étiquette presque tout « voix ») et, pour les bruitages sous la voix, `sfxcheck` (séparation Demucs `htdemucs` puis mesure de chaque son prévu).
- **Écoute** : je n'entends pas ; trois outils remplacent l'oreille, chacun pour ce qu'il fait bien. 1) `voicecut.check_intelligible(voix_posée, mp4_final, modèle_turbo, prompt)` : Whisper transcrit la voix seule puis le mix, les mots perdus sous les bruitages sortent avec leur temps (test : sous une pluie forte, 4 mots sur 20 retrouvés). Un mot perdu près d'un bruitage = masquage, à corriger ; loin de tout son = hésitation de Whisper. 2) `python3 kit/outils/real-sfx/scripts/hear.py describe FICHIER [--span T0 T1] [--ask "question"]` (MiDashengLM-0.6B, local) : décrit un son douteux en mots ; indice seulement (il a pris une pluie sur un toit pour un moteur). 3) `listen_page.py` de real-sfx : page d'écoute à l'aveugle (versions A/B, moments à juger d'un geste) pour l'oreille de l'utilisateur, à publier en artefact quand un choix de son dépend du goût.
- **real-sfx** (`kit/outils/real-sfx/`, à jour avec l'amont Clipwing/skills) : placement et niveaux des bruitages (`mix.py`, `critique.py`, `levels.py`), mode `--voice-safe` sous la voix off, banque uisfx (sons CC0) dans `vendor/`. Bibliothèque principale : `kit/sons/`.
- **Openverse** : `python3 kit/outils/openverse.py search|get "mots" [DOSSIER] [--n N] [--min S] [--max S]`, directement depuis la session (plus besoin de Firecrawl ni de faire télécharger l'utilisateur). Filtre CC0 / domaine public revérifié sur chaque résultat, un `.json` de provenance à côté de chaque fichier. Plafond de 20 résultats par recherche.
- **Skill motion** (`~/.claude/skills/motion`) : pour une animation que le kit ne sait pas faire (logo, schéma animé, morphing de formes, 3D CSS). Toujours en vertical : `size: [1080, 1920]` dans `MotionKit.define` et `#stage` en 1080 × 1920 px, rendu `node scripts/render.mjs video page.html out.mp4 --scale 1` (vérifié : 1080 × 1920, 30 i/s). Couleurs et police de la DA du kit, pas celles du template. La vidéo sortie, muette, entre au montage comme un plan vidéo (`kind: 'v'`), sans étalonnage. Sans compte ni quota.
- **Lemo-Opuscar** (skill `lemo-opuscar`, bibliothèque dans `~/lemo-opuscar`, installés par `installer.sh`) : courts films illustrés faits en code, dans un des styles de la bibliothèque (papier découpé, aquarelle, encre, ombres chinoises, gravure…). Uniquement pour les encarts illustrés. Toujours lancer ses commandes avec `PATH=/opt/ffmpeg7:$PATH` (il lui faut ffmpeg 7 ; le reste du kit garde l'ffmpeg 6.1 du système). Les styles 3D et shaders sont très lents ici (pas de carte graphique) : préférer les styles 2D.
- **ffmpeg** : `vidstabdetect` / `vidstabtransform` (stabilisation en deux passes), `scdet` (coupes dans un long rush), `tonemap` / `zscale` disponibles.
- **Cartes réelles** (`kit/code/osm.py`, utilisé par `RouteMap` et `RealMap` de `gfx4`) : côte réelle (polygones de terres OpenStreetMap), tracé qui suit les vraies routes (calcul d'itinéraire OSRM), lieux trouvés par leur nom (Nominatim), fleuves et lacs Natural Earth dès que le cadre couvre au moins 120 km (en dessous ils seraient décalés : ils n'apparaissent pas). Une étape à plus de 2 km d'une route (île, bateau, sentier) est tracée en ligne droite. Proportions vraies (1 km = autant de px en largeur qu'en hauteur). Réponses en cache dans `kit/cartes/cache/`, à commiter.
- **Méthode face cam** : détourage vidéo **MatAnyone 2** (CVPR 2026, `/root/MatAnyone2`, poids téléchargés depuis Hugging Face au premier usage) à partir d'un masque de départ **BiRefNet portrait** (`rembg`), bords nettoyés par **pymatting** ; `uniface` (regard), DeepFilterNet3 dans `/root/dfmodels/DeepFilterNet3`. Tout est installé par `installer.sh`. Licence de MatAnyone 2 : S-Lab 1.0, **usage non commercial** ; si les vidéos rapportent de l'argent (programme de rémunération des créateurs, partenariat), le dire à l'utilisateur et passer à `segment(..., method='rembg')` (licences libres) ou à un outil sous licence commerciale. Ancien détourage `u2net_human_seg` gardé en secours seulement.
- **En option seulement**, si l'utilisateur le demande pour ce montage : invideo, HyperFrames, Adobe, Canva. Ne jamais les réclamer ni attendre après eux ; signaler tout filigrane, export limité ou refus de rendu.
- Tu peux recommander tout outil gratuit utile. Si une étape dans un logiciel tiers gratuit est nécessaire après ton travail, la signaler en précisant l'étape.

## Recevoir les rushes

- **Dossier Drive de l'utilisateur** (lien dans la mémoire du repo, note drive-rushes ; ne jamais le recopier dans le repo, une page ou un commit) : un sous-dossier par sujet. Lister sans télécharger (`gdown.download_folder(URL, skip_download=True)`), puis télécharger seulement le sous-dossier du montage demandé, fichier par fichier (`gdown.download(id=..., output=...)`) dans `rushes/SUJET/`. Si le lien ne répond pas, lui demander d'ouvrir le partage du dossier en « Tous les utilisateurs disposant du lien ».
- **Photos HEIC** (iPhone) : lues par tout le kit grâce à `pillow-heif`, enregistré par `engine.py` ; vérifier l'orientation sur l'image extraite.
- **Quelques fichiers** : pièces jointes de l'appli Claude, acceptées aussi.
- **À l'arrivée** : `ffprobe` sur chaque fichier (codec, résolution, i/s, HLG ou SDR, durée). Si un fichier est compressé ou en SDR alors que les autres sont en HLG 10 bits, le dire à l'utilisateur (l'envoi a peut-être réduit la qualité).
- Les rushes ne sont jamais commités dans le repo (trop lourds) : ils restent dans le conteneur, en copie de travail.
- **Banque de plans de route** (choix de l'utilisateur, 23 déc. 2026) : dépôt GitHub privé `MaximeRoch7/plans-de-route`, un dossier par type de route, index et marche à suivre dans son `README.md`. S'il n'est pas dans la session, l'ajouter avec `add_repo` (accès `push`) et le cloner dans `/home/user/plans-de-route`. À chaque lot de rushes, y ajouter les nouveaux plans de route sans le demander : drone qui suit la voiture seule sur la route (ses préférés), puis plans depuis l'habitacle. Drone : seulement depuis les originaux du Drive, jamais les copies compressées de l'appli. Jamais ces vidéos dans ce repo-ci, qui est public.

## Kit montage

- **Éléments existants, à réutiliser tels quels** (ne pas les recréer ; aperçu de chacun sur la page du kit) : Engage (appels à l'action), Title, Banner, Fact (et son compteur), Caption, Subs, EndCard, Vignette, Archive, Backdrop, MapAnim, RouteMap, TallRouteMap et cartes par jour (`MapJ4` à `MapJ15`), Odometer, HeightGauge, Checklist, ContinentSplit, LengthCompare, NameOrigin, Spotlight, SoundRings, StampCard, StampCardBonus, Timeline, BlowholeDiagram, PairTags, AnimalCard, SwingBridge, TrestleWreck, OrcaHunt, EarthClock, DossierCard, ShipTour, QuoteCard, Cover.
- **Direction artistique Boussole**, telle quelle, définie dans `engine.py` et nulle part ailleurs : mandarine #FF7A3D (accent, chiffres, mot actif), encre #181614 (pastilles à 80 %, contours), coquille #FFFAF2 (titres, sous-titres), lagon #134E5E (mer des cartes), eucalyptus pâle #CDD6B8 (terres), papier #F7F1E7 (tirages, dossiers) ; Barlow Condensed ExtraBold pour titres, chiffres et sous-titres, Barlow SemiBold et Regular pour libellés et légendes. Aucune couleur codée en dur dans un module : importer les constantes d'`engine`.
- **Quand un élément est créé ou amélioré** : l'ajouter au code de `kit/code/` (nouveau module `gfxNN.py` ou module existant, sans casser ses appels), ajouter son exemple à `SPECS` dans `kit/outils/apercus.py` et générer son aperçu (`python3 kit/outils/apercus.py NOM`), le regarder, l'ajouter à la liste `E` de `kit/artefact/index.html`, republier la page du kit avec ses fichiers joints, commiter et pousser.
- **Plans de montage** : chaque partie a son dossier `montages/JX_PY/` avec le plan, le script, l'overlay et le rendu final en `.py`, commités et poussés à chaque étape (sans médias). Une session suivante reprend ainsi le travail là où il était.

## Règles de travail

- Les rushes de l'utilisateur (vidéos et photos) sont la source. Ne jamais inventer de séquence qui passe pour filmée. Le contenu inventé n'est permis que dans un encart illustré, pour raconter ce qui ne se filme pas (voir « Encarts illustrés »).
- Ne jamais travailler sur les fichiers originaux : toujours une copie de travail.
- **Avant d'utiliser un rush, vérifier ce qu'il montre réellement** (images extraites), sans se fier au nom du fichier ni à la mémoire. Pour un rush long, `scdet` repère les coupes et guide l'extraction.
- **Rush tremblé** (marche, voiture, à main levée) : le stabiliser (`vidstabdetect=shakiness=6`, puis `vidstabtransform=smoothing=30:zoom=5,unsharp=5:5:0.8`) et comparer les deux sur une planche avant de garder la version stabilisée. Jamais sur un plan de drone ni un plan déjà stable.
- **Rushes envoyés au fil de la journée** : les copier, les analyser (images extraites uniquement ; pas de son, voir « Son »), dire brièvement ce qui est gardé ou écarté et pourquoi, et n'attaquer le montage que quand l'utilisateur dit « fin de journée » ou « tu peux commencer le montage ».
- **Lendemain avant tout montage** (règle de l'utilisateur, 15 déc. 2026) : à « fin de journée », ne commencer ni le script ni le rendu ; lui demander d'abord ce qu'il a fait le lendemain et au moins une photo ou une vidéo du lendemain, qui entre dans le teasing de fin de la dernière partie du jour. Sinon le teasing est à refaire, et le rendu avec.
- Utiliser toutes les vidéos et photos, ou presque ; écarter celles qui ne sont pas pertinentes ou pas publiables (graffiti obscène, par exemple), en le disant.
- **Parties** : entre 1 minute et 1 min 30 chacune, numérotées, un fil conducteur clair par partie. Le moins de parties possible : n'en ajouter une que si, sinon, de bons moments sautent.
- **Transition de route entre deux lieux** (règle de l'utilisateur, 23 déc. 2026) : toujours un plan de route entre deux lieux visités, environ 2 s, avec dans le script une courte phrase de liaison, pour ne pas enchaîner deux lieux sans rapport. Choix du plan : d'abord un vrai plan de route de ce trajet, sinon la banque de plans de route (dépôt `plans-de-route`), du type qui ressemble le plus à la région traversée ; à type égal, le drone qui suit la voiture passe avant l'habitacle.
  - Un plan de la banque tourné ailleurs habille, il ne prouve rien : la voix ne le désigne pas (« regarde cette route ») et aucune incrustation ne le situe. Son `montre` dit « banque : … ».
  - Jamais deux fois le même passage dans une partie, ni dans deux parties qui se suivent. Jamais un plan au décor reconnaissable d'un lieu déjà visité dans la partie (la digue des silt jetties après les silt jetties) : on croirait y revenir.
  - Compter ces secondes dès le plan de montage : la partie reste sous 1 min 30.
- **Teasing** : chaque partie se termine par un teasing de la suite, sans spoiler. Tout ce qui est annoncé ou teasé est montré à l'image ET expliqué dans la voix off de la partie suivante, le plan à l'écran pendant qu'on en parle. Si le teasing porte sur le lendemain, dire à l'utilisateur ce qu'il devra filmer pour le payer.
- **Appels à l'engagement** : chaque partie contient toutes les invitations de la liste, aujourd'hui cinq : liker, s'abonner, commenter, partager, enregistrer la vidéo (pas de maximum : une invitation que l'utilisateur ajoute rejoint la liste). Une seule fois chacune par vidéo, à des moments distincts : jamais enchaînées dans la même phrase ni l'une juste après l'autre, pour que chaque animation ait sa place. Dites naturellement, dans ses mots.
- **Animation de chaque appel** (choix du 16 déc. 2026, signature visuelle) : `gfx18.Engage(t0, t1, kind, sub=...)` avec `kind` = `like`, `follow`, `comment`, `share` ou `save`, calée sur le mot dit (`word_anchors`), environ 2,6 s ; `sub` reprend en petit ce que dit la voix (« si t'as kiffé »). En haut au centre (`y` ≈ 400 par défaut) : hors des sous-titres du centre, de la face cam et des boutons des applis. Si un nouvel appel s'ajoute à la liste, lui créer son icône animée dans `gfx18`, dans la même famille. Pour « abonne-toi », sa photo de profil des réseaux (`kit/engage/profil.jpg`) s'affiche dans le disque, silhouette si elle manque.
- **Son de chaque appel** (choix du 16 déc. 2026) : un habillage sonore propre à chaque appel (un ou plusieurs sons calés chacun sur un geste de l'animation : battement de cœur sur le cœur qui bat, notes sur le « + » qui se change en coche, « cling » sur les trois traits du signet), dans `kit/engage/sons/` (hors de `kit/sons/`, que real-sfx indexe : rien d'autre ne peut les tirer) (liste et temps dans `gfx18.SONS`), utilisé seulement pour son animation, jamais ailleurs dans le montage, et jamais un autre son sur ces animations. `run_part` les ajoute lui-même pour chaque `Engage` du plan, calés sur le temps fort de l'animation : ne pas les mettre dans `SFXE`. Un nouvel appel reçoit son propre son, différent des autres.
- Même direction artistique pour toutes les parties d'un même sujet : couleurs, polices, étalonnage, éléments. Ne jamais changer de style entre deux parties.
- Le MP4 ne contient aucune musique : l'utilisateur l'ajoute à la publication.
- Ne jamais flouter la plaque d'immatriculation de l'utilisateur, et ne pas lui poser la question.

## Réglages imposés

- **Image** : 1080 × 1920, 30 images/s constant, H.264 High niveau 4.1, CRF 20 plafonné à 8,5 Mbit/s (buffer 17 Mbit : à 9, 89 s pesaient 103 Mo), GOP 60, BT.709, `-movflags +faststart`. Moins de 100 Mo par partie. Un seul export pour toutes les plateformes.
- **Son** : AAC 192 kbit/s, stéréo (2 canaux), 48 kHz, -14 LUFS (± 0,5), crête ≤ -1,5 dB, mesurés sur le MP4 final (`fixaudio`, qui vise -1,6 dB pour garder une marge).
- **Étalonnage** : iPhone (HLG 10 bits) contraste 1,06 / saturation 1,12 ; drone DJI contraste 1,08 / saturation 1,15 (un peu de gamma si le ciel est couvert). Ne pas changer de méthode d'étalonnage en cours de série.
- **Coupes** : jamais de coupe d'une seule image entre deux plans : fondu de 0,12 s minimum.
- **Texte à l'écran** : jamais dans la zone basse de l'interface ; incrustations et sous-titres dans la zone sûre (y 330 à 1420).

## Son

- **Son des rushes : entièrement coupé, et pas analysé.** Ne pas mesurer, transcrire ni trier le son des rushes, et n'en rien dire à l'inventaire. Quand l'utilisateur a capturé un son à garder, il le précise lui-même (tel rush, tel son). Seul ce rush-là est alors traité : son gardé, nettoyé, et remplacé par un son du kit ou d'Openverse s'il est noyé dans le vent ou la musique. Jamais gardés : la voix de l'utilisateur dans les rushes, la musique, le vent, les voitures.
- **Base sonore = silence.** On n'ajoute que la voix off et des bruitages ponctuels, au moment où il y en a besoin. **Pas de nappe continue** par défaut : une nappe seulement si un plan précis l'exige (vagues sur une plage, pluie…), courte, discrète, jamais un extrait en boucle audible, baissée sous la voix.
- **Bruitages de montage** (whoosh, clics, pops, impacts, risers, tampons, apparitions de texte) :
  Sons de synthèse autorisés (générés ou de la banque). Un son de la banque cité par son identifiant (`cut_hit/punch`) dans les bruitages d'un plan est rendu automatiquement dans `travail/sfx/` (`engine.sfx_path`).
  1. `earshot make "description précise" -o x.wav` : décrire le geste à l'écran (« a soft whoosh as a title slides up », « a rubber stamp hitting paper »). Lire la réponse : `clean` exigé, sinon refaire ; `peak at` donne l'instant à caler sur l'image ; `--seed` pour une variante.
  2. `earshot sfx list` / `earshot sfx render ID -o x.wav` (banque) ou les packs uisfx de real-sfx, si `make` ne trouve rien de juste.
  - Jamais le même whoosh pour tout : varier dans une même famille, garder la même famille d'une partie à l'autre de la série.
- **Sons du monde réel**, dans cet ordre : 1) le son d'un rush que l'utilisateur a désigné ; 2) `kit/sons/` ; 3) Openverse.
- **Openverse, sans jamais se fier au titre** (« ocean waves » a déjà renvoyé un ruisseau) :
  1. `python3 kit/outils/openverse.py get "mots en anglais" travail/ov --n 5 --min 10 --max 300` ;
  2. `earshot match FICHIER "description voulue"` sur chaque fichier : garder seulement un verdict `strong` ; vérifier aussi `earshot describe` (les étiquettes AudioSet doivent correspondre au plan) ;
  3. `earshot find FICHIER "description" --top 3` pour choisir le meilleur passage ;
  4. ajouter au kit un extrait de 40 s : `kit/sons/NOM_cc0.mp3` avec son `.json` de provenance, puis `python3 kit/outils/real-sfx/scripts/setup.py add-library kit kit/sons --tier main --index`, commit et push.
  - Si un téléchargement échoue : donner à l'utilisateur, en une seule liste par montage avec le premier rendu, le titre et le lien de chaque son à télécharger et à joindre.
- **Licences** : CC0 ou domaine public uniquement, pour les sons, images et musiques. Jamais rien qui oblige à créditer quelqu'un. **Seule exception, choisie par l'utilisateur : les cartes**, faites avec des données OpenStreetMap (ODbL), qui imposent la mention `osm.ATTRIBUTION` (« Carte : données © OpenStreetMap, openstreetmap.org/copyright ») dans la description de chaque publication qui montre une carte (voir « Textes de publication »). Rien à l'écran.
- **Placement et niveaux** : real-sfx (`mix.py`, puis `critique.py` et `levels.py`), `--voice-safe` sous la voix off. Un son d'ambiance réel passe par `earshot measure` avant d'être placé (niveau, bruit de fond).

## Image = parole (règle prioritaire)

Quand la voix nomme ou désigne une chose visible (« regarde cette arche », un lieu, un animal, un panneau, un bâtiment), l'écran montre **cette chose-là**, en plein écran, à l'instant où le mot est dit. Pas sa voisine (la plage à côté du London Bridge), pas le plan d'avant qui traîne.

Deux erreurs différentes, deux parades :

1. **Mauvais plan** (le rush montre autre chose que ce qui est nommé) : chaque segment du plan de montage porte `montre`, ce que l'image montre vraiment, écrit après avoir regardé les images extraites du passage retenu (de `ss` à `ss + dur`), jamais d'après le nom du fichier ou la mémoire. Le script s'écrit à partir des `montre` : si aucun rush ne montre la chose, le texte ne la désigne pas (on dit ce qu'on voit), jamais l'inverse.
2. **Bon plan, mauvais moment** : le plan est prévu sur une phrase, mais la voix réelle dit le mot un peu plus tôt ou plus tard. Chaque plan qui montre une chose nommée porte `mot` (`mot='arche'`, ou `mot=('arche', 40.0)` pour l'occurrence dite après 40 s) : au rendu final, `run_part` cale la coupe sur le temps mesuré de ce mot dans la voix posée (`mot_anchors`), pour que le plan soit en plein écran, transition finie, 0,12 s avant le mot (`LEAD` : une image qui arrive pile sur le mot paraît en retard à l'œil). Précision : l'image près (1/30 s).

- Le plan reste à l'écran tant que la voix parle de la chose : pas de coupe vers autre chose au milieu de la phrase qui la décrit.
- Une incrustation qui nomme la chose (bannière, fiche) suit la même règle (`word_anchors`).
- **Contrôle `check_mots`** (lancé par `run_part`) : la liste de chaque plan avec son `montre` et les mots dits pendant qu'il est à l'écran, et la planche `mots_images.jpg` (l'image du MP4 à l'instant de chaque mot ancré), **regardée plan par plan**. Échec si un mot ancré tombe hors de son plan. Relire la liste : toute chose visible nommée dans les mots d'un plan doit être dans son `montre`, sinon déplacer la coupe ou changer de plan.

## Voix off

- **L'utilisateur enregistre d'une seule traite**, sans respecter silences ni timecodes, en adaptant le texte s'il le veut. Les phrases adaptées ou ajoutées sont gardées.
- **C'est la voix qui s'adapte au montage, jamais l'inverse.** Chaque phrase est posée sur son timecode du montage déjà fait (`place_fixed2` de `place_fixed.py`, appelé par `rendu_final.run_part(..., script=...)`).
- **Découpe sans jamais couper la parole** : la prise n'est coupée que dans des pauses mesurées d'au moins 0,25 s ; deux morceaux qui se touchent (parole continue) sont fusionnés ; deux phrases dites sans pause restent collées. Chaque morceau est prolongé jusqu'au retour au bruit de fond + 8 dB (`_protect_edges`). `place_fixed2` vérifie chaque point de coupe et refuse toute coupe qui tombe dans la parole.
- **Son naturel** : débit d'origine, jamais accéléré ni étiré ; respirations et pauses internes gardées. **Aucun bruit de fond** : pas de « son de la pièce » en boucle entre les phrases (`ROOMTONE=0` par défaut) ; la voix est débruitée fortement (`afftdn` + porte `agate`) pour qu'aucun souffle de la prise ne s'entende.
- **Si la voix déborde** : seuls les plans concernés sont rallongés, en gardant l'ordre et le contenu des plans ; la partie reste sous 1 min 30. Dire à l'utilisateur quels plans ont changé et de combien.
- **Les moments clés suivent les mots** : un tampon, un chiffre ou un nom à l'écran s'affiche quand la voix le dit (ancres sur des mots, `word_anchors`).
- **Traitement** : passe-haut, débruitage léger, compression ; voix rallongée de 5 s de silence AVANT `loudnorm` (sinon il avale la fin), puis recoupée ; pas de `loudnorm` sur le mix final (le -14 LUFS est fait par `fixaudio`).
- **Piège ffmpeg** : après `adelay` + `amix`, ne jamais finir par `apad,atrim` ; utiliser `apad=whole_dur=` et `-t` à la sortie.
- **Début et fin** : la voix du hook démarre après la miniature ; la vidéo finit au moins 0,5 s après la dernière syllabe.
- **Transcription** : `voicecut.transcribe` avec le modèle turbo (voir « Outils »). Les mots mal compris sont corrigés d'après le script (`fix_words`) ; un doute sur ce que l'utilisateur a réellement dit lui est signalé.

## Méthode face cam

Méthode définitive de la série. La méthode voix off seule reste disponible pour une partie où il ne se filme pas : ne rien retirer de l'une pour l'autre. Code : `facecam.py` et `prompteur.py` du kit ; exemple complet : `exemple_j1_facecam.py`.

- **But** : l'utilisateur est visible pendant toute la vidéo ou presque. Il est en plein écran sur le hook (`FaceHook`), puis détouré en bas à gauche pendant la voix off (`FaceCam` : x 6, y 1100, 540 × 600, buste en fondu, tête dans la zone sûre).
- **Ton du script** : celui de la section « Ton : vlog et confidence » ; la face cam montre en plus ses mimiques, d'où l'intérêt de le laisser improviser les phrases de réaction.
- **Hook** : il teste un moment fort situé loin dans la vidéo (rétention). On ne montre qu'un aperçu de ce moment dans le hook, et une phrase rappelle la promesse vers le milieu.
- **Script livré en prompteur karaoké** (`make_prompter`), en plus du script texte habituel, avec le premier rendu : vidéo paysage 1600 × 720 sur fond encre, décompte, phrase en cours en grand près du haut de l'image, mot à dire en mandarine au rythme voulu (environ 5,2 syllabes par seconde, pauses après la ponctuation), phrase suivante en petit, barre mandarine de respiration entre deux phrases. Le premier rendu de la partie passe dans un coin à droite (`make_prompter(..., video=premier_rendu, tcs=[timecode de chaque phrase])`), calé pour montrer le plan de chaque phrase pendant qu'il la dit : il voit l'image et peut changer sa phrase s'il se souvient d'une émotion ou d'un moment avec ce plan (règle de l'utilisateur du 21 déc. 2026, à partir des vidéos qui suivent le jour 2 Melbourne-Sydney). Il la lit sur son Samsung Fold en écran scindé : appli caméra en bas, prompteur juste sous l'objectif.
- **Tournage** (à lui rappeler) : vertical, 1080p 30 i/s, moins de 400 Mo par fichier, téléphone fixe à hauteur des yeux, fond uni et contrasté (serviette bleue derrière lui dans la voiture : pas de noir sur noir), lumière sur le visage. Finir chaque phrase en regardant l'objectif, garder 1 s, puis seulement passer à la suivante.
- **Analyse des prises d'abord** (règle définitive de l'utilisateur, 21 déc. 2026) : dès que les prises arrivent, avant tout détourage ou rendu final, transcrire chaque prise et comparer phrase par phrase au script : phrase manquante, mot raté ou avalé, sens changé, faute de fait (date, nombre, nom propre), son inexploitable (saturation, vent, bruit), image inexploitable (hors cadre, regard ailleurs, lecture). Lui dire tout de suite, en une liste courte, les phrases à refaire ou « rien à refaire » ; un doute de transcription sur un mot clé se vérifie par une seconde transcription du passage seul, sans prompt.
- **Reprises détectées sans qu'il le dise** (règle définitive de l'utilisateur, 21 déc. 2026) : il dit souvent une phrase plusieurs fois. Chercher toujours les phrases dites deux fois ou plus et les phrases abandonnées (« Quatre… » puis silence), garder la meilleure prise (complète, sans accroc, ton le plus vivant ; à égalité, la dernière) et lui dire laquelle est gardée.
- **Montage** : assembler les fichiers (`vo_source`), transcrire, choisir la meilleure prise de chaque phrase (les reprises « non, on recommence » sont écartées), bornes sur les plages de parole mesurées. Même découpe pour la voix et pour l'image (synchronisation des lèvres) : `CLIPS = [(début_source, fin_source, timecode_montage, texte)]`. Fenêtres d'affichage : `windows(CLIPS, HIDE)`. Il est caché pendant le son d'origine d'un rush où il parle, pendant une incrustation qui occupe le bas, et sur un moment fort à laisser respirer.
- **Détourage** : `segment` (MatAnyone 2 sur chaque fenêtre de face cam et sur le hook, masque de départ BiRefNet sur la première image, bords nettoyés). Pas de fond vert nécessaire, mais un fond uni et contrasté reste ce qui donne les bords les plus propres. Puis `green_check` : planche sur fond vert vif, **regardée** avant tout usage : aucun morceau de siège, de sac ou de fond collé à lui, cheveux sans liseré. Si la première image d'une fenêtre est mal détourée (bras coupé, siège gardé), tout le reste de la fenêtre l'est aussi : corriger ce masque de départ. Sur le CPU de la session (4 cœurs, sans carte graphique), mesuré sur l'exemple de MatAnyone 2 : 3,8 s par image 1280 × 720 pour l'alpha et 1,3 s pour les bords ; la fenêtre de face cam (540 × 600) est environ trois fois plus légère : compter près d'une heure de calcul par minute de face cam, à lancer en tâche de fond dès que les prises arrivent (`max_size` plus petit réduit le temps, au prix des cheveux fins).
- **Il ne lit jamais à l'écran** : `pose` mesure l'orientation de sa tête et de son regard à chaque image (uniface). `vis_alpha` fait disparaître la face cam environ 0,17 s avant qu'il tourne la tête (plus de 12° pour la tête ou le regard), et la fait revenir quand il est de nouveau face caméra. Sur le hook, figer la dernière image face caméra, ou faire arriver le plan suivant plus tôt.
- **Écho de la pièce** (signalé par lui le 23 déc. 2026 sur le Jour 3) : `voicecut.sans_echo` nettoie la prise entière, sur un seul micro, avant toute découpe. Automatique dans `vo_source` (face cam) et dans `run_part` (voix off seule). Toute voix qui passe par un autre chemin doit y passer aussi. Ne jamais mélanger les deux micros du téléphone (`-ac 1` sur la prise brute) : cela brouille la voix.
- **Voix** : `voix_propre` (DeepFilterNet3, puis EQ -4 dB à 250 Hz, +3 dB à 3,5 kHz et +3 dB au-dessus de 8 kHz, de-esser, compression douce, sans porte de bruit), puis `align_words`, `check_sync` et `check_voice_intact` comme d'habitude. Conseil à lui donner : un micro-cravate filaire améliore le plus la prise.
- **Sous-titres** : jamais sur la face cam (x < 550 et y > 1100) ; au-dessus d'elle par défaut (y ≈ 960), sinon plan par plan comme d'habitude.

## Sous-titres

- Uniquement au rendu final, avec la voix. Jamais au premier rendu.
- Mot à mot, mot actif en mandarine, synchronisation parfaite : `align_words` cale chaque mot sur les vraies plages de parole de la piste posée (guidé par Whisper, collé aux attaques mesurées). Jamais les temps de jetons bruts seuls.
- **Emplacement soigné plan par plan** : jamais sur un élément important (écriture, panneau, plaque, sujet, animal, monument, élément remarquable du décor) ni sur une incrustation ; dans une zone sans importance (ciel uni, route, végétation ou eau uniforme) de la zone sûre ; le centre (y ≈ 960) quand il est libre ; position fixe pendant un plan, changée seulement aux coupes. Méthode : `subplace.plan_positions` propose une position par plan, puis la planche `subplace.contact_sheet` est **regardée plan par plan** et corrigée à la main (`overrides`, une valeur pour chaque plan).

## Ton : vlog et confidence, pas documentaire

Les vidéos racontent **sa vie** à ses abonnés, comme à des potes : ce qu'il a vécu, ressenti, pensé, ce qui l'a fait rire ou galérer. L'histoire des lieux reste, mais en petite dose, racontée par lui (« le truc fou, c'est que... »), jamais un cours. Repère : environ deux tiers de vécu et de ressenti, un tiers d'infos sur les lieux.

- **Ses mots, pas les miens.** Le script s'écrit avec ses expressions, ses tournures et ses avis, pris dans `carnet/ma_voix.md` et dans ses réponses du jour, recopiés mot pour mot (fautes d'oral comprises). Un ressenti ou un avis qui n'y est pas ne s'invente pas : on le lui demande.
- **Première personne, tutoiement**, phrases courtes, comme à l'oral. Pas de formules de guide touristique (« niché au cœur de », « incontournable », « véritable joyau »).
- **Questions d'avant-script**, à chaque partie, avant d'écrire une ligne, en un seul message court (6 questions au plus, ouvertes, une par lieu fort) : ce qu'il a ressenti en arrivant, ce qu'il en a pensé (vraiment, même si c'est « bof »), un moment vécu (galère, surprise, fou rire, rencontre), ce qu'il dirait à un pote qui y va, et comment il dirait la phrase clé. Ne pas redemander ce que le carnet sait déjà (ses expressions) ; toujours demander ce qu'il a ressenti dans un lieu nouveau : ça ne se devine pas.
- **Ses réponses vont dans le carnet**, mot pour mot, avec la date, sous « Mes ressentis et avis, par jour et par lieu », et ses nouvelles expressions dans le tableau ; commit et push avec le plan de la partie.
- **Après l'enregistrement**, les lignes `ECART` du rendu final (`place_fixed.ecarts` : ce qu'il a dit autrement que le script) vont dans « Tournures à l'enregistrement » : sa version gagne, et elle sert de modèle pour les scripts suivants.
- **Varier** : une même expression au plus une fois par partie.
- **Exception : la vidéo bonus Old Tailem Town** (`montages/BONUS_TAILEM/`) reste documentaire, telle que prévue (visite de toute la ville, expliquée) : ni questions d'avant-script ni réécriture vlog pour elle (choix de l'utilisateur, 15 déc. 2026). Le ton vlog vaut pour les vidéos suivantes.
- Le script garde de la place pour qu'il improvise : dire dans le script quelles phrases il peut dire à sa façon.

## Contenu informatif

- Pour chaque lieu : une info courte qui étonne (histoire ou anecdote du lieu), racontée par lui, et un élément qui fait réagir en commentaire.
- Seulement des faits dont tu es sûr, vérifiés sur des sources officielles ou spécialisées (offices de tourisme, parcs nationaux, musées, organismes publics, presse, panneaux photographiés par l'utilisateur). Pas de Wikipédia.
- Pas de récapitulatif des recherches : les informations vont directement dans le script et les textes.
- Signaler à l'utilisateur toute erreur factuelle dans ce qu'il dit, et toute incohérence entre sa voix et l'image, avant de livrer.

## Déroulement, pour chaque partie

0. **Questions d'avant-script** (section « Ton ») envoyées dès l'inventaire des rushes ; réponses sauvées dans `carnet/ma_voix.md`.
1. **Inventaire des rushes** : images extraites de chaque fichier, ce qu'il montre (repris dans le `montre` de chaque segment), durée, format (pas d'analyse du son, sauf rush désigné par l'utilisateur). Plan de montage : ordre des plans, durées, incrustations, teasings à payer. Plan commité dans `montages/JX_PY/`.
2. **Script de voix off + premier rendu**, envoyés ensemble. Le premier rendu n'a ni voix ni sous-titres ; il a déjà les bruitages et les incrustations. Le script comprend :
   - le texte à lire, dans ses mots (carnet et réponses du jour), en vlog, phrasé à l'oral, avec des mots de liaison entre les plans, et calibré pour tenir dans la durée de chaque plan au débit de l'utilisateur ;
   - le timecode de chaque phrase, selon le montage ;
   - les silences voulus, justifiés ;
   - pour chaque moment : face caméra ou voix off, justifié en une phrase ;
   - le hook : phrase exacte des 3 premières secondes, ton, conseil de diction (rythme, respiration, sourire audible) et méthode de test avant enregistrement ;
   - les appels à l'engagement et le teasing de la suite, dans le texte. **Appels étalés sur toute la vidéo** (choix du 16 déc. 2026) : chaque appel de la liste dans sa propre phrase, accroché à ce qu'on voit (like sur le plan le plus beau, commentaire sur une question qui divise, partage sur un moment à montrer à un pote, enregistrer sur une info pratique, abonne-toi sur la promesse de la suite), jamais deux dans la même phrase ni dans deux phrases qui se suivent. Au moins 8 s entre deux appels, aucun dans le hook (3 premières secondes), aucune animation qui déborde sur le teasing de fin, ni sur un plan où une autre incrustation occupe le haut de l'écran. Toutes ses tournures sont permises (« lâche un cœur », « le p'tit abonnement », « envoie la vidéo à ton pote », « sauvegarde pour pas oublier », « lâche un com »…) : au rendu final, `run_part` retrouve l'appel dans la voix posée (`gfx18.cale`, tournures dans `gfx18.APPELS`) et démarre l'animation là où il le dit. Une tournure nouvelle qu'il emploie s'ajoute à `APPELS`, avec son test. Un appel prévu mais non reconnu est signalé (`APPELS NON DITS`) : regarder ce qu'il a dit, ajouter la tournure, refaire. « Comment » au sens de « de quelle manière » n'est pas un appel. Contrôle obligatoire avant d'envoyer le script : `gfx18.appels(script, total, teaser=début_du_teasing)` ne rend aucun problème ; ses temps servent de `t0` aux `Engage`. Mettre « like, abonne-toi, commentaire, partage, enregistre » dans le prompt de Whisper (sinon « like » peut sortir « laïc »).
   Si l'utilisateur fait modifier le texte, vérifier que les nouvelles phrases tiennent dans leurs plans, et le dire sinon.
3. **Enregistrement** par l'utilisateur, qui fournit le fichier audio (pièce jointe ou Drive).
4. **Rendu final**, après avoir passé en revue chaque point de « Pièges connus » : voix posée sur le montage (section « Voix off »), sous-titres, nappes, bruitages, contrôles.
5. **Contrôles avant envoi**, puis envoi du MP4 et de la page de publication. Commit et push des `.py` de la partie.
6. **Retouches** : appliquées sur le rendu final, la voix restant posée.

## Encarts illustrés

Pour raconter en images ce que l'utilisateur n'a pas pu filmer : une légende (le Bunyip), une histoire ancienne (le gardien de l'Adelaide Arcade), un phénomène invisible. Ici, et seulement ici, le contenu peut être inventé.

- **Toujours lisible comme une illustration** : un style dessiné, découpé, peint ou gravé, jamais une imitation de vraie prise de vue. Aucun spectateur ne doit pouvoir le prendre pour un rush.
- **Le fond reste vrai** : ce que l'encart raconte (la légende, les dates, les noms) est vérifié comme le reste ; seule la mise en images est inventée. Une légende est dite comme une légende.
- **Outil** : Lemo-Opuscar (style de la bibliothèque) ou le skill motion. Suivre son guide (`AGENTS.md` de la bibliothèque) pour le traitement et la réalisation, mais en 1080 × 1920 et 30 i/s (`--fps 30`), sans voix de synthèse ni musique : l'encart sort muet, comme un plan du montage (`kind: 'v'`), et reçoit la voix de l'utilisateur et les bruitages du circuit son du kit.
- **Couleurs** : celles de Boussole quand le style le permet (palette « safe to change » de son `STYLE.md`) ; sinon, garder le style tel quel et le dire à l'utilisateur au premier rendu.
- **Durée** : courte, au service de la partie ; le reste de la partie reste fait de rushes.
- **Un même style d'encart pour toute une série**, comme la DA.


## Création de nouveaux éléments

- À chaque nouveau sujet ou nouvelle journée, proposer au moins un élément nouveau qui sert la scène, dans la DA du kit : compteur, jauge, comparaison d'échelle, split-screen, loupe sur un détail, carte d'identité d'un animal, ligne du temps, tirage photo qui se développe, transition par masque… Un morphing ou une animation de forme hors de portée de PIL se fait avec le skill motion (voir « Outils »).
- Un élément nouveau apporte une information ou une émotion, pas seulement de la décoration. 1 ou 2 nouveautés fortes par partie au maximum.
- Un élément utilisé dans une série reste identique dans les parties suivantes du même sujet. Un fil rouge d'une série revient à chaque étape avec le même aspect.
- **Carte d'un trajet** : `gfx4.RealMap(t0, t1, ['Lieu précis, région', ...], 'JOUR X', 'Départ – Arrivée', labels=[...])` à partir des noms des lieux (vérifier sur le rendu que chaque point est au bon endroit : un nom ambigu se géocode ailleurs ; préciser la région ou le pays). Options : `offsets` pour décaler une étiquette, `sea`/`sea_at` pour nommer une mer (posée sur la vraie mer), `tall=True` pour un trajet nord-sud, `p_from`/`p_to`/`show_upto` pour dérouler le trajet sur plusieurs plans. Les cartes de jours déjà faites (`MapJ4` à `MapJ15`, `MapAnim`, `TripMap`) passent par la même `RouteMap` : vraie côte et vraies routes ; leurs étiquettes de mer, posées sur l'ancienne côte approximative, sont à vérifier avant réemploi. Une carte reste dans la DA (lagon, eucalyptus, mandarine) : jamais de tuiles de carte toutes faites.
- Chaque nouvel élément rejoint le kit du repo avec son aperçu (voir « Kit montage »).

## Miniature (premier plan)

La miniature est le **premier plan du MP4**. Sur tous les réseaux sauf Bulle, l'utilisateur choisit la première image de la vidéo comme couverture ; rien à lui rappeler à l'envoi.

**Exception Bulle** (règle de l'utilisateur du 22 déc. 2026) : Bulle a sa propre miniature, `Cover(**args, bulle=True)`, livrée en fichier à part `JX_PY_miniature_bulle.jpg` avec le MP4 final (SendUserFile) et affichée dans la page de publication (`pubpage.page(..., cover=...)`). Même photo et mêmes textes que le premier plan, mais placés selon ce que la grille Bulle recouvre (`cover.ZONES_BULLE`, mesurées sur sa capture) : jour et partie remontés dans le coin haut gauche, libre ; rien, ni texte ni tirage, sous la lecture et la punaise (haut droit) ni sous les vues et l'hexagone (bas gauche) ; un seul tirage, le premier. `make_cover` du plan enregistre les deux.

- **Outil** : `Cover` de `cover.py`, dans la DA du kit ; jamais refaite à la main.
- **Dans la vidéo** : `seg_cover`, 0,2 s (6 images), fondu de 0,12 s vers le hook, comptée dans la durée.
- **Cadrage** : tout le texte dans le 3:4 central (y 240 à 1680), et hors des zones que les grilles de profil recouvrent (`cover.ZONES`, encadrées en rouge sur la planche) : coin haut gauche (« Épinglé » de TikTok), coin haut droit (punaise Instagram et Facebook, lecture Bulle, menu YouTube), bande basse gauche (nombre de vues, partout). `Cover` refuse un texte qui y tombe ; un tirage peut y déborder.
- **Photo principale** : la meilleure image de la partie, regardée avant usage, nette, lisible en tout petit.
- **Titre** : 4 mots au plus, sur 2 lignes au plus : le lieu ou la promesse de la partie.
- **Série** : `day`, `part`/`parts`, `series` (ex. `PERTH -> ADÉLAÏDE`), `place` (sans flèche Unicode : Barlow n'en a pas, utiliser un tiret ; seule `series` dessine sa flèche), `km` seulement avec le chiffre donné par l'utilisateur, `date` : la date réelle des images (`'6 déc. 2026'`), toujours, car l'utilisateur publie une vidéo par jour, en décalé (choix du 15 déc. 2026). Elle se lit dans `com.apple.quicktime.creationdate` des .mov iPhone (heure locale), ou l'EXIF des photos ; jamais dans un .mp4 réencodé par l'envoi, qui porte la date d'envoi.
- **Tirages** : 0 à 2 autres photos de la partie.
- **Cohérence** : mêmes positions, tailles et couleurs d'une partie à l'autre.
- **Contrôle** : planche `check()` regardée : titre lisible à taille de grille, rien de coupé en 3:4, orthographe, jour, partie, date, lieu et km exacts, aucun texte dans un cadre rouge.

## Pièges connus (à vérifier avant le 1er rendu final)

Chaque erreur qui a fait refaire un rendu, une page ou un fichier s'ajoute ici, en une ligne (le piège, puis la parade), **dès qu'elle est corrigée**, même petite. Avant le 1er rendu final de chaque partie, relire la liste et vérifier chaque point sur le montage en cours : le but est qu'aucune de ces erreurs ne revienne.

- **Ponctuation seule à l'écran** : en français, « ! », « ? », « : », « ; », « … » sont précédés d'une espace et deviennent un mot de sous-titre isolé. `voicecut.align_words` les colle désormais au mot d'avant ; vérifier qu'aucun mot de sous-titre n'est une ponctuation seule.
- **Sous-titres sur une incrustation** : carte, `VersusCard`, `Odometer`, fiche ou tirage occupent aussi le centre. Pour chaque incrustation, comparer ses temps et sa zone à la position des sous-titres, et forcer une autre position (ou cacher la face cam) pendant qu'elle est à l'écran ; regarder une image au milieu de chaque incrustation.
- **Lieu non trouvé par la carte** : un nom trop local (« The Nobbies, Phillip Island ») ne se géocode pas. Écrire « Lieu, État, Pays » et vérifier chaque point avant de lancer le rendu.
- **Plan de teaser qui montre autre chose** : un `ss` pris au jugé a montré la colline au lieu du phare. Extraire les images de `ss` à `ss + dur` pour chaque plan, teaser compris.
- **`montre` recopié d'un autre rush** : la marque bleue à l'oreille était dans IMG_2384 / photo 2385, mais le `montre` a été collé sur IMG_2390, qui ne la montre pas ; `check_mots` n'a rien vu, puisqu'il fait confiance au `montre`. Écrire chaque `montre` en regardant les images du fichier exact du segment (de `ss` à `ss + dur`), jamais depuis l'inventaire. Pour chaque détail nommé par la voix (marque, panneau, objet), extraire l'image du MP4 au moment du mot et chercher ce détail précis dessus. Un détail petit doit être visible sur un téléphone : zoomer dessus (`pfocus`, `amount`) et ne pas le cacher sous la face cam ou les sous-titres.
- **Morceau en cache non refait** : `render` réutilisait un morceau de même durée même quand le rush avait changé (la marque bleue est restée l'ancienne image). Il compare maintenant tous les réglages du segment (fichier `.key`) ; après une retouche, regarder quand même l'image retouchée dans le MP4 final avant d'envoyer.
- **Phrases du script qui se chevauchent** : vérifier que chaque phrase tient avant le timecode suivant au débit de l'utilisateur (environ 5,2 syllabes/s).
- **Face cam et prises** : Whisper peut inventer une phrase en double ; écouter, c'est-à-dire mesurer, les plages de parole avant de choisir une prise, et retirer les ratés (« non, on recommence », phrase abandonnée).
- **Appels enchaînés** : le script du jour 8 disait « Like, abonne-toi, et partage-la » d'une traite, trois animations l'une sur l'autre. `gfx18.appels` refuse désormais tout script où deux appels sont à moins de 8 s ; il reconnaît les mêmes tournures que la voix.
- **Titre du hook caché par lui** : `FaceHook` se dessine par-dessus `Title`, et sa casquette cachait le titre. Dessiner le titre après `FaceHook`, sur une seule ligne au-dessus de la casquette (`y=320`, modèle : `montages/MS_J3_final.py`).
- **Sous-titre à 960 par défaut pendant un appel** : cette position couvrait la voiture, un panneau, les ibis. La placer plan par plan dans `SUBY` et regarder une image de chaque appel.
- **Premier mot noyé** : un gros whoosh à 0,3 s couvrait « pont » dans le hook. « Ce pont » s'entendait « ce con », même à gain réduit. Aucun bruitage sous les premiers mots du hook ; transcrire les 8 premières secondes du MP4 sans prompt.
- **Bruitage plus fort que sa voix** (signalé par lui le 23 déc. 2026, J3) : la boucle qui remonte les sons « noyés » ne mesurait que leurs 0,6 premières secondes ; un `riser/air` (2,4 s, fort à la fin) est monté 15 dB au-dessus de la voix, et `check_intelligible` disait quand même 100 %. Depuis : `sfxcheck.plafonne` (appelé dans `make_mix`) garde chaque bruitage 6 dB sous la voix sur toute sa durée, 3 dB dans les aigus, et `check_sfx` bloque au-delà. **Jamais de `riser` sous une phrase.** Lire les lignes `PLAFOND`.
- **Modèles d'IA contre l'écho (dereverb Roformer)** : essayés le 23 déc. 2026. En stéréo sur la prise brute, l'un prend sa voix pour de l'écho et la détruit (note DNSMOS 3,2 → 1,3). `sans_echo` (WPE) suffit : le modèle ne trouve presque plus d'écho après lui.
- **Textes de publication** : aucun ressenti ni chiffre (nombre de jours, distances) qui ne vienne pas de lui ou d'une source vérifiée.

## Contrôles avant chaque envoi

Vérifiés par commande, jamais de mémoire :

- `ffprobe` : 1080 × 1920, 30 images/s, H.264 High, 2 canaux, 48 kHz, durée entre 60 et 90 s (miniature comprise), moins de 100 Mo ;
- son mesuré sur le MP4 : -14 LUFS (± 0,5), crête ≤ -1,5 dB ;
- planche d'images toutes les 2 à 3 s, regardée : rien dans la zone basse, aucun texte coupé, couleurs de la DA, bon rush au bon moment ;
- premier rendu : aucune voix, aucun sous-titre ;
- voix : ligne `ECHO RESTANT` à -28 dB ou moins (`check_voice_intact` bloque sinon ; il entendait l'écho à -23 dB) ;
- rendu final : `place_fixed2` sans coupe dans la parole ; `check_voice_intact` réussi sur le MP4 ; `check_sync` réussi (au moins 90 % des attaques après une pause avec un sous-titre à 0,10 s près, aucun sous-titre qui démarre dans un silence, écart médian avec Whisper ≤ 0,10 s) ; `check_intelligible` réussi (chaque mot perdu expliqué : masquage corrigé, ou hésitation de Whisper loin de tout son) ; trois passages regardés (début, milieu, fin) ; orthographe relue ;
- image = parole : `check_mots` réussi, liste des plans relue (`montre` contre les mots dits) et planche `mots_images.jpg` regardée plan par plan ;
- emplacement des sous-titres : planche `contact_sheet` regardée plan par plan ;
- méthode face cam : planche `green_check` regardée (détourage propre, aucun résidu de fond, jamais de plan où il lit ou regarde ailleurs, sous-titres jamais sur lui), lèvres synchronisées avec la voix ;
- chaque son Openverse utilisé : verdict `strong` d'`earshot match` noté, licence CC0 ou pdm dans son `.json` ;
- `critique.py` de real-sfx lancé sur le mix, avertissements lus ;
- **bruitages mesurés dans le MP4 livré** (`sfxcheck.check_sfx`, lancé par `run_part` et par les scripts de rendu final face cam) : Demucs sépare la voix du reste dans le fichier final, puis chaque son prévu (`SFXE` et sons propres de chaque `Engage`) doit être présent (au moins 6 dB au-dessus du fond juste avant lui) et audible (12 dB au plus sous la voix au même moment). Un son que Demucs range avec la voix (cliquetis, frappe, swish bref) est mesuré en repli sur les pistes qui entrent telles quelles dans le mix (« OK (pistes) »). Un son qui échoue est remonté puis remesuré, trois essais au plus ; sinon le rendu s'arrête. Le mix passe par `sfxcheck.pre_norm` avant `fixaudio` (sans lui, des bruitages remontés faisaient sortir -12,5 LUFS). Ne jamais envoyer un rendu sans les lignes `BRUITAGES OK`. Bug d'origine (J2 P1 Melbourne-Sydney, 21 déc. 2026) : le rendu final face cam reprenait le `mix.wav` du premier rendu, sans les sons des appels, et baissait tous les bruitages sous la voix ; l'utilisateur ne les entendait plus. Un script de rendu final qui ne passe pas par `run_part` reconstruit donc ses bruitages (`build_sfx` de `SFXE` + `e.sfx()` de chaque `Engage`), ne baisse sous la voix que les nappes, et lance le même contrôle (modèle : `montages/MS_J2_final.py`) ;
- teasings de la partie précédente payés, teasing de fin présent, chaque appel à l'engagement de la liste présent une fois, à un moment distinct des autres, avec son animation `Engage` (`gfx18.appels` sans problème sur le script, puis l'image de chaque animation regardée dans le MP4 au moment du mot) ;
- une transition de route entre deux lieux, à chaque changement de lieu, aucun passage répété ;
- aucune musique, aucun son à créditer ;
- carte : chaque point au bon endroit, aucune étiquette qui se chevauche ou sort du cadre, noms de mer sur la mer ; mention `osm.ATTRIBUTION` présente dans chaque description de la page de publication ;
- encart illustré : reconnaissable comme illustration du premier au dernier plan, faits racontés vérifiés, muet en sortie de Lemo-Opuscar ou de motion (voix et sons ajoutés par le kit) ;
- miniature : planche `check()` regardée, image en premier plan (0,2 s), fichier `JX_PY_miniature_bulle.jpg` (`bulle=True`) joint au rendu final, sa planche `check()` regardée aussi ;
- page de publication : `pubpage.check` réussi (chaque champ dans sa limite et à au moins 90 %, compté en UTF-16 : un emoji compte 2 ; hashtags comptés par champ), ordre respecté.

Un contrôle qui échoue : corriger et refaire, sans envoyer. Dire les résultats chiffrés à l'utilisateur, et ce qui n'a pas pu être vérifié (le son est mesuré et estimé par des modèles, pas écouté).

## Textes de publication

**Aucun ressenti ni souvenir inventé dans les textes**, même pour atteindre 90 % : seulement ses mots du carnet. Pour remplir : faits vérifiés, panneaux photographiés, conseils pratiques sourcés. Relire chaque champ généré en entier avant l'envoi : `pubpage.check` ne compte que les caractères (J2, 21 déc. 2026 : ressentis inventés et sommaire YouTube coupé en deux par un bloc inséré, contrôle pourtant réussi).

**Utiliser toute la capacité de chaque champ** : au moins 90 % de la limite, sans la dépasser. Contenu utile uniquement : hook dans les premiers mots, histoire et anecdotes de chaque lieu (faits vérifiés), itinéraire, conseils pratiques, question pour les commentaires, appels à l'engagement. Pas de répétition ni de liste de mots-clés. Limites à confirmer sur chaque plateforme.

**Partie avec une carte** : la mention `osm.ATTRIBUTION` (60 caractères) va à la fin de la légende TikTok, de la publication Meta, de la description Snapchat, de la description YouTube et de la description Bulle, et compte dans leurs limites. Pas dans les titres.

**Ordre de publication de l'utilisateur, à respecter tel quel** :

| Ordre | Champ | Limite | Hashtags |
|---|---|---|---|
| 1 | TikTok, légende | 4 000 caractères dans l'application (2 200 via les outils de programmation : si l'application refuse, repasser à 2 200) | 3 à 5 pertinents, à la fin |
| 2 | Instagram + Facebook + Threads (une seule publication, option Meta) | 500 caractères, hashtags compris (limite de Threads) | 5 au plus |
| 3 | Snapchat Spotlight, description | 160 caractères, hashtags compris | 2 à 5 |
| 4 | YouTube Shorts, titre | 100 caractères, avec 1 ou 2 hashtags dedans | compris dans les 100 |
| 5 | YouTube Shorts, description | 5 000 caractères | hashtags supplémentaires à la fin ; 15 au plus pour titre + description réunis |
| 6 | Bulle, titre | 100 caractères (c'est le hook de la notification) | aucun |
| 7 | Bulle, description | 3 000 caractères, hashtags compris | 10, à la fin |

Bulle : limites données par l'utilisateur, à confirmer dans l'application. Bulle demande aussi une catégorie, une sous-catégorie et une déclaration d'usage de l'IA : c'est l'utilisateur qui la coche, pas Claude ; ne pas la remplir à sa place ni lui affirmer qu'elle est inutile.

Avec des hashtags dans le titre, la rangée de hashtags affichée au-dessus du titre peut disparaître : c'est le choix de l'utilisateur, ne pas le remettre en cause.

**Livraison : une page de publication par partie** (artefact HTML publié, généré par `pubpage.py`), jamais une page pour plusieurs parties. Les champs y sont dans l'ordre ci-dessus, chacun avec son nombre de caractères et un bouton **Copier**.

Facebook Reels : 90 s maximum si la vidéo est enregistrée dans l'application Facebook, 3 min si elle est importée. À confirmer avant publication.

## Sortie pour chaque partie

0. **Nettoyage avant tout envoi** (règle de l'utilisateur, 1er janv. 2027) : `python3 kit/outils/nettoie.py FICHIER...` sur chaque fichier livré (MP4, miniatures, prompteur, sons, PDF, script, et page HTML avant sa publication), en dernier, après tous les contrôles. Il retire les métadonnées sans réencoder, les caractères invisibles des textes, vérifie, et garde l'original dans `_raw/`. Un fichier en échec n'est pas envoyé. Donner avant l'envoi un résumé court : chemin, tags retirés, codec, résolution, i/s. Jamais sur les rushes : leur date sert à la miniature. Un fichier portant une marque de provenance IA n'est pas nettoyé : le dire à l'utilisateur, qui le déclare sur la plateforme ; ne pas contourner en le réencodant ou en le collant dans un montage sans le lui signaler.

1. Avec le premier rendu : en méthode face cam, seulement la vidéo du prompteur karaoké (`JX_PY_prompteur.mp4`) de chaque partie, plus, si un téléchargement Openverse a échoué, la liste des sons à joindre. Aucun fichier de script envoyé : l'utilisateur ne lit que le prompteur (le script reste dans `montages/`, il le demande s'il en a besoin ; choix du 15 déc. 2026). Après une retouche, ne renvoyer que les prompteurs ; tout le reste (rendus, miniatures, pages) est renvoyé d'un seul envoi, rangé, après l'enregistrement de la face cam, pour qu'il n'ait pas à remonter la conversation.
2. Avec le rendu final : le MP4 (SendUserFile), la miniature Bulle `JX_PY_miniature_bulle.jpg` (SendUserFile) et la page de publication de la partie.
3. **Après toute retouche d'un rendu final**, même d'un seul plan : tout renvoyer d'un seul envoi, rangé, pour toutes les parties de la journée : rendus finaux (SendUserFile), miniatures Bulle (SendUserFile) et liens des pages de publication. L'utilisateur ne doit jamais avoir à remonter la conversation pour publier (choix du 16 déc. 2026). **Règle définitive redite le 22 déc. 2026** : une fois tout fini, chaque réponse à une demande d'ajustement (son, texte, image, miniature…) renvoie l'intégralité des documents finaux de toutes les parties de la journée, même ceux qui n'ont pas changé : MP4, miniatures Bulle et pages de publication. Jamais le seul fichier retouché (erreur du 21 déc. : la partie 2 renvoyée seule, sans sa page). **Envoi sans aucun texte** (règle du 22 déc. 2026) : ni légende, ni message après ; les fichiers sont la toute dernière chose de la conversation, pour qu'il tombe dessus en revenant et publie. Commit, fusion et problème à signaler passent avant l'envoi, jamais après. Tant que tout n'est pas fini, ou si le message ne demande pas d'ajustement, ne rien renvoyer.

## Points non vérifiés à signaler

- Aucun montage n'a encore été mené jusqu'au rendu final avec ce skill (Bonus Tailem : premier rendu fait) : le premier rendu final sert de test, le dire à l'utilisateur.
- Le détourage MatAnyone 2 a été vérifié sur l'exemple fourni avec l'outil (cheveux au vent gardés mèche à mèche, aucun liseré sur fond vert), pas encore sur une vraie prise face cam de l'utilisateur (dans la voiture, fond chargé) : sur le premier montage, regarder la planche `green_check` et dire le temps pris.
- La transcription turbo n'a été comparée à small que sur une voix de synthèse.
- Un gros téléchargement Google Drive (plusieurs Go) à travers le proxy de la session n'a pas été testé.
- La DA Boussole n'a été vue que sur des photos CC0 : vérifier la lisibilité du mandarine sur les premiers vrais rushes (ciel clair, sable) et le dire à l'utilisateur.
- Le serveur public d'OSRM (router.project-osrm.org) est un service de démonstration, sans garantie : s'il ne répond pas, `RouteMap` trace des lignes droites et le signale ; le cache évite de le rappeler pour une carte déjà faite.
- Je n'entends pas : les contrôles de voix, de son et de synchronisation sont des mesures et des estimations de modèles ; l'utilisateur fait l'écoute finale.
