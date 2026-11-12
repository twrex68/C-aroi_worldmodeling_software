"""Inventory the retained candidate and bounded official screening services."""
from pathlib import Path
from urllib.parse import urlencode
import argparse
import hashlib
import json
import sys
import time

import numpy as np
import rasterio
from scipy.ndimage import label, find_objects
from c1_etopo_windows_v11 import verified_windows_response

R = Path(__file__).resolve().parents[4]
B = R/'ChatGPT/world_model/evidence/LP_R04_20261025'
read = lambda p: json.loads(p.read_text(encoding='utf-8-sig'))
ap = argparse.ArgumentParser()
ap.add_argument('--out', required=True, type=Path)
a = ap.parse_args()
a.out.mkdir()
sys.stdout = (a.out/'stdout.txt').open('x', buffering=1)
sys.stderr = (a.out/'stderr.txt').open('x', buffering=1)
path = B/'district_priority_masks_20261111/out/review_masks.npz'
assert hashlib.sha256(path.read_bytes()).hexdigest() == '69c86542cae032ceb2a73ab720a5cd17b6f1817f5b53d33dc35e9b18a5b3bb8a'
with np.load(path) as f:
    candidate = f['uruguay_lomadas_expanded_candidate']
q = read(B/'district_qualification_capacity_r2_20261111/out/REPORT.json')['references'][0]
with rasterio.open(R/q['grid']) as ds:
    transform, crs = ds.transform, ds.crs
    assert ds.shape == candidate.shape and ds.res == (25, 25)
groups, count = label(candidate, np.ones((3, 3), bool))
sizes = np.bincount(groups.ravel())
components = []
for i, sl in enumerate(find_objects(groups), 1):
    if sl is None:
        continue
    ys, xs = sl
    components.append(dict(id=i, cells=int(sizes[i]), area_km2=int(sizes[i])/1600,
                           bbox_yxyx=[ys.start, ys.stop, xs.start, xs.stop]))
components.sort(key=lambda r: -r['cells'])
tiles = []
for y in range(0, candidate.shape[0], 320):
    for x in range(0, candidate.shape[1], 320):
        y1, x1 = min(y+320, candidate.shape[0]), min(x+320, candidate.shape[1])
        cells = int(candidate[y:y1, x:x1].sum())
        if not cells:
            continue
        west, north = transform*(x, y)
        east, south = transform*(x1, y1)
        tiles.append(dict(id=f'r{y}_c{x}', bbox_yxyx=[y, y1, x, x1],
                          bounds_utm=[west, south, east, north], candidate_km2=cells/1600))
report = dict(candidate_km2=int(candidate.sum())/1600, crs=crs.to_string(),
              transform=list(transform), components=count, largest_components=components[:100],
              area_components_below_1km2=sum(r['area_km2'] for r in components if r['area_km2'] < 1),
              imagery_tiles=tiles, source_record=q, layouts=0, terrain_attempts=0)
(a.out/'INVENTORY.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
items = [
    ('forest_2015_layer', 'https://sit.mvot.gub.uy/arcgis/rest/services/04_MTERR/PRODUCCI%C3%93N/MapServer/3?f=pjson'),
    ('forest_service', 'https://sit.mvot.gub.uy/arcgis/rest/services/04_MTERR/PRODUCCI%C3%93N/MapServer?f=pjson'),
    ('national_hydro_wfs', 'https://mapas.ide.uy/geoservicios/WFS/WFS_Uruguay_IDEuy_Hidrografia_Nacional?service=WFS&version=2.0.0&request=GetCapabilities'),
    ('urban_areas_wfs', 'https://mapas.ide.uy/geoservicios/WFS/WFS_Uruguay_IDEuy_Areas_Urbanizadas_Nacional?service=WFS&version=2.0.0&request=GetCapabilities'),
    ('rural_roads_wfs', 'https://geoservicios.mtop.gub.uy/geoserver/caminerias_intendencias/wfs?service=WFS&version=2.0.0&request=GetCapabilities'),
    ('base_map_wms', 'https://visualizador.ide.uy/descargas/datos/Documentos_IDE/WMS_Uruguay_IDEuy_Mapa_Base')]
results = []
for name, url in items:
    item = dict(id=name, url=url)
    try:
        dest = a.out/name
        with verified_windows_response(url, 5_000_000, dest, request_seconds=20):
            pass
        payload = dest/'response.bin'
        raw = payload.read_bytes()
        item.update(path=str(payload.relative_to(R)), bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
    except Exception as exc:
        item['failure'] = repr(exc)
    results.append(item)
    (a.out/(name+'.json')).write_text(json.dumps(item, indent=2), encoding='utf-8')
    print(json.dumps(item), flush=True)
(a.out/'SERVICES.json').write_text(json.dumps(results, indent=2), encoding='utf-8')
print(json.dumps(dict(area=report['candidate_km2'], components=count, tiles=len(tiles),
                      largest=components[:8], small_area=report['area_components_below_1km2'])), flush=True)
