"""nf15 centred-relief test (author D-7, "Yes, test it"): relief about the coarse height, valleys across the tile edge.

Frozen bf14 fixture, four seeds. For this test only the context collar is NOT held at the coarse height:
it is constructed ground. The outermost ring of cells is the receiving level, a depth d below the coarse
height; the authored anchor stays exact; heights stay within +/- the registered adjustment limit of the
coarse height. d is solved so the mean height over the original measured area equals the coarse height.

Two variants, both reported:
  room_scaled      design_relief_m=None: the constructor lays out the network for the whole room.
  relief_designed  design_relief_m=relief target: layout for the target relief, room used by the roll-over.
REUSE CHECK: same inputs, noise, referee, ranges and original measurement mask as probe.py and transfer.py.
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
    from scipy import ndimage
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
    inp=load(S/'INPUTS.npz');base,authored,context,ports=(inp[k] for k in ('height_m','authored_fixed','context_fixed','outlets'))
    t=cfg['targets'];c=cfg['construction'];frame=cfg['frame'];R=float(c['max_initial_adjustment_m'])
    _,geometry=producer.district_latlon_geometry(frame,base.shape)
    mask=producer.district_control_distance(authored,context,frame)>=cfg['taper_m']                 # the original measured area
    ring=np.zeros_like(context);ring[0]=ring[-1]=True;ring[:,0]=ring[:,-1]=True
    assert context[ring].all() and ring[ports].all() and not authored[ring].any()
    nothing=np.zeros_like(authored)
    try:distance=producer.district_control_distance(nothing,ring,frame);distance_source='producer spherical distance to the ring'
    except Exception as error:
        distance=ndimage.distance_transform_edt(~ring)*float(np.sqrt(np.mean(geometry['area_km2'])))*1000.;distance_source='planar distance to the ring (producer refused: %s)'%error
    edge=~context&ndimage.binary_dilation(context,np.ones((3,3),bool))                              # first cells inside the old collar: the old tile edge
    old_collar=context&~ring
    def morph(field):
        m=generated_metric_summary(np.asarray(field,np.float32),mask,frame)
        g=assess_generated_morphology(m['metrics'],cfg['ranges'],complete_support=m['complete_contributor_support'])
        return dict(metrics={k:v for k,v in m['metrics'].items() if not isinstance(v,dict)},passed=g['passed'],failed=[k for k,v in g['comparisons'].items() if not v['inside']])
    q=lambda v:{k:float(np.quantile(v,x)) for k,x in (('p05',.05),('p50',.5),('p95',.95))}
    variants=dict(room_scaled=None,relief_designed=float(t['relief_1km_mw_m']))
    # Diagnostic switch per job (OPTIONS.json). no_anchor releases the authored anchor to see how much of a result depends on it.
    # A no-anchor field can never be a candidate: the anchor is authored.
    options=read(D/'OPTIONS.json').get(a.out.parent.name,{});used=nothing if options.get('no_anchor') else authored
    if options.get('no_anchor'):variants=dict(relief_designed_no_anchor=float(t['relief_1km_mw_m']))
    seed0=cfg['seed'];results={};heights={}
    for seed in (seed0,seed0+1,seed0+2,seed0+3):
        noise,_=producer.district_metric_noise(frame,seed,t['structure_hurst'])
        for variant,design in variants.items():
            d=12.;history=[];start=time.perf_counter()
            for _ in range(12):
                d=float(min(max(d,.5),R-.5))
                lowered=(base.astype(float)-d).astype(np.float32);lowered[used]=base[used]
                z,stages,report=nf.construct(lowered,used,ring,ports,geometry,noise,distance,targets=t,max_raise_m=d+R,max_lower_m=R-d,taper_m=cfg['taper_m'],design_relief_m=design)
                mean=float((z.astype(float)-base)[mask].mean());history.append([d,mean])
                if abs(mean)<.05:break
                d+=mean
            d=history[-1][0]                                                                        # the depth actually used (probe_r10 reported the next iterate when the loop ran out; see probe_r10_ERRATUM.md)
            seconds=time.perf_counter()-start;name='seed_%d_%s'%(seed,variant);heights[name]=z;m=morph(z);routes,_=route_stats(z,ports,mask,geometry);dz=z.astype(float)-base
            gates=dict(anchor_exact=bool(np.array_equal(z[used],base[used])),ring_exact=bool(np.array_equal(z[ring],lowered[ring])),drains=raw_oracle(z,ports)==base.size,
                within_symmetric_limit=bool(np.max(abs(dz))<=R+1e-4),mean_centred=abs(mean)<.05,morphology=m['passed'])
            results[name]=dict(seed=seed,variant=variant,design_relief_m=design,receiving_depth_m=d,raise_limit_m=d+R,iterations=history,gates=gates,all_gates_pass=all(gates.values()),
                metrics=m['metrics'],failed_ranges=m['failed'],margins={k:[m['metrics'][k]-cfg['ranges'][k][0],cfg['ranges'][k][1]-m['metrics'][k]] for k in cfg['ranges']},
                height_minus_coarse=dict(mean_measured_m=mean,median_measured_m=float(np.median(dz[mask])),minimum_m=float(dz.min()),maximum_m=float(dz.max()),measured=q(dz[mask])),
                old_tile_edge=dict(cells=int(edge.sum()),height_minus_coarse=q(dz[edge]),share_below_coarse=float((dz[edge]<0).mean()),lowest_m=float(dz[edge].min()),highest_m=float(dz[edge].max())),
                old_collar_height_minus_coarse=q(dz[old_collar]),anchor_released=bool(options.get('no_anchor',False)),height_minus_coarse_at_anchor_cell_m=float(dz[authored][0]),anchor_above_receiving_level_m=d,trunks=report['trunks'],
                rolled_share=report['rolled_cells']/report['hillslope_cells'],capped_share=report['capped_share_of_grown'],channel_threshold_m2=report['channel_threshold_m2'],
                channel_distance_at_quantile_m=report['channel_distance_at_quantile_m'],run_length_m=routes['run_length_m'],seconds=seconds)
    reference=load(D/'probe_r5/out/HEIGHTS.npz')
    np.savez_compressed(a.out/'HEIGHTS.npz',**heights)
    gy=float(np.mean(geometry['gyy']))*1000.;gx=float(np.mean(geometry['gxx']))*1000.
    def panel(z):
        zz=z.astype(float);dy,dx=np.gradient(zz*4.,gy,gx)
        slope=np.pi/2-np.arctan(np.hypot(dx,dy));aspect=np.arctan2(dy,-dx);az,alt=np.radians(315.),np.radians(45.)
        shade=np.clip(np.sin(alt)*np.sin(slope)+np.cos(alt)*np.cos(slope)*np.cos(az-np.pi/2-aspect),0,1)
        v=np.clip((zz-base+R)/(2*R),0,1)[...,None]                                                  # one scale for every panel: coarse height at the middle
        lo,mid,hi=np.array([45,95,110.]),np.array([225,215,170.]),np.array([150,85,55.])
        tint=np.where(v<.5,lo+(mid-lo)*(v/.5),mid+(hi-mid)*((v-.5)/.5))
        return (tint*(.35+.65*shade[...,None])).astype(np.uint8)
    hh,ww=base.shape;pad=12;top=44;rows=[('upward only (probe_r5)',None)]+[(k.replace('_',' '),k) for k in variants]
    sheet=Image.new('RGB',(4*ww+5*pad,len(rows)*(hh+top)+56),(250,250,246));draw=ImageDraw.Draw(sheet)
    for r,(label,variant) in enumerate(rows):
        for i,seed in enumerate((seed0,seed0+1,seed0+2,seed0+3)):
            z=reference['seed_%d_identity'%seed] if variant is None else heights['seed_%d_%s'%(seed,variant)];mm=morph(z);x0=pad+i*(ww+pad);y0=r*(hh+top)
            sheet.paste(Image.fromarray(panel(z)),(x0,y0+top))
            draw.text((x0,y0+8),'seed %d, %s%s'%(seed,label,'' if mm['passed'] else '  FAILS '+', '.join(mm['failed'])),fill=(20,20,20) if mm['passed'] else (170,30,30))
            k=mm['metrics'];draw.text((x0,y0+24),'slope p50 %.2f, p90 %.2f deg, relief %.1f m, Hurst %.2f'%(k['slope_p50_deg'],k['slope_p90_deg'],k['relief_1km_mw_m'],k['structure_hurst']),fill=(60,60,60))
    bar=int(round(5000./gx));yb=len(rows)*(hh+top)+18;draw.line((pad,yb,pad+bar,yb),fill=(0,0,0),width=3)
    draw.text((pad,yb+6),'5 km. North up. Frozen analytical fixture, about 49 m cells. Tint: 30 m below (blue-green) to 30 m above (brown) the coarse height, pale at the coarse height. Shading 4x. Rows 2 and 3: collar constructed, outer ring is the receiving level. Diagnostic, not a review layout.',fill=(20,20,20))
    sheet.save(a.out/'PLATE.png')
    save(a.out/'REPORT.json',dict(passed=True,options=options,cases=len(results),cases_passing_all_gates=sum(r['all_gates_pass'] for r in results.values()),
        by_variant={k:sum(r['all_gates_pass'] for r in results.values() if r['variant']==k) for k in variants},
        control_change=dict(note='Test-only control set. Context collar released; outer ring lowered to the receiving level; authored anchor exact.',original_fixed_cells=int((authored|context).sum()),
            fixed_cells_in_test=int((authored|ring).sum()),released_collar_cells=int(old_collar.sum()),ring_cells=int(ring.sum()),symmetric_limit_m=R,taper_distance=distance_source,
            anchor_height_m=float(base[authored][0]),measured_cells=int(mask.sum())),
        results=results,ranges=cfg['ranges'],targets=t,construction=c,module_sha256=sha(a.root/'ChatGPT/world_model/network_first.py'),heights_sha256=sha(a.out/'HEIGHTS.npz'),plate_sha256=sha(a.out/'PLATE.png'),
        decision='Author 2026-11-15 D-7: "Yes, test it".',production_adoption=False,scientific_acceptance=False,real_terrain_attempt=False))
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
