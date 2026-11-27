"""Register each of the two landmasses in the river drawing to its own native sheet."""
import argparse
import json
import os
from pathlib import Path
import sys
import traceback

import numpy as np
from PIL import Image
from scipy.spatial import cKDTree

from world_model.obligations import declared

MODEL = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(MODEL/'evidence/mg27'))
from register_map import (SOURCE, SOURCE_HASH, REFERENCE_HASH, coarse_starts,
                          fit, previous, summarize)


SHEETS = {
    'lp': dict(path=previous.REFERENCE,sha256=REFERENCE_HASH,native_wh=(8192,7572),
               training_rows=(0,595)),
    'arisca_ulthwain': dict(path='Review/Cearoi reference images/Arisca and ulthwain flat no grid.png',
                            sha256='e6259e205941e9a09981ef6b540397df8f7c7d60f4e829f60e6a5efc67c793b3',
                            native_wh=(8192,4722),training_rows=(659,1031))}


def fit_sheet(mask, native, info):
    path = native/info['path']
    if previous.sha(path)!=info['sha256']:
        raise ValueError(f'Changed registration reference: {path.name}')
    with Image.open(path) as im:
        assert im.size == info['native_wh']
        reference = previous.water(im)
    native_points = previous.edge_xy(reference)
    tree = cKDTree(native_points)
    row_start,row_end = info['training_rows']
    initial = coarse_starts(mask[row_start:row_end],Image.fromarray(reference))
    points = previous.edge_xy(mask)
    x,y = points.T
    keep = (x>12)&(x<mask.shape[1]-7)&(y>max(3,row_start+2))&(y<row_end-4)
    points = points[keep]
    blocks = np.floor_divide(points,[43,51]).astype(int)
    holdout = (blocks[:,0]+3*blocks[:,1])%4 == 0
    sparse = points[~holdout][::4]
    proposals = []
    for score,slope,shift in initial:
        shift = shift - slope*np.array([0.,row_start])
        slope,shift = fit(sparse,tree,native_points,(score,slope,shift))
        distances,_ = tree.query(sparse*slope+shift)
        proposals.append((float(np.mean(np.minimum(distances,60))),slope,shift))
    _,slope,shift = min(proposals,key=lambda row:row[0])
    # Clip only to the physical support of this native sheet. An adjacent map can
    # occupy the same image beyond that support.
    pred = points*slope+shift
    native_wh = np.array(info['native_wh'])
    valid = np.all((pred>=2*slope)&(pred<native_wh-2*slope),axis=1)
    active,held = points[valid],holdout[valid]
    slope,shift = fit(active[~held],tree,native_points,(0.,slope,shift))
    test = active[held]
    distances,_ = tree.query(test*slope+shift)
    metrics = summarize(distances,slope)
    centre = np.median(test,axis=0)
    regions = {}
    for horizontal in (False,True):
        for vertical in (False,True):
            sample = ((test[:,0]>=centre[0])==horizontal)&((test[:,1]>=centre[1])==vertical)
            label = ('south' if vertical else 'north')+('east' if horizontal else 'west')
            regions[label]=summarize(distances[sample],slope)
    passed = len(test)>=800 and metrics['p95_screen_px'] < 1.15 and all(
        result['count']>=35 and result['p95_screen_px']<1.5 for result in regions.values())
    max_error = max(metrics['native_px']['p99'],max(r['native_px']['p95'] for r in regions.values()))
    source_domain = np.array([(-.5-shift)/slope,(native_wh-.5-shift)/slope])
    report = dict(reference=info['path'],reference_sha256=info['sha256'],native_size_wh=native_wh.tolist(),
        screenshot_center_to_native_center_xy=[[float(slope[0]),0.,float(shift[0])],
                                                [0.,float(slope[1]),float(shift[1])]],
        source_native_coverage_xyxy=source_domain.ravel().tolist(),regional_fit_source_rows=info['training_rows'],
        scale_ratio_x_over_y=float(slope[0]/slope[1]),fit_edges=int((~held).sum()),held_out=metrics,
        held_out_regions=regions,locator_margin_native_px=int(np.ceil(max_error+np.linalg.norm(slope))),
        registration_supported=bool(passed))
    return report,slope,shift,test,distances


def register(root,native):
    for name,info in SHEETS.items():
        w,h=info['native_wh']
        declared.require_inside(name,[0,0,h,w],root=native)
    source_path = root/SOURCE
    assert previous.sha(source_path)==SOURCE_HASH
    with Image.open(source_path) as picture:
        mask = previous.water(picture)
    trace_path = MODEL/'evidence/mg27/trace_r3/out/TRACE.json'
    assert previous.sha(trace_path)=='3f55e8a82cd0b615dee970b55dd180fc9b8c8e3f751d34ac1ca16c446d177537'
    trace = json.loads(trace_path.read_bytes())
    assert trace['source_sha256']==SOURCE_HASH and tuple(trace['source_size_wh'])==mask.shape[::-1]
    fits = {name:fit_sheet(mask,native,info) for name,info in SHEETS.items()}
    components = []
    for c in trace['components']:
        component_id = c['id']
        xy = []
        for y,*bounds in c['ink_rows_y_xstart_xstop']:
            for x0,x1 in zip(bounds[::2],bounds[1::2],strict=True):
                assert x0<x1
                xy.extend((x,y) for x in range(x0,x1))
        source_xy = np.asarray(xy)
        assert len(source_xy)==c['ink_pixels']
        assert np.r_[source_xy.min(axis=0),source_xy.max(axis=0)+1].tolist()==c['bbox_xyxy']
        possible = []
        for name,(report,slope,shift,points,errors) in fits.items():
            pixels = source_xy*slope+shift
            # Require every vertex to lie on this sheet, allowing for the
            # source line width and measured registration uncertainty.
            margin = report['locator_margin_native_px']
            if not np.all((pixels>=margin)&(pixels<np.asarray(report['native_size_wh'])-margin)):
                continue
            x0,y0,x1,y1 = c['bbox_xyxy']
            around = ((points[:,0]>=x0-50)&(points[:,0]<=x1+50)&
                      (points[:,1]>=y0-50)&(points[:,1]<=y1+50))
            sample = summarize(errors[around],slope) if around.any() else {}
            if sample.get('count',0)<15 or sample.get('p95_screen_px',np.inf)>=1.5:
                continue
            possible.append(dict(sheet=name,local_held_out_shore=sample,
                                 native_ink_bbox_xyxy=np.r_[pixels.min(axis=0),pixels.max(axis=0)].tolist()))
        components.append(dict(component_id=component_id,source_bbox_xyxy=c['bbox_xyxy'],ink_pixels=len(source_xy),
                               unresolved_point_mark=c['unresolved_point_mark'],candidates=possible,
                               sheet=possible[0]['sheet'] if len(possible)==1 else None))
    sheets = {name:rows[0] for name,rows in fits.items()}
    return dict(schema='authored-mega-river-map-registrations-v1',source=SOURCE,source_sha256=SOURCE_HASH,
        source_size_wh=list(mask.shape[::-1]),trace_sha256=previous.sha(trace_path),sheets=sheets,
        components=components,registration_supported=bool(all(c['sheet'] for c in components) and
            all(record['registration_supported'] for record in sheets.values())),
        method='Independent native registration of each drawing using shoreline shape. Broad northern and southern image windows initialize each fit. Integer XY values are pixel centres. Entire component membership requires a single native chart that contains every source ink pixel and has agreement on geographically local withheld shore points. Positions remain broad course guides.',
        validation='Initial coarse pan and independent XY scale search, followed by robust least squares on training shoreline points. One in four spatial blocks held out of fine fitting; residuals measured in native pixels and converted to screen pixels using the smaller fitted scale. The native coverages can extend outside the source image.')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for key in ('root','work','out'):
        parser.add_argument('--'+key,type=Path,required=True)
    args=parser.parse_args()
    args.out.mkdir(exist_ok=True,parents=True)
    try:
        output=register(args.root,Path(os.environ['CEAROI_ROOT']))
        (args.out/'REGISTRATION.json').write_bytes((json.dumps(output,indent=2)+'\n').encode())
        if not output['registration_supported']:
            raise ValueError('An ink component or native sheet lacks geographic support. See REGISTRATION.json.')
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
