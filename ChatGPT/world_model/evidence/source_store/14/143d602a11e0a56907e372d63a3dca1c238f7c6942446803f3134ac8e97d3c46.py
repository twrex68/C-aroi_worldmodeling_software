"""Measure source start/ceiling ordering without changing the terrain recipe."""
import ast
from pathlib import Path
import numpy as np
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
from adopt_saral_feature_cuts_v2 import read,arrays

PROFILE=PKG/'profiles/carrand_contact_start_ceiling_diagnosis_v1.json'


def worker(report):
    cfg=load_json(PROFILE)
    for k,r in cfg['inputs'].items():assert file_identity(ROOT/r['path'])['sha256']==r['sha256'],k
    docs={k:read(cfg['inputs'][k]) for k in ('support','fields','previous')};rows=[]
    for win in docs['fields']['domains']:
        f=arrays(win['payload']);raw=arrays(next(r for r in docs['support']['domains'] if r['id']==win['id'])['payload'])
        old=arrays(next(r for r in docs['previous']['domains'] if r['id']==win['id'])['payload'])
        bad=f['z_start']>f['ceiling'];before_bad=old['z_start']>old['ceiling'];y,x=np.nonzero(bad);b=win['bbox']
        rows.append(dict(id=win['id'],before_islands_passes_bad_cells=int(before_bad.sum()),after_islands_passes_bad_cells=int(bad.sum()),
            excess_m=float((f['z_start'][bad]-f['ceiling'][bad]).max()) if bad.any() else None,
            classes={str(int(k)):int(v) for k,v in zip(*np.unique(raw['cls'][bad],return_counts=True))},
            all_in_released_pass=bool(f['pass_col'][bad].all()),
            examples=[dict(y=int(a+b[0]),x=int(c+b[2]),cls=int(raw['cls'][a,c]),reference_m=float(raw['reference'][a,c]),
                start_m=float(f['z_start'][a,c]),ceiling_m=float(f['ceiling'][a,c]),upl_type=int(f['upl_type'][a,c]),upl_group=int(f['upl_group'][a,c]),
                donor_y=int(f['pass_donor_y'][a,c]),donor_x=int(f['pass_donor_x'][a,c])) for a,c in zip(y[:20],x[:20])]))
    out=report.parent/'CARRAND_CONTACT_START_CEILING_DIAGNOSIS_v1.json'
    write_new_json(out,dict(passed=True,inputs=cfg['inputs'],domains=rows,scope='Source start/ceiling ordering diagnosis only; no fix, gate waiver or terrain approval.'))
    write_new_json(report,dict(passed=True,control=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))


if __name__=='__main__':
    local=Path(__file__).parent;seen=set();queue=[Path(__file__)]
    while queue:
        for node in ast.walk(ast.parse(queue.pop().read_text(encoding='utf-8'))):
            names=[node.module] if isinstance(node,ast.ImportFrom) and node.module else [a.name for a in node.names] if isinstance(node,ast.Import) else []
            for name in names:
                child=local/(name.split('.')[0]+'.py')
                if child.exists() and child not in seen:seen.add(child);queue.append(child)
    raise SystemExit(run(__file__,PROFILE,worker,extra_sources=tuple(sorted(seen))))
