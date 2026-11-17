"""ri16 option A on the frozen fixture (author 2026-11-16 D-30: "Yes, test A"). Consuming step: README shortest path step 3.

Question: does the form plains_feathered_graded_follow_v1 with level_channel_quantile 0.9 (the setting that made
the size series of probe_r9 independent of frame size) still meet every gate and all four registered ranges on the
frozen 177,317-cell fixture, four seeds? Both the form as merged and the form with the option are run and reported.
Gates: fixed exact, complete raw drainage, raise and lower limits, nothing but roots below the coarse surface,
registered morphology ranges. Reported, not gated: the three like-for-like shape numbers against the real ranges
of D-18 (valley-floor share 0.5 to 7.9 percent, median height above valley floors 14.7 to 31.9 m, distance to a
valley floor at the 90th percentile 3.1 to 6.9 km). One diagnostic two-panel plate of the first seed.
"""
import argparse,hashlib,json,sys,traceback
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir();D=Path(__file__).resolve().parent;E=D.parent
read=lambda q:json.loads(q.read_text(encoding='utf-8-sig'));sha=lambda q:hashlib.sha256(q.read_bytes()).hexdigest()
try:
    import numpy as np
    from scipy import ndimage
    from PIL import Image,ImageDraw
    import l3_plains_stage_v150 as producer
    from world_model import network_first as nf
    from world_model.tests.test_witness_construction import raw_oracle
    from world_model.district_descriptors_v5 import generated_metric_summary
    from world_model.district_carver import assess_generated_morphology
    S=E/'bf14/baseline_r1/out';cfg=read(S/'CONFIG.json');assert sha(S/'INPUTS.npz')==cfg['inputs_sha256']
    with np.load(S/'INPUTS.npz',allow_pickle=False) as f:base,authored,context,ports=(f[k] for k in ('height_m','authored_fixed','context_fixed','outlets'))
    t=cfg['targets'];c=cfg['construction'];frame=cfg['frame'];R=float(c['max_initial_adjustment_m']);relief=float(t['relief_1km_mw_m'])
    form=dict(producer.NETWORK_FIRST_PLAINS_FORMS['plains_feathered_graded_follow_v1']);settings=dict(design_relief_m=float(form.pop('design_over_relief_target'))*relief,**form)
    _,geometry=producer.district_latlon_geometry(frame,base.shape);distance=producer.district_control_distance(authored,context,frame);mask=distance>=cfg['taper_m']
    lower_limit=R+min(.55*relief,c['max_cut_m']);limit=2*relief;fixed=authored|context;tpc=producer.smoothstep(np.clip(distance/cfg['taper_m'],0,1));cell=50.
    def shape(q):
        k=int(round(3000./cell));floor=np.minimum(ndimage.gaussian_filter(ndimage.minimum_filter(q,size=k,mode='nearest'),k/2.,mode='nearest'),q);rr=q-floor;low=rr<2.;away=ndimage.distance_transform_edt(~low)*cell
        return dict(valley_floor_share=float(low[mask].mean()),height_above_floor_p50_m=float(np.median(rr[mask])),distance_to_valley_floor_p90_km=float(np.quantile(away[mask&~low],.9))/1000.)
    seed0=cfg['seed'];rows=[];keep={}
    for seed in range(seed0,seed0+4):
        noise=producer.district_metric_noise(frame,seed,t['structure_hurst'])[0]
        for level in (None,.9):
            z,stages,report=nf.construct(base,authored,context,ports,geometry,noise,distance,targets=t,max_raise_m=limit,max_lower_m=lower_limit,taper_m=cfg['taper_m'],**settings,level_channel_quantile=level)
            zz=z.astype(float);dz=zz-base;root=stages['root'];m=generated_metric_summary(z,mask,frame);g=assess_generated_morphology(m['metrics'],cfg['ranges'],complete_support=m['complete_contributor_support'])
            gates=dict(fixed_exact=bool(np.array_equal(z[fixed],base[fixed])),drains=bool(raw_oracle(z,ports)==base.size),within_raise_limit=bool(np.all(dz<=limit*tpc+1e-9)),
                within_lower_limit=bool(np.all(dz>=-lower_limit*tpc-1e-9)),nothing_but_roots_below_coarse_surface=bool(dz[~root].min()>=0.),morphology=bool(g['passed']))
            rows.append(dict(seed=seed,level_channel_quantile=level,gates=gates,all_gates_pass=all(gates.values()),referee={k:v for k,v in m['metrics'].items() if not isinstance(v,dict)},
                failed_ranges=[k for k,v in g['comparisons'].items() if not v['inside']],shape=shape(zz),mean_above_base_m=float(dz[mask].mean()),floor_above_base_m=report['floor_above_base_m'],
                level_channel_area_km2=(None if report['level_channel_area_m2'] is None else report['level_channel_area_m2']/1e6),level_channel_cells=report['level_channel_cells'],
                channel_cells=report['channel_cells'],capped_share=report['capped_share_of_grown'],breached_cells=report['breached_cells'],lifted_pits=report['lifted_pits'],
                pairs_over_5m_share=float(((np.abs(np.diff(zz,axis=0))>5).sum()+(np.abs(np.diff(zz,axis=1))>5).sum())/(2*zz.size))))
            if seed==seed0:keep[level]=dz
    def panel(dz):
        gy,gx=np.gradient(dz*4.,cell,cell);s=np.pi/2-np.arctan(np.hypot(gx,gy));asp=np.arctan2(gy,-gx);az,alt=np.radians(315.),np.radians(45.)
        shade=np.clip(np.sin(alt)*np.sin(s)+np.cos(alt)*np.cos(s)*np.cos(az-asp),0,1);v=np.clip(dz/limit,0,1)
        rgb=np.stack([120+110*v,150+60*v,110+40*v],-1)*(.45+.55*shade[...,None]);return Image.fromarray(np.clip(rgb,0,255).astype(np.uint8)).resize((dz.shape[1]*2,dz.shape[0]*2),Image.LANCZOS)
    a1,a2=panel(keep[None]),panel(keep[.9]);W,H=a1.size;page=Image.new('RGB',(2*W+60,H+90),'white');page.paste(a1,(20,60));page.paste(a2,(W+40,60));d=ImageDraw.Draw(page)
    d.text((20,10),'Frozen 25 km fixture, seed %d. Height above the coarse surface, tint 0 to %.0f m, shading exaggerated 4 times. North up; each panel about 23 km wide.'%(seed0,limit),fill='black')
    d.text((20,35),'Left: form as merged (every channel climbs).',fill='black');d.text((W+40,35),'Right: option A, channels above the level area run on the coarse surface.',fill='black')
    d.text((20,H+65),'Question: does the right panel still read as a rolling plain, and are its broad level main valleys acceptable?',fill='black');page.save(a.out/'PLATE.png')
    (a.out/'REPORT.json').write_text(json.dumps(dict(passed=all(r['all_gates_pass'] for r in rows),rows=rows,settings=settings,ranges=cfg['ranges'],
        real_terrain_attempt=False,heights_written=False,scientific_acceptance=False,production_adoption=False),indent=2,allow_nan=False)+'\n',encoding='utf-8')
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
