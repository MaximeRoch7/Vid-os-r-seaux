"""Données réelles des cartes : côte (polygones de terres OSM), tracés sur les vraies routes (OSRM),
lieux par leur nom (Nominatim). Réponses en cache dans kit/cartes/cache (commité : une carte refaite
est identique et ne dépend plus du réseau).

Données © OpenStreetMap (ODbL). Toute publication qui montre une de ces cartes porte ATTRIBUTION dans
sa description (TikTok, Meta, Snapchat, YouTube, Bulle). Polygones de terres : bash installer.sh.
"""
import hashlib, json, math, os, time, urllib.parse, urllib.request

ATTRIBUTION = 'Carte : données © OpenStreetMap, openstreetmap.org/copyright'
LAND = '/root/cartes/simplified-land-polygons-complete-3857/simplified_land_polygons.shp'
RIVERS = '/root/cartes/ne_10m_rivers_lake_centerlines/ne_10m_rivers_lake_centerlines.shp'   # Natural Earth :
LAKES = '/root/cartes/ne_10m_lakes/ne_10m_lakes.shp'                                        # domaine public
CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'cartes', 'cache')
UA = {'User-Agent': 'kit-montage-boussole/1.0'}
R = 6378137.0
_last = [0.0]


def _get(url, pause=0.0):
    os.makedirs(CACHE, exist_ok=True)
    path = os.path.join(CACHE, hashlib.sha1(url.encode()).hexdigest()[:16] + '.json')
    if os.path.exists(path):
        return json.load(open(path))
    wait = _last[0] + pause - time.time()   # Nominatim : 1 requête par seconde au plus
    if wait > 0: time.sleep(wait)
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
        data = json.load(r)
    _last[0] = time.time()
    json.dump(data, open(path, 'w'))
    return data


def geocode(q):
    """'Murray Bridge, South Australia' -> (lon, lat) ; None si introuvable."""
    res = _get('https://nominatim.openstreetmap.org/search?' + urllib.parse.urlencode(
        {'q': q, 'format': 'json', 'limit': 1}), pause=1.1)
    return (float(res[0]['lon']), float(res[0]['lat'])) if res else None


def route(a, b):
    """Tracé routier en voiture de a à b ((lon, lat)) : liste de (lon, lat), None si pas de route."""
    url = ('https://router.project-osrm.org/route/v1/driving/'
           f'{a[0]:.5f},{a[1]:.5f};{b[0]:.5f},{b[1]:.5f}?overview=full&geometries=geojson')
    res = _get(url)
    if res.get('code') != 'Ok' or not res.get('routes'):
        return None
    if any(w.get('distance', 0) > 2000 for w in res.get('waypoints', [])):
        return None   # arrêt à plus de 2 km d'une route (île, bateau, sentier) : pas un trajet routier
    return [tuple(p) for p in res['routes'][0]['geometry']['coordinates']]


_land = []


def land(bounds):
    """Terres (polygones shapely en lon/lat) qui touchent bounds = (lon0, lon1, lat0, lat1) ; [] sans données."""
    import shapefile
    from shapely.geometry import shape, box
    import numpy as np, shapely
    if not os.path.exists(LAND):
        return []
    lon0, lon1, lat0, lat1 = bounds
    m = 0.2 * max(abs(lon1 - lon0), abs(lat1 - lat0))    # marge : la côte déborde du cadre, sans trou au bord
    x0, y0 = merc(min(lon0, lon1) - m, min(lat0, lat1) - m)
    x1, y1 = merc(max(lon0, lon1) + m, max(lat0, lat1) + m)
    if not _land:
        _land.append(shapefile.Reader(LAND))
    win = box(x0, y0, x1, y1)
    out = []
    for i, sh in enumerate(_land[0].shapes()):
        bx = sh.bbox
        if bx[2] < x0 or bx[0] > x1 or bx[3] < y0 or bx[1] > y1:
            continue
        g = shape(sh.__geo_interface__).buffer(0).intersection(win)
        if not g.is_empty:
            out.append(shapely.transform(g, lambda c: np.column_stack(unmerc(c[:, 0], c[:, 1]))))
    return out


_ne = {}


def water(bounds):
    """(fleuves, lacs) en lon/lat dans bounds : lignes et polygones shapely Natural Earth ; ([], []) sans données."""
    import shapefile
    from shapely.geometry import shape, box
    lon0, lon1, lat0, lat1 = bounds
    win = box(min(lon0, lon1), min(lat0, lat1), max(lon0, lon1), max(lat0, lat1))
    out = []
    for path in (RIVERS, LAKES):
        if not os.path.exists(path):
            out.append([]); continue
        if path not in _ne:
            _ne[path] = shapefile.Reader(path).shapes()
        got = []
        for sh in _ne[path]:
            bx = sh.bbox
            if bx[2] < win.bounds[0] or bx[0] > win.bounds[2] or bx[3] < win.bounds[1] or bx[1] > win.bounds[3]:
                continue
            g = shape(sh.__geo_interface__).buffer(0) if path == LAKES else shape(sh.__geo_interface__)
            g = g.intersection(win)
            if not g.is_empty: got.append(g)
        out.append(got)
    return out[0], out[1]


def merc(lon, lat):
    return lon * math.pi / 180 * R, math.log(math.tan(math.pi / 4 + math.radians(lat) / 2)) * R


def unmerc(x, y):
    import numpy as np
    return np.degrees(x / R), np.degrees(2 * np.arctan(np.exp(y / R)) - np.pi / 2)


if __name__ == '__main__':   # contrôle rapide : Adélaïde -> Murray Bridge, côte du golfe
    a, b = (138.6007, -34.9285), (139.2737, -35.1197)
    r = route(a, b)
    assert r and len(r) > 50 and math.dist(r[0], a) < 0.05 and math.dist(r[-1], b) < 0.05, r and r[:2]
    L = land((138.0, 139.6, -34.4, -35.8))
    assert L and any(p.contains(__import__('shapely.geometry', fromlist=['Point']).Point(138.6, -34.93)) for p in L)
    rv, lk = water((138.5, 139.6, -34.7, -35.6))
    assert rv, 'fleuve Murray absent'
    print('osm OK :', len(r), 'points de route,', len(L), 'polygones de terre,', len(rv), 'fleuves,', len(lk), 'lacs')
