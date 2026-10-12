"""Replay complete native enclosed-gap ownership for contact source domains."""
import ast
from pathlib import Path
import numpy as np
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
from adopt_saral_feature_cuts_v2 import read
import build_carrand_enclosed_holes_v1 as original

PROFILE=PKG/'profiles/carrand_contact_holes_v1.json'


def worker(report):
    cfg=load_json(PROFILE);paths={k:ROOT/r['path'] for k,r in cfg['inputs'].items()}
    for k,p in paths.items():assert file_identity(p)['sha256']==cfg['inputs'][k]['sha256'],k
    support=read(cfg['inputs']['support']);prior=read(cfg['inputs']['previous_holes']);g=read(cfg['inputs']['provinces'])
    assert prior['hole_max_km2']==1000. and prior['cell_km2']==g['dy_km']*g['dx_km']
    wins=support['domains'];source=original.context.Members({'cls':(paths['partition'],'cls'),
        'lake_id':(paths['partition'],'lake_id'),'protect':(paths['aux'],'protect')})
    result,labels,holes=original.scan(source,[w['bbox'] for w in wins],g['dy_km']*g['dx_km'],1000.)
    checks={'all_native_enclosed_gap_metadata_replayed':all(prior[k]==v for k,v in result.items())}
    assert all(checks.values()),checks
    rows=[]
    for win,lab,hole in zip(wins,labels,holes):
        dest=report.parent/(win['id']+'_holes_v1.npz')
        with dest.open('xb') as f:np.savez_compressed(f,source_hole_component=lab,hole_enclosed=hole,native_bbox=np.asarray(win['bbox'],np.int32))
        rows.append(dict(id=win['id'],bbox=win['bbox'],enclosed_cells=int(hole.sum()),
            accepted_component_ids=np.unique(lab[hole]).tolist(),payload=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
    out=report.parent/'CARRAND_CONTACT_HOLES_v1.json'
    write_new_json(out,dict(passed=True,checks=checks,inputs=cfg['inputs'],domains=rows,**result,
        scope='Whole-native original hole identities, area and bad-neighbour classification for current source domains. No margin uplift or terrain adoption.'))
    write_new_json(report,dict(passed=True,checks=checks,enclosed_cells={r['id']:r['enclosed_cells'] for r in rows},
        control=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))


if __name__=='__main__':
    local=Path(__file__).parent;seen=set();queue=[Path(__file__)]
    while queue:
        for node in ast.walk(ast.parse(queue.pop().read_text(encoding='utf-8'))):
            names=[node.module] if isinstance(node,ast.ImportFrom) and node.module else [a.name for a in node.names] if isinstance(node,ast.Import) else []
            for name in names:
                child=local/(name.split('.')[0]+'.py')
                if child.exists() and child not in seen:seen.add(child);queue.append(child)
    raise SystemExit(run(__file__,PROFILE,worker,extra_sources=tuple(sorted(seen))))
