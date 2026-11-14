"""Retain native DEMs; derive explicit 50 m screening grids and source-quality holds."""
import argparse,hashlib,json,struct,zipfile,sys,traceback
from pathlib import Path
import numpy as np
import rasterio
from rasterio.features import rasterize
from rasterio.warp import reproject,Resampling
from rasterio.transform import Affine
from pyproj import Transformer
from scipy.ndimage import maximum_filter,minimum_filter
ap=argparse.ArgumentParser()
for k in ('root','work','out'):ap.add_argument('--'+k,type=Path,required=True)
a=ap.parse_args();a.work.mkdir();a.out.mkdir();R=a.root;D=R/'ChatGPT/world_model/evidence/dq13'
sys.excepthook=lambda k,v,t:(a.out/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
crs='+proj=aeqd +lat_0=36.2 +lon_0=-116.95 +datum=WGS84 +units=m';T=Affine(50,0,-25000,0,-50,25000);CT=Affine(50,0,-32500,0,-50,32500);shape=(1000,1000)
req=read(D/'acquire_r1/out/REPORT.json')['requests'];arrays={};headers=[];z=np.full((1300,1300),np.nan,'float32');overlap=np.zeros(z.shape,'uint8');seam=np.zeros(z.shape,'float32')
for row in req:
 if row['kind']!='dem':continue
 assert row['status']=='RETAINED' and sha(R/row['path'])==row['sha256']
 with rasterio.open(R/row['path']) as ds:
  raw=ds.read(1);valid=ds.read_masks(1)>0;assert ds.crs.to_epsg()==4269 and abs(ds.res[0]-1/3600)<1e-10 and np.isfinite(raw[valid]).all()
  headers.append(dict(id=row['id'],path=row['path'],sha256=row['sha256'],shape=list(raw.shape),transform=list(ds.transform),crs=ds.crs.to_wkt(),nodata=float(ds.nodata),valid_cells=int(valid.sum()),min_m=float(raw[valid].min()),max_m=float(raw[valid].max()),negative_valid_cells=int((valid&(raw<0)).sum())))
  part=np.full(z.shape,np.nan,'float32');reproject(raw,part,src_transform=ds.transform,src_crs=ds.crs,src_nodata=ds.nodata,dst_transform=CT,dst_crs=crs,dst_nodata=np.nan,resampling=Resampling.average,num_threads=1)
  both=np.isfinite(part)&np.isfinite(z);seam[both]=np.maximum(seam[both],abs(part[both]-z[both]));ok=np.isfinite(part);z[ok]=part[ok];overlap+=ok
assert np.isfinite(z).all();arrays.update(context_height_m=z,height_m=z[150:1150,150:1150],native_overlap_count=overlap[150:1150,150:1150],native_overlap_difference_m=seam[150:1150,150:1150])
def dbf(blob):
 n,hlen,rlen=struct.unpack_from('<IHH',blob,4);fields=[]
 for pos in range(32,hlen-1,32):
  if blob[pos]==13:break
  fields.append((blob[pos:pos+11].split(b'\0')[0].decode(),blob[pos+16]))
 rows=[]
 for i in range(n):
  raw=blob[hlen+i*rlen:hlen+(i+1)*rlen];assert len(raw)==rlen and raw[:1]==b' ';pos=1;row={}
  for name,size in fields:row[name]=raw[pos:pos+size].decode('cp1252').strip();pos+=size
  assert pos==rlen;rows.append(row)
 return rows
def polygons(blob):
 assert struct.unpack_from('>i',blob)[0]==9994 and struct.unpack_from('>i',blob,24)[0]*2==len(blob)
 assert struct.unpack_from('<i',blob,32)[0]==5;pos=100;out=[]
 while pos<len(blob):
  number,length=struct.unpack_from('>ii',blob,pos);pos+=8;end=pos+length*2;assert struct.unpack_from('<i',blob,pos)[0]==5
  parts,points=struct.unpack_from('<ii',blob,pos+36);idx=list(struct.unpack_from('<'+str(parts)+'i',blob,pos+44))+[points]
  xy=np.frombuffer(blob,dtype='<f8',count=points*2,offset=pos+44+parts*4).reshape(-1,2).copy();assert pos+44+parts*4+points*16==end
  rings=[xy[lo:hi] for lo,hi in zip(idx,idx[1:])];assert all(np.array_equal(v[0],v[-1]) for v in rings);out.append(rings);pos=end
 return out
features=[];groups=[]
def load_layer(ident,shp,attrs,prj):
 rows=dbf(attrs);polys=polygons(shp);assert len(rows)==len(polys);tr=Transformer.from_crs(prj,crs,always_xy=True);fs=[]
 for i,(row,rings) in enumerate(zip(rows,polys)):
  coords=[]
  for ring in rings:
   x,y=tr.transform(ring[:,0],ring[:,1]);coords.append(np.column_stack([x,y]).tolist())
  f=dict(layer=ident,index=i,properties=row,geometry=dict(type='Polygon',coordinates=coords));fs.append(f)
 try:op=tr.get_last_used_operation();operation=dict(description=op.description,declared_accuracy_m=op.accuracy)
 except Exception as e:operation=dict(unavailable=str(e))
 groups.append(dict(id=ident,count=len(fs),native_crs=prj,operation=operation,shp_sha256=hashlib.sha256(shp).hexdigest(),dbf_sha256=hashlib.sha256(attrs).hexdigest()));features.extend(fs);return fs
def burn(fs,values=None,touch=False):
 return rasterize([(f['geometry'],1 if values is None else values[i]) for i,f in enumerate(fs)],out_shape=shape,transform=T,all_touched=touch,dtype='uint16') if fs else np.zeros(shape,'uint16')
with zipfile.ZipFile(D/'context_r1/out/geology_archive/response.bin') as arc:
 stem=next(x[:-4] for x in arc.namelist() if x.endswith('dvjQ_poly.shp'));fs=load_layer('geology',arc.read(stem+'.shp'),arc.read(stem+'.dbf'),arc.read(stem+'.prj').decode())
units=sorted(set(f['properties']['UNIT'] for f in fs));codes={unit:i+1 for i,unit in enumerate(units)}
arrays['geology_unit']=burn(fs,[codes[f['properties']['UNIT']] for f in fs]);arrays['geology_coverage']=burn(fs)>0
edge=maximum_filter(arrays['geology_unit'],size=3)!=minimum_filter(arrays['geology_unit'],size=3)
arrays['geology_contact_hold']=maximum_filter(edge,size=7,mode='constant',cval=1).astype(bool)
for ident in ('low_confidence_polygons','snow_extent_polygon','temporal_polygon','work_unit_index'):
 def payload(ext):
  row=next(x for x in req if x['id']==ident+'_'+ext);assert row['status']=='RETAINED' and sha(R/row['path'])==row['sha256'];return (R/row['path']).read_bytes()
 fs=load_layer(ident,payload('shp'),payload('dbf'),payload('prj').decode());m=burn(fs,touch=ident!='work_unit_index')>0;arrays[ident]=m
 if ident!='work_unit_index':arrays[ident+'_hold']=maximum_filter(m,size=3,mode='constant').astype(bool)
arrays['quality_hold']=arrays['low_confidence_polygons_hold']|arrays['snow_extent_polygon_hold']|arrays['temporal_polygon_hold']|~arrays['work_unit_index']
# An alluvial map unit is a candidate role only: no fan/core or works clearance is inferred.
arrays['mapped_alluvial_candidate']=np.isin(arrays['geology_unit'],[codes[x] for x in ('Qao','Qai','Qay','Qayo','Qayy','QTa')])
arrays['alluvial_interior_after_known_holds']=arrays['mapped_alluvial_candidate']&~arrays['geology_contact_hold']&~arrays['quality_hold']
np.savez_compressed(a.out/'SCREENING.npz',**arrays)
(a.out/'FEATURES.json').write_text(json.dumps(features,separators=(',',':'))+'\n')
report=dict(crs=crs,transform=list(T),context_transform=list(CT),native_headers=headers,groups=groups,geology_unit_codes=codes,study_km2=2500,context_km2=4225,complete_numeric_study_cells=1000000,mean_height_range_m=[float(arrays['height_m'].min()),float(arrays['height_m'].max())],maximum_overlap_difference_m=float(seam.max()),masks_km2={k:float(v.sum()*.0025) for k,v in arrays.items() if v.dtype==bool},source_admissions=0,qualified_examples=0,limits=['Alluvial deposits remain candidates, not delineated fan sectors/apex/toes.','150 m mapped-contact screen is a conservative screening convention, not a measured positional error.','Quality footprints are padded one 50 m cell; coverage and work-unit attribution need independent verification.','No absolute-error weight, calibrated erosion or source reuse approval.','Imagery/works and local uncertainty qualification remain open.'])
report['outputs']=[dict(path=p.relative_to(R).as_posix(),sha256=sha(p),bytes=p.stat().st_size) for p in (a.out/'SCREENING.npz',a.out/'FEATURES.json')]
(a.out/'REPORT.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
