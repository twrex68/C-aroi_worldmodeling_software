"""nf15 district variants on the fixture (author D-21: "the initial plates were closer, the current plate
isnt bad as a variation but still misses cordoba"). Consuming step: README shortest path step 1.

Question: can the constructor reach the Cordoba example when it is given Cordoba's own measured numbers
as targets, in place of the bank-wide fixture targets? Each variant in OPTIONS.json for this job names
its targets, its raise limit as a multiple of its relief target (D-9: twice) and its constructor
settings. Registered ranges, controls, lower limit and the referee are unchanged. Four seeds each.
Reported against one named Earth example by the same plain routine as calibrate.py. Fixture only.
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
    from PIL import Image,ImageDraw
    import l3_plains_stage_v147 as producer
    from world_model import network_first as nf,reference_use
    from world_model.tests.test_witness_construction import raw_oracle
    from world_model.district_descriptors_v5 import generated_metric_summary
    from world_model.district_carver import assess_generated_morphology
    cell=50.;KEYS=('slope_p50_deg','slope_p90_deg','relief_1km_median_m','height_above_floor_p50_m','height_above_floor_p95_m','valley_floor_share','distance_to_valley_floor_p90_m')
    def above_floor(z):
        k=int(round(3000./cell));floor=ndimage.gaussian_filter(ndimage.minimum_filter(z,size=k,mode='nearest'),k/2.,mode='nearest');return z-np.minimum(floor,z)
    def numbers(z):
        gy,gx=np.gradient(z,cell,cell);slope=np.degrees(np.arctan(np.hypot(gy,gx)));k=int(round(1000./cell))
        relief=(ndimage.maximum_filter(z,size=k)-ndimage.minimum_filter(z,size=k))[k:-k:k//2,k:-k:k//2];r=above_floor(z);low=r<2.
        away=ndimage.distance_transform_edt(~low)*cell
        return dict(slope_p50_deg=float(np.median(slope)),slope_p90_deg=float(np.quantile(slope,.9)),relief_1km_median_m=float(np.median(relief)),
            height_above_floor_p50_m=float(np.median(r)),height_above_floor_p95_m=float(np.quantile(r,.95)),valley_floor_share=float(low.mean()),
            distance_to_valley_floor_p90_m=float(np.quantile(away[~low],.9)))
    def step_numbers(z,fixed,distance,gradient):
        out={}
        for axis in (0,1):
            a,b=(slice(1,None),slice(None,-1)) if axis==0 else ((slice(None),slice(1,None)),(slice(None),slice(None,-1)))
            ok=~fixed[a]&~fixed[b];d=np.abs(z[a]-z[b]);allowed=np.maximum(gradient[a],gradient[b])*cell;i=np.unravel_index(int(np.argmax(np.where(ok,d,0))),d.shape)
            out[str(axis)]=dict(p999_m=float(np.quantile(d[ok],.999)),max_m=float(d[i]),max_control_distance_m=float(distance[a][i]),max_over_allowed=float((d/allowed)[ok].max()),
                over_allowed_share=float((d[ok]>allowed[ok]*1.001+1e-3).mean()),over_5m_share=float((d[ok]>5.).mean()))
        return out
    def panel(z,top):
        r=above_floor(z);dy,dx=np.gradient(r*4.,cell,cell);slope=np.pi/2-np.arctan(np.hypot(dx,dy));aspect=np.arctan2(dy,-dx);az,alt=np.radians(315.),np.radians(45.)
        shade=np.clip(np.sin(alt)*np.sin(slope)+np.cos(alt)*np.cos(slope)*np.cos(az-np.pi/2-aspect),0,1)
        v=np.clip(r/top,0,1)[...,None];lo,mid,hi=np.array([70,120,80.]),np.array([215,200,140.]),np.array([150,95,60.])
        tint=np.where(v<.5,lo+(mid-lo)*(v/.5),mid+(hi-mid)*((v-.5)/.5));return (tint*(.35+.65*shade[...,None])).astype(np.uint8)
    S=E/'bf14/baseline_r1/out';cfg=read(S/'CONFIG.json');assert sha(S/'INPUTS.npz')==cfg['inputs_sha256']
    with np.load(S/'INPUTS.npz',allow_pickle=False) as f:base,authored,context,ports=(f[k] for k in ('height_m','authored_fixed','context_fixed','outlets'))
    fixed=authored|context;t0=cfg['targets'];c=cfg['construction'];frame=cfg['frame'];R=float(c['max_initial_adjustment_m'])
    _,geometry=producer.district_latlon_geometry(frame,base.shape);distance=producer.district_control_distance(authored,context,frame);mask=distance>=cfg['taper_m']
    lower_limit=R+min(.55*t0['relief_1km_mw_m'],c['max_cut_m']);tp=producer.smoothstep(np.clip(distance/cfg['taper_m'],0,1));h,w=base.shape[0]-42,base.shape[1]-42
    options=read(D/'OPTIONS.json')[a.out.parent.name];top=float(options.get('tint_top_m',60.))
    bank=read(E/'LP_R04_20261025/dqi12/measure_r1/out/DESCRIPTORS.json');earth={};pictures=[]
    for name in options['earth_panels']:
        source=bank['sources'][name];fr=source['frames'][0]['frame'];hp,mp=a.root/fr['source']['path'],a.root/fr['mask']['path'];assert sha(hp)==fr['source']['sha256'] and sha(mp)==fr['mask']['sha256']
        with np.load(hp,allow_pickle=False) as f:z=f[fr['height_key']]
        with np.load(mp,allow_pickle=False) as f:eligible=f[fr['mask_key']].astype(bool)
        means,masks,_=reference_use._comparison_support(z,eligible,float(abs(fr['transform'][0])),source['consumer_contract'],target_spacing_m=50);full=masks['landscape_context']
        ii=np.pad(np.cumsum(np.cumsum(full,0),1),((1,0),(1,0)));count=ii[h:,w:]-ii[:-h,w:]-ii[h:,:-w]+ii[:-h,:-w];r0,c0=np.unravel_index(int(np.argmax(count)),count.shape)
        crop=means[r0:r0+h,c0:c0+w].copy();ok=full[r0:r0+h,c0:c0+w]
        if not ok.all():
            _,(iy,ix)=ndimage.distance_transform_edt(~ok,return_indices=True);crop=crop[iy,ix]
        earth[name]=dict(numbers(crop),eligible_share=float(count[r0,c0]/(h*w)),raw_source_patch_exported=False);pictures.append(('Earth: '+name.replace('_',' '),crop,ok))
    aim=earth[options['aim']];results={};show=[]
    for variant in options['variants']:
        t=dict(t0,**variant.get('targets',{}));relief=float(t['relief_1km_mw_m']);limit=float(variant.get('raise_over_relief',2.))*relief
        extra=dict(variant.get('construct',{}));settings=dict(design_relief_m=extra.pop('design_over_relief_target',1.)*relief);settings.update(extra);rows={}
        for seed in range(cfg['seed'],cfg['seed']+4):
            noise,_=producer.district_metric_noise(frame,seed,t['structure_hurst'])
            try:
                z,stages,rep=nf.construct(base,authored,context,ports,geometry,noise,distance,targets=t,max_raise_m=limit,max_lower_m=lower_limit,taper_m=cfg['taper_m'],**settings)
            except ValueError as failure:
                rows[str(seed)]=dict(constructed=False,refusal=str(failure));continue
            m=generated_metric_summary(z,mask,frame);g=assess_generated_morphology(m['metrics'],cfg['ranges'],complete_support=m['complete_contributor_support']);dz=z.astype(float)-base
            plain=numbers(z.astype(float)[21:-21,21:-21])
            gates=dict(fixed_exact=bool(np.array_equal(z[fixed],base[fixed])),drains=raw_oracle(z,ports)==base.size,within_raise_limit=bool(np.all(dz<=limit*tp+1e-9)),
                within_lower_limit=bool(np.all(dz>=-lower_limit*tp-1e-9)),morphology=bool(g['passed']))
            rows[str(seed)]=dict(constructed=True,gates=gates,all_gates_pass=all(gates.values()),referee={k:v for k,v in m['metrics'].items() if not isinstance(v,dict)},
                failed_ranges=[k for k,v in g['comparisons'].items() if not v['inside']],plain=plain,ratio_to_aim={k:plain[k]/aim[k] for k in KEYS},
                mean_above_base_m=float(dz[mask].mean()),largest_step_m=max(float(np.abs(np.diff(z.astype(float),axis=0))[~fixed[1:]&~fixed[:-1]].max()),float(np.abs(np.diff(z.astype(float),axis=1))[~fixed[:,1:]&~fixed[:,:-1]].max())),ramped_share=rep.get('ramped_cells',0)/base.size,steps=step_numbers(z.astype(float),fixed,distance,float(np.tan(np.radians(t['slope_p50_deg'])))*np.exp(rep['hillslope_log_sigma']*noise)),channel_cells=rep['channel_cells'],capped_share=rep['capped_share_of_grown'],rolled_share=rep['rolled_cells']/rep['hillslope_cells'])
            if seed==cfg['seed']:show.append((variant['label'],z.astype(float)[21:-21,21:-21],np.ones((h,w),bool)))
        built=[v for v in rows.values() if v['constructed']]
        results[variant['label']]=dict(targets=t,raise_limit_m=limit,settings=settings,seeds=rows,seeds_all_gates=sum(v['all_gates_pass'] for v in built),
            plain_range={k:[min(v['plain'][k] for v in built),max(v['plain'][k] for v in built)] for k in KEYS} if built else None)
    show+=pictures;pad=12;head=44;sheet=Image.new('RGB',(len(show)*w+(len(show)+1)*pad,h+head+104),(250,250,246));draw=ImageDraw.Draw(sheet)
    for i,(label,zz,ok) in enumerate(show):
        picture=panel(zz,top);picture[~ok]=(150,150,150);x0=pad+i*(w+pad);sheet.paste(Image.fromarray(picture),(x0,head));draw.text((x0,8),label,fill=(20,20,20))
        n=numbers(zz);draw.text((x0,24),'relief %.0f m, top %.0f m, slope %.1f/%.1f, dist p90 %.1f km'%(n['relief_1km_median_m'],n['height_above_floor_p95_m'],n['slope_p50_deg'],n['slope_p90_deg'],n['distance_to_valley_floor_p90_m']/1000.),fill=(60,60,60))
    bar=int(round(5000./cell));yb=head+h+18;draw.line((pad,yb,pad+bar,yb),fill=(0,0,0),width=3)
    for i,text in enumerate(('5 km. All panels: 50 m cells, same size, same tint and shading.','Tint: height above a smooth valley-floor surface, 0 (green) to %.0f m (brown). Shading 4x. Grey: held source cells.'%top,
        'Caption numbers: median 1 km relief, height above valley floors (95th percentile), slope median/90th percentile, distance to a valley floor (90th percentile).',
        'Generated panels: fixture seed 20261112, collar removed. Plain like-for-like numbers, not the project referee.','Diagnostic, not a review layout.')):
        draw.text((pad+(bar+16 if i==0 else 0),yb-6 if i==0 else yb+2+13*i),text,fill=(20,20,20))
    sheet.save(a.out/'PLATE.png')
    (a.out/'REPORT.json').write_text(json.dumps(dict(passed=True,earth=earth,aim=options['aim'],results=results,referee_ranges=cfg['ranges'],lower_limit_m=lower_limit,earth_arrays_written=False,
        options=options,module_sha256=sha(a.root/'ChatGPT/world_model/network_first.py'),decision='Author 2026-11-15 D-21.',production_adoption=False,scientific_acceptance=False,real_terrain_attempt=False),indent=2,allow_nan=False)+'\n',encoding='utf-8')
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
