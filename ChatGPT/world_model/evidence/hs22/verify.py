"""Read the retained multibeam node bins on the published Corprey survey footprint."""
import argparse
import hashlib
import json
from pathlib import Path
import traceback

import numpy as np
from pyproj import CRS
import rasterio
from rasterio.windows import from_bounds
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
    # NOAA InPort 52597 documents the delivered lidar in NAD83(2011), UTM 19N.
    # Reproduce the prior supported raster on the original north-up metre lattice.
    bh=D.parent/'bh21'
    point=read(bh/'measure_r2/out/POINT_HEADER.json')
    assert '2011' in point['srs']['wkt']
    with rasterio.open(bh/'acquire_r2/out/rielg_dtm.tif') as dem, rasterio.open(bh/'measure_r2/out/class40.tif') as bed:
        win=from_bounds(*w['box'],transform=dem.transform)
        bwin=from_bounds(*w['box'],transform=bed.transform)
        assert list(dem.window_transform(win))[:6]==list(bed.window_transform(bwin))[:6]==w['transform']
        lidar_z=dem.read(1,window=win,masked=True).filled(np.nan)
        bed_dist=distance_transform_edt(bed.read(1)==0)
        br,bc=int(bwin.row_off),int(bwin.col_off)
        lidar=np.isfinite(lidar_z)&(bed_dist[br:br+z.shape[0],bc:bc+z.shape[1]]<=2)
    datum=CRS.from_wkt(w['crs'])
    assert datum.sub_crs_list[0].to_epsg()==6348 and 'MLLW' in datum.name
    support=np.isfinite(z)
    assert int(support.sum())==w['node_bins']
    nearest=distance_transform_edt(~support) if support.any() else None
    def sample(s,t):
        x,y=origin[0]+s*dx+t*dy, origin[1]-s*dy+t*dx
        r,c=int(np.floor(w['box'][3]-y)),int(np.floor(x-w['box'][0]))
        assert 0<=r<z.shape[0] and 0<=c<z.shape[1]
        return dict(has_node=bool(support[r,c]),lidar_valid=bool(lidar[r,c]),local_bin_distance_m=None if nearest is None else float(nearest[r,c]),
                    bag_value=float(z[r,c]) if support[r,c] else None,
                    uncertainty=float(u[r,c]) if np.isfinite(u[r,c]) else None)
    def runs(along,mask):
        ix=np.flatnonzero(mask)
        return [[int(along[a[0]]),int(along[a[-1]])] for a in np.split(ix,np.flatnonzero(np.diff(ix)>1)+1) if a.size]
    along=np.arange(0,251)
    line=[sample(s,0) for s in along]
    line_ok=np.array([v['has_node'] for v in line])
    r,c=np.indices(z.shape)
    x,y=w['box'][0]+c+.5,w['box'][3]-r-.5
    s=(x-origin[0])*dx-(y-origin[1])*dy
    t=(x-origin[0])*dy+(y-origin[1])*dx
    cells=[]
    faces=[]
    for sub in proof['wet_subcells']:
        a,b=sub['rc']
        zone=(s>=a*pitch)&(s<(a+1)*pitch)&(t>=(b-.5)*pitch)&(t<(b+.5)*pitch)
        assert int(zone.sum())==sub['pixels'] and int((zone&lidar).sum())==sub['supported']
        cells.append(dict(rc=[a,b],pixels=int(zone.sum()),with_node=int((zone&support).sum()),
                          both=int((zone&support&lidar).sum()),neither=int((zone&~support&~lidar).sum()),
                          lidar_supported=sub['supported'],center=sample((a+.5)*pitch,b*pitch)))
        if a==4:
            vals=[sample(5*pitch,(b-.5+(i+.5)/50)*pitch) for i in range(50)]
            faces.append(dict(col=b,supported=sum(v['has_node'] for v in vals),count=len(vals)))
    result=dict(source=sources[0].relative_to(D).as_posix(),nodes_sha256=hashlib.sha256((source/'nodes.npz').read_bytes()).hexdigest(),
                horizontal_operation='Common delivered NAD83(2011) UTM 19N chart per NOAA InPort 52597. DEM header is generic NAD83.',
                lidar_counts_reproduced=True,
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
