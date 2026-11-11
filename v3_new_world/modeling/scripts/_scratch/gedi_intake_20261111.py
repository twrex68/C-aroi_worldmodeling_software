"""Bounded, read-only GEDI V003 subset adapter for the approved Papua frame.
REUSE: owned_process_v3 controls execution; no new collection/runner pipeline.
Field definitions: LP DAAC GEDI L2A V3 dictionary, retrieved 2026-11-11.
"""
from pathlib import Path
import argparse, datetime, hashlib, json, re, sys, shutil

ap=argparse.ArgumentParser();ap.add_argument('--input',required=True);ap.add_argument('--out',required=True);a=ap.parse_args()
src=Path(a.input);out=Path(a.out);out.with_name('work').mkdir();sys.stderr=(out.with_name('work')/'failure.log').open('x',buffering=1)
import h5py
import numpy as np
out.mkdir()
fields='beam degrade_flag delta_time elev_highestreturn elev_lowestmode elevation_bias_flag l2a_quality_flag_rel3 lat_lowestmode lon_lowestmode num_detectedmodes rh selected_algorithm selected_mode sensitivity shot_number solar_elevation surface_flag geophys_corr/geoid geophys_corr/geoid_free2mean'.split()
columns={k.replace('/','__'):[] for k in fields};columns.update(orbit=[],granule_index=[],power_beam=[],selected_mode_present=[])
report=dict(status='INCOMPLETE',source_folder=str(src),bbox=[137.707374,-2.894350,138.292697,-2.305710],files=[],errors=[],missing_fields=[],field_metadata={})
files=sorted(src.glob('*_V003_subsetted.h5'));assert files,'No customized V003 HDF5 files'
start=(datetime.datetime(2021,1,1)-datetime.datetime(2018,1,1)).total_seconds();end=(datetime.datetime(2022,1,1)-datetime.datetime(2018,1,1)).total_seconds()
def plain(x):
 if isinstance(x,bytes):return x.decode('utf-8',errors='replace')
 if isinstance(x,np.ndarray):return [plain(v) for v in x.tolist()]
 if isinstance(x,np.generic):return x.item()
 return x
for fi,p in enumerate(files):
 before=p.stat();frec=dict(name=p.name,bytes=before.st_size,beams=[]);report['files'].append(frec)
 try:
  with p.open('rb') as raw:frec['sha256']=hashlib.file_digest(raw,'sha256').hexdigest()
  with h5py.File(p,'r') as f:
   frec['root_attributes']={k:plain(v) for k,v in f.attrs.items()}
   if 'METADATA/DatasetIdentification' in f:frec['dataset_identity']={k:plain(v) for k,v in f['METADATA/DatasetIdentification'].attrs.items()}
   orbit=int(re.search(r'_O(\d+)_',p.name).group(1))
   for bn in sorted(k for k in f if k.startswith('BEAM')):
    b=f[bn];missing=[k for k in fields if k not in b];br=dict(beam=bn,description=plain(b.attrs.get('description','')),missing=missing);frec['beams'].append(br)
    if missing:report['missing_fields'].append(dict(file=p.name,beam=bn,fields=missing))
    if any(k!='selected_mode' for k in missing):continue
    n=len(b['shot_number']);br['shots']=n
    arrays={k:b[k][:] if k in b else np.full(n,255,dtype=np.uint8) for k in fields}
    columns['selected_mode_present'].append(np.full(n,'selected_mode' in b,dtype=bool))
    assert arrays['shot_number'].dtype==np.dtype('uint64'), 'Shot ID precision/type'
    for k,v in arrays.items():
     assert v.shape==((n,101) if k=='rh' else (n,)),(k,v.shape,n)
     if k not in report['field_metadata'] and k in b:report['field_metadata'][k]=dict(dtype=str(v.dtype),attributes={ak:plain(av) for ak,av in b[k].attrs.items()})
     columns[k.replace('/','__')].append(v)
    columns['orbit'].append(np.full(n,orbit,dtype=np.uint32));columns['granule_index'].append(np.full(n,fi,dtype=np.uint16));columns['power_beam'].append(np.full(n,'power' in br['description'].lower(),dtype=bool))
  after=p.stat();assert (before.st_size,before.st_mtime_ns)==(after.st_size,after.st_mtime_ns),'File changed during intake'
 except Exception as exc:report['errors'].append(dict(file=p.name,error=str(exc)))
if columns['shot_number']:
 data={k:np.concatenate(v) for k,v in columns.items()};lat=data['lat_lowestmode'];lon=data['lon_lowestmode'];t=data['delta_time'];ids=data['shot_number'];inside=(lon>=137.707374)&(lon<=138.292697)&(lat>=-2.894350)&(lat<=-2.305710)
 finite=np.isfinite(lat)&np.isfinite(lon)&np.isfinite(t);dateok=(t>=start)&(t<end)
 report.update(shots=len(ids),unique_shots=len(np.unique(ids)),orbit_count=len(np.unique(data['orbit'])),bbox_observed=[float(lon.min()),float(lat.min()),float(lon.max()),float(lat.max())],outside_bbox=int((~inside).sum()),outside_2021=int((~dateok).sum()),nonfinite_location_or_time=int((~finite).sum()),power_shots=int(data['power_beam'].sum()),night_shots=int((data['solar_elevation']<0).sum()),quality_counts={str(int(k)):int(v) for k,v in zip(*np.unique(data['l2a_quality_flag_rel3'],return_counts=True))})
 report['delta_time_range']=[float(t.min()),float(t.max())]
 for k in ['degrade_flag','elevation_bias_flag','surface_flag']:report[k+'_counts']={str(int(x)):int(y) for x,y in zip(*np.unique(data[k],return_counts=True))}
 report['finite_and_fill_counts']={}
 for k,v in data.items():
  if v.dtype.kind!='f':continue
  original=k.replace('__','/');attrs=report['field_metadata'].get(original,{}).get('attributes',{});fill=attrs.get('_FillValue',attrs.get('missing_value'))
  report['finite_and_fill_counts'][k]=dict(nonfinite=int((~np.isfinite(v)).sum()),declared_fill=fill,fill_count=int((v==fill).sum()) if fill is not None else None)
 np.savez_compressed(out/'shots.npz',**data)
 report['extracted_path']=str(out/'shots.npz')
 with (out/'shots.npz').open('rb') as raw:report['extracted_sha256']=hashlib.file_digest(raw,'sha256').hexdigest()
 required_missing=any(any(k!='selected_mode' for k in m['fields']) for m in report['missing_fields'])
 report['selected_mode_missing_shots']=int((~data['selected_mode_present']).sum())
 report['status']='VALID_CORE_WITH_OPTIONAL_GAP' if not(report['errors'] or required_missing or report['outside_bbox'] or report['outside_2021'] or report['nonfinite_location_or_time'] or report['shots']!=report['unique_shots']) else 'REQUIRES_REVIEW'
 if report['status']=='VALID_CORE_WITH_OPTIONAL_GAP':
  rawdir=out/'raw';rawdir.mkdir()
  for p,fr in zip(files,report['files']):
   dest=rawdir/p.name;shutil.copyfile(p,dest)
   with dest.open('rb') as raw:assert hashlib.file_digest(raw,'sha256').hexdigest()==fr['sha256']
  report['raw_copies_sha256_verified']=True
(out/'REPORT.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
print(json.dumps({k:v for k,v in report.items() if k not in ['files','errors','missing_fields','field_metadata','finite_and_fill_counts']},indent=2))
assert report['status']=='VALID_CORE_WITH_OPTIONAL_GAP',(report['status'],report['errors'],report['missing_fields'])
