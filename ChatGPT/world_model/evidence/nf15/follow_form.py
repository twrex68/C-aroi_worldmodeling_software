"""nf15: the chosen plains form (D-21 to D-23) joined to floors-follow mode. Consuming step: README shortest path step 2.

Author 2026-11-16: "continue work towards viable terrain." (D-25). Open decision 16: join the plains form to
floors-follow mode, which the real frame needs (14 percent of its editable cells are refused in root mode).

Hypothesis: with floor_mode='surface' and the settings of plains_feathered_graded_v1 the constructor
(a) on the frozen level fixture, four seeds, at raise factor 2, meets every gate and all four registered ranges and
    stays close to the root-mode heights of the same form (computed here by the same call without floor_mode);
(b) on the same fixture tilted to the gradients measured on the real frame's high block (probe_r16: 9.5 m per km
    at the 95th percentile, four seeds; 29.4 m per km at most, one seed) keeps controls exact, drains every cell,
    stays inside the registered limits, sets no cell that is not a root below the coarse surface, and keeps every
    step between two cells that are not roots within the larger of the local gradient step and the coarse step.
Not gated on tilted cases, only reported: the referee numbers (they include the tilt) and the same numbers for
height above the coarse surface. The tilted fixtures are analytical inputs, built exactly as in follow.py.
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
    from PIL import Image,ImageDraw
    import l3_plains_stage_v149 as producer
    from world_model import network_first as nf
    from world_model.tests.test_witness_construction import raw_oracle
    from world_model.district_descriptors_v5 import generated_metric_summary
    from world_model.district_carver import assess_generated_morphology
    S=E/'bf14/baseline_r1/out';cfg=read(S/'CONFIG.json');assert sha(S/'INPUTS.npz')==cfg['inputs_sha256']
    with np.load(S/'INPUTS.npz',allow_pickle=False) as f:base0,authored,context,ports=(f[k] for k in ('height_m','authored_fixed','context_fixed','outlets'))
    t=cfg['targets'];c=cfg['construction'];frame=cfg['frame'];R=float(c['max_initial_adjustment_m']);relief=float(t['relief_1km_mw_m'])
    form=dict(producer.NETWORK_FIRST_PLAINS_FORMS['plains_feathered_graded_v1']);settings=dict(design_relief_m=float(form.pop('design_over_relief_target'))*relief,**form)
    _,geometry=producer.district_latlon_geometry(frame,base0.shape)
    distance=producer.district_control_distance(authored,context,frame);mask=distance>=cfg['taper_m']
    lower_limit=R+min(.55*relief,c['max_cut_m']);limit=2*relief
    gy=float(np.mean(geometry['gyy']))*1000.;gx=float(np.mean(geometry['gxx']))*1000.
    sy,sx=np.gradient(base0.astype(float));native=float(np.median(np.hypot(sy/gy,sx/gx)));anchor=float(base0[authored][0])
    def tilted(m_per_km):
        z=(anchor+(m_per_km/1000./native)*(base0.astype(float)-anchor)).astype(np.float32);z[authored]=base0[authored];return z
    def morph(field):
        m=generated_metric_summary(np.asarray(field,np.float32),mask,frame)
        g=assess_generated_morphology(m['metrics'],cfg['ranges'],complete_support=m['complete_contributor_support'])
        return dict(metrics={k:v for k,v in m['metrics'].items() if not isinstance(v,dict)},passed=bool(g['passed']),failed=[k for k,v in g['comparisons'].items() if not v['inside']])
    def steps(z,base,root,gradient):
        out=dict(over_bound_pairs=0,pairs=0,over_5m_pairs=0,largest_m=0.,largest_over_bound_m=0.)
        for sa,sb,length in (((slice(1,None),slice(None)),(slice(None,-1),slice(None)),gy),((slice(None),slice(1,None)),(slice(None),slice(None,-1)),gx)):
            ok=~root[sa]&~root[sb];d=np.abs(z[sa]-z[sb])[ok];allowed=np.maximum(np.maximum(gradient[sa],gradient[sb])*length,np.abs(base[sa].astype(float)-base[sb]))[ok]
            out['pairs']+=int(ok.sum());out['over_bound_pairs']+=int((d>allowed+1e-2).sum());out['over_5m_pairs']+=int((d>5.).sum())
            out['largest_m']=max(out['largest_m'],float(d.max()));out['largest_over_bound_m']=max(out['largest_over_bound_m'],float((d-allowed).max()))
        return out
    seed0=cfg['seed'];seeds=list(range(seed0,seed0+4));nothing=np.zeros_like(authored)
    cases=[('level_seed_%d'%s,base0,s,True,authored) for s in seeds]+[('tilt_9p5_seed_%d'%s,tilted(9.5),s,False,authored) for s in seeds]+[
        ('tilt_29p4_seed_%d'%seed0,tilted(29.4),seed0,False,authored),('tilt_29p4_no_anchor_seed_%d'%seed0,tilted(29.4),seed0,False,nothing)]   # the last: slope behaviour alone, never a candidate
    results={};heights={};bases={};noises={}
    for name,base,seed,level,held in cases:
        fixed=held|context;span=distance if held.any() else producer.district_control_distance(held,context,frame);tpc=producer.smoothstep(np.clip(span/cfg['taper_m'],0,1))
        if seed not in noises:noises[seed]=producer.district_metric_noise(frame,seed,t['structure_hurst'])[0]
        call=lambda **more:nf.construct(base,held,context,ports,geometry,noises[seed],span,targets=t,max_raise_m=limit,max_lower_m=lower_limit,taper_m=cfg['taper_m'],**settings,**more)
        start=time.perf_counter()
        try:z,stages,report=call(floor_mode='surface')
        except ValueError as failure:
            results[name]=dict(constructed=False,refusal=str(failure),seconds=time.perf_counter()-start);continue
        seconds=time.perf_counter()-start;heights[name]=z;bases[name]=base;zz=z.astype(float);dz=zz-base;root=stages['root']
        gradient=float(np.tan(np.radians(t['slope_p50_deg'])))*np.exp(report['hillslope_log_sigma']*noises[seed]);st=steps(zz,base,root,gradient)
        gates=dict(fixed_exact=bool(np.array_equal(z[fixed],base[fixed])),drains=raw_oracle(z,ports)==base.size,within_raise_limit=bool(np.all(dz<=limit*tpc+1e-9)),
            within_lower_limit=bool(np.all(dz>=-lower_limit*tpc-1e-9)),nothing_but_roots_below_coarse_surface=bool(dz[~root].min()>=0.),steps_within_bound=st['over_bound_pairs']==0)
        m=morph(z)
        if level:gates['morphology']=m['passed']
        row=dict(constructed=True,seed=seed,base_fall_m=float(base.max()-base.min()),gates=gates,all_gates_pass=all(gates.values()),referee=m['metrics'],referee_passed=m['passed'],failed_ranges=m['failed'],
            mean_above_base_m=float(dz[mask].mean()),highest_above_base_m=float(dz.max()),roots_below_base=int((root&(dz<0)).sum()),deepest_root_below_base_m=float(-dz[root].min()),
            floor_above_base_m=report['floor_above_base_m'],steps=st,ramped_share=report['ramped_cells']/base.size,capped_share=report['capped_share_of_grown'],breached_cells=report['breached_cells'],
            lifted_pits=report['lifted_pits'],channel_cells=report['channel_cells'],trunks=report['trunks'],seconds=seconds)
        if level:
            ref,_,_=call();row['against_root_mode']=dict(identical_cells=int(np.sum(z==ref)),maximum_abs_difference_m=float(abs(zz-ref).max()),rms_difference_m=float(np.sqrt(np.mean((zz-ref)**2))),root_mode_referee=morph(ref))
            if seed==seed0:heights['root_mode_seed_%d'%seed]=ref;bases['root_mode_seed_%d'%seed]=base
        else:
            above=morph((dz+anchor).astype(np.float32));row['height_above_coarse_surface']=dict(referee=above['metrics'],inside_all_ranges=above['passed'],failed_ranges=above['failed'])
        results[name]=row
    np.savez_compressed(a.out/'HEIGHTS.npz',**heights)
    def panel(z,base):
        zz=z.astype(float);dy,dx=np.gradient((zz-base)*4.,gy,gx);slope=np.pi/2-np.arctan(np.hypot(dx,dy));aspect=np.arctan2(dy,-dx);az,alt=np.radians(315.),np.radians(45.)
        shade=np.clip(np.sin(alt)*np.sin(slope)+np.cos(alt)*np.cos(slope)*np.cos(az-np.pi/2-aspect),0,1)
        v=np.clip((zz-base)/limit,0,1)[...,None];lo,mid,hi=np.array([70,120,80.]),np.array([215,200,140.]),np.array([150,95,60.])
        tint=np.where(v<.5,lo+(mid-lo)*(v/.5),mid+(hi-mid)*((v-.5)/.5));return (tint*(.35+.65*shade[...,None])).astype(np.uint8)
    show=[('Root mode, level (the form of D-23)','root_mode_seed_%d'%seed0),('Floors follow, level','level_seed_%d'%seed0),('Floors follow, coarse fall 9.5 m per km','tilt_9p5_seed_%d'%seed0),
        ('Floors follow, 29.4 m per km','tilt_29p4_seed_%d'%seed0),('Floors follow, 29.4 m per km, anchor released','tilt_29p4_no_anchor_seed_%d'%seed0)]
    show=[(label,key) for label,key in show if key in heights];hh,ww=base0.shape;pad=12;top=44;cols=3;rows=(len(show)+cols-1)//cols
    sheet=Image.new('RGB',(cols*ww+(cols+1)*pad,rows*(hh+top)+74),(250,250,246));draw=ImageDraw.Draw(sheet)
    for i,(label,key) in enumerate(show):
        x0=pad+(i%cols)*(ww+pad);y0=(i//cols)*(hh+top);sheet.paste(Image.fromarray(panel(heights[key],bases[key])),(x0,y0+top));draw.text((x0,y0+8),label,fill=(20,20,20))
        r=results.get(key)
        if r:draw.text((x0,y0+24),'coarse fall %.0f m, mean %.0f m above coarse, largest step %.1f m, gates %s'%(r['base_fall_m'],r['mean_above_base_m'],r['steps']['largest_m'],'pass' if r['all_gates_pass'] else 'FAIL'),fill=(60,60,60) if r['all_gates_pass'] else (170,30,30))
    bar=int(round(5000./gx));yb=rows*(hh+top)+18;draw.line((pad,yb,pad+bar,yb),fill=(0,0,0),width=3)
    for i,text in enumerate(('5 km. North up. 50 m cells. Fixture seed %d. The fixed 1 km collar is included.'%seed0,
        'Tint and shading show height ABOVE the coarse surface, 0 (green) to %.0f m (brown), shading 4x, so tilted cases compare with level ones.'%limit,
        'The coarse surface falls to the south-east. Tilted fixtures are analytical inputs. Diagnostic, not a review layout.')):
        draw.text((pad+(bar+16 if i==0 else 0),yb-6 if i==0 else yb+2+13*i),text,fill=(20,20,20))
    sheet.save(a.out/'PLATE.png')
    built=lambda prefix:[v for k,v in results.items() if k.startswith(prefix)]
    summary=dict(level_all_gates=sum(bool(v.get('all_gates_pass')) for v in built('level')),tilt_9p5_all_gates=sum(bool(v.get('all_gates_pass')) for v in built('tilt_9p5')),
        tilt_29p4={k:(v.get('all_gates_pass') if v['constructed'] else v['refusal']) for k,v in results.items() if k.startswith('tilt_29p4')})
    (a.out/'REPORT.json').write_text(json.dumps(dict(passed=True,summary=summary,form='plains_feathered_graded_v1',settings=settings,raise_limit_m=limit,lower_limit_m=lower_limit,
        frozen_plane_gradient_m_per_km=native*1000.,results=results,ranges=cfg['ranges'],targets=t,module_sha256=sha(a.root/'ChatGPT/world_model/network_first.py'),
        decision='Author 2026-11-16 D-25: "continue work towards viable terrain."',production_adoption=False,scientific_acceptance=False,real_terrain_attempt=False),indent=2,allow_nan=False)+'\n',encoding='utf-8')
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
