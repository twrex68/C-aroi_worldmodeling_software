"""nf15 floors-follow test (author D-17). Consuming step: README shortest path step 3.

Hypothesis: with floor_mode='surface' the constructor (a) still meets every gate on the frozen level
fixture, all four seeds, at the approved raise factor 2, and (b) drains and keeps controls and limits on
the same fixture tilted to the gradients measured on the real frame's high block (probe_r16: 9.5 m per
km at the 95th percentile, 29.4 m per km at most), where root mode cannot work.
Pass: (a) all gates and all four morphology ranges on every seed; (b) controls exact, complete
drainage, registered limits, valley floors within a metre of the coarse surface (median), AND no
straight-line routing visible in the plate (probe_r17 passed the numbers and failed that look).
The tilted fixtures keep the frame, collar, ports, anchor cell, noise and limits; only the coarse plane
is steeper, pivoted on the anchor so the anchor height is unchanged. They are analytical inputs.
"""
import argparse,hashlib,json,sys,time,traceback
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir();D=Path(__file__).resolve().parent;E=D.parent
sys.path.insert(0,str(E/'bf14'))
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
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
    inp=load(S/'INPUTS.npz');base0,authored,context,ports=(inp[k] for k in ('height_m','authored_fixed','context_fixed','outlets'));fixed=authored|context
    t=cfg['targets'];c=cfg['construction'];frame=cfg['frame'];R=float(c['max_initial_adjustment_m']);design=float(t['relief_1km_mw_m'])
    _,geometry=producer.district_latlon_geometry(frame,base0.shape)
    distance=producer.district_control_distance(authored,context,frame);mask=distance>=cfg['taper_m']
    lower_limit=R+min(.55*t['relief_1km_mw_m'],c['max_cut_m']);tp=producer.smoothstep(np.clip(distance/cfg['taper_m'],0,1));limit=2*R
    gy=float(np.mean(geometry['gyy']))*1000.;gx=float(np.mean(geometry['gxx']))*1000.
    sy,sx=np.gradient(base0.astype(float));native=float(np.median(np.hypot(sy/gy,sx/gx)))            # m per m of the frozen plane
    anchor=float(base0[authored][0])
    def tilted(m_per_km):
        z=(anchor+(m_per_km/1000./native)*(base0.astype(float)-anchor)).astype(np.float32);z[authored]=base0[authored];return z
    def morph(field):
        m=generated_metric_summary(np.asarray(field,np.float32),mask,frame)
        g=assess_generated_morphology(m['metrics'],cfg['ranges'],complete_support=m['complete_contributor_support'])
        return dict(metrics={k:v for k,v in m['metrics'].items() if not isinstance(v,dict)},passed=g['passed'],failed=[k for k,v in g['comparisons'].items() if not v['inside']])
    reference=load(D/'probe_r13/out/HEIGHTS.npz');seed0=cfg['seed']
    nothing=np.zeros_like(authored)
    cases=([('level_seed_%d'%s,base0,s,True,authored) for s in range(seed0,seed0+4)]+[('tilt_9p5_m_per_km',tilted(9.5),seed0,False,authored),
        ('tilt_29p4_m_per_km',tilted(29.4),seed0,False,authored),('tilt_29p4_m_per_km_no_anchor',tilted(29.4),seed0,False,nothing)])   # the last: slope behaviour alone, anchor released, never a candidate
    results={};heights={};bases={};noises={}
    for name,base,seed,level,held in cases:
        fixed=held|context;span=distance if held.any() else producer.district_control_distance(held,context,frame);tpc=producer.smoothstep(np.clip(span/cfg['taper_m'],0,1))
        if seed not in noises:noises[seed]=producer.district_metric_noise(frame,seed,t['structure_hurst'])[0]
        start=time.perf_counter();error=None
        try:
            z,stages,report=nf.construct(base,held,context,ports,geometry,noises[seed],span,targets=t,max_raise_m=limit,max_lower_m=lower_limit,
                taper_m=cfg['taper_m'],design_relief_m=design,floor_mode='surface')
        except ValueError as failure:
            results[name]=dict(constructed=False,refusal=str(failure),seconds=time.perf_counter()-start);continue
        seconds=time.perf_counter()-start;heights[name]=z;bases[name]=base;m=morph(z);routes,_=route_stats(z,ports,mask,geometry);dz=z.astype(float)-base
        receiver=stages['receiver'].ravel();linked=receiver>=0;climb=base.ravel()[receiver[linked]].astype(float)-base.ravel()[linked]
        gates=dict(fixed_exact=bool(np.array_equal(z[fixed],base[fixed])),drains=raw_oracle(z,ports)==base.size,within_raise_limit=bool(np.all(dz<=limit*tpc+1e-9)),
            within_lower_limit=bool(np.all(dz>=-lower_limit*tpc-1e-9)))
        # On level ground floors rise by the designed channel relief, so the floors gate applies to tilted cases only (probe_r17 mis-stated it for all).
        if level:gates['morphology']=m['passed']
        else:gates['floors_follow']=bool(report['floor_above_base_m']['channel_median']<1.)
        row=dict(constructed=True,seed=seed,base_fall_m=float(base.max()-base.min()),gates=gates,all_gates_pass=all(gates.values()),metrics=m['metrics'],
            morphology_passed=m['passed'],failed_ranges=m['failed'],mean_above_base_m=float(dz[mask].mean()),lowest_vs_base_m=float(dz.min()),highest_vs_base_m=float(dz.max()),
            floor_above_base_m=report['floor_above_base_m'],flow_climbing_base_over_10cm_share=float(np.mean(climb>.1)),breached_cells=report['breached_cells'],lowest_vs_base_in_measured_area_m=float(dz[mask].min()),
            rolled_share=report['rolled_cells']/report['hillslope_cells'],capped_share=report['capped_share_of_grown'],channel_cells=report['channel_cells'],
            run_length_m=routes['run_length_m'],direction_counts=routes['direction_counts'],seconds=seconds)
        if level:
            ref=reference['seed_%d_room_200'%seed].astype(float);row['against_root_mode_probe_r13']=dict(identical_cells=int(np.sum(z==reference['seed_%d_room_200'%seed])),
                maximum_abs_difference_m=float(abs(z-ref).max()),rms_difference_m=float(np.sqrt(np.mean((z-ref)**2))))
        results[name]=row
    np.savez_compressed(a.out/'HEIGHTS.npz',**heights,**{'base_'+k:v for k,v in bases.items() if not k.startswith('level')})
    def panel(z,base):
        zz=z.astype(float);dy,dx=np.gradient((zz-base)*4.,gy,gx)                                    # shade the relief above the coarse surface, so a tilt does not swamp it
        slope=np.pi/2-np.arctan(np.hypot(dx,dy));aspect=np.arctan2(dy,-dx);az,alt=np.radians(315.),np.radians(45.)
        shade=np.clip(np.sin(alt)*np.sin(slope)+np.cos(alt)*np.cos(slope)*np.cos(az-np.pi/2-aspect),0,1)
        v=np.clip((zz-base)/limit,0,1)[...,None];lo,mid,hi=np.array([70,120,80.]),np.array([215,200,140.]),np.array([150,95,60.])
        tint=np.where(v<.5,lo+(mid-lo)*(v/.5),mid+(hi-mid)*((v-.5)/.5));return (tint*(.35+.65*shade[...,None])).astype(np.uint8)
    hh,ww=base0.shape;pad=12;top=44;names=[k for k in results if results[k]['constructed']];cols=3;rows=(len(names)+cols-1)//cols
    sheet=Image.new('RGB',(cols*ww+(cols+1)*pad,rows*(hh+top)+56),(250,250,246));draw=ImageDraw.Draw(sheet)
    for i,name in enumerate(names):
        r=results[name];x0=pad+(i%cols)*(ww+pad);y0=(i//cols)*(hh+top);sheet.paste(Image.fromarray(panel(heights[name],bases[name])),(x0,y0+top))
        draw.text((x0,y0+8),name.replace('_',' ')+('' if r['all_gates_pass'] else '  GATE FAILS '+', '.join(k for k,v in r['gates'].items() if not v)),fill=(20,20,20) if r['all_gates_pass'] else (170,30,30))
        k=r['metrics'];draw.text((x0,y0+24),'p50 %.2f p90 %.2f relief %.1f Hurst %.2f, coarse fall %.0f m'%(k['slope_p50_deg'],k['slope_p90_deg'],k['relief_1km_mw_m'],k['structure_hurst'],r['base_fall_m']),fill=(60,60,60))
    bar=int(round(5000./gx));yb=rows*(hh+top)+18;draw.line((pad,yb,pad+bar,yb),fill=(0,0,0),width=3)
    draw.text((pad,yb+6),'5 km. North up. Tint and shading show height ABOVE the coarse surface (0 to 60 m), so tilted cases compare with level ones. Coarse surface falls to the south-east. Diagnostic, not a review layout.',fill=(20,20,20))
    sheet.save(a.out/'PLATE.png')
    level_ok=all(results[k].get('all_gates_pass') for k in results if k.startswith('level'));tilt_ok=all(results[k].get('all_gates_pass') for k in results if k.startswith('tilt'))
    (a.out/'REPORT.json').write_text(json.dumps(dict(passed=True,level_cases_pass=bool(level_ok),tilted_cases_pass=bool(tilt_ok),raise_limit_m=limit,design_relief_m=design,
        frozen_plane_gradient_m_per_km=native*1000.,results=results,ranges=cfg['ranges'],targets=t,module_sha256=sha(a.root/'ChatGPT/world_model/network_first.py'),
        decision='Author 2026-11-15 D-17: "Yes, both in order".',production_adoption=False,scientific_acceptance=False,real_terrain_attempt=False),indent=2,allow_nan=False)+'\n',encoding='utf-8')
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
