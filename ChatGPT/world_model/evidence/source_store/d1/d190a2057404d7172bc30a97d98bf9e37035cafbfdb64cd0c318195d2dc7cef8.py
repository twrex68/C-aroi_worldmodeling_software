"""Fresh source textures for both complete contact domains with prior-grid replay."""
import ast
import io
from pathlib import Path
import numpy as np
from carrand_bounded_job_v1 import ROOT, load_json, file_identity, write_new_json, run
from adopt_saral_feature_cuts_v2 import read, arrays
import carrand_noise_from_moments_v1 as noise


def worker(report,profile):
    cfg=load_json(profile);paths={k:ROOT/r['path'] for k,r in cfg['inputs'].items()}
    for k,p in paths.items():assert file_identity(p)['sha256']==cfg['inputs'][k]['sha256'],k
    support=read(cfg['inputs']['support']);wins=support['domains'];shape=support['native_shape']
    fields=[{} for _ in wins];checks={};statistics={};replay={}
    for spec in cfg['fields']:
        name=spec['name'];prior=read(cfg['inputs'][spec['control']]);stats=prior
        assert all(r['passed'] for r in prior['checks']),name
        for part in spec['stats'].split('.'):stats=stats[part]
        assert stats['seed_keys']==spec['seed_keys'] and stats['octaves']==spec['octaves']
        boxes=[r['bbox'] for r in wins]+[r['bbox'] for r in prior['windows']]
        values,measure=noise.sample(shape,boxes,stats,spec['normalization'],spec['block_rows'])
        errors=[]
        for r,value in zip(prior['windows'],values[len(wins):]):
            expected=arrays(r['payload'])[spec['payload_key']]
            check_value=np.clip(value,-2.,2.) if spec.get('compare_clip_2') else value
            errors.append(float(np.max(np.abs(check_value-expected))))
        checks[name+'_all_saved_windows_replayed']=max(errors)<=2e-6
        # Independently retained overlapping native rectangles must agree.
        a,b=wins[0]['bbox'],wins[1]['bbox'];over=[max(a[0],b[0]),min(a[1],b[1]),max(a[2],b[2]),min(a[3],b[3])]
        if over[0]<over[1] and over[2]<over[3]:
            sa=(slice(over[0]-a[0],over[1]-a[0]),slice(over[2]-a[2],over[3]-a[2]))
            sb=(slice(over[0]-b[0],over[1]-b[0]),slice(over[2]-b[2],over[3]-b[2]))
            checks[name+'_overlap_exact']=np.array_equal(values[0][sa],values[1][sb])
        for out,value in zip(fields,values):out[name]=value
        statistics[name]=dict(moments=stats,sampling=measure)
        replay[name]=dict(windows=len(errors),maximum_error=max(errors))
        del values
    assert all(checks.values()),checks
    encoded=[]
    for win,out in zip(wins,fields):
        buf=io.BytesIO();np.savez_compressed(buf,**out,native_bbox=np.asarray(win['bbox'],np.int32));encoded.append(buf.getvalue())
    assert sum(map(len,encoded))<7*1024*1024,'Texture output exceeds per-job allowance'
    rows=[]
    for win,data in zip(wins,encoded):
        dest=report.parent/(win['id']+'_'+cfg['name']+'_v1.npz')
        with dest.open('xb') as f:f.write(data)
        rows.append(dict(id=win['id'],bbox=win['bbox'],payload=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
    out=report.parent/('CARRAND_CONTACT_'+cfg['name'].upper()+'_v1.json')
    write_new_json(out,dict(passed=True,checks=checks,inputs=cfg['inputs'],domains=rows,statistics=statistics,replay=replay,
        scope='Original seeded full-native texture sampled with prior verified global moments. Every corresponding saved source window is replayed and overlap is exact. These are source inputs, not completed current terrain.'))
    write_new_json(report,dict(passed=True,checks=checks,replay=replay,control=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))


def launch(entry,profile):
    local=Path(__file__).parent;seen=set();queue=[Path(entry),Path(__file__)]
    while queue:
        for node in ast.walk(ast.parse(queue.pop().read_text(encoding='utf-8'))):
            names=[node.module] if isinstance(node,ast.ImportFrom) and node.module else [a.name for a in node.names] if isinstance(node,ast.Import) else []
            for name in names:
                child=local/(name.split('.')[0]+'.py')
                if child.exists() and child not in seen:seen.add(child);queue.append(child)
    seen.add(Path(noise.base.seeds.__file__))
    return run(entry,profile,lambda report:worker(report,profile),extra_sources=tuple(sorted(seen)))
