"""nf15 probe: network-first constructor on the frozen bf14 fixture, scored with the unchanged referee.

REUSE CHECK: bf14 frozen inputs/config and diagnostics.route_stats; producer v147 noise, geometry and
control distance (unchanged seed and Hurst target); rd15 gate definitions. No projector is called.
Gates: controls exact, complete strict raw drainage, registered limits, four unchanged morphology ranges.
"""
import argparse,hashlib,json,sys,traceback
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
    distance=producer.district_control_distance(authored,context,frame);mask=distance>=cfg['taper_m']
    noise,_=producer.district_metric_noise(frame,cfg['seed'],t['structure_hurst'])
    lower_limit=c['max_initial_adjustment_m']+min(.55*t['relief_1km_mw_m'],c['max_cut_m'])
    height,stages,report=nf.construct(base,authored,context,ports,geometry,noise,distance,targets=t,
        max_raise_m=c['max_initial_adjustment_m'],max_lower_m=lower_limit,taper_m=cfg['taper_m'])
    def morph(field):
        m=generated_metric_summary(np.asarray(field,np.float32),mask,frame)
        g=assess_generated_morphology(m['metrics'],cfg['ranges'],complete_support=m['complete_contributor_support'])
        return dict(metrics={k:v for k,v in m['metrics'].items() if not isinstance(v,dict)},passed=g['passed'],failed=[k for k,v in g['comparisons'].items() if not v['inside']])
    m=morph(height);routes,_=route_stats(height,ports,mask,geometry)
    tp=producer.smoothstep(np.clip(distance/cfg['taper_m'],0,1))
    gates=dict(fixed_exact=bool(np.array_equal(height[fixed],base[fixed])),drains=raw_oracle(height,ports)==base.size,
        within_raise_limit=bool(np.all(height.astype(float)<=base.astype(float)+c['max_initial_adjustment_m']*tp+1e-9)),
        within_lower_limit=bool(np.all(height.astype(float)>=base.astype(float)-lower_limit*tp-1e-9)),morphology=m['passed'])
    d=(height.astype(float)-base)[mask]
    np.savez_compressed(a.out/'FIELDS.npz',baseline_m=base,height_m=height,measurement_mask=mask,authored_fixed=authored,context_fixed=context,outlets=ports,**stages)
    # One diagnostic comparison plate. Same window, light and colour scale for all three panels.
    others=dict(v147=load(E/'cg14/probe_r3/out/FIELDS.npz')['height_m'],hg14=load(E/'hg14/probe_r1/out/FIELDS.npz')['height_m'])
    gy=float(np.mean(geometry['gyy']))*1000.;gx=float(np.mean(geometry['gxx']))*1000.
    def panel(z):
        zz=z.astype(float);dy,dx=np.gradient(zz*4.,gy,gx)                      # 4x vertical exaggeration for shading only
        slope=np.pi/2-np.arctan(np.hypot(dx,dy));aspect=np.arctan2(dy,-dx);az,alt=np.radians(315.),np.radians(45.)
        shade=np.clip(np.sin(alt)*np.sin(slope)+np.cos(alt)*np.cos(slope)*np.cos(az-np.pi/2-aspect),0,1)
        v=np.clip((zz-base)/c['max_initial_adjustment_m'],0,1)[...,None]
        lo,mid,hi=np.array([70,120,80.]),np.array([215,200,140.]),np.array([150,95,60.])
        tint=np.where(v<.5,lo+(mid-lo)*(v/.5),mid+(hi-mid)*((v-.5)/.5))
        return (tint*(.35+.65*shade[...,None])).astype(np.uint8)
    hh,ww=base.shape;pad=12;top=44;sheet=Image.new('RGB',(3*ww+4*pad,hh+top+56),(250,250,246));draw=ImageDraw.Draw(sheet)
    labels=[('Existing v147 (noise, stamp, projection)',others['v147']),('hg14 headroom guidance',others['hg14']),('nf15 network-first',height)]
    for i,(label,z) in enumerate(labels):
        x0=pad+i*(ww+pad);sheet.paste(Image.fromarray(panel(z)),(x0,top));draw.text((x0,8),label,fill=(20,20,20))
        mm=morph(z)['metrics'];draw.text((x0,24),'slope p50 %.2f deg, relief %.1f m, Hurst %.2f'%(mm['slope_p50_deg'],mm['relief_1km_mw_m'],mm['structure_hurst']),fill=(60,60,60))
    bar=int(round(5000./gx));y0=top+hh+18;draw.line((pad,y0,pad+bar,y0),fill=(0,0,0),width=3);draw.text((pad,y0+6),'5 km. North up. Frozen analytical fixture, 511 x 347 cells at about 49 m. Tint: 0 to 30 m above baseline. Shading 4x. Diagnostic, not a review layout.',fill=(20,20,20))
    sheet.save(a.out/'PLATE.png')
    save(a.out/'REPORT.json',dict(passed=True,all_gates_pass=all(gates.values()),gates=gates,final_morphology=m,ranges=cfg['ranges'],targets=t,construction=c,seed=cfg['seed'],
        constructor=report,height_minus_base=dict(mean_measured_m=float(d.mean()),median_measured_m=float(np.median(d)),minimum_m=float((height.astype(float)-base).min()),maximum_m=float((height.astype(float)-base).max())),
        raw_run_length_m=routes['run_length_m'],southeast_fraction=routes['southeast_fraction'],direction_counts=routes['direction_counts'],
        module_sha256=sha(a.root/'ChatGPT/world_model/network_first.py'),fields_sha256=sha(a.out/'FIELDS.npz'),plate_sha256=sha(a.out/'PLATE.png'),
        decision='Author 2026-11-15: session approved to fix and repair; Claude primary code writer.',
        production_adoption=False,scientific_acceptance=False,real_terrain_attempt=False))
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
