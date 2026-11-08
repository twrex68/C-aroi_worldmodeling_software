"""Scratch qualification of anchors v5's GIS view, not terrain or a bank.
Reuse: anchors v4/v5 registration/identity; existing recovered source receipts.
Fixtures are analytic planes, never Earth references. No replacement router.
"""
import argparse,ast,contextlib,hashlib,json,os,sys,zipfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np,rasterio
from rasterio.transform import from_origin
from pyproj import Transformer
import c1_dem_anchors_v7 as A
ap=argparse.ArgumentParser()
for key in ('root','out','work'):ap.add_argument('--'+key,required=True)
a=ap.parse_args();root=Path(a.root);out=Path(a.out);work=Path(a.work);out.mkdir();work.mkdir()
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
with (work/'check.log').open('x',encoding='utf-8') as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  checks=[];fixture=out/'registration.zip';members=[]
  cx,cy=Transformer.from_crs(4326,32632,always_xy=True).transform(9.,45.)
  transform=from_origin(cx-5000,cy+5000,25,25);yy,xx=np.mgrid[:400,:400]
  plane=(100+(.001*((xx+.5)*25-5000))+.002*(5000-(yy+.5)*25)).astype('float32')
  with zipfile.ZipFile(fixture,'x',compression=zipfile.ZIP_STORED) as z:
   for tag in ('Point','Area'):
    with rasterio.io.MemoryFile() as mem:
     with mem.open(driver='GTiff',width=400,height=400,count=1,dtype='float32',crs='EPSG:32632',transform=transform,nodata=-9999) as ds:
      ds.write(plane,1);ds.update_tags(AREA_OR_POINT=tag)
     raw=mem.read();name=tag+'.tif';z.writestr(name,raw)
     members.append(dict(member=name,sha256=hashlib.sha256(raw).hexdigest(),registration=tag,crs='EPSG:32632'))
  base=dict(format='gdal_average_geotiff_zip',path=str(fixture.resolve()),sha256=sha(fixture),centre_wgs84=[45.,9.])
  p,pg=A.source_grid(dict(base,members=members[:1]),2.,.05,{})
  q,qg=A.source_grid(dict(base,members=members[1:]),2.,.05,{})
  assert np.array_equal(p,q);checks.append('Point/Area physical fields bit-exact')
  n,e=A._grid(2.,.05);tx,ty=Transformer.from_crs(pg['target_crs_wkt'],32632,always_xy=True).transform(e*1000,n*1000)
  error=float(np.max(np.abs(p-(100+.001*(tx-cx)+.002*(ty-cy)))))
  assert error<.1;checks.append('analytic plane error <0.1 m')
  for change in ({'members':[dict(members[0],sha256='0'*64)]},{'members':[dict(members[0],crs='EPSG:4326')]},{'members':[dict(members[0],registration='Area')]}):
   try:A.source_grid(dict(base,**change),2.,.05,{})
   except ValueError:pass
   else:raise AssertionError('invalid source admitted')
  try:A.source_grid(dict(base,members=members[:1]),12.,.05,{})
  except ValueError:pass
  else:raise AssertionError('uncovered view admitted')
  checks.append('hash, CRS, registration, coverage failures refused')
  ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
  source=json.loads((ev/'earth_source_inspection_20261031_r2/INSPECTION.json').read_text())['sources'][0]['source']
  nodes=ast.parse(Path(A.__file__).with_name('c1_dem_anchors_v4.py').read_text(encoding='utf-8')).body
  fn=next(n for n in nodes if isinstance(n,ast.FunctionDef) and n.name=='source_grid');fn.name='parent_source_grid'
  scope=dict(vars(A));exec(compile(ast.Module(body=[fn],type_ignores=[]),'parent','exec'),scope)
  for step in (.03125,.25):
   before,_=scope['parent_source_grid'](source,18.,step,{})
   after,_=A.source_grid(source,18.,step,{})
   assert np.array_equal(before,after)
  checks.append('actual legacy geographic arrays bit-exact at two scales')
  manifest=json.loads((ev/'national_gis_tiles_20261031_r2/manifest.json').read_text())
  rows=[dict(id='national_dtm',mosaic_before_average=True,format='gdal_average_geotiff_zip',path=str((ev/'national_gis_tiles_20261031_r2/raw_gis_assets.zip').resolve()),sha256=manifest['archive_sha256'],centre_wgs84=source['centre_wgs84'],vertical_datum='EGM2008 national programme; delivery-specific quality pending',members=[dict(member=r['member'],sha256=r['sha256'],crs='EPSG:5382',registration='Point') for r in manifest['assets']]),dict(source,id='copernicus_dsm',format='gdal_average_geotiff_zip',members=[dict(member=source['member'],sha256=source['member_sha256'],crs='EPSG:4326',registration='Point')])]
  arrays={};views=[];cache={}
  for row in rows:
   for step in (.03125,.075,.25):
    z,g=A.source_grid(row,18.,step,cache);key=row['id']+'_'+str(step)
    arrays[key]=z.astype('float32');views.append(dict(key=key,source=row,geometry=g,range_m=[float(z.min()),float(z.max())]));print(key,flush=True)
  path=out/'views.npz';np.savez_compressed(path,**arrays)
  with np.load(path,allow_pickle=False) as saved:
   for key,z in arrays.items():assert np.array_equal(saved[key],z)
  receipt=dict(checks=checks,analytic_plane_max_error_m=error,views=views,payload_sha256=sha(path),qualified_bank=False,producer_sha256=sha(A.__file__),checker_sha256=sha(__file__))
  with (out/'READBACK.json').open('x',encoding='utf-8') as f:json.dump(receipt,f,indent=2);f.flush();os.fsync(f.fileno())
 except BaseException:
  import traceback
  traceback.print_exc();raise
