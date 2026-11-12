"""Independent full-observation readback, extending the prior GEDI verifier.

REUSE CHECK: verify_gedi_expansion_20261111 used sorted-ID source lookup.
Keep separate raw reads and hashes; generalize its fixed 97,154-shot expectation
to configured batches and check explicit diagnostic missingness and both tiers.
"""
from pathlib import Path
import argparse, datetime, hashlib, json, re, sys
ap=argparse.ArgumentParser(); ap.add_argument('--input',required=True); ap.add_argument('--out',required=True); a=ap.parse_args()
O=Path(a.out); O.with_name('work').mkdir(); O.mkdir(); sys.stderr=(O.with_name('work')/'failure.log').open('x',buffering=1)
import h5py
import numpy as np
def sha(p):
    with p.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
I=Path(a.input); report=read(I/'REPORT.json'); cfg=read(Path(report['config_path']))
assert sha(Path(report['config_path']))==report['config_sha256']
fields='beam degrade_flag delta_time elev_highestreturn elev_lowestmode elevation_bias_flag l2a_quality_flag_rel3 lat_lowestmode lon_lowestmode num_detectedmodes selected_algorithm selected_mode sensitivity shot_number solar_elevation surface_flag geophys_corr/geoid geophys_corr/geoid_free2mean'.split()
results=[]; allids=[]
for r,spec in zip(report['batches'],cfg['batches'],strict=True):
    assert r['slug']==spec['slug']; npz=Path(r['extracted_path']); assert sha(npz)==r['extracted_sha256']
    with np.load(npz) as f: d={k:f[k] for k in f.files}
    n=len(d['shot_number']); assert d['shot_number'].dtype==np.uint64 and len(np.unique(d['shot_number']))==n
    seen=np.zeros(n,bool); total=arrays=missing_bias=0; source=Path(r['source_folder'])
    assert sorted(p.name for p in source.glob('*.h5'))==[rec['name'] for rec in r['files']]
    for fi,rec in enumerate(r['files']):
        p=source/rec['name']; st=p.stat(); assert (st.st_size,st.st_mtime_ns)==(rec['bytes'],rec['mtime_ns']) and sha(p)==rec['sha256']
        orbit=int(re.search(r'_O(\d+)_',p.name).group(1)); counted=0
        with h5py.File(p,'r') as f:
            for bn in sorted(k for k in f if k.startswith('BEAM')):
                b=f[bn]; raw=b['shot_number'][:]; count=len(raw); counted+=count
                if count==0: continue
                beam=int(b['beam'][0]); take=np.flatnonzero((d['granule_index']==fi)&(d['beam']==beam))
                assert len(take)==count and not seen[take].any(); seen[take]=True
                order=np.argsort(raw); pos=np.searchsorted(raw[order],d['shot_number'][take]); assert (pos<count).all()
                ix=order[pos]; assert np.array_equal(raw[ix],d['shot_number'][take])
                for key in fields+['rh98']:
                    saved=d[key.replace('/','__')][take]
                    if key not in b and key!='rh98':
                        assert key in ['selected_mode','elevation_bias_flag'] and (saved==255).all()
                        assert not d[key+'_present'][take].any()
                        if key=='elevation_bias_flag': missing_bias+=count
                    else:
                        values=b['rh'][:,98] if key=='rh98' else b[key][:]
                        assert np.array_equal(values[ix],saved,equal_nan=True),(r['slug'],rec['name'],bn,key)
                        if key in ['selected_mode','elevation_bias_flag']: assert d[key+'_present'][take].all()
                    arrays+=1
                desc=b.attrs['description']; desc=desc.decode() if isinstance(desc,bytes) else str(desc)
                assert (d['power_beam'][take]==('power' in desc.lower())).all() and (d['orbit'][take]==orbit).all()
        assert counted==rec['shots']; total+=counted
    assert seen.all() and total==n==r['unique_shots'] and missing_bias==r['missing_bias_flag_shots']
    lon,lat,dt=(d[k] for k in ['lon_lowestmode','lat_lowestmode','delta_time']); w,s,e,no=spec['bbox_wsen']
    assert np.isfinite(lon).all() and np.isfinite(lat).all() and ((lon>=w)&(lon<=e)&(lat>=s)&(lat<=no)).all()
    epoch=datetime.datetime(2018,1,1); start=(datetime.datetime(cfg['year'],1,1)-epoch).total_seconds(); end=(datetime.datetime(cfg['year']+1,1,1)-epoch).total_seconds()
    assert np.isfinite(dt).all() and ((dt>=start)&(dt<end)).all()
    h=d['elev_lowestmode'].astype(float); g=d['geophys_corr__geoid'].astype(float)
    assert np.array_equal(h-g,d['ground_egm2008_tidefree'],equal_nan=True)
    quality=(np.isfinite(h-g)&(h>-1000)&(h<25000)&(g>=-107)&(g<=86)&(d['sensitivity']>0)&(d['sensitivity']<1)&(d['l2a_quality_flag_rel3']==1)&(d['degrade_flag']==0)&d['elevation_bias_flag_present']&(d['elevation_bias_flag']==0)&(d['surface_flag']==1)&(d['num_detectedmodes']>0))
    conservative=quality&d['power_beam']&np.isfinite(d['solar_elevation'])&(d['solar_elevation']>=-90)&(d['solar_elevation']<0)&(d['sensitivity']>.98)
    assert np.array_equal(quality,d['quality_screen']) and np.array_equal(conservative,d['conservative_screen'])
    assert not (d['quality_screen']&~d['elevation_bias_flag_present']).any()
    assert np.array_equal(d['holdout'],d['orbit']%5==0)
    for key in ['quality_screen','conservative_screen']:
        for split,select in [('all',np.ones(n,bool)),('development',~d['holdout']),('holdout',d['holdout'])]:
            mask=d[key]&select; assert r['support'][key][split]==dict(shots=int(mask.sum()),orbits=len(np.unique(d['orbit'][mask])))
    results.append(dict(slug=r['slug'],files_checked=len(r['files']),raw_shots_bit_exact=n,field_arrays_checked=arrays,missing_bias_flag_observations_excluded=missing_bias,passed=True))
    allids.append(d['shot_number'])
assert len(np.intersect1d(*allids))==0
(O/'REPORT.json').write_text(json.dumps(dict(passed=True,batches=results,cross_batch_duplicates=0,intake_report_sha256=sha(I/'REPORT.json'),source_files_unchanged=True,newly_admitted_area_km2=0),indent=2)+'\n',encoding='utf-8')
