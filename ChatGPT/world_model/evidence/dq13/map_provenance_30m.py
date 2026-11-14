"""Map spatial-metadata provenance, explicitly not DEM eligibility."""
import argparse,hashlib,json,sqlite3,struct,sys,traceback
from pathlib import Path
import numpy as np
from pyproj import CRS,Transformer
from rasterio.features import rasterize
from affine import Affine
ap=argparse.ArgumentParser()
for k in ('root','work','out'):ap.add_argument('--'+k,type=Path,required=True)
a=ap.parse_args();a.work.mkdir();a.out.mkdir();R=a.root;D=R/'ChatGPT/world_model/evidence/dq13'
sys.excepthook=lambda k,v,t:(a.out/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
src=read(D/'preflight_r1/out/REPORT.json');src['requests']=[x for x in src['requests'] if x['kind']=='gpkg'];base=read(R/'ChatGPT/world_model/evidence/dv13/catalogue_r1/out/REPORT.json');lat,lon=base['candidate']['centre_latlon'];local=CRS.from_proj4(f'+proj=aeqd +lat_0={lat} +lon_0={lon} +datum=WGS84 +units=m');tx=Transformer.from_crs(4269,local,always_xy=True)
def unpack_geom(data):
 assert data[:2]==b'GP' and data[2]==0;flags=data[3];assert not flags&0x30
 env=(flags>>1)&7;assert env in (0,1);pos=8+(32 if env else 0)
 def wkb(pos):
  endian='<' if data[pos]==1 else '>';pos+=1;typ=struct.unpack_from(endian+'I',data,pos)[0];pos+=4
  assert typ in (3,6),typ
  count=struct.unpack_from(endian+'I',data,pos)[0];pos+=4;parts=[]
  for _ in range(count):
   if typ==6:q,pos=wkb(pos);assert q['type']=='Polygon';parts.append(q['coordinates'])
   else:
    n=struct.unpack_from(endian+'I',data,pos)[0];pos+=4;v=np.frombuffer(data,dtype=endian+'f8',count=n*2,offset=pos).reshape(n,2);pos+=n*16
    x,y=tx.transform(v[:,0],v[:,1]);parts.append(np.column_stack([x,y]).tolist())
  return dict(type='MultiPolygon' if typ==6 else 'Polygon',coordinates=parts),pos
 geom,end=wkb(pos);assert end==len(data);return geom
features=[];groups={};keys=('workpackage','workpackage_id','p_method','p_device','collect_start','collect_end')
for item in src['requests']:
 assert item['status']=='RETAINED';p=R/item['path'];assert sha(p)==item['sha256'];g=item['geometry_columns'][0];assert g['srs_id']==4269
 with sqlite3.connect(p.as_uri()+'?mode=ro',uri=True) as con:
  con.row_factory=sqlite3.Row
  for row in con.execute('select * from "'+g['table_name']+'"'):
   row=dict(row);raw=row.pop(g['column_name']);key=json.dumps({k:row[k] for k in keys},sort_keys=True);code=groups.setdefault(key,len(groups)+1)
   features.append(dict(tile=item['id'],fid=row['fid'],code=code,properties=row,geometry_sha256=hashlib.sha256(raw).hexdigest(),geometry=unpack_geom(raw)))
transform=Affine(50,0,-25000,0,-50,25000);shape=(1000,1000);counts=np.zeros(shape,'uint8');labels=np.zeros(shape,'uint8');summaries=[];masks={}
for key,code in groups.items():
 shapes=[(f['geometry'],1) for f in features if f['code']==code];mask=rasterize(shapes,out_shape=shape,transform=transform,fill=0,dtype='uint8').astype(bool);masks['group_'+str(code)]=mask
 counts+=mask;labels[mask]=code;summaries.append(dict(code=code,source=json.loads(key),nominal_cell_centres=int(mask.sum()),nominal_projected_area_km2=float(mask.sum()*.0025)))
labels[counts!=1]=0
np.savez_compressed(a.out/'PROVENANCE.npz',labels=labels,source_count=counts,**masks)
(a.out/'FEATURES.json').write_text(json.dumps(features,separators=(',',':'))+'\n',encoding='utf-8')
out=dict(source_report_sha256=sha(D/'preflight_r1/out/REPORT.json'),features_path=(a.out/'FEATURES.json').relative_to(R).as_posix(),features_sha256=sha(a.out/'FEATURES.json'),array_path=(a.out/'PROVENANCE.npz').relative_to(R).as_posix(),array_sha256=sha(a.out/'PROVENANCE.npz'),features=len(features),grid_crs=local.to_wkt(),transform=list(transform)[:6],shape=list(shape),source_crs='EPSG:4269',transform_description=tx.description,transform_accuracy_m=tx.accuracy,groups=summaries,uncovered_centres=int((counts==0).sum()),overlapping_source_centres=int((counts>1).sum()),source_admissions=0,elevation_bytes_downloaded=0,
 limits=['Nominal cell-centre source attribution only, not complete-stencil eligibility, pixel validity or local accuracy.','Coordinate transformation accuracy is its declared operation accuracy, not total spatial metadata error.','Sidecar source dates and tile XML date ranges disagree; preserve both until provider lineage is reconciled.'])
(a.out/'REPORT.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8');print(json.dumps(dict(features=len(features),groups=[x for x in summaries if x['nominal_cell_centres']],uncovered=out['uncovered_centres'],overlap=out['overlapping_source_centres'])))
