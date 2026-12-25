"""Aperçus 9:16 de chaque élément du kit, rendus par le vrai code (DA d'engine.py).
Usage : python3 kit/outils/apercus.py [NOM ...]   -> kit/previews/NOM.jpg (720x1280)
Fonds : photos CC0 de kit/previews/fonds (provenance dans les .json)."""
import os, sys
from PIL import Image, ImageEnhance
K = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
sys.path.insert(0, os.path.join(K, 'code'))
import gfx, gfx4, gfx5, gfx6, gfx7, gfx8, gfx9, gfx10, gfx11, gfx12, gfx13, gfx14, gfx15, gfx16, gfx17, gfx18, gfx19, gfx20, gfx21
from engine import W, H
from cover import Cover

FONDS = os.path.join(K, 'previews', 'fonds')
PLAGE, ROUTE, GORGE = (os.path.join(FONDS, f) for f in ('beach_sunset.jpg', 'desert_road.jpg', 'ocean_coast_cliffs.jpg'))
WORDS = [{'w': w, 't0': 0.3 * i, 't1': 0.3 * i + 0.28} for i, w in enumerate(
    "Le voilà, le Bunyip ! Une légende pour que les enfants ne nagent jamais seuls.".split())]

# (nom, fond, temps de l'aperçu, fabrique de l'élément)
SPECS = [
    ('title', GORGE, 2.0, lambda: gfx.Title(0, 5, 'JOUR 1 · ADÉLAÏDE – MELBOURNE', 'DERNIERS JOURS\nÀ ADÉLAÏDE', y=330)),
    ('banner', GORGE, 2.5, lambda: gfx.Banner(0, 5, 'MOUNT LOFTY SUMMIT', 'Adelaide Hills')),
    ('fact', ROUTE, 3.0, lambda: gfx.Fact(0, 5, '1802', 'Matthew Flinders baptise le sommet', y=330, big_size=150)),
    ('caption', PLAGE, 2.0, lambda: gfx.Caption(0, 5, 'Adélaïde, vue du sommet', y=330)),
    ('endcard', PLAGE, 3.0, lambda: gfx.EndCard(0, 5, 'JOUR 2', 'pionniers, pélicans et homard géant', y=620)),
    ('subs', GORGE, 1.65, lambda: gfx.Subs(WORDS, lambda t: 960)),
    ('archive', ROUTE, 3.0, lambda: gfx.Archive(0, 5, GORGE, (0.1, 0.2, 0.9, 0.7), 'Gorges · photo d\'archive')),
    ('map', ROUTE, 4.5, lambda: gfx.MapAnim(0, 5, 0, 4, 4)),
    ('routemap', ROUTE, 4.5, lambda: gfx15.MapJ15(0, 5, 0, 5, 5)),
    ('realmap', ROUTE, 4.5, lambda: gfx4.RealMap(0, 5, ['Adelaide Arcade, Adelaide', 'Mount Lofty Summit, South Australia',
                                                         'Murray Bridge, South Australia'], 'JOUR 1', 'Adélaïde – Murray Bridge',
                                                         labels=['Adélaïde', 'Mount Lofty', 'Murray Bridge'])),
    ('odometer', ROUTE, 3.5, lambda: gfx4.Odometer(0, 4, 77, start=0, sub='Jour 1 · 77,3 km', y=380, dur=1.8)),
    ('height', GORGE, 4.0, lambda: gfx4.HeightGauge(0, 5, 45, 'HAUTEUR DES FALAISES', vmax=80,
                                                     refs=[(10, 'immeuble de 3 étages'), (30, 'baleine bleue')])),
    ('checklist', PLAGE, 4.5, lambda: gfx5.Checklist(0, 5, 'À FAIRE À ADÉLAÏDE', [('Adelaide Arcade', 1.0),
                                                     ('Mount Lofty', 2.0), ('Le Bunyip', 3.0), ('Pizza peri peri', None)])),
    ('continents', GORGE, 4.0, lambda: gfx5.ContinentSplit(0, 5, 2.0)),
    ('lengthcompare', ROUTE, 3.5, lambda: gfx6.LengthCompare(0, 5, [(53.5, 'Road train', True), (16.5, 'Semi français', False)],
                                                              title='LONGUEUR')),
    ('nameorigin', GORGE, 3.5, lambda: gfx6.NameOrigin(0, 5, 'MULYAWONK', 'le Bunyip des Ngarrindjeri',
                                                       'se prononce « Moul-ya-wonk »', y=330)),
    ('spotlight', GORGE, 3.0, lambda: gfx6.Spotlight(0, 5, 560, 900, 140, 'le pont du Galetas', lx=180, ly=560)),
    ('soundrings', PLAGE, 2.6, lambda: gfx7.SoundRings(0, 5, 540, 1100, 'le ressac', lx=380, ly=640)),
    ('stampcard', ROUTE, 3.5, lambda: gfx8.StampCard(0, 5, [('90 Mile Straight', 'Par 4', '263 m', 'Caiguna', 1.0)], before=7)),
    ('timeline', GORGE, 4.6, lambda: gfx9.Timeline(0, 5, [(0.6, '1802', 'Flinders cartographie la côte'),
                                                       (1.6, '1836', 'fondation d\'Adélaïde'),
                                                       (2.6, '1885', 'ouverture de l\'Arcade')], title='HISTOIRE')),
    ('blowhole', GORGE, 4.5, lambda: gfx10.BlowholeDiagram(0, 5, [(0.8, 'La pluie creuse une cheminée'),
                                                                  (2.0, 'La vague s\'engouffre dessous'),
                                                                  (3.2, 'L\'air et l\'eau jaillissent')])),
    ('pairtags', PLAGE, 3.0, lambda: gfx11.PairTags(0, 5, [(0.5, (520, 900), (90, 560), 'COCOTIER', 'Cocos nucifera'),
                                                          (1.2, (700, 1300), (560, 1450), 'TRANSATS', 'à louer')])),
    ('animalcard', PLAGE, 5.0, lambda: gfx12.AnimalCard(0, 6, 'PHALANGER RENARD', 'Trichosurus vulpecula',
                                                        [(1.0, 'TAILLE', 'celle d\'un chat'), (2.0, 'VIE', 'nocturne'),
                                                         (3.0, 'STATUT', 'espèce protégée')], y=330)),
    ('earthclock', GORGE, 5.5, lambda: gfx13.EarthClock(0, 6, [(1.0, 4.0, 'PREMIÈRE VIE', '3,8 Ga'),
                                                               (3.0, 23.9, 'HOMO SAPIENS', '300 000 ans')])),
    ('dossier', ROUTE, 5.5, lambda: gfx13.DossierCard(0, 6, 'DOSSIER · LE GARDIEN', [(0.5, 'Adelaide Arcade, 1887'),
                                                                                    (2.0, 'Mort dans le générateur')],
                                                       stamp=(4.2, 'CLASSÉ'))),
    ('shiptour', GORGE, 3.5, lambda: gfx14.ShipTour(0, 5, [(0.5, 'PASSERELLE'), (1.5, 'SALLE DES MACHINES'), (2.5, 'CALE')])),
    ('quotecard', PLAGE, 5.5, lambda: gfx15.QuoteCard(0, 6, 'La mer, ici, ne dort jamais.', 'Un gardien de phare',
                                                      source='panneau du site')),
    ('lottag', ROUTE, 1.5, lambda: gfx16.LotTag(0, 5, '37', 'Écuries', '1890 · venues de Tepko')),
    ('villagemap', ROUTE, 3.2, lambda: gfx16.TailemMap(0, 6, [(0.4, ['1', '2', '3']), (2.0, ['37', '36'])],
                                                        seen=['4', '5', '6', '7'], sub='Visite dans l\'ordre')),
    ('versus', PLAGE, 4.0, lambda: gfx17.VersusCard(0, 6, 'MANCHOT', 'PINGOUIN', [(0.6, 'HÉMISPHÈRE', 'SUD', 'NORD'),
                                                                                 (1.6, 'IL VOLE ?', 'NON', 'OUI')],
                                                    win=(2.8, 0))),
    ('swingbridge', GORGE, 2.2, lambda: gfx19.SwingBridge(0, 6, 0.5)),
    ('trestlewreck', GORGE, 3.5, lambda: gfx20.TrestleWreck(0, 6, 2.0, 'JUIN 1964 · LE DÉRAILLEMENT', '11 wagons déraillent, 3 tombent aussitôt')),
    ('orcahunt', PLAGE, 2.6, lambda: gfx21.OrcaHunt(0, 6, 4.0, 'EDEN · LES ORQUES ET LES BALEINIERS', 'elles poussent la baleine vers la barque', 'en échange : la langue de la baleine')),
    ('engage', PLAGE, 2.0, lambda: _Pile([gfx18.Engage(0, 6, k, sub=s, y=330 + 230 * i) for i, (k, s) in enumerate(
        [('like', "si t'as kiffé"), ('follow', 'pour la suite'), ('comment', 'ton avis'), ('share', 'à ton pote'),
         ('save', 'pour ton trip')])])),
]


class _Pile:
    """Plusieurs éléments sur un même aperçu."""
    def __init__(self, els): self.els = els
    def draw(self, base, t):
        for e in self.els: e.draw(base, t)


def render(name, bg, t, make):
    base = ImageEnhance.Contrast(Image.open(bg).convert('RGB').resize((W, H))).enhance(1.06).convert('RGBA')
    gfx.Vignette().draw(base, t)
    make().draw(base, t)
    out = os.path.join(K, 'previews', name + '.jpg')
    base.convert('RGB').resize((720, 1280), Image.LANCZOS).save(out, 'JPEG', quality=86)
    return out


def cover():
    c = Cover(hero=GORGE, title='GORGES\nTURQUOISE', day=3, part=1, parts=2, series='PERTH → ADÉLAÏDE', date='14 nov. 2026',
              place='Albany · Australie-Occidentale', insets=[PLAGE], km=1022)
    out = os.path.join(K, 'previews', 'cover.jpg')
    c.im.resize((720, 1280), Image.LANCZOS).save(out, 'JPEG', quality=86)
    return out


if __name__ == '__main__':
    want = set(sys.argv[1:])
    for s in SPECS:
        if not want or s[0] in want:
            try: print('ok', render(*s))
            except Exception as e: print('ÉCHEC', s[0], type(e).__name__, e)
    if not want or 'cover' in want:
        print('ok', cover())
