"""Locate native-file checks from retained source arrays without changing terrain.
REUSE CHECK: prior source readbacks provide archive identities and fixed geometry.
This selects one nearest-centre zero/nonzero edge and lists catalogue candidates;
bounding-envelope inclusion alone is not native-sheet or source-lineage proof.
"""
from pathlib import Path
import hashlib, json, os, sys, zipfile, xml.etree.ElementTree as E
import numpy as np
import rasterio
from pyproj import CRS, Transformer

root = Path(__file__).resolve().parents[4]
read = lambda p: json.loads(p.read_text(encoding='utf-8-sig'))
cfg = read(Path(sys.argv[1]))
campaign = root / cfg['campaign']; out = campaign / 'out'
out.mkdir(); (campaign / 'work').mkdir()
sys.stderr = (campaign / 'work' / 'stderr.log').open('x', encoding='utf-8')
def sha(p):
    with p.open('rb') as f: return hashlib.file_digest(f, 'sha256').hexdigest()
def publish(name, obj):
    p = out / name
    with p.open('x', encoding='utf-8') as f:
        json.dump(obj, f, indent=2, ensure_ascii=False); f.flush(); os.fsync(f.fileno())
    assert read(p) == json.loads(json.dumps(obj))

source = root / cfg['poland']; m = read(source / 'manifest.json')
archive = source / 'raw_gis_assets.zip'; assert sha(archive) == m['archive_sha256']
plan = read(root / cfg['poland_plan']); lat, lon = plan['centre_wgs84']
local = CRS.from_proj4(f'+proj=aeqd +lat_0={lat} +lon_0={lon} +datum=WGS84 +units=m +no_defs')
to_local = Transformer.from_crs(plan['epsg'], local, always_xy=True)
to_geo = Transformer.from_crs(plan['epsg'], 4326, always_xy=True)
choices = []
with zipfile.ZipFile(archive) as z:
    for row in m['assets']:
        with z.open(row['member']) as f: assert hashlib.file_digest(f, 'sha256').hexdigest() == row['sha256']
        with rasterio.open('/vsizip/' + archive.as_posix() + '/' + row['member']) as d:
            a = d.read(1); zero = a == 0
            iy, ix = np.nonzero((zero[:, :-1] != zero[:, 1:]) & np.isfinite(a[:, :-1]) & np.isfinite(a[:, 1:]))
            if not iy.size: continue
            x, y = d.transform * (ix + 1, iy + .5)
            lx, ly = to_local.transform(x, y)
            ok = (abs(lx) < 24000) & (abs(ly) < 24000)
            if not ok.any(): continue
            k = int(np.argmin(np.where(ok, lx*lx + ly*ly, np.inf)))
            r, c = int(iy[k]), int(ix[k]); points = []
            for col in (c, c+1):
                px, py = d.transform * (col+.5, r+.5); east, north = to_geo.transform(px, py)
                points.append(dict(row=r, column=col, xy_m=[px, py], lonlat=[east, north], height_m=float(a[r,col])))
            choices.append(dict(member=row['member'], source_sha256=row['sha256'], distance_from_centre_m=float(np.hypot(lx[k], ly[k])), points=points))
chosen = min(choices, key=lambda r: r['distance_from_centre_m'])
source = root / cfg['poland_index']; m = read(source / 'manifest.json'); archive = source / 'raw_gis_assets.zip'
assert sha(archive) == m['archive_sha256']
with zipfile.ZipFile(archive) as z:
    row = next(r for r in m['assets'] if r['id'] == 'source_footprints')
    raw = z.read(row['member']); assert hashlib.sha256(raw).hexdigest() == row['sha256']; index = E.fromstring(raw)
ns = {'gml': 'http://www.opengis.net/gml/3.2'}; candidates = []
for feature in index.iter():
    if not feature.tag.startswith('{http://www.gugik.gov.pl}Skorowidz'): continue
    envelope = feature.find('gml:boundedBy/gml:Envelope', ns)
    if envelope is None: continue
    assert envelope.attrib['srsName'].endswith('2180')
    lower = list(map(float, envelope.find('gml:lowerCorner', ns).text.split()))
    upper = list(map(float, envelope.find('gml:upperCorner', ns).text.split()))
    if not all(lower[0] <= p['xy_m'][1] <= upper[0] and lower[1] <= p['xy_m'][0] <= upper[1] for p in chosen['points']): continue
    fields = {c.tag.rsplit('}',1)[-1]: c.text for c in feature if c.tag.startswith('{http://www.gugik.gov.pl}')}
    candidates.append(dict(fields=fields, envelope_northing_easting_m=[lower, upper], feature_id=feature.attrib))
publish('POLAND_SELECTION.json', dict(status='NATIVE_COMPARISON_TARGET_NOT_ELIGIBILITY', selection=chosen, candidates=candidates,
    selection_rule='Nearest fixed-centre horizontal zero/nonzero source edge inside the 50 km view with a 1 km edge margin',
    index_sha256=row['sha256'], envelope_inclusion_only=True, eligible=False))

arrays = []; inputs = []; tile = None
for folder in cfg['japan']:
    folder = root / folder; report = read(folder / 'READBACK.json')
    entry = next(r for r in report['tiles'] if r['sample']['id'] == 'centre')
    p = folder / 'centre.npz'; assert sha(p) == entry['saved_sha256']
    if tile is not None: assert all(tile[k] == entry['sample'][k] for k in ['zoom','x','y'])
    tile = entry['sample']
    with np.load(p) as f: arrays.append(f['height_m'])
    inputs.append(dict(path=str(p.relative_to(root)), sha256=entry['saved_sha256']))
missing = ~np.isfinite(arrays[0]) & ~np.isfinite(arrays[1]); rows, cols = np.nonzero(missing)
world = 2*np.pi*6378137; step = world/(256*2**tile['zoom'])
to_geo = Transformer.from_crs(3857, 4326, always_xy=True)
records = []
for r,c in zip(rows,cols):
    x = -world/2+(tile['x']*256+int(c)+.5)*step
    y = world/2-(tile['y']*256+int(r)+.5)*step
    east,north = to_geo.transform(x,y)
    records.append(dict(row=int(r),column=int(c),lonlat=[east,north]))
publish('JAPAN_TARGET.json',dict(status='NATIVE_ACCESS_PENDING',inputs=inputs,tile=tile,missing_cells=records,
    missing_pixel_footprint_lonlat=[list(to_geo.transform(-world/2+(tile['x']*256+int(cols.min()))*step, world/2-(tile['y']*256+int(rows.max())+1)*step)),
                                  list(to_geo.transform(-world/2+(tile['x']*256+int(cols.max())+1)*step, world/2-(tile['y']*256+int(rows.min()))*step))],
    native_access='Official GSI download service requires user registration and login. No account or authenticated download used.',eligible=False))
print(json.dumps(dict(poland=chosen,candidates=candidates,japan_missing_cells=len(records)),ensure_ascii=False))
