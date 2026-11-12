"""Conservative outer-strip proposal on unchanged retained DEM.
Reuse physical-coordinate boxes, distance exclusions and component screens.
No source admission; no generated terrain; no layout until independent checks.
"""
from pathlib import Path
import argparse,json,hashlib,sys,traceback
import numpy as np
from scipy.ndimage import distance_transform_edt,binary_erosion,label
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);O=ap.parse_args().out;O.mkdir()
sys.excepthook=lambda k,v,t:(O/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
p=B/'a1_expansion_readback_20261112/out/REPORT.json';r=read(p);assert sha(R/r['payload'])==r['sha256']
with np.load(R/r['payload']) as f:z=f['height_m'];photo=f['photo_rgba'];water=f['water'];old=f['old_view'];old_accepted=f['old_accepted']
yy,xx=np.ogrid[:2600,:2600];x=(-32500+(xx+.5)*25)/1000;y=(32500-(yy+.5)*25)/1000
include=[[-28.5,25.15,-8,28.5],[8,25.15,28.5,28.5],[25.15,-25,28.5,25],[-28.5,-4,-25.15,25],[10,-28.5,25,-25.15]]
exclude=[dict(bounds=[-29,17,-24,25],reason='Broad northwest valley floor and its road/field context'),dict(bounds=[-24,24,-12,29],reason='Northwest broad-floor corridor and ambiguous cultivated transition'),dict(bounds=[24,22,29,29],reason='Northeast valley-floor corridor'),dict(bounds=[-4,25,8,30],reason='Central northern transport/irrigation context, outside inclusion')]
def boxes(rows):
    mask=np.zeros(z.shape,bool)
    for l,b,rr,t in rows:mask|=(x>=l)&(x<rr)&(y>=b)&(y<t)
    return mask
base=boxes(include);manual=boxes([a['bounds'] for a in exclude]);cuts={}
cuts['manual_100m']=distance_transform_edt(~manual,sampling=25)<=100
cuts['water_150m']=distance_transform_edt(~water,sampling=25)<=150
cuts['old_view_100m']=distance_transform_edt(~old,sampling=25)<=100
coverage=photo[3]==255;cuts['image_edge_150m']=distance_transform_edt(coverage,sampling=25)<=150
# Existing imagery is historical. Do not invent a universal brightness rule
# that discards pale natural soil or cropland; whole-feature cuts are explicit.
selected=base.copy();removed={}
for k,v in cuts.items():removed[k]=int((selected&v).sum())/1600;selected&=~v
labs,n=label(selected,np.ones((3,3),bool));sizes=np.bincount(labs.ravel());small=sizes<1600;small[0]=False;cuts['small_under_1km2']=small[labs];selected&=~cuts['small_under_1km2']
assert selected.any() and not (selected&old).any() and np.isfinite(z[selected]).all() and (photo[3][selected]==255).all()
safe=binary_erosion(selected,np.ones((5,5),bool));phases=[int(safe[dy::2,dx::2].sum())*.0025 for dy in (0,1) for dx in (0,1)]
gy,gx=np.gradient(z.astype(float),25);slope=np.degrees(np.arctan(np.hypot(gx,gy)))
mask=O/'proposed_mask.npz';np.savez_compressed(mask,proposed=selected,base=base,manual=manual,coverage=coverage,**cuts)
area=int(selected.sum())/1600;bank=read(B/'a1_binding_confirmation_20261112/out/APPROVAL.json');upper=read(B/'a1_binding_verify_r2_20261112/out/REPORT.json')
result=dict(status='PROPOSED_OUTER_STRIPS_AWAITING_CONFIRMATION',source_id='kansas_west',provider='USGS 3DEP',grid=r['payload'],grid_sha256=r['sha256'],readback_sha256=sha(p),mask=str(mask.relative_to(R)),mask_sha256=sha(mask),shape=list(z.shape),transform=r['geometry']['target_transform'],crs_wkt=r['geometry']['target_crs_wkt'],include_boxes_km=include,exclude_boxes=exclude,removed_sequential_km2=removed,proposed_area_km2=area,safe_centre_km2=int(safe.sum())/1600,nominal_50m_phase_km2=phases,height_percentiles_m=np.percentile(z[selected],[0,5,50,95,100]).tolist(),slope_percentiles_degrees=np.percentile(slope[selected],[5,50,95]).tolist(),original_admitted_km2=bank['admitted_area_km2'],if_confirmed_bank_km2=bank['admitted_area_km2']+area,if_confirmed_usgs_percent=100*(bank['provider_areas_km2']['USGS 3DEP']+area)/(bank['admitted_area_km2']+area),old_upper_plus_candidate_without_losses_km2=upper['optimistic_current_path_upper_km2']+area,distinct_sources=8,layouts=0,newly_admitted_km2=0,limitations=['Retained image bounds cover about 60 km physically despite the earlier acquisition recipe describing 54 km raw DEM context; coverage is measured from registered alpha, not that label.','Cultivated rolling terrain retained; subpixel/current roads, buildings, drainage works and residual vegetation are unquantified.','Source identity and DTM lineage verified; local absolute height accuracy not calibrated.','Thin outer strips may lose further support to complete branch selection and physical single use. Nominal sampling counts do not prove arrangement coverage.','No new example or provider variety; eight examples remain eight.'])
(O/'REPORT.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8');print(json.dumps({k:result[k] for k in ['proposed_area_km2','safe_centre_km2','if_confirmed_bank_km2','if_confirmed_usgs_percent','old_upper_plus_candidate_without_losses_km2']}))
