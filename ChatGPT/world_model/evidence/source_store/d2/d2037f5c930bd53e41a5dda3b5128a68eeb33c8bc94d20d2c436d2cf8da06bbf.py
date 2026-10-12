"""Sample the current approved terrain reader for complete contact source cores."""
import ast
import io
from pathlib import Path
import numpy as np
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
from adopt_saral_feature_cuts_v2 import read
from carrand_saral_terrain_reader_v13 import SaralSystemTerrain

PROFILE=PKG/'profiles/carrand_contact_water_v1.json'


def worker(report):
    cfg=load_json(PROFILE)
    for k,r in cfg['inputs'].items():assert file_identity(ROOT/r['path'])['sha256']==r['sha256'],k
    source=read(cfg['inputs']['source']);assert source['passed']
    terrain=SaralSystemTerrain(ROOT/cfg['inputs']['terrain']['path']);rows=[];encoded=[];checks={}
    keys=('kind','feature_id','solid_m','water_m','minimum_land_m','bank_core','bank_contributors','valley_grade_applied')
    for win in source['domains']:
        b=win['bbox'];h=b[1]-b[0];w=b[3]-b[2];output={}
        for start in range(0,h*w,1024):
            ix=np.arange(start,min(start+1024,h*w));y=ix//w+b[0];x=ix%w+b[2];r=terrain.sample_native(y,x)
            for key in keys:
                if key not in output:output[key]=np.empty(h*w,r[key].dtype)
                output[key][start:start+len(ix)]=r[key]
        output={k:v.reshape(h,w) for k,v in output.items()};wet=output['kind']==1;island=output['kind']==2
        checks[win['id']+'_wet_levels_and_beds_finite']=bool(np.isfinite(output['water_m'][wet]).all() and np.isfinite(output['solid_m'][wet]).all())
        checks[win['id']+'_wet_beds_below_water']=bool(np.all(output['solid_m'][wet]<=output['water_m'][wet]))
        output['native_bbox']=np.asarray(b,np.int32);buf=io.BytesIO();np.savez_compressed(buf,**output);encoded.append(buf.getvalue())
        rows.append(dict(id=win['id'],bbox=b,wet_cells=int(wet.sum()),fine_island_cells=int(island.sum()),
            bank_cells=int((output['bank_contributors']>0).sum()),valley_grade_cells=int(output['valley_grade_applied'].sum()),
            water_features={str(int(k)):int(v) for k,v in zip(*np.unique(output['feature_id'][wet],return_counts=True))}))
    assert all(checks.values()),checks
    assert sum(map(len,encoded))<7*1024*1024
    for row,data in zip(rows,encoded):
        dest=report.parent/(row['id']+'_water_v1.npz')
        with dest.open('xb') as f:f.write(data)
        row['payload']=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))
    dest=report.parent/'CARRAND_CONTACT_WATER_v1.json'
    write_new_json(dest,dict(passed=True,inputs=cfg['inputs'],checks=checks,domains=rows,
        scope='Current approved composite reader at every native centre of the contact source cores. Bed, surface and feature identity remain separate; no source datum carry, production lake migration or hydraulics yet.'))
    write_new_json(report,dict(passed=True,checks=checks,control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))


if __name__=='__main__':
    roots=(Path(__file__).parent,ROOT/'v3_new_world/modeling/scripts');seen=set();queue=[Path(__file__)]
    while queue:
        for node in ast.walk(ast.parse(queue.pop().read_text(encoding='utf-8'))):
            names=[node.module] if isinstance(node,ast.ImportFrom) and node.module else [a.name for a in node.names] if isinstance(node,ast.Import) else []
            for name in names:
                child=next((r/(name.split('.')[0]+'.py') for r in roots if (r/(name.split('.')[0]+'.py')).exists()),None)
                if child is not None and child not in seen:seen.add(child);queue.append(child)
    raise SystemExit(run(__file__,PROFILE,worker,extra_sources=tuple(sorted(seen))))
