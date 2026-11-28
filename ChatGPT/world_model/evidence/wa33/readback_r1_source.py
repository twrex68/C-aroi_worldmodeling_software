"""Reopen the immutable VRT, tiles, and saved D8 controls against the source graph and the previous shore."""
import os
from pathlib import Path

import numpy as np
import rasterio
from pyproj import CRS
from rasterio.windows import Window
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json
from common import HERE,LAKE,NET,OLD,POLICY,dispatch,prior,write

PREFIX='northeastern-drawn-river/lake-to-estuary-v1'


def main(args):
    declared.require_inside('lp',[0,0,7572,8192],root=Path(os.environ['CEAROI_ROOT']))
    store=Path(load_json(POLICY)['destination'])
    receipt=next(p for p in sorted(HERE.glob('export_r*/out/PUBLISHED.json'),reverse=True))
    published=load_json(receipt)
    manifest=store/published['release']['manifest']
    assert file_identity(manifest)['sha256']==published['release']['sha256']
    release=load_json(manifest)
    for name,expected in release['files'].items():
        assert file_identity(store/name)==expected
    index=release['summary']['vrt']
    restart=store/f'restart/{PREFIX}/terrain-controls.npz'
    with np.load(restart) as f:
        coords=f['coords'];salt=f['sea_block'];old=f['old_block']
        sy,sx=f['native_subdivisions'];bed=f['bed_m'];stage=f['water_m']
        lat=float(f['latitude_at_y0']);lon=float(f['longitude_at_x0']);dy=float(f['dlat_deg']);dx=float(f['dlon_deg'])
    with np.load(store/f'drainage/{PREFIX}/receivers.npz') as f:
        np.testing.assert_equal(f['coords'],coords)
        code=f['receiver_code'];directions=np.vstack(([0,0],f['dy_dx']))
    low=coords.min(axis=0)
    ntiles=0;wet=0;full_area=0.;old_area=0.
    with rasterio.open(store/index) as mosaic:
        crs=CRS.from_wkt(mosaic.crs.to_wkt())
        assert crs.is_geographic and crs.ellipsoid.semi_major_metre==crs.ellipsoid.semi_minor_metre==10512070.
        assert mosaic.descriptions==('Riverbed elevation','Water surface')
        for name,off,ss in published['tiles']:
            with rasterio.open((store/index).parent/name) as tile:
                fields=tile.read()
                np.testing.assert_equal(mosaic.read(window=Window(off[1],off[0],ss[1],ss[0])),fields)
                expected=np.full_like(fields,np.nan)
                dimensions=np.array([sy,sx])
                first=low+off//dimensions
                end=first+ss//dimensions
                selected=np.flatnonzero(((coords>=first)&(coords<end)).all(axis=1))
                for k in selected:
                    i,j=(coords[k]-first)*dimensions
                    expected[:,i:i+sy,j:j+sx]=[bed[k],stage[k]]
                np.testing.assert_equal(fields,expected)
                ii,jj=np.where(np.isfinite(fields[1]))
                lat_at_row=tile.transform.f+tile.transform.e*(np.arange(tile.height)+.5)
                area=10512.070**2*np.deg2rad(dx)*(np.sin(np.deg2rad(lat_at_row+dy/2))-np.sin(np.deg2rad(lat_at_row-dy/2)))
                full_area+=np.bincount(ii,minlength=len(area))@area
                for k in selected[old[selected]]:
                    i,j=(coords[k]-first)*dimensions
                    old_area+=np.isfinite(fields[1,i:i+sy,j:j+sx]).sum(axis=1)@area[i:i+sy]
                wet+=len(ii);ntiles+=1
        for k in (0,len(coords)//2,len(coords)-1):
            y,x=coords[k]
            col,row=~mosaic.transform*(lon+x*sx*dx,lat-y*sy*dy)
            assert abs(col-((x-low[1])*sx+sx/2))<1.e-7 and abs(row-((y-low[0])*sy+sy/2))<1.e-7
    assert wet==published['build']['wet'] and abs(full_area-old_area-published['new_wet_area_km2'])<1.e-5
    # Independent descent proof: every freshwater receiver is adjacent and strictly
    # lower, all diagonals have wet side cells, and only signed sea cells may terminate.
    pos={tuple(p):k for k,p in enumerate(coords)}
    loc=np.indices((sy,sx))
    total_edges=0;diagonals=0
    for k,p in enumerate(coords):
        valid=np.isfinite(stage[k]);c=code[k]
        assert np.array_equal(c>0,valid&~salt[k])
        if salt[k]:
            assert np.all(stage[k]==0.);continue
        row,col=loc[:,valid];d=directions[c[valid]]
        refs=np.array([[pos.get((p[0]+a,p[1]+b),-1) for b in (-1,0,1)] for a in (-1,0,1)])
        def destinations(ystep,xstep):
            y=row+ystep;x=col+xstep
            blocks=refs[y//sy+1,x//sx+1]
            assert np.all(blocks>=0)
            return stage[blocks,y%sy,x%sx]
        receiver=destinations(d[:,0],d[:,1])
        assert np.all(receiver<stage[k,valid])
        diagonal=(d[:,0]!=0)&(d[:,1]!=0)
        if diagonal.any():
            assert np.isfinite(destinations(d[:,0],0)[diagonal]).all()
            assert np.isfinite(destinations(0,d[:,1])[diagonal]).all()
        total_edges+=len(d);diagonals+=int(diagonal.sum())
    with np.load(prior(store,'24-74-absolute-water-001',NET)) as f:
        gr={tuple(a):tuple(b) for a,b in zip(f['native_yx'],f['receiver_yx'])}
        ctrl=dict(zip(map(tuple,f['native_yx']),f['water_surface_m']))
    sea={tuple(p) for p in coords[salt]}
    assert sea==set(gr.values())-set(gr)
    for p,q in gr.items():
        a=pos[p];b=pos[q]
        assert stage[a,sy//2,sx//2]==ctrl[p] and stage[b,sy//2,sx//2]==ctrl.get(q,0.)
        assert bed[a,sy//2,sx//2]>bed[b,sy//2,sx//2]
    with np.load(prior(store,'northeastern-lake-complete-water-grade-controls-v1',LAKE)) as f:
        faces=f['lake_yx'];inlet=f['channel_yx'];st=f['stations'];offset=f['offsets']
    head=published['build']['lake_stage_m'];max_departure=0.
    for face,q,start,stop in zip(faces,inlet,offset,offset[1:]):
        k=pos[tuple(q)]
        h=stage[k,sy//2,sx//2];shift=face-q
        delta=shift*[sy//2,sx//2]
        edge=stage[k,sy//2+delta[0],sx//2+delta[1]]
        assert h<edge<=head and h==st[stop-1,3] and st[start,3]==head
        theoretical=h+(head-h)*2*max(abs(delta[0]/sy),abs(delta[1]/sx))
        max_departure=max(max_departure,abs(edge-theoretical))
    assert max_departure<1.e-8
    with np.load(prior(store,'northeastern-river-24-74-estuary-v1',OLD)) as f:
        origin=f['native_origin_yx']*[sy,sx]+[f['fine_steps_y'][0],f['fine_steps_x'][0]]
        oldbed=f['bed_m'];oldwater=f['water_m']
        for k in np.flatnonzero(old):
            i,j=coords[k]*[sy,sx]-origin-[sy//2,sx//2]
            np.testing.assert_equal(bed[k],oldbed[i:i+sy,j:j+sx])
            np.testing.assert_equal(stage[k],oldwater[i:i+sy,j:j+sx])
    evidence=dict(status='PASS',release=published['release']['manifest'],release_sha256=file_identity(manifest)['sha256'],
                  vrt=index,raster_tiles=ntiles,unique_wet=wet,all_area_km2=full_area,
                  overlap_wet=int(np.isfinite(stage[old]).sum()),overlap_area_km2=old_area,
                  new_unique_wet=int(np.isfinite(stage[~old]).sum()),new_area_km2=full_area-old_area,
                  verified_fresh_edges=total_edges,verified_wet_diagonals=diagonals,native_centres_and_edges=len(gr),
                  signed_sea_terminals=len(sea),sea_stage_m=0.,lake_face_count=len(faces),donor_lake_stage_m=head,
                  max_lake_face_grade_error_m=float(max_departure),cargo_control=published['cargo_reference'],
                  registry_sha256=declared.record()['registry_sha256'],restart_payload=str(restart))
    write(args.out/'CHECK.json',evidence)


if __name__=='__main__':
    dispatch(main)
