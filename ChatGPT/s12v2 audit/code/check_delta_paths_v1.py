"""Distinguish non-increasing procedural paths from proven downhill flow."""
from pathlib import Path
import json,numpy as np
BASE=Path(__file__).resolve().parents[1]
r=json.loads((BASE/'experiments/delta_v2/results.json').read_text());rows=[]
for s in r['sites']:
    z=np.load(BASE/f"experiments/delta_v2/{s['slug']}_delta.npz")['candidate']
    for i,b in enumerate(s['branches']):
        a=np.array(b['path_yx']);dz=np.diff(z[a[:,0],a[:,1]])
        rows.append({'slug':s['slug'],'branch':i+1,'flat_step_fraction':float(np.mean(np.abs(dz)<1e-6)),'strict_downhill_every_step':bool(np.all(dz<0)),'uphill_step_fraction':float(np.mean(dz>1e-6))})
out=BASE/'evidence/delta_path_review_v1.json';assert not out.exists();out.write_text(json.dumps({'_meta':'check_delta_paths_v1; flat centreline segments are not proof of active hydraulic drainage','rows':rows},indent=2),encoding='utf-8');print(json.dumps(rows))
