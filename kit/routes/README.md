# Banque de plans de route : index

Plans de route de l'utilisateur, réutilisés comme transition entre deux lieux (règle « Transition de route » du skill `montage-cloud`). Les vidéos sont sur son Drive, dans « Banque plans de route » (sous-dossier du dossier des rushes), un dossier par type de route ; ici, seulement l'index : ce repo est public et les vidéos sont lourdes.

Ordre de choix : 1) drone qui suit la voiture, seule sur la route ; 2) plan filmé depuis l'habitacle.

| Fichier | Dossier Drive | Sur le Drive | Vue | Passage utile | Ce que l'image montre | Tourné le |
|---|---|---|---|---|---|---|
| IMG_2592.mp4 | bitume en forêt | oui (720p compressé) | habitacle | 0 à 5 s, 9 à 13 s (deux passages différents) | longue courbe à droite, route goudronnée, eucalyptus | 9 déc. 2026 |
| IMG_2591.mov | bitume en forêt | non, à déposer | habitacle | 0 à 1,2 s seulement, avec `speed=0.6` (2 s à l'écran) ; ensuite le téléphone bascule | route goudronnée droite, eucalyptus, ciel bleu | 9 déc. 2026 |
| IMG_2574.mov | gravier en forêt | non, à déposer | habitacle | 0 à 11 s | piste droite entre de grands eucalyptus, reflets du pare-brise, capot en bas | 9 déc. 2026 |
| DJI_20261209131432_0004_D | gravier en forêt | non, attendre l'original | drone | 5 à 24 s | voiture suivie de dos entre les arbres, eau seulement à l'horizon : le plus réutilisable | 9 déc. 2026 |
| DJI_20261209131349_0003_D | gravier au bord de l'eau | non, attendre l'original | drone | 21 à 34 s | voiture suivie de dos, digue de pierres et eau à droite | 9 déc. 2026 |
| DJI_20261209131308_0002_D | gravier au bord de l'eau | non, attendre l'original | drone | 4 à 19 s | voiture vue du dessus, arbres et eau | 9 déc. 2026 |
| DJI_20261209131153_0001_D | gravier au bord de l'eau | non, attendre l'original | drone | 14 à 34 s | voiture vue du dessus, digue de pierres et eau | 9 déc. 2026 |

## Ajouter un plan

1. Regarder les images, noter le passage utile. Pour les plans de drone ci-dessus, les temps viennent des copies compressées : les revérifier sur l'original.
2. Original déjà sur le Drive : `copy_file` du connecteur vers le dossier du type (pas encore testé : vérifier la taille de la copie). Jamais les copies compressées des plans de drone (demande de l'utilisateur).
3. Fichier reçu seulement dans l'appli : `create_file` refuse au-delà d'environ 7 Mo ; demander à l'utilisateur de le déposer sur le Drive.
4. Créer le dossier s'il manque (bord de mer, ville, campagne, montagne…), puis ajouter la ligne ici.
