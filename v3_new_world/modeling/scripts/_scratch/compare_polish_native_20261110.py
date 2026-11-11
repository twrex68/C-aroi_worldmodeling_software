"""Compare original LiDAR and two retained WCS extents at identical locations.
REUSE CHECK: original-file transfers use raw-GIS v8; existing sample readback
supplies saved geometries. This is a bounded source diagnostic, not a mosaic,
terrain repair, mask, source admission or interpolation-policy selection.
"""
from pathlib import Path
import hashlib, json, os, sys, zipfile
import numpy as np
import rasterio
from rasterio.windows import from_bounds
from rasterio.warp import reproject, Resampling

root=Path(__file__).resolve().parents[4]
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
cfg=read(Path(sys.argv[1])); campaign=root/cfg['campaign']; out=campaign/'out'
out.mkdir(); (campaign/'work').mkdir()
sys.stderr=(campaign/'work/stderr.log').open('x',encoding='utf-8')
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def verified(folder, allow_partial=False):
    folder=root/folder; m=read(folder/'manifest.json'); p=folder/'raw_gis_assets.zip'
    assert (m['download_complete'] or allow_partial) and sha(p)==m['archive_sha256']
    with zipfile.ZipFile(p) as z:
        for r in m['assets']:
            with z.open(r['member']) as f:assert hashlib.file_digest(f,'sha256').hexdigest()==r['sha256']
    return p,m
def open_member(p,name):return rasterio.open('/vsizip/'+p.as_posix()+'/'+name)
selection=read(root/cfg['selection'])['selection']; points=selection['points']
native,nm=verified(cfg['native'],cfg['read_verified_partial_native']); small,sm=verified(cfg['small']); large,lm=verified(cfg['large'])
assert sorted(r['member'] for r in nm['assets'])==cfg['expected_native_members']
results=[]; original=[]
for member in nm['assets']:
    with zipfile.ZipFile(native) as z, z.open(member['member']) as f: header=[f.readline().decode('ascii').strip() for _ in range(6)]
    with open_member(native,member['member']) as d:
        assert d.count==1 and d.res==(1,1) and d.transform.b==d.transform.d==0
        assert d.crs is None or d.crs.to_epsg()==2180
        original.append(dict(id=member['id'],sha256=member['sha256'],header=header,bounds=list(d.bounds),shape=list(d.shape),
            crs_embedded=d.crs.to_string() if d.crs else None,crs_from_source_index='EPSG:2180',vertical_datum_from_index='PL-KRON86-NH',
            nodata=d.nodata,transform=list(d.transform),tags=d.tags()))
        for point in points:
            x,y=point['xy_m']; left,right,bottom,top=x-4,x+4,y-4,y+4
            cf,rf=(~d.transform)*(left,top); ce,re=(~d.transform)*(right,bottom)
            c0,c1=max(0,int(np.floor(cf))),min(d.width,int(np.ceil(ce)))
            r0,r1=max(0,int(np.floor(rf))),min(d.height,int(np.ceil(re)))
            assert c0<c1 and r0<r1
            a=d.read(1,window=((r0,r1),(c0,c1)),masked=True)
            xx=d.transform.c+np.arange(c0,c1)*d.transform.a
            yy=d.transform.f+np.arange(r0,r1)*d.transform.e
            wx=np.maximum(0,np.minimum(xx+1,right)-np.maximum(xx,left))
            wy=np.maximum(0,np.minimum(yy,top)-np.maximum(yy-1,bottom)); weights=wy[:,None]*wx[None,:]
            valid=~np.ma.getmaskarray(a)&np.isfinite(a.data); area=float(weights[valid].sum())
            assert 0<weights.sum()<=64+1e-8
            values=a.data[valid]; centre=next(d.sample([(x,y)],masked=True))
            oracle=np.full((1,1),np.nan,dtype='float64')
            reproject(source=rasterio.band(d,1),destination=oracle,src_crs='EPSG:2180',dst_crs='EPSG:2180',
                dst_transform=rasterio.transform.from_bounds(left,bottom,right,top,1,1),src_nodata=d.nodata,
                dst_nodata=np.nan,resampling=Resampling.average,num_threads=1)
            results.append(dict(source=member['id'],xy_m=[x,y],wcs_large_m=point['height_m'],
                native_centre_m=None if np.ma.getmaskarray(centre).any() else float(centre[0]),
                valid_area_m2=area,cell_area_m2=64,native_area_mean_m=float((a.data[valid]*weights[valid]).sum()/area) if area else None,
                native_min_m=float(values.min()) if values.size else None,native_max_m=float(values.max()) if values.size else None,
                gdal_average_m=float(oracle[0,0]) if np.isfinite(oracle[0,0]) else None,
                valid_zero_count=int((values==0).sum()),samples=int(values.size)))

with open_member(small,'delivery_8m.raw') as s,open_member(large,selection['member']) as l,open_member(small,'native_1m.raw') as n:
    assert s.res==l.res==(8,8) and s.crs==l.crs==n.crs and n.res==(1,1)
    bounds=[max(s.bounds.left,l.bounds.left),max(s.bounds.bottom,l.bounds.bottom),min(s.bounds.right,l.bounds.right),min(s.bounds.top,l.bounds.top)]
    sw=from_bounds(*bounds,s.transform); lw=from_bounds(*bounds,l.transform)
    assert all(abs(v-round(v))<1e-8 for w in [sw,lw] for v in [w.col_off,w.row_off,w.width,w.height])
    sa=s.read(1,window=sw); la=l.read(1,window=lw); assert sa.shape==la.shape and np.isfinite(sa).all() and np.isfinite(la).all()
    delta=la.astype('float64')-sa
    overlap=dict(bounds=bounds,cells=int(sa.size),large_zero_cells=int((la==0).sum()),small_zero_cells=int((sa==0).sum()),
        mismatch_cells=int((la!=sa).sum()),rms_m=float(np.sqrt(np.mean(delta**2))),max_abs_m=float(abs(delta).max()),
        small_min_at_large_zeros_m=float(sa[la==0].min()) if (la==0).any() else None)
    for point in points:
        x,y=point['xy_m']; sc=float(next(s.sample([(x,y)]))[0]); nc=float(next(n.sample([(x,y)]))[0])
        for row in results:
            if row['xy_m']==[x,y]:row.update(wcs_small_8m_m=sc,wcs_small_1m_m=nc)
result=dict(status='NATIVE_AND_WCS_REQUEST_EXTENT_COMPARISON_NOT_ELIGIBILITY',original_files=original,
    native_download_complete=nm['download_complete'],native_missing_members=nm['missing_members'],
    selection=selection,point_comparisons=results,same_grid_wcs_overlap=overlap,eligible=False,
    limitations=['Two original sheets and one centre overlap cannot qualify the full footprint or identify every zero region.',
                'Source CRS and vertical datum come from official index; ASCII files lack embedded CRS.',
                'No terrain, filling, exclusion masks or new production source selection.'])
p=out/'READBACK.json'
with p.open('x',encoding='utf-8') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())
assert read(p)==result
print(json.dumps(dict(points=results,overlap=overlap)))
