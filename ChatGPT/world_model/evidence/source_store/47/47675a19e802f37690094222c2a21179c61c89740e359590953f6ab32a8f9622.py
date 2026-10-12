"""Actual C29 raw lone/hill source equations before upland overrides and carry."""
import faulthandler
faulthandler.enable(all_threads=True)
import argparse
import ast
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
from adopt_saral_feature_cuts_v2 import read,arrays
import build_carrand_families_v1 as families
import build_carrand_fabric_v1 as fabric
import build_carrand_initial_stamps_v2 as stamps


def worker(report,profile):
    cfg=load_json(profile);paths={k:ROOT/r['path'] for k,r in cfg['inputs'].items()}
    for k,p in paths.items():assert file_identity(p)['sha256']==cfg['inputs'][k]['sha256'],k
    for key in ('families_verified','seed_verified','fabric_verified'):assert read(cfg['inputs'][key])['passed']
    raw=read(cfg['inputs']['stamps']);doc=read(cfg['inputs']['families']);a=arrays(doc['payload']);h,w=raw['native_shape'];lo,hi=cfg['slice'];sl=slice(lo,hi)
    a={k:v[sl].copy() for k,v in a.items()};idx=a['native_index'];yy,xx=np.divmod(idx,w);count=len(idx)
    zz=np.load(paths['z13'],mmap_mode='r',allow_pickle=False)[yy,xx];ref=np.load(paths['reference'],mmap_mode='r',allow_pickle=False)[yy,xx]
    sampled={}
    for key in ('seed','fabric'):
        tex=arrays(read(cfg['inputs'][key])['payload']);assert np.array_equal(tex['native_index'][sl],idx)
        sampled[key]=tex['values'][sl].copy();del tex
    code=stamps.extract_source_blocks(paths['source']);api=families.source_api(paths['source'])
    tree=ast.parse(paths['source'].read_text(encoding='utf-8'));node=next(n for n in tree.body if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Tuple) and [t.id for t in n.targets[0].elts]==['HILL_ACC','HILL_D','HILL_K'])
    constants={};exec(compile(ast.Module([node],[]),str(paths['source']),'exec'),constants)
    u=np.zeros(count,np.float32);k=np.ones(count,np.float32);acc=np.zeros(count,np.float32);dm=np.ones(count,np.float32);zs=ref.copy();ceiling=np.full(count,np.inf,np.float32)
    checks={};dt=ndi.minimum(np.asarray([0,1],zz.dtype),np.asarray([0,1]),np.arange(2)).dtype
    for kind,cls in (('lone',5),('hill',6)):
        summary=raw['stamps'][kind]['components'];lows=np.zeros(summary['n_components']+1,dt);highs=lows.copy();tops=np.zeros(len(lows),np.float32)
        for r in summary['records']:lows[r['label']]=r['z13_min'];highs[r['label']]=r['z13_max'];tops[r['label']]=r['reference_max']
        mask=a['cls']==cls;lab=np.where(mask,a['stamp_label'],0)
        env=dict(np=np,z13=zz,u=u,lo_l=lows,hi_l=highs,lab_l=lab,lone_c=mask,lo_h=lows,hi_h=highs,lab_h=lab,hill_c=mask)
        exec(code[kind],env)
        exec(code['start'],dict(np=np,z13=zz,zs=zs,lo=lows,lab=lab,mask=mask,protect=a['source_protect'],noise5=5.*sampled['seed']))
        ceiling[mask]=tops[lab[mask]] if cls==5 else ref[mask]+100.
        if cls==5:
            acc[mask]=np.asarray([api['CARVE'].get(i,api['CARVE'][1])[0] for i in range(256)],np.float32)[a['family'][mask]]
            dm[mask]=np.asarray([api['CARVE'].get(i,api['CARVE'][1])[1] for i in range(256)],np.float32)[a['family'][mask]]
        else:acc[mask]=constants['HILL_ACC'];dm[mask]=constants['HILL_D'];k[mask]=constants['HILL_K']
    env=dict(np=np,u=u,k=k,acc=acc,dm=dm,mtn_all=np.ones(count,bool),family=a['family'],fab=sampled['fabric'],coh=a['coherence'],protect=a['source_protect'])
    exec(fabric.source_fabric(paths['source']),env)
    prot=a['source_protect'];zs=np.where(~prot&(zs<np.minimum(ref,.5)),np.minimum(ref,.5),zs).astype(np.float32)
    fields=dict(native_index=idx,cls=a['cls'],stamp_label=a['stamp_label'],source_protect=prot,family=a['family'],
        u_shape=env['u'],k_mult=env['k'],acc_crit_km2=env['acc'],d_mult=env['dm'],z_start=zs,ceiling=ceiling)
    checks['every_field_finite']=all(np.isfinite(v).all() for v in fields.values())
    checks['all_unprotected_u_positive']=bool((env['u'][~prot]>0).all())
    checks['original_protection_terms_and_start_preserved']=bool((env['u'][prot]==0).all() and (k[prot]==1).all() and (acc[prot]==0).all() and (dm[prot]==1).all() and np.array_equal(zs[prot],ref[prot]))
    checks['unprotected_starts_respect_original_floor']=bool((zs[~prot]>=np.minimum(ref[~prot],.5)).all())
    assert all(checks.values()),checks
    dest=report.parent/'CARRAND_RAW_STAMP_PREFIX_v1.npz'
    with dest.open('xb') as f:np.savez_compressed(f,**fields)
    assert dest.stat().st_size<7*1024*1024
    out=report.parent/'CARRAND_RAW_STAMP_PREFIX_v1.json'
    write_new_json(out,dict(passed=True,inputs=cfg['inputs'],checks=checks,slice=cfg['slice'],cells=count,protected_cells=int(prot.sum()),source_extrema_dtype=str(dt),
        lone_cells=int((a['cls']==5).sum()),hill_cells=int((a['cls']==6).sum()),u_min_max=[float(env['u'].min()),float(env['u'].max())],
        z_start_min_max_m=[float(zs.min()),float(zs.max())],ceiling_min_max_m=[float(ceiling.min()),float(ceiling.max())],
        payload=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest)),fresh_stage_c_complete=False,driver_ready=False,
        scope='Actual C29 raw lone/hill equations, whole component extrema, original global seed/fabric, family parameters, protection and starts/ceilings. Regional/fjord/lone/island overrides, passes, final blend/base rise and current datum carry remain.'))
    write_new_json(report,dict(passed=True,checks=checks,control=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))


if __name__=='__main__':
    parser=argparse.ArgumentParser(add_help=False);parser.add_argument('--report',type=Path,required=True);parsed,_=parser.parse_known_args()
    stem=parsed.report.parent.stem if parsed.report.name=='worker.json' else parsed.report.stem
    profile=PKG/'profiles'/(stem+'.json');assert stem.startswith('carrand_raw_stamp_prefix_') and profile.exists()
    local=Path(__file__).parent;seen=set();queue=[Path(__file__)]
    while queue:
        for node in ast.walk(ast.parse(queue.pop().read_text(encoding='utf-8'))):
            names=[node.module] if isinstance(node,ast.ImportFrom) and node.module else [a.name for a in node.names] if isinstance(node,ast.Import) else []
            for name in names:
                child=local/(name.split('.')[0]+'.py')
                if child.exists() and child not in seen:seen.add(child);queue.append(child)
    seen.update(Path(m.__file__) for m in (fabric.seeds,fabric.legacy,families.districts))
    raise SystemExit(run(__file__,profile,lambda report:worker(report,profile),extra_sources=tuple(sorted(seen))))
