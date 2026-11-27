"""Read the declared LP map window for the E021 northern-limit review."""
import argparse
from hashlib import file_digest
import json
import os
from pathlib import Path
import traceback
import zipfile

import numpy as np
from numpy.lib import format as npformat

from cearoi_native_geom_v1 import NativeTransform
from world_model.obligations import declared
from review_inputs import verify_inputs


BBOX = [900, 1600, 4400, 5200]
SHAPE = (7572, 8192)
Y0, X0, Y1, X1 = BBOX
RF = 'v3_new_world/modeling/intermediates/rf1/'
SOURCES = {
    'district_record': RF + 'districts_20260920_v9/lp_districts.json',
    'district_blocks': RF + 'districts_20260920_v9/lp_districts.npz',
    'ranges': RF + 'ranges_20260918_v3/lp_ranges.npz',
    'uplift_regions': RF + 'uplift_field_20260927_v2_lp/lp_uplift_field.npz',
    'partition': RF + 'partition_20260924_v17d_lp/lp_partition.npz',
    'registration': RF + 'c1/refit_drymatched_20260918/lp/candidate_transform.json',
}
NAMES = ('carrand', 'saral', 'wuran', 'osul')
READ_LAYER = {'district_blocks':'instance', 'ranges':'range_id', 'uplift_regions':'region_id', 'partition':'cls'}


def file_hash(path):
    with path.open('rb') as f:
        return file_digest(f, 'sha256').hexdigest()


def grid_window(path, key, box, shape=None):
    """Read only the requested field's row spans from a compressed NPY stream."""
    y0, x0, y1, x1 = box
    with zipfile.ZipFile(path) as archive, archive.open(key + '.npy') as f:
        if npformat.read_magic(f) != (1, 0):
            raise ValueError(f'Unsupported NPY header in {path.name}:{key}')
        size, fortran, dtype = npformat.read_array_header_1_0(f)
        if fortran or len(size) != 2 or (shape is not None and tuple(size) != shape):
            raise ValueError(f'Unexpected field shape or order in {key}')
        if not (0 <= y0 < y1 <= size[0] and 0 <= x0 < x1 <= size[1]):
            raise ValueError(f'{key} window outside source')
        offset = f.tell()
        out = np.empty((y1-y0, x1-x0), dtype=dtype)
        for i, row in enumerate(out):
            f.seek(offset + ((y0+i)*size[1] + x0)*dtype.itemsize)
            raw = f.read(row.size*dtype.itemsize)
            row[:] = np.frombuffer(raw, dtype=dtype, count=row.size)
        return out


def arguments():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('root', 'work', 'out'):
        p.add_argument('--'+name, type=Path, required=True)
    return p.parse_args()


def read_inputs(branch, data_root):
    declared.require_inside('lp', BBOX, root=data_root)
    review_hash = verify_inputs()
    paths = {key: data_root / name for key, name in SOURCES.items()}
    identity = {key: dict(path=SOURCES[key], sha256=file_hash(p)) for key,p in paths.items()}
    identity['cartographic_rulings'] = dict(sha256=review_hash)
    for key, layer in READ_LAYER.items():
        identity[key]['member'] = layer
    reg = NativeTransform.from_json(paths['registration'])
    if tuple(reg.source) != SHAPE:
        raise ValueError('LP registration shape mismatch')
    info = json.loads(paths['district_record'].read_text(encoding='utf-8-sig'))
    block = info['block_px']
    idx = next(i for i, d in enumerate(info['instances'], 1) if d['district_instance_id']=='LP-E021')
    box = [Y0//block, X0//block, (Y1+block-1)//block, (X1+block-1)//block]
    raw_blocks = grid_window(paths['district_blocks'], 'instance', box)
    ys = np.arange(Y0,Y1)//block - box[0]
    xs = np.arange(X0,X1)//block - box[1]
    district = raw_blocks[ys[:,None],xs] == idx
    classes = grid_window(paths['partition'], 'cls', BBOX, SHAPE)
    ranges = grid_window(paths['ranges'], 'range_id', BBOX, SHAPE).astype(np.uint8)
    region = grid_window(paths['uplift_regions'], 'region_id', BBOX, SHAPE) == 8
    # Partition classes 0,1,2,3 respectively encode ocean, fjord, lake and channel.
    dry = classes >= 4
    cross = branch/'ChatGPT/world_model/obligations/CROSSWALK.json'
    caps = json.loads(cross.read_bytes())['names']
    identity['crosswalk'] = dict(path=cross.relative_to(branch).as_posix(), sha256=file_hash(cross))
    lake_id = np.zeros_like(classes)
    for n, name in enumerate(NAMES, 1):
        loc = caps[name.upper()]['locator']
        p = data_root / loc['path']
        cy,cx = loc['origin_yx']
        h,w = loc['shape']
        if loc['type']!='cells_npz' or not (Y0<=cy<cy+h<=Y1 and X0<=cx<cx+w<=X1):
            raise ValueError(f'{name} footprint outside declared window')
        with p.open('rb') as f:
            if file_hash(p) != loc['sha256']:
                raise ValueError(f'{name} registered bed identity mismatch')
            with np.load(f, allow_pickle=False) as z:
                y, x = z['cell_y'], z['cell_x']
        if y.shape != x.shape or y.ndim != 1 or y.min()<0 or y.max()>=h or x.min()<0 or x.max()>=w:
            raise ValueError(f'Invalid sparse coordinates for {name}')
        y, x = y.astype(np.int32)+cy-Y0, x.astype(np.int32)+cx-X0
        if np.any(lake_id[y,x]):
            raise ValueError(f'Overlapping registered footprints at {name}')
        lake_id[y,x] = n
        identity[name] = dict(loc, cells=int(y.size), older_partition_nonlake_cells=int(np.count_nonzero(classes[y,x]!=2)))
    dry &= lake_id == 0
    return dict(classes=classes, district=district, dry=dry, ranges=ranges, lp8=region, lakes=lake_id,
                reg=reg, identity=identity)


def runs(mask, offset=X0):
    edges = np.flatnonzero(np.diff(np.r_[False, mask, False]))
    return (edges.reshape(-1,2) + offset).tolist()


def measure(layers):
    dry, d, r, lp8, lakes = (layers[k] for k in ('dry','district','ranges','lp8','lakes'))
    e = d & dry
    points = np.argwhere(e)
    subjects = dict(E021=e, R01=r==1, R03=r==3, R04=r==4, R05=r==5,
                    LP8=lp8, Carrand=lakes==1, Saral=lakes==2)
    # Exact intervals on selected transects, with 96-native-row spacing within E021 and
    # finer spacing at the northeastern end of Kav Oritha and the head of LP-8.
    by_y = {}
    for row in sorted(set(range(1728,3760,96)) | set(range(2560,3500,32))):
        by_y[row] = {key: runs(mask[row-Y0]) for key,mask in subjects.items()}
    boundaries = {}
    for key,mask in subjects.items():
        py,px = np.nonzero(mask)
        boundaries[key] = [int(py.min()+Y0), int(px.min()+X0), int(py.max()+Y0+1), int(px.max()+X0+1)]
    return dict(window=BBOX, crop_bounds_yxyx=boundaries, district_dry_count=len(points),
                district_block_count=int(d.sum()), district_lp8_dry=int((e&lp8).sum()),
                range_in_district={str(k):int((e&(r==k)).sum()) for k in (1,3,4,5)},
                dry_native_row_spans_x0_x1=by_y, source_records=layers['identity'])


if __name__=='__main__':
    args=arguments()
    args.out.mkdir(parents=True,exist_ok=True)
    source=Path(os.environ.get('CEAROI_ROOT', args.root)).resolve(strict=True)
    declared.require_inside('lp', BBOX, root=source)
    try:
        doc=measure(read_inputs(args.root,source))
        (args.out/'GEOMETRY.json').write_text(json.dumps(doc,indent=1)+'\n',encoding='utf-8')
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
