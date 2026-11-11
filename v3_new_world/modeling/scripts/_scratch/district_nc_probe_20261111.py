"""Inspect the verified NC archive's native georeferencing before sampling.
REUSE: Lungau archive hash and /vsizip reader; no inferred projection.
"""
from pathlib import Path
import json,hashlib,zipfile,traceback
import rasterio
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
O=B/'district_nc_probe_20261111/out';O.mkdir();O.with_name('work').mkdir()
receipt=json.loads((B/'district_nc_archive_r2_20261111/out/REPORT.json').read_text());assert receipt['status']=='NATIVE_ARCHIVE_RETAINED' and receipt['zip_crc_passed']
p=R/receipt['archive']
with p.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==receipt['sha256']
report=dict(probe_only=True,archive=receipt['archive'],sha256=receipt['sha256'])
with zipfile.ZipFile(p) as z:
 infos=z.infolist();asc=[i for i in infos if i.filename.endswith('.asc')];report['asc_count']=len(asc)
 report['metadata']={i.filename:z.read(i).decode('utf-8',errors='replace') for i in infos if i.file_size<150000 and i.filename.lower().endswith(('.prj','.txt','.xml'))}
 report['other_members']=[dict(name=i.filename,bytes=i.file_size) for i in infos if not i.filename.startswith(('BDALTI-NC.gdb/','MNT_NC_ASC/'))]
 report['first_asc_header']=z.read(asc[0]).decode('ascii').splitlines()[:6]
 report['gdal_sources']=[]
 for member in ['BDALTI-NC.gdb',asc[0].filename]:
  record=dict(member=member)
  try:
   with rasterio.open('/vsizip/'+p.as_posix()+'/'+member) as ds:
    record.update(driver=ds.driver,count=ds.count,crs=ds.crs.to_wkt() if ds.crs else None,subdatasets=ds.subdatasets,res=ds.res,shape=ds.shape,nodata=ds.nodata,dtypes=ds.dtypes,tags=ds.tags(),bounds=list(ds.bounds))
  except Exception as e:record['failure']=repr(e)
  report['gdal_sources'].append(record)
(O/'REPORT.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print(json.dumps(report))
