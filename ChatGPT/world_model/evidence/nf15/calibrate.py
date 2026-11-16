"""nf15 shape calibration (author D-18, "Yes, recalibrate"). Consuming step: README shortest path step 1
(the fixture must show whole-feature organization, not only scalars) before step 3.

Defect: probe_r21 showed generated plains are mostly valley with narrow ridges; real plains are mostly
upland with narrow valleys. Hypothesis: the cause is channel_relief_share, a declared heuristic never
examined. At 0.25 every channel sits near the coarse surface and every hillslope climbs the whole
budget, so small valleys are as deep as large ones. Real valleys deepen with size: headwater channels
climb most of the relief and hillslopes beside them are short.
One lever, three values, all reported: 0.25 (current), 0.5, 0.75. Nothing else changes.
Measured targets, from every qualified plains example with a usable window, by one plain routine on
both sides: share of ground at valley-floor level, median height above valley floors, distance to a
valley floor at the 90th percentile. Pass: a share value whose three numbers fall inside the Earth
ranges on all four seeds AND which keeps every existing gate and all four referee ranges, AND whose
plate reads like the Earth panels. The plain numbers are comparators, not new registered gates.
"""
import argparse,hashlib,json,sys,time,traceback
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir();D=Path(__file__).resolve().parent;E=D.parent
sys.path.insert(0,str(E/'bf14'))
read=lambda q:json.loads(q.read_text(encoding='utf-8-sig'));sha=lambda q:hashlib.sha256(q.read_bytes()).hexdigest()
try:
    import numpy as np
    from scipy import ndimage
    from PIL import Image,ImageDraw
    import l3_plains_stage_v147 as producer
    from world_model import network_first as nf,reference_use
    from world_model.tests.test_witness_construction import raw_oracle
    from world_model.district_descriptors_v5 import generated_metric_summary
    from world_model.district_carver import assess_generated_morphology
    cell=50.;KEYS=('valley_floor_share','height_above_floor_p50_m','distance_to_valley_floor_p90_m')
    def above_floor(z):
        k=int(round(3000./cell));floor=ndimage.gaussian_filter(ndimage.minimum_filter(z,size=k,mode='nearest'),k/2.,mode='nearest');return z-np.minimum(floor,z)
    def numbers(z):
        gy,gx=np.gradient(z,cell,cell);slope=np.degrees(np.arctan(np.hypot(gy,gx)));k=int(round(1000./cell))
        relief=(ndimage.maximum_filter(z,size=k)-ndimage.minimum_filter(z,size=k))[k:-k:k//2,k:-k:k//2];r=above_floor(z);low=r<2.
        away=ndimage.distance_transform_edt(~low)*cell
        return dict(slope_p50_deg=float(np.median(slope)),slope_p90_deg=float(np.quantile(slope,.9)),relief_1km_median_m=float(np.median(relief)),
            height_above_floor_p50_m=float(np.median(r)),height_above_floor_p95_m=float(np.quantile(r,.95)),valley_floor_share=float(low.mean()),
            distance_to_valley_floor_p90_m=float(np.quantile(away[~low],.9)))
    def panel(z):
        r=above_floor(z);dy,dx=np.gradient(r*4.,cell,cell);slope=np.pi/2-np.arctan(np.hypot(dx,dy));aspect=np.arctan2(dy,-dx);az,alt=np.radians(315.),np.radians(45.)
        shade=np.clip(np.sin(alt)*np.sin(slope)+np.cos(alt)*np.cos(slope)*np.cos(az-np.pi/2-aspect),0,1)
        v=np.clip(r/60.,0,1)[...,None];lo,mid,hi=np.array([70,120,80.]),np.array([215,200,140.]),np.array([150,95,60.])
        tint=np.where(v<.5,lo+(mid-lo)*(v/.5),mid+(hi-mid)*((v-.5)/.5));return (tint*(.35+.65*shade[...,None])).astype(np.uint8)
    def load(q):
        with np.load(q,allow_pickle=False) as f:return {k:f[k] for k in f.files}
    S=E/'bf14/baseline_r1/out';cfg=read(S/'CONFIG.json');assert sha(S/'INPUTS.npz')==cfg['inputs_sha256']
    inp=load(S/'INPUTS.npz');base,authored,context,ports=(inp[k] for k in ('height_m','authored_fixed','context_fixed','outlets'));fixed=authored|context
    t=cfg['targets'];c=cfg['construction'];frame=cfg['frame'];R=float(c['max_initial_adjustment_m']);design=float(t['relief_1km_mw_m']);limit=2*R
    _,geometry=producer.district_latlon_geometry(frame,base.shape)
    distance=producer.district_control_distance(authored,context,frame);mask=distance>=cfg['taper_m']
    lower_limit=R+min(.55*t['relief_1km_mw_m'],c['max_cut_m']);tp=producer.smoothstep(np.clip(distance/cfg['taper_m'],0,1))
    h,w=base.shape[0]-42,base.shape[1]-42
    # Earth side: every qualified plains example with a usable window.
    bank=read(E/'LP_R04_20261025/dqi12/measure_r1/out/DESCRIPTORS.json');earth={};pictures=[]
    for name,source in bank['sources'].items():
        try:
            fr=source['frames'][0]['frame'];hp,mp=a.root/fr['source']['path'],a.root/fr['mask']['path'];assert sha(hp)==fr['source']['sha256'] and sha(mp)==fr['mask']['sha256']
            with np.load(hp,allow_pickle=False) as f:z=f[fr['height_key']]
            with np.load(mp,allow_pickle=False) as f:eligible=f[fr['mask_key']].astype(bool)
            means,masks,_=reference_use._comparison_support(z,eligible,float(abs(fr['transform'][0])),source['consumer_contract'],target_spacing_m=50)
            full=masks['landscape_context']
            if full.shape[0]<h or full.shape[1]<w:earth[name]=dict(used=False,reason='frame smaller than the window');continue
            ii=np.pad(np.cumsum(np.cumsum(full,0),1),((1,0),(1,0)));count=ii[h:,w:]-ii[:-h,w:]-ii[h:,:-w]+ii[:-h,:-w]
            r0,c0=np.unravel_index(int(np.argmax(count)),count.shape);share=float(count[r0,c0]/(h*w))
            if share<.95:earth[name]=dict(used=False,reason='no window with 95 percent eligible support',best_eligible_share=share);continue
            crop=means[r0:r0+h,c0:c0+w].copy();ok=full[r0:r0+h,c0:c0+w]
            if not ok.all():
                _,(iy,ix)=ndimage.distance_transform_edt(~ok,return_indices=True);crop=crop[iy,ix]
            earth[name]=dict(numbers(crop),used=True,eligible_share=share,continent=source['continent'],raw_source_patch_exported=False)
            pictures.append((name,crop,ok))
        except Exception as error:
            earth[name]=dict(used=False,reason='%s: %s'%(type(error).__name__,error))
    used=[v for v in earth.values() if v.get('used')];assert len(used)>=3,'Too few usable Earth windows'
    ranges={k:[min(v[k] for v in used),max(v[k] for v in used)] for k in KEYS+('slope_p50_deg','slope_p90_deg','relief_1km_median_m','height_above_floor_p95_m')}
    # Generated side: one lever.
    # Job options (OPTIONS.json): the channel profile and the share values for this run. probe_r22 ran scaled at .25, .5, .75.
    options=read(D/'OPTIONS.json').get(a.out.parent.name,{});profile=options.get('channel_profile','scaled')
    shares=tuple(options.get('shares',(.25,.5,.75)));seeds=range(cfg['seed'],cfg['seed']+4);results={};keep={}
    for seed in seeds:
        noise,_=producer.district_metric_noise(frame,seed,t['structure_hurst'])
        for share in shares:
            name='seed_%d_share_%03d'%(seed,round(100*share))
            try:
                settings=dict(design_relief_m=design,channel_relief_share=share,channel_profile=profile);extra=dict(options.get('construct',{}))
                if 'design_over_relief_target' in extra:settings['design_relief_m']=extra.pop('design_over_relief_target')*design     # top height over 1 km relief, measured on the examples
                settings.update(extra)
                z,stages,rep=nf.construct(base,authored,context,ports,geometry,noise,distance,targets=t,max_raise_m=limit,max_lower_m=lower_limit,taper_m=cfg['taper_m'],**settings)
            except ValueError as failure:
                results[name]=dict(constructed=False,refusal=str(failure));continue
            m=generated_metric_summary(z,mask,frame);g=assess_generated_morphology(m['metrics'],cfg['ranges'],complete_support=m['complete_contributor_support']);dz=z.astype(float)-base
            plain=numbers(z.astype(float)[21:-21,21:-21]);inside={k:bool(ranges[k][0]<=plain[k]<=ranges[k][1]) for k in KEYS}
            gates=dict(fixed_exact=bool(np.array_equal(z[fixed],base[fixed])),drains=raw_oracle(z,ports)==base.size,within_raise_limit=bool(np.all(dz<=limit*tp+1e-9)),
                within_lower_limit=bool(np.all(dz>=-lower_limit*tp-1e-9)),morphology=bool(g['passed']))
            results[name]=dict(constructed=True,seed=seed,channel_relief_share=share,channel_profile=profile,gates=gates,all_gates_pass=all(gates.values()),
                referee={k:v for k,v in m['metrics'].items() if not isinstance(v,dict)},failed_ranges=[k for k,v in g['comparisons'].items() if not v['inside']],
                plain=plain,inside_earth_range=inside,all_three_inside=all(inside.values()),mean_above_base_m=float(dz[mask].mean()),
                channel_cells=rep['channel_cells'],channel_threshold_m2=rep['channel_threshold_m2'],channel_scale=rep['channel_scale'],rolled_share=rep['rolled_cells']/rep['hillslope_cells'],
                capped_share=rep['capped_share_of_grown'],channel_distance_at_quantile_m=rep['channel_distance_at_quantile_m'])
            if seed==cfg['seed']:keep[share]=z.astype(float)[21:-21,21:-21]
    summary={('%.2f'%s):dict(seeds_constructed=sum(results['seed_%d_share_%03d'%(d,round(100*s))]['constructed'] for d in seeds),
        seeds_all_gates=sum(results['seed_%d_share_%03d'%(d,round(100*s))].get('all_gates_pass',False) for d in seeds),
        seeds_all_three_inside=sum(results['seed_%d_share_%03d'%(d,round(100*s))].get('all_three_inside',False) for d in seeds)) for s in shares}
    # One plate: three generated panels, then Earth panels, identical treatment.
    show=[(options.get('label','Generated, %s, share %.2f'%(profile,s)),keep[s],np.ones((h,w),bool)) for s in shares if s in keep]+[('Earth: '+n.replace('_',' '),zz,ok) for n,zz,ok in pictures[:4]]
    pad=12;top=44;sheet=Image.new('RGB',(len(show)*w+(len(show)+1)*pad,h+top+104),(250,250,246));draw=ImageDraw.Draw(sheet)
    for i,(label,zz,ok) in enumerate(show):
        picture=panel(zz);picture[~ok]=(150,150,150);x0=pad+i*(w+pad);sheet.paste(Image.fromarray(picture),(x0,top));draw.text((x0,8),label,fill=(20,20,20))
        n=numbers(zz);draw.text((x0,24),'floor %.0f%%, median %.0f m, dist p90 %.1f km'%(100*n['valley_floor_share'],n['height_above_floor_p50_m'],n['distance_to_valley_floor_p90_m']/1000.),fill=(60,60,60))
    bar=int(round(5000./cell));yb=top+h+18;draw.line((pad,yb,pad+bar,yb),fill=(0,0,0),width=3)
    for i,text in enumerate(('5 km. All panels: 50 m cells, same size, same tint and shading.','Tint: height above a smooth valley-floor surface, 0 (green) to 60 m (brown). Shading 4x. Grey: held source cells.',
        'Caption numbers: share of ground at valley-floor level, median height above valley floors, distance to a valley floor (90th percentile).',
        'Generated panel(s): fixture seed 20261112, collar removed. Plain like-for-like numbers, not the project referee.','Diagnostic, not a review layout.')):
        draw.text((pad+(bar+16 if i==0 else 0),yb-6 if i==0 else yb+2+13*i),text,fill=(20,20,20))
    sheet.save(a.out/'PLATE.png')
    (a.out/'REPORT.json').write_text(json.dumps(dict(passed=True,earth=earth,earth_examples_used=len(used),earth_ranges=ranges,summary=summary,results=results,
        referee_ranges=cfg['ranges'],raise_limit_m=limit,design_relief_m=design,earth_arrays_written=False,options=options,module_sha256=sha(a.root/'ChatGPT/world_model/network_first.py'),
        decision='Author 2026-11-15 D-18: "Yes, recalibrate".',production_adoption=False,scientific_acceptance=False,real_terrain_attempt=False),indent=2,allow_nan=False)+'\n',encoding='utf-8')
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
