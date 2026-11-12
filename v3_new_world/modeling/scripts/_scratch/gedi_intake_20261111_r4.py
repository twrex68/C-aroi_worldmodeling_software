"""Configured intake with explicit exclusion of missing quality diagnostics.

REUSE CHECK: code inventory and existing GEDI assets inspected. Extend r2's
field/identity checks, exact IDs, hashing and optional missingness. Its fixed
New Guinea frame and old-shot overlap are replaced by per-batch configuration.
R3's field audit found missing elevation_bias_flag in populated BEAM0101.
R4 preserves those observations with presence masks and excludes them from
quality screens; it never substitutes a passing bias flag. Other mandatory
fields still fail closed. The owner and raw-readback verifier remain in use.
"""
from pathlib import Path
import argparse, collections, datetime, hashlib, json, re, sys

ap=argparse.ArgumentParser(); ap.add_argument('--config',required=True); ap.add_argument('--out',required=True); args=ap.parse_args()
O=Path(args.out); O.with_name('work').mkdir(); O.mkdir()
sys.stderr=(O.with_name('work')/'failure.log').open('x',buffering=1)
import h5py
import numpy as np

def sha(p):
    with p.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
def plain(x): return x.decode('utf-8') if isinstance(x,bytes) else str(x)
def save(p,v): p.write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
cfg=json.loads(Path(args.config).read_text(encoding='utf-8-sig'))
fields='beam degrade_flag delta_time elev_highestreturn elev_lowestmode elevation_bias_flag l2a_quality_flag_rel3 lat_lowestmode lon_lowestmode num_detectedmodes selected_algorithm selected_mode sensitivity shot_number solar_elevation surface_flag geophys_corr/geoid geophys_corr/geoid_free2mean'.split()
epoch=datetime.datetime(2018,1,1); year=cfg['year']
start=(datetime.datetime(year,1,1)-epoch).total_seconds(); end=(datetime.datetime(year+1,1,1)-epoch).total_seconds()
reports=[]; batch_ids=[]
for spec in cfg['batches']:
    src=Path(spec['folder']); files=sorted(src.glob('*_V003_subsetted.h5'))
    before={p.name:(p.stat().st_size,p.stat().st_mtime_ns) for p in files}
    assert len(files)==spec['expected_files'] and sum(v[0] for v in before.values())==spec['expected_bytes']
    assert {p.name for p in src.iterdir() if p.is_file()}==set(before)
    cols={k.replace('/','__'):[] for k in fields}
    cols.update({k:[] for k in ['rh98','orbit','granule_index','selected_mode_present','elevation_bias_flag_present','power_beam']})
    records=[]; missing=[]; versions=collections.Counter(); fills=collections.Counter()
    for fi,p in enumerate(files):
        row=dict(name=p.name,bytes=before[p.name][0],mtime_ns=before[p.name][1],sha256=sha(p),beams=[],shots=0); records.append(row)
        orbit=int(re.search(r'_O(\d+)_',p.name).group(1))
        with h5py.File(p,'r') as f:
            assert plain(f.attrs['short_name'])=='GEDI_L2A'
            identity=f['METADATA/DatasetIdentification'].attrs
            assert plain(identity['fileName']).endswith('_V003.h5')
            versions[plain(identity['VersionID'])]+=1
            for bn in sorted(k for k in f if k.startswith('BEAM')):
                b=f[bn]; absent=[k for k in fields+['rh'] if k not in b]
                assert all(k in ['selected_mode','elevation_bias_flag'] for k in absent),(p.name,bn,absent)
                n=len(b['shot_number']); a={k:b[k][:] if k in b else np.full(n,255,np.uint8) for k in fields}
                assert b['rh'].shape==(n,101) and all(v.shape==(n,) for v in a.values())
                assert a['shot_number'].dtype==np.uint64
                if absent: missing.append(dict(file=p.name,beam=bn,fields=absent,shots=n))
                for k,v in a.items():
                    cols[k.replace('/','__')].append(v)
                    if k in b and '_FillValue' in b[k].attrs: fills[k]+=int(np.count_nonzero(v==b[k].attrs['_FillValue']))
                cols['rh98'].append(b['rh'][:,98]); cols['orbit'].append(np.full(n,orbit,np.uint32)); cols['granule_index'].append(np.full(n,fi,np.uint16))
                cols['selected_mode_present'].append(np.full(n,'selected_mode' not in absent,bool))
                cols['elevation_bias_flag_present'].append(np.full(n,'elevation_bias_flag' not in absent,bool))
                cols['power_beam'].append(np.full(n,'power' in plain(b.attrs['description']).lower(),bool))
                row['beams'].append(dict(beam=bn,shots=n,missing=absent)); row['shots']+=n
        assert (p.stat().st_size,p.stat().st_mtime_ns)==before[p.name]
    assert sorted(p.name for p in src.glob('*_V003_subsetted.h5'))==list(before)
    d={k:np.concatenate(v) for k,v in cols.items()}; n=len(d['shot_number']); assert n>0
    unique=np.unique(d['shot_number']); duplicates=n-len(unique); batch_ids.append(unique)
    lon,lat,dt=(d[k] for k in ['lon_lowestmode','lat_lowestmode','delta_time'])
    w,s,e,no=spec['bbox_wsen']; finite=np.isfinite(lon)&np.isfinite(lat)&np.isfinite(dt)
    inside=finite&(lon>=w)&(lon<=e)&(lat>=s)&(lat<=no); inyear=(dt>=start)&(dt<end)
    h=d['elev_lowestmode'].astype(float); g=d['geophys_corr__geoid'].astype(float)
    d['ground_egm2008_tidefree']=h-g
    keep=inside&inyear&np.isfinite(h-g)&(h>-1000)&(h<25000)&(g>=-107)&(g<=86)&(d['sensitivity']>0)&(d['sensitivity']<1)
    counts={'raw_shots':n,'physical_in_bounds_and_year':int(keep.sum())}
    stages=[('release3_quality',d['l2a_quality_flag_rel3']==1),('not_degraded',d['degrade_flag']==0),('bias_flag_available',d['elevation_bias_flag_present']),('no_elevation_bias_flag',d['elevation_bias_flag']==0),('surface_with_modes',(d['surface_flag']==1)&(d['num_detectedmodes']>0))]
    for name,mask in stages: keep &= mask; counts[name]=int(keep.sum())
    d['quality_screen']=keep.copy()
    for name,mask in [('power_beams',d['power_beam']),('night',np.isfinite(d['solar_elevation'])&(d['solar_elevation']<0)&(d['solar_elevation']>=-90)),('sensitivity_gt098',d['sensitivity']>.98)]:
        keep &= mask; counts[name]=int(keep.sum())
    d['conservative_screen']=keep.copy(); d['holdout']=d['orbit']%5==0
    orbits=[]
    for orb in np.unique(d['orbit']):
        m=d['orbit']==orb
        orbits.append(dict(orbit=int(orb),holdout=bool(orb%5==0),raw=int(m.sum()),quality=int((m&d['quality_screen']).sum()),conservative=int((m&keep).sum())))
    support={}
    for key in ['quality_screen','conservative_screen']:
        support[key]={}
        for split,mask in [('all',np.ones(n,bool)),('development',~d['holdout']),('holdout',d['holdout'])]:
            m=d[key]&mask; support[key][split]=dict(shots=int(m.sum()),orbits=len(np.unique(d['orbit'][m])))
    npz=O/(spec['slug']+'_shots.npz'); np.savez_compressed(npz,**d)
    r=dict(slug=spec['slug'],source_folder=str(src),source_bytes=spec['expected_bytes'],files=records,requested_bbox_wsen=spec['bbox_wsen'],
        actual_bbox_wsen=[float(lon.min()),float(lat.min()),float(lon.max()),float(lat.max())],year=year,
        actual_time_range=[(epoch+datetime.timedelta(seconds=float(x))).isoformat()+'Z' for x in [dt.min(),dt.max()]],
        nonfinite_location_time=int((~finite).sum()),outside_requested_bbox=int((~inside).sum()),outside_year=int((~inyear).sum()),
        counts=counts,unique_shots=len(unique),duplicate_shot_ids=duplicates,orbits=orbits,support=support,
        missing_fields=missing,missing_bias_flag_shots=int((~d['elevation_bias_flag_present']).sum()),fill_counts=dict(fills),metadata_internal_version_ids=dict(versions),
        extracted_path=str(npz),extracted_sha256=sha(npz),copied_raw_files=0,
        limitations=['Quality flags are preliminary; screens do not certify ground returns.', 'Land cover, water, built surfaces, source-datum and raster pairing remain unverified.', 'Extra V3 outlier/geolocation diagnostics are not part of the retained mandatory-field contract.', 'Conservative forest screen is reported separately, not imposed as a cropland acceptance law.', 'Orbit holdout does not establish spatial independence.'])
    reports.append(r); save(O/(spec['slug']+'_REPORT.json'),r)
    assert not duplicates and inside.all() and inyear.all()
assert len(batch_ids)==2
overlap=len(np.intersect1d(*batch_ids,assume_unique=True)); assert overlap==0
save(O/'REPORT.json',dict(status='INTAKE_WITH_EXPLICIT_MISSING_QUALITY_EXCLUSIONS_PENDING_READBACK',config_path=str(Path(args.config)),config_sha256=sha(Path(args.config)),batches=reports,cross_batch_duplicate_shot_ids=overlap,newly_admitted_area_km2=0,applied_weights=False))
