"""Register the first Corprey shelf cell to the previously qualified Blue Hill Bay transect."""
import argparse
import hashlib
import json
import sys
import traceback
from pathlib import Path

import numpy as np
import rasterio
from rasterio.windows import Window
from scipy.ndimage import distance_transform_edt

D=Path(__file__).resolve().parent
ROOT=D.parents[3]
AC=D.parent/'ac21'
BH=D.parent/'bh21'

def read(p):
    return json.loads(p.read_text(encoding='utf-8-sig'))

def pinned(folder, rel):
    p=folder/rel
    row=next(v for v in read(folder/'checkpoint/RETENTION.json')['files'] if v['path']==p.relative_to(ROOT).as_posix())
    with p.open('rb') as f:
        assert hashlib.file_digest(f,'sha256').hexdigest()==row['sha256']
    return p

def runs(axis,mask):
    indices=np.flatnonzero(mask)
    return [[float(axis[g[0]]),float(axis[g[-1]])] for g in np.split(indices,np.where(np.diff(indices)>1)[0]+1) if g.size]

def main(out):
    rule=pinned(AC,'CROSSING.json')
    prior=read(pinned(AC,'verify_r1/out/VERIFY.json'))
    masks=[]
    for rec in read(pinned(AC,'bind_r1/out/BOUND.json'))['records']:
        with np.load(pinned(AC,Path('bind_r1/out')/rec['file'])) as pack:
            m=json.loads(str(pack['_meta']))
            assert m['authored_crossing']['rule_sha256']==hashlib.sha256(rule.read_bytes()).hexdigest()
            r,c=m['port_rc']
            pitch=m['pitch_m']
            assert r%5==c%5==0
            wet=(pack['native_class']==0)&(pack['lake_id']==0)
            assert np.all(pack['marine_stage_m'][wet].view('uint64')==0)
            assert np.array_equal(pack['route_yx'],prior['route']['path_yx'])
            assert np.array_equal(pack['route_height_m'],prior['route']['height_m'])
            masks.append(wet[r:r+5,c:c+5])
    assert np.array_equal(*masks) and masks[0].sum()==15
    wet=masks[0]
    summary=read(pinned(BH,'measure_r2/out/SUMMARY.json'))
    dy,dx=summary['axis_rc_per_m']
    x0,y0=summary['transition']['xy']
    origin_z=summary['transition']['z_m']
    with rasterio.open(pinned(BH,'measure_r2/out/class40.tif')) as bed, rasterio.open(pinned(BH,'measure_r2/out/class2.tif')) as ground, rasterio.open(pinned(BH,'acquire_r2/out/rielg_dtm.tif')) as dem:
        base=bed.transform
        r0,c0,*_=summary['window_rc']
        win=Window(c0,r0,bed.width,bed.height)
        assert dem.window_transform(win)==base==ground.transform and ground.shape==bed.shape
        z=dem.read(1,window=win,masked=True).filled(np.nan)
        nb=bed.read(1)
        ng=ground.read(1)
    db=distance_transform_edt(nb==0)
    ok=np.isfinite(z)&(db<=2)
    yy,xx=np.indices(z.shape)
    x,y=base*(xx+.5,yy+.5)
    along=(x-x0)*dx-(y-y0)*dy
    cross=(x-x0)*dy+(y-y0)*dx

    def sample(s,t):
        col,row=(~base)*(x0+s*dx+t*dy,y0-s*dy+t*dx)
        rr,cc=int(np.floor(row)),int(np.floor(col))
        assert 2<=rr<z.shape[0]-2 and 2<=cc<z.shape[1]-2
        return dict(along_m=float(s),cross_m=float(t),survey_rc=[rr,cc],
                    valid_raster=bool(np.isfinite(z[rr,cc])),bed_support=bool(db[rr,cc]<=2),
                    nearest_bed_bin_m=float(db[rr,cc]),ground_returns=int(ng[rr,cc]),
                    bed_returns=int(nb[rr,cc]),supported=bool(ok[rr,cc]),
                    relative_bed_m=float(z[rr,cc]-origin_z) if ok[rr,cc] else None)

    for s in (0,5*pitch):
        for t in (-pitch/2,4.5*pitch):
            sample(s,t) # guard the full rotated cell and the two-metre support neighborhood
    cells=[]
    for a,b in zip(*np.nonzero(wet)):
        q=(along>=a*pitch)&(along<(a+1)*pitch)&(cross>=(b-.5)*pitch)&(cross<(b+.5)*pitch)
        missing_z=~np.isfinite(z[q])
        missing_bed=db[q]>2
        cells.append(dict(rc=[int(a),int(b)],pixels=int(q.sum()),supported=int(ok[q].sum()),
            direct_bed_bins=int((nb[q]>0).sum()),ground_bins=int((ng[q]>0).sum()),
            missing_raster_only=int((missing_z&~missing_bed).sum()),
            missing_bed_only=int((~missing_z&missing_bed).sum()),missing_both=int((missing_z&missing_bed).sum()),
            center=sample((a+.5)*pitch,b*pitch)))
    def line(axis,points):
        both=np.array([v['supported'] for v in points])
        return dict(count=len(points),supported=int(both.sum()),supported_ranges=runs(axis,both),
            unsupported_ranges=runs(axis,~both),
            missing_raster_ranges=runs(axis,np.array([not v['valid_raster'] for v in points])),
            missing_bed_ranges=runs(axis,np.array([not v['bed_support'] for v in points])),samples=points)
    axis=np.arange(116,251,dtype=float)
    trace=line(axis,[sample(s,0) for s in axis])
    assert abs(trace['samples'][0]['relative_bed_m']-prior['fixtures']['120']['bed_end_m'])<1e-6
    assert not trace['samples'][1]['valid_raster']
    faces=[]
    for b in np.flatnonzero(wet[-1]):
        offsets=(b-.5)*pitch+(np.arange(50)+.5)*pitch/50
        faces.append(dict(column=int(b),line=line(offsets,[sample(5*pitch,t) for t in offsets])))
    center=sample(2.5*pitch,2*pitch)
    can_join=(all(v['supported']==v['pixels'] and v['center']['supported'] for v in cells)
              and trace['count']==trace['supported'] and center['supported']
              and all(v['line']['count']==v['line']['supported'] for v in faces))
    # Partition coverage and cross-check the complete native-pixel totals.
    for v in cells:
        assert v['supported']+v['missing_raster_only']+v['missing_bed_only']+v['missing_both']==v['pixels']
    result=dict(join_supported=bool(can_join),footprints_identical=True,source_tile_covers_entire_check=True,
        axis_rc_per_m=[dy,dx],survey_origin_xy=[x0,y0],pitch_m=pitch,wet_subcells=cells,
        axis=trace,far_face=faces,shelf_center=center,held_route_and_stage_rechecked=True)
    (out/'SUPPORT.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n',encoding='utf8')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('root','work','out'):
        p.add_argument('--'+k,type=Path,required=True)
    out=p.parse_args().out
    out.mkdir(parents=True,exist_ok=True)
    try:
        main(out)
    except Exception:
        (out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf8')
        raise
