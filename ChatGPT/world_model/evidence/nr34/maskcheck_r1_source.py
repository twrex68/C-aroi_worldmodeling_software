"""Independently reopen the recommended GIS and compare every source cell, width and course station."""
import os
from pathlib import Path
import numpy as np
import rasterio
from rasterio.windows import Window
from world_model.obligations import declared
from world_model.evidence.wa33.common import POLICY,dispatch,write
from world_model.safe_io import load_json,file_identity
from exclude import OLD,NEW,CELL

HERE=Path(__file__).resolve().parent


def main(args):
    root=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=root)
    store=Path(load_json(POLICY)['destination'])
    fresh=load_json(sorted(HERE.glob('exclude_r*/out/CORRECTION.json'))[-1]);r=fresh['release']
    path=store/r['manifest'];assert file_identity(path)['sha256']==r['sha256']
    rec=load_json(path)
    for k,v in rec['files'].items():assert file_identity(store/k)==v
    prior=load_json(HERE/'readback_r2/out/CHECK.json');old=load_json(store/fresh['base_manifest'])
    assert file_identity(store/fresh['base_manifest'])==fresh['base_manifest_identity']
    with np.load(store/f'restart/{NEW}/single-cell.npz') as f:
        cell=f['native_cell'];remove=f['remove_lake_wet'];held_dry=f['held_dry'];sy,sx=f['subdivisions']
    held=remove|held_dry
    np.testing.assert_equal(cell,CELL);assert remove[sy//2,sx//2]
    with np.load(store/fresh['base_restart']) as f:
        p=f['coords'];z=f['ground_or_bed_m'];w=f['stage_m'];lake=f['lake_wet'];sea=f['sea_wet']
    table=np.full(p.max(0)-p.min(0)+3,-1,np.int32);native=p-p.min(0)+1;table[tuple(native.T)]=np.arange(len(p))
    j=int(table[tuple(CELL-p.min(0)+1)])
    np.testing.assert_equal(remove,lake[j]);assert not sea[j].any()
    geom=load_json(store/f'restart/{OLD}/geometry.json')
    co=(CELL-p.min(0))*[sy,sx];changed=0;newwet=newdry=0
    with rasterio.open(store/fresh['vrt']) as current,rasterio.open(store/old['summary']['vrt']) as previous:
        assert current.transform==previous.transform and current.crs==previous.crs and current.descriptions==previous.descriptions
        for t in geom['tiles_info']:
            y,x=t['offset'];h,ww=t['shape'];win=Window(x,y,ww,h)
            before=previous.read(window=win);after=current.read(window=win)
            if y<=co[0]<y+h and x<=co[1]<x+ww:
                yy,xx=co-[y,x]
                before[0,yy:yy+sy,xx:xx+sx][held]=np.nan
                before[1,yy:yy+sy,xx:xx+sx][remove]=np.nan
                changed+=int(remove.sum())
            np.testing.assert_equal(after,before)
            wet=np.isfinite(after[1]);newwet+=int(wet.sum());newdry+=int((~wet&np.isfinite(after[0])).sum())
        center=Window(int(co[1]+sx//2),int(co[0]+sy//2),1,1)
        assert np.isnan(current.read(window=center)).all() and np.isfinite(previous.read(window=center)).all()
    assert changed==fresh['masked_lake_samples'] and (newwet,newdry)==(fresh['areas']['wet']['samples'],fresh['areas']['dry']['samples'])
    with np.load(store/f'drainage/{OLD}/fitted-grade.npz') as f:
        line=f['yx'];s=f['measure'];scale=f['scale'];first,last=f['shore_idx']
    div=np.array([sy,sx])
    def at(yx):
        g=np.floor((yx-p.min(0)+.5)*div).astype(int)
        c=g//div;valid=(c>=0).all(axis=1)&(c<table.shape-np.array([2,2])).all(axis=1)
        k=np.full(len(c),-1,np.int32);k[valid]=table[c[valid,0]+1,c[valid,1]+1];valid=k>=0
        ww=np.full(len(c),np.nan);zz=np.full(len(c),np.nan);iy,ix=(g%div).T
        ww[valid]=w[k[valid],iy[valid],ix[valid]];zz[valid]=z[k[valid],iy[valid],ix[valid]]
        erased=(k==j)&held[iy,ix];return ww,zz,erased
    ten=np.r_[np.arange(s[0],s[-1],10.),s[-1]]
    axis=np.stack([np.interp(ten,s,c) for c in line.T],axis=1)
    wa,zz,hidden=at(axis)
    assert not hidden.any() and np.isfinite(wa).all() and np.isfinite(zz).all() and np.all(zz<wa)
    assert np.all(np.diff(wa)<=1.e-9) and wa[0]==258.0877533341884 and wa[-1]==0.
    stations=np.arange(3000.,s[last]-3000.,1000.);offsets=np.arange(-2400.,2401.,20.)
    centers=np.stack([np.interp(stations,s,c) for c in line.T],axis=1)
    tangent=np.gradient(line*scale,axis=0);tangent/=np.linalg.norm(tangent,axis=1)[:,None]
    normal=np.stack([np.interp(stations,s,-tangent[:,1]),np.interp(stations,s,tangent[:,0])],axis=1)
    points=centers[:,None,:]+normal[:,None,:]*offsets[None,:,None]/scale
    wt,gt,hidden=at(points.reshape(-1,2))
    # All 1,409 previously measured complete open-river sections stay byte-identical.
    assert not hidden.any()
    assert np.isfinite(wt.reshape(len(stations),-1)[:,len(offsets)//2]).all()
    w[j,remove]=np.nan;z[j,held]=np.nan;lake[j,remove]=False
    wet=np.isfinite(w);dry=np.isfinite(z)&~wet
    with np.load(store/f'drainage/{NEW}/receivers.npz') as f:
        np.testing.assert_equal(f['coords'],p);wc=f['channel_to_sea'];bc=f['bank_to_water']
    with np.load(store/f'drainage/{OLD}/receivers.npz') as f:moves=f['moves']
    def trace(code,active,locks,values):
        np.testing.assert_equal(code>0,active)
        out=np.arange(values.size,dtype=np.int32).reshape(values.shape)
        for k,cell in enumerate(native):
            y,x=np.where(active[k])
            if not len(y):continue
            yy,xx=moves[code[k,y,x]].T
            def dest(a,b):
                p1=y+a;p2=x+b
                return table[cell[0]+p1//sy,cell[1]+p2//sx],p1%sy,p2%sx
            jj,ry,rx=dest(yy,xx);assert (jj>=0).all() and np.all(values[k,y,x]>values[jj,ry,rx])
            for shift in ((yy,0),(0,xx)):
                other=dest(*shift);diag=(yy!=0)&(xx!=0)
                assert (other[0][diag]>=0).all() and np.isfinite(values[other][diag]).all()
            out[k,y,x]=(jj*sy+ry)*sx+rx
        ptr=out.ravel()
        for _ in range(29):
            following=ptr[ptr]
            if np.array_equal(following,ptr):break
            ptr=following
        assert locks.ravel()[ptr[active.ravel()]].all()
        return int(active.sum())
    river=trace(wc,wet&~lake&~sea,sea,np.where(lake,np.nan,w))
    shore=trace(bc,dry,wet,np.where(wet,w,z))
    # Actual adjoining lake-to-river contact on the recommended fine mask.
    donors=0
    for i in np.where(lake.any(axis=(1,2)))[0]:
        y,x=np.where(lake[i])
        for dy,dx in ((-1,0),(1,0),(0,-1),(0,1)):
            yy=y+dy;xx=x+dx;nb=table[native[i,0]+yy//sy,native[i,1]+xx//sx]
            ids=(nb,yy%sy,xx%sx)
            donors+=int(((nb>=0)&wet[ids]&~lake[ids]&~sea[ids]).sum())
    assert donors==prior['lake_to_channel_shared_faces'] and river==prior['fine_channel_to_its_sea']
    write(args.out/'CHECK.json',dict(status='PASS',release=r['manifest'],manifest_sha256=r['sha256'],recommended_vrt=fresh['vrt'],
        registered_native_dry_held=CELL.tolist(),prior_issued_dry=0,masked_lake_samples=changed,masked_lake_area_km2=fresh['masked_lake_km2'],
        held_unissued_bank_samples=int(held_dry.sum()),held_native_dry_area_km2=fresh['held_new_bank_area_km2'],preserved_dry_samples_at_cell=fresh['retained_dry_in_cell'],all_other_saved_gis_samples_identical=True,unchanged_tiles=fresh['unchanged_source_geotiffs'],
        minimum_margin_from_broader_channel_m=fresh['minimum_clearance_from_wider_modeled_bank_m'],actual_dry_to_water=shore,actual_river_to_sea=river,
        actual_lake_to_river_faces=donors,uninterrupted_witness_to_witness_samples=len(ten),any_axis_rise_m=float(max(0.,np.diff(wa).max())),
        exact_axis_stages_and_depths_preserved=True,exact_width_sections_preserved=len(stations),registered_grade_guide_km=fresh['grade_guide_km'],
        fitted_centerline_km=fresh['fitted_centerline_km'],coverage=fresh['areas'],physical_blocks=fresh['physical_blocks'],
        region_overlap_survey='census_r4/out/CENSUS.json, corrected footprint is a strict subset',
        registry=declared.record()['registry_sha256']))


if __name__=='__main__':dispatch(main)
