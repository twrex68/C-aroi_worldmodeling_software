"""Read-only production inputs; deterministic local audit windows and rendering trials.
Run with the existing production Python. No parameters fitted to reference pictures.
Outputs use a new directory and refuse replacement. See notes/render_derivation_v1.md.
"""
from pathlib import Path
import sys, json, hashlib, time, platform, shutil
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'ChatGPT/.python-packages'))
import numpy as np
from scipy import ndimage
from PIL import Image, ImageDraw, ImageFont

BASE=ROOT/'ChatGPT/s12v2 audit'
sys.path.insert(0,str(ROOT/'v3_new_world/modeling/scripts'))
import cearoi_native_geom_v1 as G
import cearoi_metric_v1 as M
RF=ROOT/'v3_new_world/modeling/intermediates/rf1'
OUT=BASE/'experiments/render_v1'
FONT=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',17)
SMALL=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',14)
# Current review coordinates, chosen by landform before evaluating test outputs.
SITES=[('kal_torith','20260929_r1',1,'KT fjord strip','norway_fjords'),
       ('kethara','20260929_r1',3,'Kethara fjord upland','norway_fjords'),
       ('lp','20260929_r1',3,'LP volcanic island range','hawaii_big_island'),
       ('lp','20260929_r1',1,'LP Himalayan range','himalaya_front'),
       ('ela_tarem','20260929_r1',7,'ET canyon plateau','colorado_plateau'),
       ('ela_tarem','20260929_r1',9,'ET reported super river mouth','maine_coast'),
       ('maris','20260929_v1',1,'Maris mixed plateau','colorado_plateau')]

def digest(a): return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def diskmeta(p):
    s=p.stat(); return dict(path=str(p.relative_to(ROOT)),bytes=s.st_size,mtime_ns=s.st_mtime_ns)
def shade(z,step,az=315,alt=45,ex=1):
    gy,gx=np.gradient(np.nan_to_num(z,nan=0).astype(float)*ex,step*1000)
    a,h=np.radians([az,alt]); return np.clip((np.sin(h)+np.cos(h)*(gx*np.cos(a)-gy*np.sin(a)))/np.sqrt(1+gx*gx+gy*gy),0,1)
def rgb(z,water,step,variant='review'):
    x=np.clip(np.nan_to_num(z)/(3000 if variant=='review' else 6500),0,1)
    knots=[0,.02,.08,.2,.45,.75,1]
    palette=np.array([[70,130,80],[110,160,90],[160,180,110],[200,180,120],[185,150,125],[235,225,220],[255,255,255]])
    if variant=='proposed':
        # Fixed neutral tint, intentionally no white plateau for high mountains.
        palette=np.array([[173,185,153],[181,189,157],[194,196,164],[207,202,178],[216,207,190],[229,224,214],[242,240,235]])
        sh=.65*shade(z,step,315,40,3)+.35*sum(shade(z,step,a,40,3) for a in [225,270,315,360])/4
        factor=.38+.88*sh
    elif variant=='gray':
        v=np.uint8(np.clip((.18+.85*shade(z,step))*255,0,255)); out=np.repeat(v[:,:,None],3,2); out[water]=[120,160,205]; out[~np.isfinite(z)]=[235]*3; return out
    else: factor=.45+.75*shade(z,step)
    col=np.stack([np.interp(x,knots,palette[:,i]) for i in range(3)],-1)
    out=np.uint8(np.clip(col*factor[:,:,None],0,255)); out[water]=[120,160,205]; out[~np.isfinite(z)]=[235]*3
    return out
def panel(im,label,step,span,size=460):
    p=Image.new('RGB',(size,size+68),'#f4f4f2'); d=ImageDraw.Draw(p); d.text((8,5),label,font=FONT,fill='black')
    im=Image.fromarray(im); im=im.resize((size,size),Image.Resampling.LANCZOS); p.paste(im,(0,32))
    # All panels here have the same physical square and same width.
    nkm=max(1,round(span/5/10)*10); npx=round(size*nkm/span)
    d.line((14,size+47,14+npx,size+47),fill='black',width=3); d.text((20+npx,size+37),f'{nkm} km',font=SMALL,fill='black')
    return p
def physical_crop(z,water,nt,y,x,n=360):
    # Local tangent linearization retains rotation AND shear; native north is not presumed up.
    J=nt.jacobian(); lat=float(nt.latlon(y,x)[0]); ns,ew=nt.world_px_km(lat)
    A=np.diag([ns,float(ew)])@J # south/east km per native y/x
    singular=np.linalg.svd(A,compute_uv=False); step=float(max(singular))
    # Fit square inside the source crop, avoiding interpolation of out-of-window data.
    span=n*float(min(singular))*.86; N=max(80,int(span/step)); span=N*step
    q=(np.arange(N)-(N-1)/2)*step; yy,xx=np.meshgrid(q,q,indexing='ij')
    inv=np.linalg.inv(A); sy=inv[0,0]*yy+inv[0,1]*xx+(z.shape[0]-1)/2
    sx=inv[1,0]*yy+inv[1,1]*xx+(z.shape[1]-1)/2
    zz=ndimage.map_coordinates(z,[sy,sx],order=1,mode='constant',cval=np.nan)
    ww=ndimage.map_coordinates(water.astype(np.uint8),[sy,sx],order=0,mode='constant',cval=1)>0
    return zz.astype(np.float32),ww,step,span,A
def earth_crop(name,step,N):
    p=RF/'etopo2022_windows_20260924_v1'/f'{name}.npz'; e=np.load(p)
    z=e['z'].astype(float); lat=e['lat']; lon=e['lon']; lm=float(np.mean(lat))
    dy=abs(float(np.median(np.diff(lat))))*111.195; dx=abs(float(np.median(np.diff(lon))))*111.195*np.cos(np.radians(lm))
    if lat[0]<lat[-1]: z=z[::-1]
    if lon[0]>lon[-1]: z=z[:,::-1]
    y=(np.arange(N)-(N-1)/2)*step/dy+(z.shape[0]-1)/2
    x=(np.arange(N)-(N-1)/2)*step/dx+(z.shape[1]-1)/2
    yy,xx=np.meshgrid(y,x,indexing='ij'); a=ndimage.map_coordinates(z,[yy,xx],order=1,mode='constant',cval=np.nan)
    return a.astype(np.float32),dict(source=diskmeta(p),coverage=float(np.isfinite(a).mean()),earth_cell_km=[dy,dx],note='Central source window; missing extent is gray, never stretched. 111.195 km/degree Earth approximation.')
def metrics(z,water,step):
    valid=np.isfinite(z)&~water
    # Coastal exclusion avoids measuring sea discontinuities as mountain texture.
    safe=ndimage.binary_erosion(valid,iterations=max(2,int(10/step)))
    if safe.sum()<100: safe=valid
    zz=np.nan_to_num(z).astype(float); out={'land_cells':int(valid.sum()),'metric_cells':int(safe.sum()),'land_p01_p50_p99_m':np.percentile(zz[valid],[1,50,99]).tolist() if valid.any() else [],'residual_rms_m':{}}
    for km in [2,6,15,40]:
        blur=ndimage.gaussian_filter(zz,km/step); r=zz-blur
        out['residual_rms_m'][str(km)]=float(np.sqrt(np.mean(r[safe]**2))) if safe.any() else None
    gy,gx=np.gradient(zz,step*1000); out['slope_degrees_p50_p95']=np.percentile(np.degrees(np.arctan(np.hypot(gx,gy)))[safe],[50,95]).tolist() if safe.any() else []
    out['note']='Window-only descriptors, not quality scores; Gaussian sigma in km. Coastal mask is excluded by 10 km, not a full 40 km filter support.'
    return out

def main():
    start=time.perf_counter(); OUT.mkdir(exist_ok=False)
    results=[]; cache={}
    for slug,tag,idx,label,ref in SITES:
        t=time.perf_counter(); key=(slug,tag)
        if key not in cache:
            cache.clear() # Bound RAM: only one sheet partition retained.
            rj=RF/f'plates_review_{tag}_{slug}'/'review.json'; rev=json.loads(rj.read_text())
            pj=RF/f'heights_v17_{tag}_{slug}'/f'{slug}_heights_v17.json'; info=json.loads(pj.read_text())
            pp=RF/info['inputs']['partition']/f'{slug}_partition.npz'; p=np.load(pp)
            cache[key]=(rev,info,p['cls'],p['lake_id'],pp)
        rev,info,cls,lid,pp=cache[key]
        spec=rev['crops'][idx]; name,ys,xs,ss,_=spec.split('|'); y,x,n=int(ys),int(xs),min(int(ss),460)
        pz=RF/f'drainage_integrity_{tag}_{slug}'/f'{slug}_elev_integrity.npy'; full=np.load(pz,mmap_mode='r')
        y0=max(0,min(full.shape[0]-n,y-n//2)); x0=max(0,min(full.shape[1]-n,x-n//2)); sl=np.s_[y0:y0+n,x0:x0+n]
        zn=np.array(full[sl]); cn=cls[sl]; wn=np.isin(cn,[0,1,2])|(lid[sl]>0)
        nt=G.NativeTransform.from_json(RF/f'c1/refit_drymatched_20260918/{slug}/candidate_transform.json')
        z,w,step,span,A=physical_crop(zn,wn,nt,y0+(n-1)/2,x0+(n-1)/2,n)
        ez,em=earth_crop(ref,step,z.shape[0]); ew=(ez<=0)|~np.isfinite(ez)
        sid=f'{slug}_{idx+1:02d}'; meta=dict(_meta='render_audit_v1.py; read-only sources; all styles share identical heights',id=sid,label=label,source_review=spec,source_heights=diskmeta(pz),source_partition=diskmeta(pp),native_crop_yxhw=[y0,x0,n,n],native_crop_sha256=digest(zn),square_km=span,sample_km=step,tangent_matrix=A.tolist(),reference=em,metrics=metrics(z,w,step),earth_metrics=metrics(ez,ew,step),no_elevation_changes=True)
        np.savez_compressed(OUT/f'{sid}_window.npz',z_native=zn,water_native=wn,cls_native=cn,z=z,water=w,earth_z=ez,_meta=json.dumps(meta))
        ims=[rgb(z,w,step,'review'),rgb(z,w,step,'overview'),rgb(z,w,step,'proposed'),rgb(ez,ew,step,'proposed')]
        labels=['Current review tint 3000 m','Current site tint 6500 m','Proposed display shading 3x',f'Earth {ref} display 3x']
        cv=Image.new('RGB',(1840,628),'#f4f4f2'); d=ImageDraw.Draw(cv); d.text((12,8),f'{label} | {span:.1f} km square | {step:.3f} km/sample | all panels identical map scale',font=FONT,fill='black')
        for k,(im,lab) in enumerate(zip(ims,labels)): cv.paste(panel(im,lab,step,span),(k*460,38))
        d.text((12,596),'Display exaggeration changes lighting only. Gray Earth margins = source does not cover this footprint. No new terrain is added.',font=SMALL,fill='black')
        cv.save(OUT/f'{sid}_comparison.png')
        # An independent neutral check prevents palette improvements being mistaken for relief improvements.
        cv2=Image.new('RGB',(920,580),'#f4f4f2');cv2.paste(panel(rgb(z,w,step,'gray'),'Cearoi neutral shading 1x',step,span),(0,0));cv2.paste(panel(rgb(ez,ew,step,'gray'),f'Earth {ref} neutral 1x',step,span),(460,0));cv2.save(OUT/f'{sid}_neutral.png')
        # Reduced output trial: shade before vs after decimation; exact same source heights.
        f=6; low=rgb(z[::f,::f],w[::f,::f],step*f,'overview'); fullrgb=rgb(z,w,step,'overview')
        agg=np.array(Image.fromarray(fullrgb).resize((low.shape[1],low.shape[0]),Image.Resampling.BOX))
        alias=Image.new('RGB',(920,580),'#f4f4f2');alias.paste(panel(low,'Decimate heights then shade',step*f,span),(0,0));alias.paste(panel(agg,'Shade native then area average',step*f,span),(460,0));alias.save(OUT/f'{sid}_overview_sampling.png')
        meta['seconds']=time.perf_counter()-t; results.append(meta);print(sid,round(meta['seconds'],2),'s',flush=True)
    report=dict(_meta='render_audit_v1; fixed variants, no fitting; all geometry unchanged',environment=dict(python=sys.version,platform=platform.platform(),numpy=np.__version__),seconds=time.perf_counter()-start,sites=results)
    (OUT/'results.json').write_text(json.dumps(report,indent=2),encoding='utf-8'); print('DONE',report['seconds'],flush=True)
if __name__=='__main__': main()
