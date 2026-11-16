"""nf15 transfer cases: the unchanged network-first constructor on the frozen bf14 fixture under
mirror images and three further seeds. No parameter of the constructor is changed.

REUSE CHECK: same inputs, referee and gate definitions as probe.py. Mirror cases flip every input
(base, masks, ports, geometry, noise, control distance), construct, flip the height back and score it in
the original orientation, so each is the same physical problem seen in another array order. Seeds are
the three integers after the fixture seed, all reported, none selected.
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
    t=cfg['targets'];c=cfg['construction'];frame=cfg['frame']
    _,geometry=producer.district_latlon_geometry(frame,base.shape)
    assert not np.any(geometry['gxy']) and not np.any(geometry['gyx']),'mirror cases need an axis-aligned metric'
    distance=producer.district_control_distance(authored,context,frame);mask=distance>=cfg['taper_m']
    lower_limit=c['max_initial_adjustment_m']+min(.55*t['relief_1km_mw_m'],c['max_cut_m'])
    tp=producer.smoothstep(np.clip(distance/cfg['taper_m'],0,1))
    flips=dict(identity=lambda x:x,mirror_ns=lambda x:x[::-1],mirror_ew=lambda x:x[:,::-1],rotate_180=lambda x:x[::-1,::-1])
    seed0=cfg['seed'];cases=[('seed_%d_%s'%(seed0,k),seed0,k) for k in flips]+[('seed_%d_identity'%(seed0+i),seed0+i,'identity') for i in (1,2,3)]
    def morph(field):
        m=generated_metric_summary(np.asarray(field,np.float32),mask,frame)
        g=assess_generated_morphology(m['metrics'],cfg['ranges'],complete_support=m['complete_contributor_support'])
        return dict(metrics={k:v for k,v in m['metrics'].items() if not isinstance(v,dict)},passed=g['passed'],failed=[k for k,v in g['comparisons'].items() if not v['inside']])
    options=read(D/'OPTIONS.json').get(a.out.parent.name,{}) if (D/'OPTIONS.json').exists() else {}   # constructor options per job; none = probe_r4 form
    results={};heights={};noises={}
    for name,seed,orient in cases:
        f=flips[orient];g=lambda x:np.ascontiguousarray(f(x))
        if seed not in noises:noises[seed]=producer.district_metric_noise(frame,seed,t['structure_hurst'])[0]
        start=time.perf_counter()
        z,stages,report=nf.construct(g(base),g(authored),g(context),g(ports),{k:g(v) for k,v in geometry.items()},g(noises[seed]),g(distance),targets=t,
            max_raise_m=c['max_initial_adjustment_m'],max_lower_m=lower_limit,taper_m=cfg['taper_m'],**options)
        seconds=time.perf_counter()-start;height=np.ascontiguousarray(f(z))                       # each flip is its own inverse
        m=morph(height);routes,_=route_stats(height,ports,mask,geometry);d=(height.astype(float)-base)
        gates=dict(fixed_exact=bool(np.array_equal(height[fixed],base[fixed])),drains=raw_oracle(height,ports)==base.size,
            within_raise_limit=bool(np.all(d<=c['max_initial_adjustment_m']*tp+1e-9)),within_lower_limit=bool(np.all(d>=-lower_limit*tp-1e-9)),morphology=m['passed'])
        heights[name]=height
        results[name]=dict(seed=seed,orientation=orient,gates=gates,all_gates_pass=all(gates.values()),metrics=m['metrics'],failed_ranges=m['failed'],
            margins={k:[m['metrics'][k]-cfg['ranges'][k][0],cfg['ranges'][k][1]-m['metrics'][k]] for k in cfg['ranges']},
            mean_above_base_m=float(d[mask].mean()),maximum_raise_m=float(d.max()),run_length_m=routes['run_length_m'],direction_counts=routes['direction_counts'],
            channel_threshold_m2=report.get('channel_threshold_m2'),channel_cells=report.get('channel_cells'),capped_share=report.get('capped_share_of_grown'),rolled_share=report['rolled_cells']/report['hillslope_cells'],
            channel_distance_at_quantile_m=report.get('channel_distance_at_quantile_m'),construct_seconds=seconds)
    first='seed_%d_identity'%seed0
    same=bool(np.array_equal(heights[first],load(D/'probe_r4/out/FIELDS.npz')['height_m']))
    mirror={k:dict(maximum_abs_difference_m=float(np.max(abs(heights[k].astype(float)-heights[first]))),rms_difference_m=float(np.sqrt(np.mean((heights[k].astype(float)-heights[first])**2))),
        identical_cells=int(np.sum(heights[k]==heights[first]))) for k in heights if k.startswith('seed_%d_'%seed0) and k!=first}
    np.savez_compressed(a.out/'HEIGHTS.npz',**heights)
    gy=float(np.mean(geometry['gyy']))*1000.;gx=float(np.mean(geometry['gxx']))*1000.
    def panel(z):
        zz=z.astype(float);dy,dx=np.gradient(zz*4.,gy,gx)
        slope=np.pi/2-np.arctan(np.hypot(dx,dy));aspect=np.arctan2(dy,-dx);az,alt=np.radians(315.),np.radians(45.)
        shade=np.clip(np.sin(alt)*np.sin(slope)+np.cos(alt)*np.cos(slope)*np.cos(az-np.pi/2-aspect),0,1)
        v=np.clip((zz-base)/c['max_initial_adjustment_m'],0,1)[...,None]
        lo,mid,hi=np.array([70,120,80.]),np.array([215,200,140.]),np.array([150,95,60.])
        tint=np.where(v<.5,lo+(mid-lo)*(v/.5),mid+(hi-mid)*((v-.5)/.5))
        return (tint*(.35+.65*shade[...,None])).astype(np.uint8)
    hh,ww=base.shape;pad=12;top=44;cols=4;rows=2
    sheet=Image.new('RGB',(cols*ww+(cols+1)*pad,rows*(hh+top)+56),(250,250,246));draw=ImageDraw.Draw(sheet)
    for i,(name,r) in enumerate(results.items()):
        x0=pad+(i%cols)*(ww+pad);y0=(i//cols)*(hh+top);sheet.paste(Image.fromarray(panel(heights[name])),(x0,y0+top))
        draw.text((x0,y0+8),'seed %d, %s%s'%(r['seed'],r['orientation'].replace('_',' '),'' if r['all_gates_pass'] else '  FAILS '+', '.join(r['failed_ranges'])),fill=(20,20,20) if r['all_gates_pass'] else (170,30,30))
        mm=r['metrics'];draw.text((x0,y0+24),'slope p50 %.2f, p90 %.2f deg, relief %.1f m, Hurst %.2f'%(mm['slope_p50_deg'],mm['slope_p90_deg'],mm['relief_1km_mw_m'],mm['structure_hurst']),fill=(60,60,60))
    bar=int(round(5000./gx));yb=rows*(hh+top)+18;draw.line((pad,yb,pad+bar,yb),fill=(0,0,0),width=3)
    draw.text((pad,yb+6),'5 km. North up; mirror cases are shown turned back to the fixture orientation. Frozen analytical fixture, about 49 m cells. Tint: 0 to 30 m above baseline. Shading 4x. Diagnostic, not a review layout.',fill=(20,20,20))
    sheet.save(a.out/'PLATE.png')
    save(a.out/'REPORT.json',dict(passed=True,constructor_options=options,cases=len(results),cases_passing_all_gates=sum(r['all_gates_pass'] for r in results.values()),
        identity_case_equals_probe_r4=same,mirror_difference_from_identity=mirror,results=results,ranges=cfg['ranges'],targets=t,construction=c,
        module_sha256=sha(a.root/'ChatGPT/world_model/network_first.py'),heights_sha256=sha(a.out/'HEIGHTS.npz'),plate_sha256=sha(a.out/'PLATE.png'),
        decision='Author 2026-11-15 D-6: "Yes, continue plan".',production_adoption=False,scientific_acceptance=False,real_terrain_attempt=False))
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
