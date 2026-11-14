"""Independent source-identity, geometry and full-grid attribution checks."""
import argparse,hashlib,json,math,sqlite3,struct,sys,traceback,xml.etree.ElementTree as ET
from pathlib import Path
import numpy as np
from pyproj import Geod,Transformer
ap=argparse.ArgumentParser()
for k in ('root','work','out'):ap.add_argument('--'+k,type=Path,required=True)
a=ap.parse_args();a.work.mkdir();a.out.mkdir();R=a.root;D=R/'ChatGPT/world_model/evidence/dv13'
sys.excepthook=lambda k,v,t:(a.out/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
pr=read(D/'provenance_r1/out/REPORT.json');rc=read(D/'reconcile_r1/out/REPORT.json');base=read(D/'catalogue_r1/out/REPORT.json');side=read(D/'sidecars_r1/out/REPORT.json')
for f in read(D/'CONTROL.json')['frozen_inputs']:assert sha(R/f['path'])==f['sha256']
assert sha(R/pr['features_path'])==pr['features_sha256'] and sha(R/pr['array_path'])==pr['array_sha256']
features=read(R/pr['features_path']);arrays=np.load(R/pr['array_path']);geod=Geod(ellps='WGS84');native_to_wgs=Transformer.from_crs(4269,4326,always_xy=True);lat0,lon0=base['candidate']['centre_latlon'];max_error=0.;vertices=0
def rings_from_blob(blob):
 flags=blob[3];assert blob[:3]==b'GP\0';start=8+{0:0,1:32}[(flags>>1)&7];cursor=start
 def u32(endian):
  nonlocal cursor
  value=struct.unpack_from(endian+'I',blob,cursor)[0];cursor+=4;return value
 def geometry():
  nonlocal cursor
  endian={0:'>',1:'<'}[blob[cursor]];cursor+=1;kind=u32(endian);n=u32(endian)
  if kind==6:return [part for _ in range(n) for part in geometry()]
  assert kind==3;result=[]
  for _ in range(n):
   count=u32(endian);v=np.array(struct.unpack_from(endian+str(2*count)+'d',blob,cursor)).reshape(-1,2);cursor+=count*16;result.append(v)
  return [result]
 result=geometry();assert cursor==len(blob);return result
for item in side['requests']:
 path=R/item['path'];assert sha(path)==item['sha256'];gc=item['geometry_columns'][0]
 with sqlite3.connect(path.as_uri()+'?mode=ro',uri=True) as con:
  con.row_factory=sqlite3.Row
  for row in con.execute('select * from "'+gc['table_name']+'"'):
   row=dict(row);blob=row.pop(gc['column_name']);f=next(x for x in features if x['tile']==item['id'] and x['fid']==row['fid']);assert f['properties']==row and f['geometry_sha256']==hashlib.sha256(blob).hexdigest()
   native=rings_from_blob(blob);projected=f['geometry']['coordinates'];assert f['geometry']['type']=='MultiPolygon' and len(native)==len(projected)
   for nr,pp in zip(native,projected):
    assert len(nr)==len(pp)
    for v,p in zip(nr,pp):
     lon,lat=native_to_wgs.transform(v[:,0],v[:,1]);az,_,dist=geod.inv(np.full(len(v),lon0),np.full(len(v),lat0),lon,lat);az=np.deg2rad(az);expected=np.column_stack([dist*np.sin(az),dist*np.cos(az)]);err=float(np.max(np.abs(expected-np.array(p))));max_error=max(max_error,err);vertices+=len(v);assert err<.001
def scan_polygon(poly):
 mask=np.zeros((1000,1000),bool)
 for ring in poly:
  v=np.asarray(ring);x1,y1=v[:-1].T;x2,y2=v[1:].T
  lo=max(0,int(math.ceil((24975-float(v[:,1].max()))/50)));hi=min(1000,int(math.floor((24975-float(v[:,1].min()))/50))+1)
  for row in range(lo,hi):
   y=24975-row*50;sel=(y1>y)!=(y2>y);xs=np.sort(x1[sel]+(y-y1[sel])*(x2[sel]-x1[sel])/(y2[sel]-y1[sel]));assert len(xs)%2==0
   for left,right in zip(xs[::2],xs[1::2]):
    c0=max(0,min(1000,int(math.ceil((left+24975)/50))));c1=max(0,min(1000,int(math.ceil((right+24975)/50))))
    mask[row,c0:c1]^=True
 return mask
counts=np.zeros((1000,1000),'uint8');labels=np.zeros_like(counts)
for group in pr['groups']:
 mask=np.zeros((1000,1000),bool)
 for f in features:
  if f['code']==group['code']:
   for poly in f['geometry']['coordinates']:mask|=scan_polygon(poly)
 assert np.array_equal(mask,arrays['group_'+str(group['code'])]);assert int(mask.sum())==group['nominal_cell_centres'];counts+=mask;labels[mask]=group['code']
labels[counts!=1]=0;assert np.array_equal(labels,arrays['labels']) and np.array_equal(counts,arrays['source_count']);assert not (counts!=1).any()
for group in rc['groups']:
 raw=read(R/group['response_path']);assert sha(R/group['response_path'])==group['sha256'] and len(raw['items'])==raw['total']==4
 assert {x['sourceId'] for x in raw['items']}=={x['sourceId'] for x in group['items']}
 boxes=[x['boundingBox'] for x in raw['items']];b=base['query_bbox_lonlat']
 # Vertical-strip interval union, separate from producer midpoint subdivisions.
 cuts=sorted(set([b[0],b[2]]+[max(b[0],min(b[2],z[k])) for z in boxes for k in ('minX','maxX')]))
 for left,right in zip(cuts,cuts[1:]):
  intervals=sorted((z['minY'],z['maxY']) for z in boxes if z['minX']<=left and z['maxX']>=right);edge=b[1]
  for low,high in intervals:
   if high<edge:continue
   assert low<=edge;edge=max(edge,high)
  assert edge>=b[3]
 assert sum(x['sizeInBytes'] for x in raw['items'])==next(x['full_tile_bytes'] for x in rc['coverage'] if x['product']==group['id'])
for item in rc['metadata']:
 assert item['status'] in ('RETAINED','RETAINED_REUSED');p=R/item['path'];assert sha(p)==item['sha256'];doc=ET.parse(p).getroot()
 for key,value in item['fields'].items():assert value==[' '.join((x.text or '').split()) for x in doc.iter(key)]
outline=rc['map']['study_intersection_outline'];total=0.;pivot=outline[0]
for p,q in zip(outline[1:-1],outline[2:]):total+=geod.polygon_area_perimeter([pivot[0],p[0],q[0]],[pivot[1],p[1],q[1]])[0]
assert abs(abs(total)/1e6-rc['map']['study_intersection_geodesic_km2'])<1e-6
# Whole-cell-centre cross-check of map intersection, without clipping the producer outline.
local_to_geo=Transformer.from_crs(pr['grid_crs'],4326,always_xy=True);x=np.arange(1000)*50-24975;y=24975-np.arange(1000)*50;xx,yy=np.meshgrid(x,y);lon,lat=local_to_geo.transform(xx,yy);b=rc['map']['bounds_lonlat'];inside=(lon>=b[0])&(lon<=b[2])&(lat>=b[1])&(lat<=b[3]);nominal=float(inside.sum()*.0025)
assert abs(nominal-rc['map']['study_intersection_geodesic_km2'])<3
for p in outline:assert b[0]-1e-9<=p[0]<=b[2]+1e-9 and b[1]-1e-9<=p[1]<=b[3]+1e-9
try:operation=native_to_wgs.get_last_used_operation();op=dict(description=operation.description,accuracy_m=operation.accuracy)
except Exception as e:op=dict(unavailable=str(e))
out=dict(passed=True,source_features=len(features),source_vertices=vertices,maximum_independent_coordinate_difference_m=max_error,independent_nad83_to_wgs84_operation=op,all_grid_cells=1000000,source_groups=len(pr['groups']),full_group_masks_verified=len(pr['groups']),current_catalogue_items=8,xml_items=8,map_triangle_area_km2=abs(total)/1e6,map_nominal_cell_centre_area_km2=nominal,map_area_discretization_difference_km2=nominal-rc['map']['study_intersection_geodesic_km2'],source_admissions=0,newly_qualified_banks=0,elevation_bytes_downloaded=0,limits=['Verifies nominal provenance mapping, not eligible source terrain or exact local acquisition dates.','Map raster comparison has 50 m centre sampling; triangle area uses the retained densified intersection outline.'])
(a.out/'VERIFY.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8');print(json.dumps(out))
