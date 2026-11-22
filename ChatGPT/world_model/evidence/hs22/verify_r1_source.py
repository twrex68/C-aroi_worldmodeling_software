"""Read the retained multibeam node bins on the published Corprey survey footprint."""
import argparse
import hashlib
import json
from pathlib import Path
import traceback

import numpy as np
from pyproj import CRS
from pyproj.transformer import TransformerGroup, AreaOfInterest
from scipy.ndimage import distance_transform_edt

D=Path(__file__).resolve().parent


def read(p):
    return json.loads(p.read_text(encoding='utf-8-sig'))


def main(out):
    sources=list(D.glob('acquire_r*/out/WINDOW.json'))
    assert len(sources)==1
    source=sources[0].parent
    w=read(sources[0])
    old=D.parent/'sc21/support_r1/out/SUPPORT.json'
    proof=read(old)
    prior=read(D.parent/'sc21/checkpoint/RETENTION.json')['files']
    assert hashlib.sha256(old.read_bytes()).hexdigest()==next(v['sha256'] for v in prior if v['path'].endswith('support_r1/out/SUPPORT.json'))
    with np.load(source/'nodes.npz') as pack:
        z=pack['elevation']
        u=pack['uncertainty']
    assert w['shape']==list(z.shape)==list(u.shape) and w['transform']==[1,0,w['box'][0],0,-1,w['box'][3]]
    origin=proof['survey_origin_xy']
    dy,dx=proof['axis_rc_per_m']
    pitch=proof['pitch_m']
    group=TransformerGroup(26919,6348,always_xy=True,area_of_interest=AreaOfInterest(-68.57,44.29,-68.54,44.32))
    trans=next(t for t in group.transformers if t.accuracy>=0)
    datum=CRS.from_wkt(w['crs'])
    assert datum.sub_crs_list[0].to_epsg()==6348 and 'MLLW' in datum.name
    support=np.isfinite(z)
    assert int(support.sum())==w['node_bins']
    nearest=distance_transform_edt(~support) if support.any() else None
    def sample(s,t):
        x,y=trans.transform(origin[0]+s*dx+t*dy, origin[1]-s*dy+t*dx)
        r,c=int(np.floor(w['box'][3]-y)),int(np.floor(x-w['box'][0]))
        assert 0<=r<z.shape[0] and 0<=c<z.shape[1]
        return dict(has_node=bool(support[r,c]),local_bin_distance_m=None if nearest is None else float(nearest[r,c]),
                    bag_value=float(z[r,c]) if support[r,c] else None,
                    uncertainty=float(u[r,c]) if np.isfinite(u[r,c]) else None)
    def runs(along,mask):
        ix=np.flatnonzero(mask)
        return [[int(along[a[0]]),int(along[a[-1]])] for a in np.split(ix,np.flatnonzero(np.diff(ix)>1)+1) if a.size]
    along=np.arange(0,251)
    line=[sample(s,0) for s in along]
    line_ok=np.array([v['has_node'] for v in line])
    r,c=np.indices(z.shape)
    x,y=trans.transform(w['box'][0]+c+.5,w['box'][3]-r-.5,direction='INVERSE')
    s=(x-origin[0])*dx-(y-origin[1])*dy
    t=(x-origin[0])*dy+(y-origin[1])*dx
    cells=[]
    faces=[]
    for sub in proof['wet_subcells']:
        a,b=sub['rc']
        zone=(s>=a*pitch)&(s<(a+1)*pitch)&(t>=(b-.5)*pitch)&(t<(b+.5)*pitch)
        cells.append(dict(rc=[a,b],pixels=int(zone.sum()),with_node=int((zone&support).sum()),
                          lidar_supported=sub['supported'],center=sample((a+.5)*pitch,b*pitch)))
        if a==4:
            vals=[sample(5*pitch,(b-.5+(i+.5)/50)*pitch) for i in range(50)]
            faces.append(dict(col=b,supported=sum(v['has_node'] for v in vals),count=len(vals)))
    result=dict(source=sources[0].relative_to(D).as_posix(),nodes_sha256=hashlib.sha256((source/'nodes.npz').read_bytes()).hexdigest(),
                horizontal_operation=trans.description,horizontal_accuracy_m=trans.accuracy,best_available=group.best_available,
                source_vertical=datum.sub_crs_list[-1].name,shore_vertical='NAVD88 Geoid12B',datum_offset_applied=False,
                wet=cells,line_start_m=0,line_bin_ranges=runs(along,line_ok),line_missing_ranges=runs(along,~line_ok),line=line,
                center=sample(2.5*pitch,2*pitch),face=faces,fixture_shelf_join_run=False)
    (out/'READBACK.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n',encoding='utf8')


if __name__=='__main__':
    p=argparse.ArgumentParser()
    for name in ('work','out','root'):
        p.add_argument('--'+name,type=Path,required=True)
    out=p.parse_args().out
    out.mkdir(exist_ok=True)
    try:
        main(out)
    except BaseException:
        (out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf8')
        raise
