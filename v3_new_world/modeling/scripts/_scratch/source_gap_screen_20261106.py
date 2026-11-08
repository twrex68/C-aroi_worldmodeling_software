"""Conservatively exclude visible Uruguay water from known-ground truth.
REUSE CHECK: exact acquired image registration and rasterio source flags.
No bed reconstruction or terrain change. Manually inspected image evidence is
explicit, proposed and reviewable; possible wet channels are not surveyed beds.
"""
from pathlib import Path
import os,json,hashlib,contextlib
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=ev/'source_gap_screen_20261106';work=ev/'_w_sgs_20261106';out.mkdir();work.mkdir()
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 import numpy as np
 from scipy import ndimage
 from rasterio.transform import Affine
 from rasterio.warp import transform
 from rasterio.features import rasterize
 from PIL import Image
 report=read(ev/'source_gap_cases_20261106_r3/READBACK.json');imagery=read(ev/'source_gap_image_protocol_20261106/IMAGERY.json')
 for im in imagery['references']:
  assert sha(im['path'])==im['sha256']
  with Image.open(im['path']) as pic:rgb=np.array(pic.convert('RGB'))
  assert rgb.std(axis=(0,1)).max()>2,'Blank spatial image'
 case=next(c for c in report['references'] if c['id']=='uruguay_lomadas');im=next(r for r in imagery['references'] if r['id']==case['id']);bounds=im['source']['bounds'];geo=case['geometry'];a,b,c,d=case['source_bbox_yxyx'];t=Affine(*geo['target_transform'][:6])*Affine.translation(c,a)
 # Points digitized from the inspected1600px display of the2048px image.
 # Store that coordinate convention, exact image hash and full geometries.
 polygons=[[(184,204),(232,208),(273,250),(260,299),(183,298)],[(1375,306),(1397,319),(1413,367),(1363,357),(1348,330)],[(981,566),(1027,563),(1050,591),(1022,634),(1000,656),(971,645)],[(1134,1448),(1174,1463),(1192,1434),(1213,1448),(1197,1501),(1158,1506)]]
 lines=[[(0,478),(200,443),(300,447),(402,429),(520,400),(650,400),(750,450),(900,440),(1000,470)],[(0,949),(250,1000),(400,960),(500,910),(550,840),(660,790),(770,800),(860,720),(960,680),(980,650)],[(0,1550),(200,1500),(400,1470),(600,1450),(820,1400),(1020,1450),(1180,1480)]]
 def coordinates(points):
  xx=[bounds[0]+x/1600*(bounds[2]-bounds[0]) for x,y in points];yy=[bounds[3]-y/1600*(bounds[3]-bounds[1]) for x,y in points];x,y=transform(im['source']['crs'],geo['target_crs_wkt'],xx,yy);return [list(p) for p in zip(x,y)]
 shapes=[]
 for points in polygons:
  xy=coordinates(points+[points[0]]);shapes.append((dict(type='Polygon',coordinates=[xy]),1))
 for points in lines:shapes.append((dict(type='LineString',coordinates=coordinates(points)),1))
 with np.load(case['truth']) as f:truth={k:f[k] for k in f.files}
 water=rasterize(shapes,out_shape=truth['height_m'].shape,transform=t,all_touched=True,fill=0,dtype='uint8')>0
 # One25mcell covers manual digitization/source-grid uncertainty for these
 # conservative test exclusions; this is not a physical shoreline width.
 excluded=ndimage.binary_dilation(water,structure=np.ones((3,3),bool));hidden=truth['hidden'];valid=~excluded;observed=~(hidden|excluded);values=truth['height_m'].copy();values[~observed]=np.nan;truth['truth_valid']=valid;truth['known_water_or_possible_wet_course']=excluded
 tp=out/'uruguay_lomadas_truth.npz';op=out/'uruguay_lomadas_observations.npz'
 for path,arrays in [(tp,truth),(op,dict(height_m=values,observed=observed,spacing_m=np.array(25.),test_gap=hidden,known_nonterrain=excluded))]:
  with path.open('xb') as f:np.savez_compressed(f,**arrays);f.flush();os.fsync(f.fileno())
 case.update(truth=str(tp),truth_sha256=sha(tp),observations=str(op),observations_sha256=sha(op),hidden_ground_cells=int(np.sum(hidden&valid)),hidden_cells_without_ground_truth=int(np.sum(hidden&excluded)),nonterrain_context_cells=int(excluded.sum()),water_exclusions_pending_visual_review=True,source_water_screen='Manual detailed-image ponds and conservative possibly wet courses; one-cell registration buffer; not exhaustive wetness/road certification.')
 report['status']='SIX_KNOWN_GROUND_TESTS_WITH_EXPLICIT_UNOBSERVED_WATER_REQUIRE_REVIEW';report['imagery_receipt']=str(ev/'source_gap_image_protocol_20261106/IMAGERY.json');report['manual_water_screen']=dict(image_sha256=im['sha256'],digitization_display_pixels=[1600,1600],polygons_xy=polygons,possible_wet_courses_xy=lines,source_grid_buffer_cells=1,terrain_not_changed=True,water_beds_not_used_as_truth=True)
 with (out/'READBACK.json').open('x') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())
 with (out/'IMAGERY.json').open('x') as f:json.dump(imagery,f,indent=2);f.flush();os.fsync(f.fileno())
 print(json.dumps(dict(nonterrain_cells=case['nonterrain_context_cells'],hidden_ground_cells=case['hidden_ground_cells'],hidden_unknown_cells=case['hidden_cells_without_ground_truth'])),flush=True)
