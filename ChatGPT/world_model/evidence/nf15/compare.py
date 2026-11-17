"""nf15 like-for-like look: generated fixture beside qualified Earth plains, same scale and rendering.

Consuming step: the Earth-seed question (author D-16, D-17). Smallest discriminating test before any
seeding machinery: if seeded ground would read as islands in generated ground, this shows it, and it
shows what the generator lacks. Use is relative_landform_comparison under each source's own contract,
checked by reference_use. No Earth array is written; outputs are one picture and plain numbers.

Both surfaces get the same treatment: 50 m cells, height shown above a smooth valley-floor surface
(3 km moving minimum, then smoothed), same tint, same shading. The plain numbers below are computed by
one simple routine on both. They are NOT the project referee and gate nothing.
"""
import argparse,hashlib,json,traceback
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir();D=Path(__file__).resolve().parent;E=D.parent
try:
    import numpy as np
    from scipy import ndimage
    from PIL import Image,ImageDraw
    from world_model import reference_use
    sha=lambda q:hashlib.sha256(q.read_bytes()).hexdigest()
    report=json.loads((E/'LP_R04_20261025/dqi12/measure_r1/out/DESCRIPTORS.json').read_text(encoding='utf-8-sig'))
    H,W=511,347;cell=50.
    def above_floor(z):
        k=int(round(3000./cell));floor=ndimage.gaussian_filter(ndimage.minimum_filter(z,size=k,mode='nearest'),k/2.,mode='nearest');return z-np.minimum(floor,z)
    def numbers(z):
        gy,gx=np.gradient(z,cell,cell);slope=np.degrees(np.arctan(np.hypot(gy,gx)));k=int(round(1000./cell))
        relief=(ndimage.maximum_filter(z,size=k)-ndimage.minimum_filter(z,size=k))[k:-k:k//2,k:-k:k//2];r=above_floor(z)
        low=r<2.                                                    # ground within 2 m of the valley-floor surface
        lab,count=ndimage.label(~low);away=ndimage.distance_transform_edt(~low)*cell
        return dict(slope_p50_deg=float(np.median(slope)),slope_p90_deg=float(np.quantile(slope,.9)),relief_1km_median_m=float(np.median(relief)),
            height_above_floor_p50_m=float(np.median(r)),height_above_floor_p95_m=float(np.quantile(r,.95)),valley_floor_share=float(low.mean()),
            distance_to_valley_floor_p90_m=float(np.quantile(away[~low],.9)),curvature_rms_per_km=float(np.sqrt(np.mean(ndimage.laplace(z)**2))/cell**2*1e6))
    def panel(z):
        r=above_floor(z);dy,dx=np.gradient(r*4.,cell,cell);slope=np.pi/2-np.arctan(np.hypot(dx,dy));aspect=np.arctan2(dy,-dx);az,alt=np.radians(315.),np.radians(45.)
        shade=np.clip(np.sin(alt)*np.sin(slope)+np.cos(alt)*np.cos(slope)*np.cos(az-np.pi/2-aspect),0,1)
        v=np.clip(r/60.,0,1)[...,None];lo,mid,hi=np.array([70,120,80.]),np.array([215,200,140.]),np.array([150,95,60.])
        tint=np.where(v<.5,lo+(mid-lo)*(v/.5),mid+(hi-mid)*((v-.5)/.5));return (tint*(.35+.65*shade[...,None])).astype(np.uint8)
    panels=[];results={}
    with np.load(D/'probe_r19/out/HEIGHTS.npz') as f:gen=f['level_seed_20261112'].astype(float)
    inner=gen[21:-21,21:-21]                                         # drop the fixed collar so only generated ground is compared
    results['generated_network_first']=dict(numbers(inner),cells=list(inner.shape));panels.append(('Generated, network-first (fixture seed 20261112, collar removed)',inner,np.ones(inner.shape,bool)))
    for name in ('nebraska_loess','kansas_west','iowa_till'):
        source=report['sources'][name];frame=source['frames'][0]['frame'];spacing=abs(frame['transform'][0])
        hp,mp=a.root/frame['source']['path'],a.root/frame['mask']['path'];assert sha(hp)==frame['source']['sha256'] and sha(mp)==frame['mask']['sha256']
        with np.load(hp,allow_pickle=False) as f:z=f[frame['height_key']]
        with np.load(mp,allow_pickle=False) as f:mask=f[frame['mask_key']].astype(bool)
        means,masks,meta=reference_use._comparison_support(z,mask,float(spacing),source['consumer_contract'],target_spacing_m=50)
        full=masks['landscape_context'];h,w=inner.shape
        if full.shape[0]<h or full.shape[1]<w:results[name]=dict(used=False,reason='frame smaller than the comparison window');continue
        ii=np.pad(np.cumsum(np.cumsum(full,0),1),((1,0),(1,0)));count=ii[h:,w:]-ii[:-h,w:]-ii[h:,:-w]+ii[:-h,:-w]
        r0,c0=np.unravel_index(int(np.argmax(count)),count.shape);share=float(count[r0,c0]/(h*w))
        if share<.95:results[name]=dict(used=False,reason='no window with at least 95 percent eligible support',best_eligible_share=share);continue
        crop=means[r0:r0+h,c0:c0+w].copy();ok=full[r0:r0+h,c0:c0+w]
        if not ok.all():                                             # held cells take the nearest eligible value so filters can run; they are drawn grey and the numbers are then approximate
            _,(iy,ix)=ndimage.distance_transform_edt(~ok,return_indices=True);crop=crop[iy,ix]
        results[name]=dict(numbers(crop),used=True,eligible_share=share,window_origin_50m=[int(r0),int(c0)],continent=source['continent'],
            source_sha256=frame['source']['sha256'],raw_source_patch_exported=False)
        panels.append(('Earth, qualified: '+name.replace('_',' ')+' ('+source['continent']+')'+('' if ok.all() else ', %.0f%% held, grey'%(100*(1-share))),crop,ok))
    h,w=inner.shape;pad=12;top=44;sheet=Image.new('RGB',(len(panels)*w+(len(panels)+1)*pad,h+top+104),(250,250,246));draw=ImageDraw.Draw(sheet)
    for i,(label,z,ok) in enumerate(panels):
        picture=panel(z);picture[~ok]=(150,150,150)
        x0=pad+i*(w+pad);sheet.paste(Image.fromarray(picture),(x0,top));draw.text((x0,8),label,fill=(20,20,20))
        n=numbers(z);draw.text((x0,24),'slope p50 %.2f p90 %.2f deg, 1 km relief %.1f m'%(n['slope_p50_deg'],n['slope_p90_deg'],n['relief_1km_median_m']),fill=(60,60,60))
    bar=int(round(5000./cell));yb=top+h+18;draw.line((pad,yb,pad+bar,yb),fill=(0,0,0),width=3)
    for i,text in enumerate(('5 km. All panels: 50 m cells, same size, same tint and shading.','Tint: height above a smooth valley-floor surface,','0 (green) to 60 m (brown). Shading 4x.',
        'Question: would real ground set into generated ground read as an island?','Numbers: a plain like-for-like routine, not the project referee.','Diagnostic, not a review layout.')):draw.text((pad+(bar+16 if i==0 else 0),yb-6 if i==0 else yb+2+13*i),text,fill=(20,20,20))
    sheet.save(a.out/'PLATE.png')
    (a.out/'REPORT.json').write_text(json.dumps(dict(passed=True,results=results,window_cells=[h,w],cell_m=cell,use='relative_landform_comparison',
        earth_arrays_written=False,plate_sha256=sha(a.out/'PLATE.png'),decision='Author 2026-11-15 D-16 and D-17.'),indent=2)+'\n',encoding='utf-8')
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
