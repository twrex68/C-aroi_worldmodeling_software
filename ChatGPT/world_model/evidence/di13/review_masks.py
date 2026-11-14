"""Add inspected conservative toe/works holds and register explicit fan-profile leads."""
import argparse,hashlib,json,sys,traceback
from pathlib import Path
import numpy as np
from pyproj import Transformer
from rasterio.features import rasterize
from rasterio.transform import Affine
from scipy.ndimage import maximum_filter,minimum_filter,label
ap=argparse.ArgumentParser()
for k in ('root','work','out'):ap.add_argument('--'+k,type=Path,required=True)
a=ap.parse_args();a.work.mkdir();a.out.mkdir();R=a.root;D=R/'ChatGPT/world_model/evidence/di13';P=R/'ChatGPT/world_model/evidence/dq13'
sys.excepthook=lambda k,v,t:(a.out/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
with np.load(D/'register_r2/out/REGISTERED.npz') as f:data={k:f[k] for k in f.files}
tr=Transformer.from_crs(3857,read(P/'masks_r1/out/REPORT.json')['crs'],always_xy=True);detail=read(D/'fan_detail_r1/out/REPORT.json')['requests'];observations=[];profiles=[]
# Coordinates below refer to the inspected 1050 x 1650 raw previews, not authored world geography.
specs={'fan_north':dict(toe=[(475,0),(560,350),(720,700),(795,1100),(850,1460),(910,1650),(1050,1650),(1050,0)],road=[(960,350),(1015,570),(1050,700),(1050,400)],pairs=[((150,225),(620,350)),((185,700),(730,830)),((220,1180),(800,1300)),((240,1580),(850,1590))]),'fan_south':dict(toe=[(880,0),(930,200),(1040,540),(1050,700),(1050,0)],road=[],pairs=[((190,260),(850,430)),((290,665),(1000,780)),((215,950),(1000,1100)),((500,1250),(1030,1450))])}
def xy(e,p):return tr.transform(float(e['xmin']+p[0]/1050*(e['xmax']-e['xmin'])),float(e['ymax']-p[1]/1650*(e['ymax']-e['ymin'])))
for row in detail:
 assert row['status']=='RETAINED';e=row['returned_extent'];s=specs[row['id']]
 for key in ('toe','road'):
  if not s[key]:continue
  ring=[list(xy(e,p)) for p in s[key]];ring.append(ring[0]);observations.append(dict(id=row['id']+'_'+key,kind='uncertain_toe_vegetation_saline_contact' if key=='toe' else 'visible_road_corridor',source_image_sha256=row['sha256'],preview_size=[1050,1650],preview_polygon=s[key],geometry=dict(type='Polygon',coordinates=[ring]),status='conservative_screening_enclosure_not_surveyed_boundary'))
 for i,(p,q) in enumerate(s['pairs']):profiles.append(dict(id=row['id']+'_'+str(i+1),source_image_sha256=row['sha256'],apex_lead=list(xy(e,p)),toe_lead=list(xy(e,q)),status='visual_profile_lead_only_exact_apex_toe_measurement_unqualified'))
T=Affine(50,0,-25000,0,-50,25000)
def burn(kind):
 fs=[(o['geometry'],1) for o in observations if o['kind']==kind];return rasterize(fs,out_shape=(1000,1000),transform=T,all_touched=True,dtype='uint8')>0
toe=maximum_filter(burn('uncertain_toe_vegetation_saline_contact'),size=3).astype(bool);road=maximum_filter(burn('visible_road_corridor'),size=3).astype(bool)
data['toe_vegetation_hold']=toe;data['visible_works_hold']=road;data['image_edge_hold']=~data['imagery_complete_cell_support'];known=data['quality_hold']|toe|road|data['image_edge_hold'];data['known_partial_hold']=known
data['unqualified_landscape_context']=~known;data['alluvial_after_review']=data['alluvial_interior_after_known_holds']&~known
report=dict(inspection='Raw 2022 full overview, 0.6 m local detail and two approximately 8 m fan-field views inspected. Bare distributary channels, inset/relict surfaces, vegetated saline toes and a road corridor are visible.',observations=observations,profile_leads=profiles,source_admissions=0,qualified_examples=0,fully_qualified_fan_profiles=0,limits=['Eight visual apex/toe leads are not calibrated profile measurements.','Partial road/vegetation screening does not certify absence of all narrow works.','2022 imagery predates 2024 terrain; local change uncertainty and exact source-use restrictions remain open.','Every previous source-quality and age-contact hold is preserved.','Remaining landscape/context is not admitted area.'])
for key in ('toe_vegetation_hold','visible_works_hold','image_edge_hold','known_partial_hold','unqualified_landscape_context','alluvial_after_review'):report[key+'_km2']=float(data[key].sum()*.0025)
# Registered non-overlapping windows, without shifting phase to improve opportunity counts.
for n in (20,80):
 m=data['alluvial_after_review'];nr,nc=m.shape[0]//n,m.shape[1]//n;full=m[:nr*n,:nc*n].reshape(nr,n,nc,n).all(axis=(1,3));report[f'complete_registered_{n*50}m_windows']=int(full.sum())
np.savez_compressed(a.out/'REVIEW.npz',**data);report['output']=dict(path=(a.out/'REVIEW.npz').relative_to(R).as_posix(),sha256=sha(a.out/'REVIEW.npz'))
(a.out/'REPORT.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k.endswith('km2') or k.startswith('complete_')}))
