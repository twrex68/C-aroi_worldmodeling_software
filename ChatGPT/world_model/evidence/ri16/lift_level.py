"""ri16 option A on analytical planes (author 2026-11-16 D-30: "Yes, test A"). Consuming step: README shortest path step 3.

Question: if large channels run level on the coarse surface and only smaller ones climb (network_first
level_channel_quantile), do the lifted floors and shallow valleys that grow with frame size (probe_r6) go away?
Input as lift_size.py: a plane falling 0.07 m per km, 1 km collar, one authored point, 50 m cells, the form
plains_feathered_graded_follow_v1 with the registered fixture targets. Sizes 25, 50 and 100 km square; three
settings, all reported: none (the form as merged), quantile 0.5 and quantile 0.9. Two forms, the stop limit.
Gates: fixed exact, complete drainage. No real control, no registered surface, no saved heights.
"""
import argparse,json,traceback
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir()
try:
    import numpy as np
    from scipy import ndimage
    import l3_plains_stage_v150 as producer
    from world_model import network_first as nf
    from world_model.tests.test_witness_construction import raw_oracle
    targets=dict(slope_p50_deg=2.312702573080104,slope_p90_deg=5.355552371153604,relief_1km_mw_m=30.131328581968866,structure_hurst=.5545592000666999);relief=targets['relief_1km_mw_m']
    form=dict(producer.NETWORK_FIRST_PLAINS_FORMS['plains_feathered_graded_follow_v1']);settings=dict(design_relief_m=form.pop('design_over_relief_target')*relief,**form);cell=50.
    def numbers(q):
        k=int(round(3000./cell));floor=np.minimum(ndimage.gaussian_filter(ndimage.minimum_filter(q,size=k,mode='nearest'),k/2.,mode='nearest'),q);rr=q-floor;low=rr<2.;away=ndimage.distance_transform_edt(~low)*cell
        gy,gx=np.gradient(q,cell,cell);slope=np.degrees(np.arctan(np.hypot(gy,gx)));k=int(round(1000./cell));rel=(ndimage.maximum_filter(q,size=k)-ndimage.minimum_filter(q,size=k))[k:-k:k//2,k:-k:k//2]
        return dict(slope_p50_deg=float(np.median(slope)),slope_p90_deg=float(np.quantile(slope,.9)),relief_1km_median_m=float(np.median(rel)),height_above_floor_p50_m=float(np.median(rr)),
            valley_floor_share=float(low.mean()),distance_to_valley_floor_p90_m=float(np.quantile(away[~low],.9)))
    rows=[]
    for side in (500,1000,2000):
      for level in (None,.5,.9):
            h=w=side;y,x=np.mgrid[:h,:w];base=(310.-.07*.05*(y+x)/np.sqrt(2.)).astype(np.float32);collar=20
            context=(y<collar)|(y>=h-collar)|(x<collar)|(x>=w-collar);authored=np.zeros((h,w),bool);authored[h//2,w//2]=True;ports=(y==h-1)|(x==w-1);del y,x
            geometry={k:np.full((h,w),v) for k,v in dict(gyy=.05,gxy=0.,gyx=0.,gxx=.05,area_km2=.0025).items()}
            noise=ndimage.gaussian_filter(np.random.default_rng(20261116).standard_normal((h,w)),6.);noise=(noise-noise.mean())/noise.std()
            fixed=authored|context;distance=ndimage.distance_transform_edt(~fixed)*cell
            z,stages,report=nf.construct(base,authored,context,ports,geometry,noise,distance,targets=targets,max_raise_m=2*relief,max_lower_m=46.7,taper_m=1000.,**settings,level_channel_quantile=level)
            ceiling=report['upland_ratio']*report['design_relief_m'];dz=z.astype(float)-base;inner=distance>=1000.;ch=stages['channel']&inner;ratio=stages['channel_rise_m'].astype(float)[ch]/ceiling
            away=ndimage.distance_transform_edt(~stages['root'])*cell
            rows.append(dict(side_km=side*cell/1000.,level_channel_quantile=level,level_channel_area_km2=(None if report['level_channel_area_m2'] is None else report['level_channel_area_m2']/1e6),level_channel_cells=report['level_channel_cells'],level_channel_fit_m=report['level_channel_fit_m'],relief_whole_m=float(np.quantile(z[inner],.95)-np.quantile(z[inner],.05)),cells=h*w,fixed_exact=bool(np.array_equal(z[fixed],base[fixed])),drains=bool(raw_oracle(z,ports)==base.size),
                distance_from_fixed_p50_km=float(np.median(away[inner]))/1000.,mean_above_plane_m=float(dz[inner].mean()),channel_floor_above_plane_p50_m=float(np.median(dz[ch])),
                channel_rise_over_ceiling_p50=float(np.median(ratio)),rise_before_ceiling_p50_m=float(np.median(-ceiling*np.log1p(-np.clip(ratio,0,1-1e-9)))),rise_before_ceiling_max_m=report['channel_rise_unscaled_max_m'],
                on_raise_limit_share=report['capped_share_of_grown'],channel_threshold_m2=report['channel_threshold_m2'],plain=numbers(z.astype(float)[collar:-collar,collar:-collar])))
            del z,stages,base,noise,distance,geometry,dz,away
    (a.out/'REPORT.json').write_text(json.dumps(dict(passed=all(r['fixed_exact'] and r['drains'] for r in rows),rows=rows,settings=settings,targets=targets,
        analytical_input=True,real_terrain_attempt=False,heights_written=False,scientific_acceptance=False,production_adoption=False),indent=2,allow_nan=False)+'\n',encoding='utf-8')
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
