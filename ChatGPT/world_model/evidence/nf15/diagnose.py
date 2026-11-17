"""nf15 shape diagnosis (author D-19: "not close enough, diagnose and repair").

Question: where does the generated ground lose upland height against real plains? One routine on both
sides, per surface:
  - height above the valley-floor surface against distance from valley-floor ground (median per band);
  - slope against that same distance (median per band);
  - the share of ground in each distance band;
  - median height over the 95th percentile height (how much of the ground is near the top).
Earth side: the five qualified plains examples with a usable window, relative-comparison use, nothing
written but numbers. Generated side: the fixture, seed 20261112, in the form given by OPTIONS.json for
this job (default: scaled 0.25 and saturating 0.5 as in probe_r22 and probe_r23).
Pass for a diagnosis: the bands show which part of the generated profile departs from the real one.
"""
import argparse,hashlib,json,sys,traceback
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir();D=Path(__file__).resolve().parent;E=D.parent
sys.path.insert(0,str(E/'bf14'))
read=lambda q:json.loads(q.read_text(encoding='utf-8-sig'));sha=lambda q:hashlib.sha256(q.read_bytes()).hexdigest()
try:
    import numpy as np
    from scipy import ndimage
    import l3_plains_stage_v147 as producer
    from world_model import network_first as nf,reference_use
    cell=50.;EDGES=(0,100,250,500,1000,2000,4000,1e9);LABELS=('0-100','100-250','250-500','500-1000','1000-2000','2000-4000','4000+')
    def above_floor(z):
        k=int(round(3000./cell));floor=ndimage.gaussian_filter(ndimage.minimum_filter(z,size=k,mode='nearest'),k/2.,mode='nearest');return z-np.minimum(floor,z)
    def profile(z):
        r=above_floor(z);low=r<2.;away=ndimage.distance_transform_edt(~low)*cell;gy,gx=np.gradient(z,cell,cell);slope=np.degrees(np.arctan(np.hypot(gy,gx)))
        top=float(np.quantile(r,.95));bands={}
        for lo,hi,label in zip(EDGES[:-1],EDGES[1:],LABELS):
            m=(away>lo)&(away<=hi)&~low
            bands[label]=dict(share=float(m.mean()),height_m=float(np.median(r[m])) if m.any() else None,height_over_top=float(np.median(r[m])/top) if m.any() else None,
                slope_deg=float(np.median(slope[m])) if m.any() else None)
        return dict(top_p95_m=top,median_over_top=float(np.median(r)/top),valley_floor_share=float(low.mean()),valley_floor_slope_deg=float(np.median(slope[low])) if low.any() else None,
            slope_p50_deg=float(np.median(slope)),bands=bands)
    def load(q):
        with np.load(q,allow_pickle=False) as f:return {k:f[k] for k in f.files}
    S=E/'bf14/baseline_r1/out';cfg=read(S/'CONFIG.json');inp=load(S/'INPUTS.npz')
    base,authored,context,ports=(inp[k] for k in ('height_m','authored_fixed','context_fixed','outlets'))
    t=cfg['targets'];c=cfg['construction'];frame=cfg['frame'];R=float(c['max_initial_adjustment_m']);design=float(t['relief_1km_mw_m'])
    _,geometry=producer.district_latlon_geometry(frame,base.shape);distance=producer.district_control_distance(authored,context,frame)
    lower_limit=R+min(.55*t['relief_1km_mw_m'],c['max_cut_m']);noise,_=producer.district_metric_noise(frame,cfg['seed'],t['structure_hurst'])
    h,w=base.shape[0]-42,base.shape[1]-42;out=dict(earth={},generated={})
    bank=read(E/'LP_R04_20261025/dqi12/measure_r1/out/DESCRIPTORS.json')
    for name,source in bank['sources'].items():
        fr=source['frames'][0]['frame'];hp,mp=a.root/fr['source']['path'],a.root/fr['mask']['path'];assert sha(hp)==fr['source']['sha256'] and sha(mp)==fr['mask']['sha256']
        with np.load(hp,allow_pickle=False) as f:z=f[fr['height_key']]
        with np.load(mp,allow_pickle=False) as f:eligible=f[fr['mask_key']].astype(bool)
        means,masks,_=reference_use._comparison_support(z,eligible,float(abs(fr['transform'][0])),source['consumer_contract'],target_spacing_m=50);full=masks['landscape_context']
        if full.shape[0]<h or full.shape[1]<w:continue
        ii=np.pad(np.cumsum(np.cumsum(full,0),1),((1,0),(1,0)));count=ii[h:,w:]-ii[:-h,w:]-ii[h:,:-w]+ii[:-h,:-w];r0,c0=np.unravel_index(int(np.argmax(count)),count.shape)
        if count[r0,c0]/(h*w)<.95:continue
        crop=means[r0:r0+h,c0:c0+w].copy();ok=full[r0:r0+h,c0:c0+w]
        if not ok.all():
            _,(iy,ix)=ndimage.distance_transform_edt(~ok,return_indices=True);crop=crop[iy,ix]
        out['earth'][name]=profile(crop)
    options=read(D/'OPTIONS.json').get(a.out.parent.name,{})
    forms=options.get('forms',{'scaled_025':dict(channel_relief_share=.25),'saturating_050':dict(channel_relief_share=.5,channel_profile='saturating')})
    for label,extra in forms.items():
        settings=dict(design_relief_m=design);extra=dict(extra)
        if 'design_over_relief_target' in extra:settings['design_relief_m']=extra.pop('design_over_relief_target')*design
        settings.update(extra)
        z,stages,rep=nf.construct(base,authored,context,ports,geometry,noise,distance,targets=t,max_raise_m=2*R,max_lower_m=lower_limit,taper_m=cfg['taper_m'],**settings)
        inner=z.astype(float)[21:-21,21:-21];row=profile(inner);ch=stages['channel'];hill=stages['hillslope_cells']
        rise=stages['channel_rise_m'].astype(float);own=(z.astype(float)-stages['root_level_m'].astype(float))
        row['constructor']=dict(options=extra,channel_ceiling_m=rep['channel_rise_max_m'],channel_rise_on_channels_p50_p90_m=[float(np.quantile(rise[ch],x)) for x in (.5,.9)],
            total_rise_all_cells_p50_p90_m=[float(np.quantile(own[hill|ch],x)) for x in (.5,.9)],hillslope_part_p50_p90_m=[float(np.quantile((own-0)[hill]-0,x)) for x in (.5,.9)],
            hillslope_travel_p50_p90_m=[float(np.quantile(stages['hillslope_travel_m'][hill],x)) for x in (.5,.9)],hillslope_budget_m=rep['hillslope_budget_m'],rollover_knee_m=rep['rollover_knee_m'],
            channel_cells=rep['channel_cells'],hillslope_cells=rep['hillslope_cells'],rolled_share=rep['rolled_cells']/rep['hillslope_cells'])
        out['generated'][label]=row
    (a.out/'REPORT.json').write_text(json.dumps(dict(passed=True,band_edges_m=list(EDGES[:-1]),**out,earth_arrays_written=False,decision='Author 2026-11-15 D-19.'),indent=2)+'\n',encoding='utf-8')
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
