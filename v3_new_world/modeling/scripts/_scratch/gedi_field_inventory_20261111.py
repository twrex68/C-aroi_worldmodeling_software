"""Bounded diagnostic of missing fields using the existing intake contract."""
from pathlib import Path
import argparse, json, sys
ap=argparse.ArgumentParser(); ap.add_argument('--config',required=True); ap.add_argument('--out',required=True); a=ap.parse_args()
o=Path(a.out); o.with_name('work').mkdir(); o.mkdir(); sys.stderr=(o.with_name('work')/'failure.log').open('x',buffering=1)
import h5py
fields='beam degrade_flag delta_time elev_highestreturn elev_lowestmode elevation_bias_flag l2a_quality_flag_rel3 lat_lowestmode lon_lowestmode num_detectedmodes selected_algorithm selected_mode sensitivity shot_number solar_elevation surface_flag geophys_corr/geoid geophys_corr/geoid_free2mean rh'.split()
results=[]
for spec in json.loads(Path(a.config).read_text(encoding='utf-8-sig'))['batches']:
    missing=[]; groups=shots=0; names=set()
    for p in sorted(Path(spec['folder']).glob('*.h5')):
        with h5py.File(p,'r') as f:
            for bn in sorted(k for k in f if k.startswith('BEAM')):
                b=f[bn]; n=len(b['shot_number']); groups+=1; shots+=n
                absent=[k for k in fields if k not in b]
                if absent: missing.append(dict(file=p.name,beam=bn,shots=n,fields=absent))
                names.update(b.keys())
    results.append(dict(slug=spec['slug'],groups=groups,shots=shots,missing=missing,root_beam_fields=sorted(names)))
(o/'REPORT.json').write_text(json.dumps(results,indent=2)+'\n',encoding='utf-8')
