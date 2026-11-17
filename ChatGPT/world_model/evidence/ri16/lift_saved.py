"""ri16 diagnosis (author 2026-11-16 D-29: "Yes, diagnose it"). Read-only. Consuming step: README shortest path step 3.

Question: why do valley floors on the real inland plain stand about 23 m above the coarse surface, with uplands
only about 10 m above them? Hypothesis under test: the channel rise is summed along each channel from fixed
ground and pressed under a ceiling (saturating profile), so at real distances nearly every channel sits at the
ceiling and only the hillside share of the relief is left as local relief.

Part A, saved fields of attempt 22 only: channel rise as a share of its ceiling by drainage area and by distance
from fixed ground or trunk; height above the coarse surface by the same distance; the rise the channels would
have had without the ceiling. Part B, the five qualified plains examples by one plain routine on both sides:
regional fall (plane fit) and how much valley-floor level varies inside a window, against the generated plain.
No constructor call, no heights written, no Earth array written.
"""
import argparse,hashlib,json,traceback
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir();D=Path(__file__).resolve().parent;E=D.parent
read=lambda q:json.loads(q.read_text(encoding='utf-8-sig'))
def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
try:
    import numpy as np
    from scipy import ndimage
    from world_model import reference_use
    C=D/'candidate_r2/out';state=read(C/'REPORT.json');entry=read(C/'journal/commit-000001.json');blob=C/'journal'/entry['blob']['path'];assert sha(blob)==entry['blob']['sha256']
    con=state['generation']['constructor'];ceiling=con['upland_ratio']*con['design_relief_m'];threshold=con['channel_threshold_m2'];slope=con['hillslope_slope'];concavity=con['heuristics']['concavity']
    with np.load(blob,allow_pickle=False) as f:F={k:f[k] for k in ('height_m','baseline_m','root','channel','channel_rise_m','root_level_m','drainage_area_m2','measurement_mask','hillslope_cells')}
    z=F['height_m'].astype(float);base=F['baseline_m'].astype(float);dz=z-base;root=F['root'];mask=F['measurement_mask'];plain=mask&(base<340.);cell=50.
    away=ndimage.distance_transform_edt(~root)*cell/1000.                 # km to the nearest fixed cell or trunk cell
    ch=F['channel']&plain;ratio=F['channel_rise_m'].astype(float)/ceiling;area=F['drainage_area_m2']/1e6
    free=-ceiling*np.log1p(-np.clip(ratio,0,1-1e-9))                       # the rise before the ceiling was applied
    q=lambda v,s:float(np.quantile(v,s)) if v.size else None
    by_area=[]
    for lo,hi in ((threshold/1e6,1.),(1.,10.),(10.,100.),(100.,1000.),(1000.,np.inf)):
        s=ch&(area>=lo)&(area<hi)
        if s.any():by_area.append(dict(area_km2=[lo,None if np.isinf(hi) else hi],cells=int(s.sum()),rise_over_ceiling_p50=q(ratio[s],.5),within_a_tenth_of_ceiling_share=float((ratio[s]>=.9).mean()),
            rise_before_ceiling_p50_m=q(free[s],.5),designed_gradient_m_per_km_at_median_area=float(slope*(threshold/1e6/np.median(area[s]))**concavity*1000.),
            floor_above_coarse_p50_m=q(dz[s],.5),distance_from_fixed_p50_km=q(away[s],.5)))
    by_distance=[]
    for lo,hi in ((0,.5),(.5,1),(1,2),(2,5),(5,10),(10,20),(20,40),(40,np.inf)):
        s=plain&(away>=lo)&(away<hi);c=s&ch
        if s.any():by_distance.append(dict(distance_km=[lo,None if np.isinf(hi) else hi],share_of_plain=float(s.sum()/plain.sum()),channel_cells=int(c.sum()),
            channel_rise_over_ceiling_p50=q(ratio[c],.5),channel_floor_above_coarse_p50_m=q(dz[c],.5),all_ground_above_coarse_p50_m=q(dz[s],.5),all_ground_above_coarse_p10_m=q(dz[s],.1)))
    whole=dict(ceiling_m=ceiling,channel_cells_on_plain=int(ch.sum()),rise_over_ceiling_p50=q(ratio[ch],.5),within_a_tenth_of_ceiling_share=float((ratio[ch]>=.9).mean()),
        within_a_quarter_of_ceiling_share=float((ratio[ch]>=.75).mean()),rise_before_ceiling_p50_m=q(free[ch],.5),rise_before_ceiling_p95_m=q(free[ch],.95),rise_before_ceiling_max_m=con['channel_rise_unscaled_max_m'],
        plain_beyond_5km_of_fixed_share=float((plain&(away>=5)).sum()/plain.sum()),plain_distance_from_fixed_p50_km=q(away[plain],.5),
        hillside_budget_m=con['hillslope_budget_m'],hillside_above_its_channel_p50_m=None)
    del F,ratio,free,area
    # One plain routine for generated and Earth windows.
    def floor_surface(v):
        k=int(round(3000./cell));return np.minimum(ndimage.gaussian_filter(ndimage.minimum_filter(v,size=k,mode='nearest'),k/2.,mode='nearest'),v)
    def window(v):
        h,w=v.shape;y,x=np.mgrid[:h,:w];A=np.c_[np.ones(v.size),y.ravel()*cell/1000.,x.ravel()*cell/1000.];coef=np.linalg.lstsq(A,v.ravel(),rcond=None)[0];fl=floor_surface(v);k=int(round(1000./cell))
        rel=(ndimage.maximum_filter(v,size=k)-ndimage.minimum_filter(v,size=k))[k:-k:k//2,k:-k:k//2];inner=fl[30:-30,30:-30]
        return dict(regional_fall_m_per_km=float(np.hypot(coef[1],coef[2])),height_range_p5_p95_m=float(np.quantile(v,.95)-np.quantile(v,.05)),
            valley_floor_level_range_p5_p95_m=float(np.quantile(inner,.95)-np.quantile(inner,.05)),height_above_floor_p50_m=float(np.median(v-fl)),relief_1km_median_m=float(np.median(rel)))
    hh,ww=305,469                                                          # the fixture window used for the Earth numbers so far
    win=read(D/'verify_r3/out/VERIFY.json')['plain_window'];r0,c0,side=win['row'],win['col'],win['side'];gen=[]
    for i in range(side//hh):
        for j in range(side//ww):
            sl=(slice(r0+i*hh,r0+(i+1)*hh),slice(c0+j*ww,c0+(j+1)*ww));row=window(z[sl]);row['coarse_surface_fall_m_per_km']=window(base[sl])['regional_fall_m_per_km']
            row['valley_floor_above_coarse_p50_m']=float(np.median((floor_surface(z[sl])-base[sl])[30:-30,30:-30]));gen.append(row)
    keys=list(gen[0]);generated={k:dict(lowest=min(r[k] for r in gen),median=float(np.median([r[k] for r in gen])),highest=max(r[k] for r in gen)) for k in keys}
    bank=read(E/'LP_R04_20261025/dqi12/measure_r1/out/DESCRIPTORS.json');names=list(read(E/'nf15/probe_r25/out/REPORT.json')['earth']);earth={}   # the five qualified plains examples of D-18
    for name in names:
        source=bank['sources'][name];fr=source['frames'][0]['frame'];hp,mp=a.root/fr['source']['path'],a.root/fr['mask']['path'];assert sha(hp)==fr['source']['sha256'] and sha(mp)==fr['mask']['sha256']
        with np.load(hp,allow_pickle=False) as f:ze=f[fr['height_key']]
        with np.load(mp,allow_pickle=False) as f:eligible=f[fr['mask_key']].astype(bool)
        means,masks,_=reference_use._comparison_support(ze,eligible,float(abs(fr['transform'][0])),source['consumer_contract'],target_spacing_m=50);full=masks['landscape_context']
        ii=np.pad(np.cumsum(np.cumsum(full,0),1),((1,0),(1,0)));count=ii[hh:,ww:]-ii[:-hh,ww:]-ii[hh:,:-ww]+ii[:-hh,:-ww];e0,e1=np.unravel_index(int(np.argmax(count)),count.shape)
        crop=means[e0:e0+hh,e1:e1+ww].astype(float).copy();ok=full[e0:e0+hh,e1:e1+ww]
        if not ok.all():
            _,(iy,ix)=ndimage.distance_transform_edt(~ok,return_indices=True);crop=crop[iy,ix]
        earth[name]=dict(window(crop),eligible_share=float(count[e0,e1]/(hh*ww)),raw_source_patch_exported=False)
    earth_range={k:[min(v[k] for v in earth.values()),max(v[k] for v in earth.values())] for k in ('regional_fall_m_per_km','height_range_p5_p95_m','valley_floor_level_range_p5_p95_m','height_above_floor_p50_m','relief_1km_median_m')}
    (a.out/'REPORT.json').write_text(json.dumps(dict(passed=True,candidate_blob_sha256=entry['blob']['sha256'],whole_plain=whole,channels_by_drainage_area=by_area,by_distance_from_fixed_ground=by_distance,
        window_cells=[hh,ww],generated_windows=len(gen),generated_plain_windows=generated,earth_windows=earth,earth_range=earth_range,
        constructor_called=False,heights_written=False,earth_arrays_written=False,scientific_acceptance=False,production_adoption=False),indent=2,allow_nan=False)+'\n',encoding='utf-8')
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
