"""Census original coastal land, true river water and banks against the precise geographic parcel."""
from context import *
from PIL import Image
from lower import geometry

def line_clearance(xy,high):
    begin=xy[:-1];delta=np.diff(xy,axis=0);boxdelta=xy-np.clip(xy,[0.,0.],high);gap=np.linalg.norm(boxdelta,axis=1);nearest=int(np.argmin(gap));distance=gap[nearest]
    for corner in (np.zeros(2),high,[0.,high[1]],[high[0],0.]):
        t=np.sum((corner-begin)*delta,axis=1)/np.maximum(1.e-30,np.sum(delta*delta,axis=1));t=np.clip(t,0,1)
        dist=np.linalg.norm(begin+delta*t[:,None]-corner,axis=1);k=int(np.argmin(dist))
        if dist[k]<distance:nearest=k+int(t[k]>.5);distance=dist[k]
    # An exterior-to-exterior segment may still cross both sides of a corner.
    low=np.zeros(len(begin));up=np.ones(len(begin))
    for axis in (0,1):
        d=delta[:,axis];moving=d!=0;stay=(begin[:,axis]>=0)&(begin[:,axis]<=high[axis]);low[~moving&~stay]=2
        t0=np.zeros(len(d));t1=t0.copy();t0[moving]=-begin[moving,axis]/d[moving];t1[moving]=(high[axis]-begin[moving,axis])/d[moving]
        low[moving]=np.maximum(low[moving],np.minimum(t0,t1)[moving]);up[moving]=np.minimum(up[moving],np.maximum(t0,t1)[moving])
    hits=np.flatnonzero(low<=up)
    return (0.,int(hits[0])) if len(hits) else (float(distance),nearest)

def counts(v):
    bed,stage=v;wet=np.isfinite(stage);dry=np.isfinite(bed)&~wet
    return dict(wet=int(wet.sum()),dry=int(dry.sum()),unknown=int((~(wet|dry)).sum()),
        bed_range=[float(bed[np.isfinite(bed)].min()),float(bed[np.isfinite(bed)].max())] if np.any(np.isfinite(bed)) else [],
        stage_range=[float(stage[wet].min()),float(stage[wet].max())] if wet.any() else [])

def main(a):
    site,fr,af,bounds=context();h,w=site['height'],site['width'];found=[];blocks=[];root=Path(os.environ['CEAROI_ROOT'])
    x0,y0,x1,y1=bounds
    for p in (STORE/'terrain/24-74').rglob('*.tif'):
        with rasterio.open(p) as s:
            l,b,r,t=s.bounds
            if min(x1,r)-max(x0,l)<1e-11 or min(y1,t)-max(y0,b)<1e-11:continue
            val=aligned_cells(s,af,h,w);found.append(dict(path=p.relative_to(STORE).as_posix(),bands=s.count,footprint=list(s.bounds),**counts(val)))
    with rasterio.open(STORE/BANK) as bank,rasterio.open(STORE/WATER) as water,rasterio.open(STORE/site['source']['terrain']) as old:
        b0=aligned_cells(bank,af,h,w);w0=aligned_cells(water,af,h,w)
        assert np.allclose(b0[1],w0[1],equal_nan=True)
        direct,rf,win=physical(bank,bounds);o=bank.transform
        legacy=old.read([1,2],masked=True).astype('float64').filled(np.nan)
        east=aligned_cells(bank,old.transform,old.height,old.width)
        ordinary=[old.height,old.width]
        fine=dict(gdal_affine=list(rf)[:6],from_bounds_native_window=[int(win.row_off),int(win.col_off),int(win.height),int(win.width)],counts=counts(direct))
        outlines=dict(stored_banks=BANK,stored_water=WATER,target_frame=list(af)[:6],native_water_step=list(o)[:6],
            east_legacy_counts=counts(legacy),east_actual_river_and_bank=counts(east),eastern_coast_size=ordinary,actual_coverage_on_target=counts(b0))
        sample_w=direct[1];sample_d=direct[0]
        rgb=np.full((*sample_d.shape,3),[238,232,212],np.uint8);rgb[np.isfinite(sample_d)]=[129,155,98];rgb[np.isfinite(sample_w)]=[66,140,166]
        Image.fromarray(rgb).save(a.out/'coverage.png')
    with np.load(STORE/OUTLETS) as data:
        offs=data['offsets'];trace=[];clearance=[]
        mx=10512070*np.pi/180*np.cos(np.radians((y0+y1)/2));my=10512070*np.pi/180
        high=np.array([(x1-x0)*mx,(y1-y0)*my])
        for i,(l,r) in enumerate(zip(offs[:-1],offs[1:])):
            v=data['stations'][l:r];take=(v[:,1]>=y0)&(v[:,1]<=y1)&(v[:,2]>=x0)&(v[:,2]<=x1)
            if take.any():trace.append(dict(outlet_index=i,local_count=int(take.sum()),first=v[take][0].tolist(),last=v[take][-1].tolist(),columns=data.files))
            xy=np.column_stack(((v[:,2]-x0)*mx,(v[:,1]-y0)*my));gap,k=line_clearance(xy,high)
            clearance.append(dict(part=i,station=v[k].tolist(),terminal=v[-1].tolist(),nearest_centerline_m=gap,metric='local tangent plane at parcel centre'))
    near_water={}
    with rasterio.open(STORE/BANK) as banks:
        raw,g,win=physical(banks,(x0-32000/mx,y0-32000/my,x1+32000/mx,y1+32000/my))
        for label,take in [('wet',np.isfinite(raw[1])),('dry_bank',np.isfinite(raw[0])&~np.isfinite(raw[1]))]:
            yy,xx=np.nonzero(take)
            if not len(xx):near_water[label]=dict(no_cell_within_32000_m=True);continue
            lon=g.c+(xx+.5)*g.a;lat=g.f+(yy+.5)*g.e
            dx=np.maximum.reduce([np.zeros(len(xx)),(lon-x1)*mx,(x0-lon)*mx]);dy=np.maximum.reduce([np.zeros(len(xx)),(lat-y1)*my,(y0-lat)*my]);dist=np.hypot(dx,dy);k=int(np.argmin(dist))
            near_water[label]=dict(closest_cell_center_m=float(dist[k]),latitude=float(lat[k]),longitude=float(lon[k]),bed_m=float(raw[0,yy[k],xx[k]]))
    g,kd,ks,_,occupation=geometry(site,fr,af,bounds)
    from scipy.spatial import cKDTree
    dist,idx=cKDTree(g['p']).query(g['xy']);rgb=np.full((*g['shape'],3),[226,225,209],np.uint8);rgb[np.isfinite(kd)]=[154,134,113];rgb[np.isfinite(ks)]=[99,161,182];rgb[dist<600]=[52,135,161];rgb[(dist<600)&np.isfinite(kd)]=[199,66,46];rgb[dist<38]=[52,62,82]
    rr,cc=g['gap'];rgb[rr:rr+h,cc]=[19,72,48];rgb[rr:rr+h,cc+w-1]=[19,72,48];rgb[rr,cc:cc+w]=[19,72,48];rgb[rr+h-1,cc:cc+w]=[19,72,48];Image.fromarray(rgb).save(a.out/'lower.png')
    save(a.out/'SURVEY.json',dict(registered_source=site,registry=declared.record()['registry_sha256'],lower_reach=occupation,bounds=bounds,support=outlines,actual_native=fine,
        other_block_terrain=found,course=trace,course_clearance=clearance,nearest_physical=near_water,known_water_proof=file_identity(EV/'wa33/readback_r1/out/CHECK.json'),known_bank_proof=file_identity(EV/'wb33/readback_r2/out/CHECK.json')))
if __name__=='__main__':dispatch(main)
