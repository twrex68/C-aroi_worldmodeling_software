"""nf15 raise-room test (author D-8, "River level holds"): upward-only form, original controls exact,
raise limit at 1, 1.25, 1.5 and 2 times the relief target, layout held to the relief target.

Frozen bf14 fixture, four seeds, all sixteen cases reported; no factor is selected here. Factor 1 uses
the default constructor and must equal probe_r5. The other factors pass design_relief_m = relief target,
so channel layout is the same and only the room above changes.
REUSE CHECK: same inputs, noise, referee, ranges and measured area as probe.py and transfer.py.
"""
import argparse,hashlib,json,sys,time,traceback
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir();D=Path(__file__).resolve().parent;E=D.parent
sys.path.insert(0,str(E/'bf14'))
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
save=lambda p,v:p.write_text(json.dumps(v,indent=2,allow_nan=False)+'\n',encoding='utf-8')
try:
    import numpy as np
    from PIL import Image,ImageDraw
    import l3_plains_stage_v147 as producer
    from world_model import network_first as nf
    from world_model.tests.test_witness_construction import raw_oracle
    from world_model.district_descriptors_v5 import generated_metric_summary
    from world_model.district_carver import assess_generated_morphology
    from diagnostics import route_stats
    def load(p):
        with np.load(p,allow_pickle=False) as f:return {k:f[k] for k in f.files}
    S=E/'bf14/baseline_r1/out';cfg=read(S/'CONFIG.json');assert sha(S/'INPUTS.npz')==cfg['inputs_sha256']
    inp=load(S/'INPUTS.npz');base,authored,context,ports=(inp[k] for k in ('height_m','authored_fixed','context_fixed','outlets'));fixed=authored|context
    t=cfg['targets'];c=cfg['construction'];frame=cfg['frame'];R=float(c['max_initial_adjustment_m']);design=float(t['relief_1km_mw_m'])
    _,geometry=producer.district_latlon_geometry(frame,base.shape)
    distance=producer.district_control_distance(authored,context,frame);mask=distance>=cfg['taper_m']
    lower_limit=R+min(.55*t['relief_1km_mw_m'],c['max_cut_m']);tp=producer.smoothstep(np.clip(distance/cfg['taper_m'],0,1))
    def morph(field):
        m=generated_metric_summary(np.asarray(field,np.float32),mask,frame)
        g=assess_generated_morphology(m['metrics'],cfg['ranges'],complete_support=m['complete_contributor_support'])
        return dict(metrics={k:v for k,v in m['metrics'].items() if not isinstance(v,dict)},passed=g['passed'],failed=[k for k,v in g['comparisons'].items() if not v['inside']])
    factors=(1.,1.25,1.5,2.);seed0=cfg['seed'];seeds=(seed0,seed0+1,seed0+2,seed0+3);results={};heights={};reference=load(D/'probe_r5/out/HEIGHTS.npz')
    for seed in seeds:
        noise,_=producer.district_metric_noise(frame,seed,t['structure_hurst'])
        for factor in factors:
            limit=factor*R;extra={} if factor==1. else dict(design_relief_m=design);start=time.perf_counter()
            z,stages,report=nf.construct(base,authored,context,ports,geometry,noise,distance,targets=t,max_raise_m=limit,max_lower_m=lower_limit,taper_m=cfg['taper_m'],**extra)
            seconds=time.perf_counter()-start;name='seed_%d_room_%03d'%(seed,round(100*factor));heights[name]=z;m=morph(z);routes,_=route_stats(z,ports,mask,geometry);dz=z.astype(float)-base
            gates=dict(fixed_exact=bool(np.array_equal(z[fixed],base[fixed])),drains=raw_oracle(z,ports)==base.size,within_raise_limit=bool(np.all(dz<=limit*tp+1e-9)),
                within_lower_limit=bool(np.all(dz>=-lower_limit*tp-1e-9)),   # channels grade to their root, so they may sit a few cm under the sloping coarse plane (probe_r12)
                morphology=m['passed'])
            if factor==1.:gates['equals_probe_r5']=bool(np.array_equal(z,reference['seed_%d_identity'%seed]))
            results[name]=dict(seed=seed,room_factor=factor,raise_limit_m=limit,design_relief_m=extra.get('design_relief_m'),gates=gates,all_gates_pass=all(gates.values()),metrics=m['metrics'],failed_ranges=m['failed'],
                margins={k:[m['metrics'][k]-cfg['ranges'][k][0],cfg['ranges'][k][1]-m['metrics'][k]] for k in cfg['ranges']},
                height_minus_coarse=dict(mean_measured_m=float(dz[mask].mean()),median_measured_m=float(np.median(dz[mask])),p95_measured_m=float(np.quantile(dz[mask],.95)),maximum_m=float(dz.max()),minimum_m=float(dz.min())),
                rolled_share=report['rolled_cells']/report['hillslope_cells'],capped_share=report['capped_share_of_grown'],channel_threshold_m2=report['channel_threshold_m2'],channel_cells=report['channel_cells'],
                channel_distance_at_quantile_m=report['channel_distance_at_quantile_m'],trunks=report['trunks'],run_length_m=routes['run_length_m'],seconds=seconds)
    np.savez_compressed(a.out/'HEIGHTS.npz',**heights)
    gy=float(np.mean(geometry['gyy']))*1000.;gx=float(np.mean(geometry['gxx']))*1000.;top_m=2*R
    def panel(z):
        zz=z.astype(float);dy,dx=np.gradient(zz*4.,gy,gx)
        slope=np.pi/2-np.arctan(np.hypot(dx,dy));aspect=np.arctan2(dy,-dx);az,alt=np.radians(315.),np.radians(45.)
        shade=np.clip(np.sin(alt)*np.sin(slope)+np.cos(alt)*np.cos(slope)*np.cos(az-np.pi/2-aspect),0,1)
        v=np.clip((zz-base)/top_m,0,1)[...,None]
        lo,mid,hi=np.array([70,120,80.]),np.array([215,200,140.]),np.array([150,95,60.])
        tint=np.where(v<.5,lo+(mid-lo)*(v/.5),mid+(hi-mid)*((v-.5)/.5))
        return (tint*(.35+.65*shade[...,None])).astype(np.uint8)
    hh,ww=base.shape;pad=12;top=44;sheet=Image.new('RGB',(len(seeds)*ww+(len(seeds)+1)*pad,len(factors)*(hh+top)+56),(250,250,246));draw=ImageDraw.Draw(sheet)
    for r,factor in enumerate(factors):
        for i,seed in enumerate(seeds):
            v=results['seed_%d_room_%03d'%(seed,round(100*factor))];x0=pad+i*(ww+pad);y0=r*(hh+top);ok=v['gates']['morphology']
            sheet.paste(Image.fromarray(panel(heights['seed_%d_room_%03d'%(seed,round(100*factor))])),(x0,y0+top))
            draw.text((x0,y0+8),'seed %d, raise limit %.1f m (x%.2f)%s'%(seed,v['raise_limit_m'],factor,'' if ok else '  FAILS '+', '.join(v['failed_ranges'])),fill=(20,20,20) if ok else (170,30,30))
            k=v['metrics'];draw.text((x0,y0+24),'slope p50 %.2f, p90 %.2f, relief %.1f m, Hurst %.2f, mean +%.1f m'%(k['slope_p50_deg'],k['slope_p90_deg'],k['relief_1km_mw_m'],k['structure_hurst'],v['height_minus_coarse']['mean_measured_m']),fill=(60,60,60))
    bar=int(round(5000./gx));yb=len(factors)*(hh+top)+18;draw.line((pad,yb,pad+bar,yb),fill=(0,0,0),width=3)
    draw.text((pad,yb+6),'5 km. North up. Frozen analytical fixture, about 49 m cells, original collar and anchor exact. Tint: 0 to 60 m above the coarse height, one scale for all panels. Shading 4x. Diagnostic, not a review layout.',fill=(20,20,20))
    sheet.save(a.out/'PLATE.png')
    save(a.out/'REPORT.json',dict(passed=True,cases=len(results),cases_passing_all_gates=sum(r['all_gates_pass'] for r in results.values()),
        morphology_passing_by_factor={'%.2f'%f:sum(r['gates']['morphology'] for r in results.values() if r['room_factor']==f) for f in factors},
        relief_target_m=design,registered_raise_limit_m=R,results=results,ranges=cfg['ranges'],targets=t,construction=c,
        module_sha256=sha(a.root/'ChatGPT/world_model/network_first.py'),heights_sha256=sha(a.out/'HEIGHTS.npz'),plate_sha256=sha(a.out/'PLATE.png'),
        decision='Author 2026-11-15 D-8: "River level holds".',production_adoption=False,scientific_acceptance=False,real_terrain_attempt=False))
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
