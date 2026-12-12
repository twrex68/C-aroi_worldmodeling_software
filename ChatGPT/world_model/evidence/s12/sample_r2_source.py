"""Read-only sample of lossless LP terrain packets from the verified rr46 catalog."""
import argparse
import csv
import hashlib
import json
import os
import re
import sys
import traceback
import zipfile
import zlib
from collections import defaultdict
from pathlib import Path

p = argparse.ArgumentParser()
for arg in ('root', 'work', 'out'):
    p.add_argument('--'+arg, type=Path, required=True)
args = p.parse_args()
args.out.mkdir()
def failed(kind, value, trace):
    (args.out/'FAILURE.txt').write_text(''.join(traceback.format_exception(kind,value,trace)),encoding='utf8')
sys.excepthook = failed

import numpy as np
import rasterio
from world_model.obligations import declared
from world_model.obligations.registry_lib import Registry

root = Path(os.environ['CEAROI_ROOT'])
declared.require_inside('lp',[0,0,7572,8192],root=root)
lookup = Registry(str(root)).check(dict(bbox=[0,0,7572,8192]))
(args.out/'lookup.json').write_text(json.dumps(lookup,indent=1),encoding='utf8')
store = Path('F:/LP-terrain')
catalog = store/'restart/whole-LP/catalog-2fafd9e80655/products.csv'
assert hashlib.sha256(catalog.read_bytes()).hexdigest() == 'fbbed9f76a110ea3c3d777601828c2beab85cff951bbee7f8f6d09b5d8ea764f'
with catalog.open(encoding='utf-8-sig',newline='') as f:
    index = {r['relative_file']:r for r in csv.DictReader(f)}
assert len(index) == 15262

def classify(path):
    if re.match(r'restart/\d+-\d+/',path):
        if path.endswith('.bin') and '/b24_74_' in path:
            return 'whole coastal catchments' if index[path]['release'].startswith('coastal-catchments') else 'coastal plain journals'
        if path.endswith('surface-and-drainage.npz'):
            return 'coastal frontage'
        if path.endswith(('terrain.npz','terrain-and-drainage.npz')):
            return 'inland extension' if '/inland-' in path else 'plain interior'
    if path.startswith('restart/eastern-coastal-joins/') and path.endswith('.npz'):
        return 'eastern coastal joins'
    if path.startswith('restart/whole-LP/eastern-contacts/') and path.endswith('/terrain.npz'):
        return 'eastern contacts'
    if path.startswith('restart/') and path.endswith('/terrain-and-drainage.npz'):
        return path.split('/')[1]
    if path.startswith('restart/saral-carrand-central-canyon/') and path.endswith('terrain-and-receivers.npz'):
        return 'central canyon'
    if path.startswith('restart/P9/') and path.endswith(('hills.npz','terrain.npz')):
        return 'P9 hills' if path.endswith('hills.npz') else 'P9 terrain'
    if path.startswith('restart/northeastern-drawn-river/') and path.endswith('banks.npz'):
        return 'river banks'
    if re.match(r'restart/.*river.*?/terrain(-\d+)?.npz$',path):
        return path.split('/')[1]
    if path.startswith('terrain/islands/') and path.endswith('land-and-marine-stage-50m.tif'):
        return 'plateau islands'
    if path.startswith('terrain/fjords/v5/') and path.endswith('/terrain.tif'):
        return 'fjord v5'
    if path.startswith('water/inland/') and re.search(r'/\d+-\d+.npz$',path):
        return 'inland water flanks' if 'flanks' in path else 'inland water'
    if path.startswith('water/fjords/r13-') and path.endswith('.npz'):
        return 'mouth 50 m' if 'revised-mouth' in path else 'mouth controls 250 m'
    if path.startswith('terrain/fjords/r13-') and path.endswith('.npz'):
        return 'shelf and trough 250 m'


def verify(path):
    row = index[path]
    file = store/path
    assert file.stat().st_size == int(row['bytes'])
    with file.open('rb') as f:
        assert hashlib.file_digest(f,'sha256').hexdigest() == row['sha256'], path
    if path.endswith(('.npz','.bin')):
        with zipfile.ZipFile(file) as archive:
            assert archive.testzip() is None
    return file


def read(family,path):
    file = verify(path)
    extra = []
    if path.endswith('.tif'):
        with rasterio.open(file) as grid:
            codec = grid.compression.name
            assert codec.lower() in ('deflate','zstd','lzw','packbits'),codec
            a = grid.read(1)
            valid = int(np.count_nonzero((grid.read_masks(1)>0)&np.isfinite(a)))
            field = grid.descriptions[0] or 'band 1'
        stem = path.split('/',1)[1].rsplit('/',1)[0]
        if family == 'plateau islands':
            extra = ['drainage/'+stem+'/receivers-and-controls.npz','restart/'+stem+'/construction.json']
        else:
            extra = ['restart/'+stem+'/owned.npz','restart/'+stem+'/restart.json']
    else:
        with np.load(file,allow_pickle=False) as bundle:
            field = next((x for x in ('land_height_m','height','height_m','ground_or_bed_m','terrain_m',
                'elevation','bed_m','z','ground_m') if x in bundle),None)
            if not field:
                raise ValueError((path,bundle.files))
            a = np.ascontiguousarray(bundle[field])
        valid = int(np.isfinite(a).sum())
        with zipfile.ZipFile(file) as archive:
            codec = 'zip:'+','.join(map(str,sorted({i.compress_type for i in archive.infolist()})))
    for other in extra:
        verify(other)
    total = sum(int(index[x]['bytes']) for x in [path]+extra)
    # Same codec across families, no precision conversion. Verify every chunk.
    raw = memoryview(a).cast('B')
    encoder = zlib.compressobj(6)
    decoder = zlib.decompressobj()
    size = offset = 0
    for pos in range(0,len(raw)+1048576,1048576):
        packed = encoder.compress(raw[pos:pos+1048576]) if pos < len(raw) else encoder.flush()
        size += len(packed)
        restored = decoder.decompress(packed)
        assert restored == raw[offset:offset+len(restored)]
        offset += len(restored)
    assert decoder.eof and offset == len(raw)
    return dict(family=family,path=path,companions=extra,field=field,dtype=str(a.dtype),
                codec=codec,cells=a.size,finite=valid,retained=total,field_bytes=size,
                sha256=index[path]['sha256'])

groups = defaultdict(list)
for path in index:
    family = classify(path)
    if family:
        groups[family].append(path)
summary = []
with (args.out/'packets.jsonl').open('x',encoding='utf8') as log:
    for family, paths in sorted(groups.items()):
        paths.sort(key=lambda k:(int(index[k]['bytes']),k))
        selected = paths if len(paths)<=9 else [paths[round((len(paths)-1)*q/4)] for q in range(5)]
        rows = []
        for path in selected:
            row = read(family,path)
            print(json.dumps(row),file=log,flush=True)
            rows.append(row)
        cells, valid, retained, field = [sum(r[k] for r in rows) for k in ('cells','finite','retained','field_bytes')]
        summary.append(dict(family=family,sampled=len(rows),available=len(paths),cells=cells,
            finite=valid,retained_bytes=retained,bytes_per_cell=retained/cells,
            bytes_per_finite=retained/valid if valid else None,field_only_per_cell=field/cells))
with (args.out/'families.csv').open('x',encoding='utf8',newline='') as f:
    writer = csv.DictWriter(f,fieldnames=summary[0])
    writer.writeheader()
    writer.writerows(summary)
