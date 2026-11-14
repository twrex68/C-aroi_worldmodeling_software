"""Use-specific six-window qualification through the existing reference consumer."""
import argparse,json,hashlib,sys,traceback
from pathlib import Path
import numpy as np
from pyproj import Transformer
from rasterio.features import rasterize
from rasterio.transform import Affine
from scipy.ndimage import maximum_filter
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir();R=a.root;D=R/'ChatGPT/world_model/evidence/fp13'
sys.excepthook=lambda k,v,t:(a.out/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)))
from world_model.reference_use import relative_descriptors,FORBIDDEN
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
identity=lambda p:dict(path=p.relative_to(R).as_posix(),sha256=sha(p))
w=read(D/'windows_r1/out/WINDOWS.json');obs=read(D/'WINDOW_OBSERVATIONS.json');e=w['extent']
crs=read(R/'ChatGPT/world_model/evidence/dq13/masks_r1/out/REPORT.json')['crs'];tr=Transformer.from_crs(3857,crs,always_xy=True)
grid=R/'ChatGPT/world_model/evidence/di13/masks_r1/out/REVIEW.npz'
with np.load(grid) as f:data={k:f[k] for k in f.files}
contract=dict(schema='reference-use-v1',permitted_uses=['relative_landform_comparison'],prohibited_uses=list(FORBIDDEN),
 source_kind='DTM',datum='USGS 3DEP CONUS elevations in NAVD88 metres; native NAD83 geographic grid reprojected to the retained WGS84 local 50 m comparison grid.',
 uncertainty=dict(local_absolute_error_status='unmeasured',local_error_sigma_m=None,inverse_variance_weight=None,provider_accuracy_is_local_measurement=False),
 mask_rule='all_contributing_cells_eligible',role_rule='separate_roles_exclude_uncertain_boundaries',no_raw_patch_export=True,
 source_evidence=[identity(R/'ChatGPT/world_model/evidence/dq13/provenance_verify_r1/out/VERIFY.json'),
 identity(R/'ChatGPT/world_model/evidence/dq13/grid_r3/out/REPORT.json'),identity(R/'ChatGPT/world_model/evidence/fr13/imagery_verify_r1/out/VERIFY.json')],
 acceptance_evidence=[identity(D/'WINDOW_OBSERVATIONS.json'),identity(D/'windows_r1/out/WINDOWS.json')],
 limitations=obs['common_limits']+['Only landscape-context summaries are enabled; no core-role array or bank admission is supplied.'])
rows=[];masks={};hold_geometries=[]
for window,observation in zip(w['windows'],obs['observations']):
 assert window['id']==observation['id'];row,col=window['row'],window['col'];sl=np.s_[row:row+20,col:col+20]
 eligible=data['alluvial_after_review'][sl].copy();assert eligible.all()
 hold=np.zeros((20,20),bool)
 if observation.get('crop_pixel_hold_polygon'):
  box=window['crop_box'];mx=[e['xmin']+(x+box[0])/w['image_size'][0]*(e['xmax']-e['xmin']) for x,y in observation['crop_pixel_hold_polygon']]
  my=[e['ymax']-(y+box[1])/w['image_size'][1]*(e['ymax']-e['ymin']) for x,y in observation['crop_pixel_hold_polygon']]
  xx,yy=tr.transform(mx,my);ring=[[float(x),float(y)] for x,y in zip(xx,yy)];ring.append(ring[0])
  geom=dict(type='Polygon',coordinates=[ring]);T=Affine(50,0,col*50-25000,0,-50,25000-row*50)
  hold=maximum_filter(rasterize([(geom,1)],out_shape=(20,20),transform=T,all_touched=True,dtype='uint8')>0,size=3,mode='constant').astype(bool)
  hold_geometries.append(dict(id=window['id'],geometry=geom,pad_cells=1,kind='unresolved_linear_feature_not_certified_road'))
 eligible&=~hold;masks[window['id']+'_eligible']=eligible;masks[window['id']+'_hold']=hold
 z=data['height_m'][sl];assert np.isfinite(z).all()
 measured=relative_descriptors(z,eligible,50,contract,lags_m=(50,250,500))
 # Poison excluded cells to verify they cannot influence complete-stencil output.
 poisoned=z.copy();poisoned[~eligible]=np.nan
 assert relative_descriptors(poisoned,eligible,50,contract,lags_m=(50,250,500))==measured
 rows.append(dict(id=window['id'],row=row,col=col,role=observation['role'],
  status='qualified_relative_landscape_context_only' if eligible.all() else 'partial_relative_context_full_window_held',
  eligible_cells=int(eligible.sum()),eligible_area_km2=float(eligible.sum()*.0025),held_cells=int(hold.sum()),
  complete_registered_1km_window=bool(eligible.all()),
  full_window_height_range_m=float(z.max())-float(z.min()) if eligible.all() else None,
  geology_unit_counts={str(int(v)):int((data['geology_unit'][sl]==v).sum()) for v in np.unique(data['geology_unit'][sl])},
  descriptors=measured,core_role_qualified=False,radial_profile_qualified=False))
np.savez_compressed(a.out/'MASKS.npz',**masks)
result=dict(passed=True,use_contract=contract,windows=rows,hold_geometries=hold_geometries,
 complete_context_windows=sum(r['complete_registered_1km_window'] for r in rows),
 eligible_context_area_km2=sum(r['eligible_area_km2'] for r in rows),
 whole_landscape_admissions=0,newly_qualified_banks=0,qualified_D11_core_windows=0,qualified_radial_profiles=0,
 generator_targets_released=False,new_layouts=0,new_terrain_attempts=0,
 native_source_spacing='1 arc-second (approximately 30 m), area-averaged to retained 50 m support; not a new native 50 m acquisition',
 datum_offset_invariant=True,spatial_error_unmeasured=True,
 next='Resolve W1 linear-feature ambiguity and separate active-channel/relict subroles before core targets; finish parent-landscape qualification. These six windows remain one regional example.',
 files=[identity(p) for p in (grid,D/'WINDOW_OBSERVATIONS.json',D/'windows_r1/out/WINDOWS.json',a.out/'MASKS.npz')])
(a.out/'REPORT.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:result[k] for k in ('complete_context_windows','eligible_context_area_km2','qualified_D11_core_windows')}))
