"""Conservative dated source-use assessment and mapped channel/works holds, no admission."""
import argparse,json,hashlib,sys,traceback
from pathlib import Path
import numpy as np
from PIL import Image
from pyproj import Transformer
from rasterio.features import rasterize
from rasterio.transform import Affine
from scipy.ndimage import maximum_filter
ap=argparse.ArgumentParser()
for k in ('root','work','out'):ap.add_argument('--'+k,type=Path,required=True)
a=ap.parse_args();a.work.mkdir();a.out.mkdir();R=a.root;D=R/'ChatGPT/world_model/evidence/fd13';P=R/'ChatGPT/world_model/evidence/di13'
sys.excepthook=lambda k,v,t:(a.out/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
older=read(D/'detail_r1/out/REPORT.json');newer=read(D/'post_r3/out/REPORT.json');e=newer['returned_extent']
for k in ('xmin','xmax','ymin','ymax'):assert abs(e[k]-older['returned_extent'][k])<1e-7
crs=read(R/'ChatGPT/world_model/evidence/dq13/masks_r1/out/REPORT.json')['crs'];tr=Transformer.from_crs(3857,crs,always_xy=True)
# Raw 1600 x 1422 viewing copies were inspected at both dates. These are
# conservative screening enclosures, not survey-grade boundaries or all channels.
specs=[('fan_complex','relict_distributary_fan_context',[(125,280),(370,180),(670,155),(1020,200),(1480,280),(1510,700),(1370,760),(950,615),(650,535),(420,435),(240,385)]),
 ('upper_channel','active_or_incised_channel_hold',[(125,250),(350,190),(640,172),(870,212),(1130,238),(1480,255),(1480,300),(1120,295),(870,270),(640,245),(375,265),(180,345)]),
 ('middle_channel','active_or_incised_channel_hold',[(125,295),(270,315),(470,373),(760,405),(1010,460),(1440,490),(1440,540),(1010,520),(760,465),(470,433),(270,380),(125,350)]),
 ('track_or_gully','unresolved_narrow_linear_feature_hold',[(690,340),(820,340),(850,510),(700,510)])]
T=Affine(50,0,-25000,0,-50,25000);observations=[];masks={}
for name,role,pts in specs:
 xy=[list(tr.transform(e['xmin']+x/1600*(e['xmax']-e['xmin']),e['ymax']-y/1422*(e['ymax']-e['ymin']))) for x,y in pts];xy.append(xy[0]);g=dict(type='Polygon',coordinates=[xy])
 mask=rasterize([(g,1)],out_shape=(1000,1000),transform=T,all_touched=True,dtype='uint8')>0
 if name!='fan_complex':mask=maximum_filter(mask,size=3).astype(bool)
 masks[name]=mask;observations.append(dict(id=name,role=role,preview_size=[1600,1422],preview_polygon=pts,geometry=g,
  image_sha256=newer['sha256'],status='conservative_visual_enclosure_not_complete_mapping'))
with np.load(P/'masks_r1/out/REVIEW.npz') as f:old={k:f[k] for k in f.files}
rr,cc=np.indices((1000,1000));x=cc*50-24975;y=24975-rr*50;to_merc=Transformer.from_crs(crs,3857,always_xy=True);coverage=np.ones((1000,1000),bool)
for dx,dy in ((-25,-25),(-25,25),(25,-25),(25,25)):
 mx,my=to_merc.transform(x+dx,y+dy);coverage&=(mx>=e['xmin'])&(mx<e['xmax'])&(my>e['ymin'])&(my<=e['ymax'])
new_holds=masks['upper_channel']|masks['middle_channel']|masks['track_or_gully'];combined=old['known_partial_hold']|new_holds
sector=masks['fan_complex']&coverage&old['alluvial_after_review'];surviving=sector&~new_holds
np.savez_compressed(a.out/'SECTOR.npz',**masks,post_flood_complete_cell_support=coverage,new_observed_holds=new_holds,combined_partial_holds=combined,mapped_sector_before_new_holds=sector,mapped_sector_after_new_holds=surviving)
report=dict(observations=observations,images=[older,newer],inspection=dict(completed=True,
  observations=['Broad fan lobes and incised relict surfaces are recognizable at both dates.',
   'Light channel tracts and sparse vegetated toes remain distinct from darker relict interfluves.',
   'A narrow linear feature remains ambiguous between track and gully at the retained export resolution; it is held, not certified as a road.',
   'Visual similarity does not establish unchanged elevations or exact change detection.']),
 source_use=dict(relative_landform_context='supported_for_this_observed_sector_only',radial_surface_profiles='held',toe_slope='held',
  absolute_height_fusion='refused',calibrated_error_weights='refused',erosion_rate_calibration='refused',earth_patch_seeding='refused',
  reason='Exact fan sector/apex/toe boundaries and complete channel/works separation remain unresolved. Coalescent/dissected geometry must not be reduced to selected ideal centerlines.'),
 chronology=dict(older='2022-06-25/26',newer='2024-06-15',terrain_parent_interval='2024-04-06 to 2025-09-06',
  intervening_event='NPS records major August 2023 flooding and road repairs; no exact local event footprint supplied.',
  remaining_uncertainty='2024 imagery closes the pre-2023-only observation gap for this sector, not exact per-pixel DEM dates or all later change.'),
 post_flood_complete_cell_support_km2=float(coverage.sum()*.0025),mapped_sector_before_new_holds_km2=float(sector.sum()*.0025),
 new_observed_holds_km2=float(new_holds.sum()*.0025),mapped_sector_after_new_holds_km2=float(surviving.sum()*.0025),
 total_partial_hold_km2=float(combined.sum()*.0025),remaining_unqualified_landscape_context_km2=float((~combined).sum()*.0025),
 remaining_unqualified_alluvial_km2=float((old['alluvial_after_review']&~new_holds).sum()*.0025),
 source_admissions=0,newly_qualified_banks=0,qualified_radial_profiles=0,new_layouts=0,
 next='Use post-2023 dated imagery for the remaining retained fan sectors; resolve exact role/channel/toe/works support before measurements and source admission. No new elevation or landscape expansion.',
 output=dict(path=(a.out/'SECTOR.npz').relative_to(R).as_posix(),sha256=sha(a.out/'SECTOR.npz')))
(a.out/'REPORT.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k.endswith('km2')}))
