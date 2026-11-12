"""Check advertised grid phase and cross-product witnesses at approved centres.

REUSE CHECK: uruguay_final_spain_probe and retained national_source_readback
provide the endpoints and prior windows. This changes request registration,
adds a small MDT05 witness and compares values without admitting any area.
"""
from pathlib import Path
from urllib.parse import urlencode
import argparse
import hashlib
import json
import xml.etree.ElementTree as ET
import numpy as np
import rasterio
from rasterio.warp import reproject, Resampling
from c1_etopo_windows_v11 import verified_windows_response

R = Path(__file__).resolve().parents[4]
B = R/'ChatGPT/world_model/evidence/LP_R04_20261025'
ap = argparse.ArgumentParser()
ap.add_argument('--out', type=Path, required=True)
out = ap.parse_args().out
out.mkdir()
rows, comparisons = [], []
old = json.loads((B/'uruguay_final_spain_probe_20261111/out/REPORT.json').read_text())
base = 'https://servicios.idee.es/wcs-inspire/mdt?'
def fetch(name, params):
    row = dict(id=name, url=base+urlencode(params)); rows.append(row)
    try:
        with verified_windows_response(row['url'], 8_000_000, out/name, request_seconds=22):
            pass
        p = out/name/'response.bin'
        row.update(path=str(p.relative_to(R)), bytes=p.stat().st_size, sha256=hashlib.sha256(p.read_bytes()).hexdigest())
        return p, row
    except Exception as exc:
        row['failure'] = repr(exc)
        return None, row
def describe(p):
    tree = ET.fromstring(p.read_bytes())
    ns = {'g': 'http://www.opengis.net/gml/3.2'}
    origin = [float(v) for v in tree.find('.//g:origin/g:Point/g:pos', ns).text.split()]
    return dict(origin=origin, offsets=[[float(v) for v in e.text.split()] for e in tree.findall('.//g:offsetVector', ns)],
                units=[e.attrib for e in tree.iter() if e.tag.endswith('}uom')])
metadata = {'25': describe(B/'uruguay_final_spain_probe_20261111/out/describe/response.bin')}
p, _ = fetch('describe5', dict(service='WCS', version='2.0.1', request='DescribeCoverage', coverageId='Elevacion25830_5'))
if p:
    metadata['5'] = describe(p)
for prior in [r for r in old['results'] if r.get('numeric_readback')]:
    name = prior['id']; x0, y0, x1, y1 = prior['requested_bounds']
    sources = {}
    for spacing, half in [(25, 3200), (5, 1000)]:
        if str(spacing) not in metadata:
            continue
        ox, oy = metadata[str(spacing)]['origin']
        cx, cy = (x0+x1)/2, (y0+y1)/2
        left = ox + np.floor((cx-half-ox)/spacing)*spacing-spacing/2
        bottom = oy + np.floor((cy-half-oy)/spacing)*spacing-spacing/2
        bounds = [float(left), float(bottom), float(left+2*half), float(bottom+2*half)]
        params = [('service', 'WCS'), ('version', '2.0.1'), ('request', 'GetCoverage'),
                  ('coverageId', f'Elevacion25830_{spacing}'), ('format', 'image/tiff'),
                  ('subset', f'x({bounds[0]},{bounds[2]})'), ('subset', f'y({bounds[1]},{bounds[3]})')]
        p, row = fetch(name+f'_{spacing}', params); row['requested_bounds'] = bounds
        if p:
            with rasterio.open(p) as ds:
                z = ds.read(1); valid = (ds.read_masks(1)>0) & np.isfinite(z)
                assert ds.crs.to_epsg() == 25830 and ds.res == (spacing, spacing)
                phase = [float((ds.transform.c+spacing/2-ox)%spacing), float((ds.transform.f-spacing/2-oy)%spacing)]
                assert phase == [0, 0] and valid.all()
                row.update(shape=list(z.shape), transform=list(ds.transform), spacing_m=spacing, phase_m=phase,
                           numeric_cells=int(valid.sum()), minimum=float(z.min()), maximum=float(z.max()), nodata=ds.nodata,
                           dtype=str(z.dtype), tags=ds.tags(), numeric_readback=True)
                sources[spacing] = (z.astype(float), ds.transform, ds.crs)
    if len(sources) == 2:
        z, t, crs = sources[25]; fine, ft, fc = sources[5]; avg = np.full(z.shape, np.nan)
        reproject(fine, avg, src_transform=ft, src_crs=fc, dst_transform=t, dst_crs=crs,
                  dst_nodata=np.nan, resampling=Resampling.average)
        inside = np.zeros(z.shape, bool); inside[2:-2, 2:-2] = True
        from scipy.ndimage import binary_erosion
        keep = binary_erosion(np.isfinite(avg), iterations=2) & inside
        d = z[keep]-avg[keep]
        comparisons.append(dict(id=name, cells=int(keep.sum()), median_m=float(np.median(d)),
            p95_absolute_m=float(np.percentile(abs(d),95)), maximum_absolute_m=float(max(abs(d))),
            interpretation='Cross-product consistency only; neither grid is independent ground truth.'))
report = dict(results=rows, metadata=metadata, comparisons=comparisons, newly_admitted_area_km2=0,
              layouts=0, qualification='Registration and small numeric witnesses only; release/datum and broader screening remain required.')
(out/'REPORT.json').write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')
print(json.dumps(comparisons))
