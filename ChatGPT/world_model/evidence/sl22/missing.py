"""Locate the remaining coverage gaps on the checked common survey chart."""
import io
import json
from pathlib import Path
import sys

import numpy as np
import rasterio
from rasterio.windows import from_bounds
from scipy.spatial import cKDTree
from scipy.ndimage import distance_transform_edt

D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'bh21'))
from acquire import outdir, save
from support import pdal


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def main(out):
    old=read(D.parent/'sc21/support_r1/out/SUPPORT.json')
    station=read(D/'stations_r2/out/STATIONS.json')
    g=D/'gaps_r1/out'
    target=read(g/'GAPS.json')
    sonar=D.parent/'hs22/acquire_r5/out'
    box=read(sonar/'WINDOW.json')['box']
    with np.load(sonar/'nodes.npz') as f:
        sonar_ok=np.isfinite(f['elevation'])
    bh=D.parent/'bh21'
    with rasterio.open(bh/'acquire_r2/out/rielg_dtm.tif') as r, rasterio.open(bh/'measure_r2/out/class40.tif') as b:
        rw=from_bounds(*box,r.transform)
        bw=from_bounds(*box,b.transform)
        rr=int(bw.row_off)
        cc=int(bw.col_off)
        rows,cols=sonar_ok.shape
        lidar_ok=np.isfinite(r.read(1,window=rw,masked=True).filled(np.nan))&(distance_transform_edt(b.read(1)==0)[rr:rr+rows,cc:cc+cols]<=2)
    pipeline=[dict(type='readers.las',filename=str(D/'stations_r1/out'/station['source_tile'])),
              dict(type='filters.expression',expression='Classification == 40 && Withheld == 0'),
              dict(type='writers.text',filename='STDOUT',order='X,Y',keep_unspecified=False,precision=6)]
    xy=np.loadtxt(io.BytesIO(pdal(['pipeline','--stdin'],input=json.dumps(pipeline).encode())),delimiter=',',skiprows=1)
    # Pixel centers of occupied bins in GDAL's north-up indexing.
    occupied=np.column_stack((np.floor(xy[:,0])+.5,np.ceil(xy[:,1])-.5))
    tree=cKDTree(np.unique(occupied,axis=0))
    row,col=np.indices(sonar_ok.shape)
    x,y=box[0]+col+.5,box[3]-row-.5
    ox,oy=old['survey_origin_xy']
    dy,dx=old['axis_rc_per_m']
    along=(x-ox)*dx-(y-oy)*dy
    across=(x-ox)*dy+(y-oy)*dx
    pitch=old['pitch_m']
    with np.load(g/'shoals_native.npz') as f:
        tr=f['transform']
        vals=f['z'][np.floor((y-tr[5])/tr[4]).astype(int),np.floor((x-tr[2])/tr[0]).astype(int)]
    gaps=[]
    for sub in target['cells']:
        a,b=sub['rc']
        missing=(~sonar_ok)&(~lidar_ok)&(along>=a*pitch)&(along<(a+1)*pitch)&(across>=(b-.5)*pitch)&(across<(b+.5)*pitch)
        rr,cc=np.where(missing)
        d,_=tree.query(np.stack((x[rr,cc],y[rr,cc]),axis=-1))
        n=len(gaps)
        for r,c,dist in zip(rr,cc,d):
            valid=bool(np.isfinite(vals[r,c]))
            if not valid or dist>2:
                gaps.append(dict(wet_rc=[a,b],xy_center=[x[r,c],y[r,c]],along_m=along[r,c],across_m=across[r,c],
                                 shoals_dem_valid=valid,nearest_shoals_bed_bin_m=float(dist)))
        assert len(gaps)-n==sub['remaining']
    assert len(gaps)==199
    save(out/'MISSING.json',dict(bins=gaps,only_bed_missing=sum(v['shoals_dem_valid'] for v in gaps),
        only_elevation_missing=sum(v['nearest_shoals_bed_bin_m']<=2 for v in gaps),
        both_missing=sum(not v['shoals_dem_valid'] and v['nearest_shoals_bed_bin_m']>2 for v in gaps)))


if __name__=='__main__':
    main(outdir())
