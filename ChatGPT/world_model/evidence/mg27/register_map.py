"""Fit the marked LP sheet to the signed native drawing using withheld coastline."""
import argparse
import json
import os
from pathlib import Path
from importlib.util import module_from_spec, spec_from_file_location

import numpy as np
from PIL import Image
from scipy import ndimage, signal
from scipy.spatial import cKDTree

from world_model.obligations import declared


HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parents[1] / 'obligations/records/lp_geology_20261127'
spec = spec_from_file_location('geological_illustration_registration', PREVIOUS / 'register_map.py')
previous = module_from_spec(spec)
spec.loader.exec_module(previous)

SOURCE = 'ChatGPT/world_model/obligations/records/lp_mega_rivers_20261127/author_map.png'
SOURCE_HASH = 'c8924255a18c2c273e13df8bc7f133f5388fa323c885dde90ce93060de135450'
REFERENCE_HASH = '735f044063774ba70ca83211375e5bf211238bb7e3fb26f028d2b90342020787'
BOX = [0, 0, 7572, 8192]


def coast(mask):
    return mask != ndimage.binary_erosion(mask, border_value=1)


def coarse_starts(source, reference):
    """Search translation and independent scales; score shore proximity in screen space."""
    sample = 7
    screen_wh = np.array(source.shape[::-1])
    small_wh = np.ceil(screen_wh / sample).astype(int)
    shore = coast(np.asarray(Image.fromarray(source).resize(tuple(small_wh), Image.Resampling.NEAREST)))
    shore[:, :2] = shore[:, -2:] = False
    shore[:2] = shore[-2:] = False
    input_fft = shore[::-1, ::-1].astype(np.float32)
    native_wh = np.array(reference.size)
    starts = []
    for sx in range(5, 19):
        for sy in range(5, 19):
            dims = np.rint(native_wh / (np.array([sx,sy])*sample)).astype(int)
            ref_coast = coast(np.asarray(reference.resize(tuple(dims), Image.Resampling.NEAREST)))
            dist = ndimage.distance_transform_edt(~ref_coast)
            proximity = np.exp(-.5*(dist/.65)**2).astype(np.float32)
            scores = signal.fftconvolve(proximity, input_fft, mode='full')
            index = np.array(np.unravel_index(np.argmax(scores), scores.shape))
            score = float(scores[tuple(index)] / shore.sum())
            ref_step = native_wh / dims
            src_step = screen_wh / small_wh
            slope = ref_step / src_step
            # Source coarse-pixel centre 0 is at (src_step-1)/2; its
            # matching reference coarse centre is at (offset+.5)*ref_step-.5.
            offset = index[::-1] - small_wh + 1
            intercept = (offset + .5)*ref_step - .5 - slope*(src_step - 1)*.5
            starts.append((score, slope, intercept))
    return sorted(starts,key=lambda row:-row[0])[:12]


def fit(train, tree, native_points, start):
    _, slope, shift = start
    slope, shift = slope.copy(), shift.copy()
    for i in range(170):
        distance, ids = tree.query(train*slope + shift)
        weight = 1/(1+(distance / max(5., 40.*.965**i))**2)
        old = np.r_[slope,shift]
        for axis in range(2):
            design = np.column_stack((train[:,axis],np.ones(len(train))))
            slope[axis], shift[axis] = np.linalg.lstsq(
                weight[:,None]*design,weight*native_points[ids,axis],rcond=None)[0]
        if i > 36 and np.max(abs(np.r_[slope,shift]-old)) < .005:
            break
    return slope,shift


def summarize(distance, slope):
    return dict(count=len(distance), native_px=previous.summary(distance),
                p95_screen_px=float(np.percentile(distance,95)/min(slope)))


def registration(root, native):
    declared.require_inside('lp', BOX, root=native)
    source_path, reference_path = root/SOURCE, native/previous.REFERENCE
    assert previous.sha(source_path)==SOURCE_HASH and previous.sha(reference_path)==REFERENCE_HASH
    with Image.open(source_path) as source, Image.open(reference_path) as reference:
        source_mask = previous.water(source)
        ref_mask = previous.water(reference)
        screen_wh, native_wh = source.size, reference.size
    assert native_wh == (BOX[3],BOX[2])
    points, native_points = previous.edge_xy(source_mask), previous.edge_xy(ref_mask)
    # The left/right editor matte and dotted selection frame are outside the drawing.
    x,y = points.T
    points = points[(x>12)&(x<screen_wh[0]-7)&(y>3)&(y<screen_wh[1]-4)]
    blocks = np.floor_divide(points,[43,51]).astype(int)
    holdout = (blocks[:,0]+3*blocks[:,1])%4 == 0
    train, test = points[~holdout],points[holdout]
    assert len(train)>2500 and len(test)>1000
    tree = cKDTree(native_points)
    starts = coarse_starts(source_mask, Image.fromarray(ref_mask))
    # Re-rank initial transforms using a sparse training set, then fit all available
    # training shoreline pixels from the best native-scale solutions.
    proposals = []
    sparse = train[::4]
    for start in starts:
        slope, shift = fit(sparse, tree, native_points, start)
        distance,_ = tree.query(sparse*slope+shift)
        proposals.append((np.mean(np.minimum(distance,60)),slope,shift))
    best = min(proposals,key=lambda row:row[0])
    slope,shift = fit(train,tree,native_points,best)
    distance,_ = tree.query(test*slope+shift)
    metrics = summarize(distance,slope)
    h = screen_wh[1]
    regions = {}
    for name,mask in {
        'northern coasts and fjords':test[:,1]<.19*h,
        'northern lakes and peninsulas':(test[:,1]>=.19*h)&(test[:,1]<.46*h),
        'central island belt':(test[:,1]>=.46*h)&(test[:,1]<.67*h),
        'southern landmass west':(test[:,1]>=.67*h)&(test[:,0]<screen_wh[0]/2),
        'southern landmass east':(test[:,1]>=.67*h)&(test[:,0]>=screen_wh[0]/2)
    }.items():
        regions[name]=summarize(distance[mask],slope)
    scores = [region['p95_screen_px'] for region in regions.values()]
    valid = bool(metrics['p95_screen_px'] < 1.1 and max(scores) < 1.6 and
                 min(region['count'] for region in regions.values())>=40)
    margin = int(np.ceil(max(max(r['native_px']['p95'] for r in regions.values()),
                             metrics['native_px']['p99']) + np.linalg.norm(slope)))
    return dict(schema='lp-author-river-map-registration-v1',registration_supported=valid,
        source=SOURCE,source_sha256=SOURCE_HASH,reference=previous.REFERENCE,reference_sha256=REFERENCE_HASH,
        source_size_wh=screen_wh,native_size_wh=native_wh,
        screenshot_center_to_native_center_xy=[[float(slope[0]),0.,float(shift[0])],[0.,float(slope[1]),float(shift[1])]],
        scale_ratio_x_over_y=float(slope[0]/slope[1]),fit_edges=len(train),held_out=metrics,held_out_regions=regions,
        locator_margin_native_px=margin,method='Independent X/Y scales and pan from water-mask coastlines on the two signed drawings. Coarse search, then robust nearest-shore least squares on reserved training blocks. One quarter of the spatial blocks are withheld from the fine fit. Residual distance to the nearest same-map coast tests shape agreement. Source and native integer XY are pixel centres.',
        locator_margin_basis='Ceiling of the greater of worst regional held-out p95 and global held-out p99, plus one screenshot-pixel diagonal for the drawn line. This is a lookup allowance, not a channel width.')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for key in ('root','work','out'):
        parser.add_argument('--'+key,type=Path,required=True)
    args=parser.parse_args()
    output=registration(args.root,Path(os.environ['CEAROI_ROOT']))
    args.out.mkdir(exist_ok=True,parents=True)
    (args.out/'REGISTRATION.json').write_bytes((json.dumps(output,indent=2)+'\n').encode())
    if not output['registration_supported']:
        raise ValueError('Held-out coasts do not support one full-sheet registration; read REGISTRATION.json.')
