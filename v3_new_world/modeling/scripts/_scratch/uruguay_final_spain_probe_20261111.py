"""Bounded official MDT25 viability checks at the two approved Spain centres.

No footprint move, source qualification or area admission. Retain failures.
"""
from pathlib import Path
from urllib.parse import urlencode
import argparse
import hashlib
import json
import sys
import xml.etree.ElementTree as ET
import numpy as np
import rasterio
from pyproj import Transformer
from c1_etopo_windows_v11 import verified_windows_response

R = Path(__file__).resolve().parents[4]
ap = argparse.ArgumentParser()
ap.add_argument('--out', type=Path, required=True)
a = ap.parse_args()
a.out.mkdir()
sys.stdout = (a.out/'stdout.txt').open('x', buffering=1)
sys.stderr = (a.out/'stderr.txt').open('x', buffering=1)
base = 'https://servicios.idee.es/wcs-inspire/mdt?'
rows = []

def fetch(name, args, cap=5_000_000):
    url = base+urlencode(args)
    row = dict(id=name, url=url)
    rows.append(row)
    try:
        with verified_windows_response(url, cap, a.out/name, request_seconds=25):
            pass
        p = a.out/name/'response.bin'
        row.update(path=str(p.relative_to(R)), bytes=p.stat().st_size,
                   sha256=hashlib.sha256(p.read_bytes()).hexdigest())
        return p, row
    except Exception as exc:
        row['failure'] = repr(exc)
        return None, row

p, rec = fetch('capabilities', dict(service='WCS', version='2.0.1', request='GetCapabilities'))
if p:
    tree = ET.fromstring(p.read_bytes())
    ids = [e.text for e in tree.iter() if e.tag.endswith('}CoverageId')]
    rec['coverage_ids'] = ids
    selected = [v for v in ids if v == 'Elevacion25830_25']
    if selected:
        coverage = selected[0]
        desc, _ = fetch('describe', dict(service='WCS', version='2.0.1', request='DescribeCoverage', coverageId=coverage))
        for name, lat, lon in [('campina_cordoba', 37.55, -4.85), ('campina_guadalete', 36.80, -6.00)]:
            cx, cy = Transformer.from_crs(4326, 25830, always_xy=True).transform(lon, lat)
            cx, cy = round(cx/25)*25, round(cy/25)*25
            bounds = [cx-3200, cy-3200, cx+3200, cy+3200]
            args = [('service', 'WCS'), ('version', '2.0.1'), ('request', 'GetCoverage'),
                    ('coverageId', coverage), ('format', 'image/tiff'),
                    ('subset', f'x({bounds[0]},{bounds[2]})'),
                    ('subset', f'y({bounds[1]},{bounds[3]})')]
            tile, row = fetch(name, args, 8_000_000)
            row.update(centre_latlon=[lat, lon], requested_bounds=bounds, probe_only=True)
            if tile:
                try:
                    with rasterio.open(tile) as ds:
                        raw = ds.read(1)
                        valid = ds.read_masks(1) > 0
                        assert ds.crs.to_epsg() == 25830 and ds.count == 1
                        assert ds.res == (25, 25) and np.any(valid)
                        assert np.isfinite(raw[valid]).all() and -1000 < raw[valid].min() < raw[valid].max() < 9000
                        row.update(numeric_readback=True, spacing_m=list(ds.res), shape=list(ds.shape),
                                   crs=ds.crs.to_string(), transform=list(ds.transform), nodata=ds.nodata,
                                   numeric_cells=int(valid.sum()), numeric_km2=int(valid.sum())/1600,
                                   minimum_m=float(raw[valid].min()), maximum_m=float(raw[valid].max()))
                except Exception as exc:
                    row['readback_failure'] = repr(exc)
            print(json.dumps(row), flush=True)
report = dict(results=rows, newly_admitted_area_km2=0, layouts=0,
              basis='Measured A1 deficit remains 519.203125 km2 even if Uruguay is confirmed.',
              qualification='Small viability probes only; coverage, licence/datum confirmation, imagery, exclusions and overlap remain required.',
              official_product='https://pnoa.ign.es/web/portal/pnoa-lidar/productos-a-descarga',
              official_service_listing='https://www.ign.es/web/es/ign/portal/ide-area-nodo-ide-ign',
              product_note='Official PNOA describes MDT25 as 25 m DTM, ETRS89 UTM in the peninsula, orthometric heights; first and second coverages exist.')
(a.out/'REPORT.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
