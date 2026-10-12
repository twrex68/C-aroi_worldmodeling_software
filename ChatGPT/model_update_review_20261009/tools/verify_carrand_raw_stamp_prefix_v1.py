"""Independently recompute every raw field from original complete-component data."""
import faulthandler
faulthandler.enable(all_threads=True)
import ast
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
from adopt_saral_feature_cuts_v2 import read,arrays
import build_carrand_families_v1 as families
PROFILE=PKG/'profiles/carrand_raw_stamp_prefix_verified_v1.json'


def worker(report):
    cfg=load_json(PROFILE);paths={k:ROOT/r['path'] for k,r in cfg['inputs'].items()}
    for k,p in paths.items():assert file_identity(p)['sha256']==cfg['inputs'][k]['sha256'],k
    fam=read(cfg['inputs']['families']);raw=read(cfg['inputs']['stamps']);a=arrays(fam['payload']);idx=a['native_index'];h,w=fam['native_shape'];yy,xx=np.divmod(idx,w)
    zz=np.load(paths['z13'],mmap_mode='r',allow_pickle=False)[yy,xx];ref=np.load(paths['reference'],mmap_mode='r',allow_pickle=False)[yy,xx]
    base=np.empty(len(idx),np.float32);peak=base.copy();maximum=base.copy();checks={}
    for key,code in (('lone',5),('hill',6)):
        m=a['cls']==code;lab=a['stamp_label'][m];summary=raw['stamps'][key]['components'];ids=np.arange(summary['n_components']+1)
        lows=ndi.minimum(zz[m],lab,ids);highs=ndi.maximum(zz[m],lab,ids);tops=ndi.maximum(ref[m],lab,ids)
        assert lows.dtype==zz.dtype==np.float32
        for r in summary['records']:
            assert float(lows[r['label']])==r['z13_min'] and float(highs[r['label']])==r['z13_max'] and float(tops[r['label']])==r['reference_max']
        base[m]=lows[lab];maximum[m]=highs[lab];peak[m]=tops[lab]
        checks[key+'_full_original_extrema_recomputed']=True
    textures={}
    for key in ('seed','fabric'):
        r=read(cfg['inputs'][key])['payload'];assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
        with np.load(ROOT/r['path'],allow_pickle=False) as f:
            assert np.array_equal(f['native_index'],idx);textures[key]=f['values']
    api=families.source_api(paths['source']);cv=api['CARVE'];offset=0;notes=dict(raw_starts_above_ceiling=0,unprotected_starts_above_ceiling=0,unprotected_negative_ceiling=0,protected_cells=0)
    ranges={};errors={}
    for part in range(1,5):
        doc=read(cfg['inputs'][f'part_{part}']);v=arrays(doc['payload']);lo,hi=doc['slice'];sl=slice(lo,hi);assert lo==offset;offset=hi
        assert np.array_equal(v['native_index'],idx[sl]);cls=a['cls'][sl];family=a['family'][sl];prot=a['source_protect'][sl];low=base[sl];z=zz[sl];r=ref[sl]
        p=np.clip((z-low)/np.maximum(maximum[sl]-low,1.),0,1);lone=cls==5
        u=np.empty(len(p),np.float32);u[lone]=.15+.85*p[lone]**1.5;u[~lone]=.3*(.15+.85*p[~lone])
        fm=np.isin(family,(1,8,10,11));u[fm]*=1.+.12*np.clip(textures['fabric'][sl][fm],-2,2)*(.5+.5*a['coherence'][sl][fm]);u=np.clip(u,0,None);u[prot]=0
        k=np.where(lone,1.,2.).astype(np.float32);k[prot]=1.
        acc=np.asarray([cv.get(int(f),cv[1])[0] if is_lone else 10. for f,is_lone in zip(family,lone)],np.float32);acc[prot]=0.
        dm=np.asarray([cv.get(int(f),cv[1])[1] if is_lone else 1.3 for f,is_lone in zip(family,lone)],np.float32);dm[prot]=1.
        zs=r.copy();zs[~prot]=low[~prot]+.12*(z[~prot]-low[~prot])+5.*textures['seed'][sl][~prot]
        zs=np.where(~prot&(zs<np.minimum(r,.5)),np.minimum(r,.5),zs).astype(np.float32)
        ceil=np.where(lone,peak[sl],r+100.).astype(np.float32)
        expected=dict(u_shape=u,k_mult=k,acc_crit_km2=acc,d_mult=dm,z_start=zs,ceiling=ceil)
        for key,value in expected.items():
            err=float(np.max(np.abs(value-v[key])));errors[key]=max(errors.get(key,0.),err)
            checks[f'part_{part}_{key}_every_value_exact']=np.array_equal(value,v[key])
            bounds=[float(value.min()),float(value.max())]
            ranges[key]=[min(ranges.get(key,bounds)[0],bounds[0]),max(ranges.get(key,bounds)[1],bounds[1])]
        checks[f'part_{part}_membership_labels_family_protection_exact']=all(np.array_equal(v[key],a[key][sl]) for key in ('native_index','cls','stamp_label','source_protect','family'))
        notes['raw_starts_above_ceiling']+=int((zs>ceil).sum());notes['unprotected_starts_above_ceiling']+=int(((zs>ceil)&~prot).sum())
        notes['unprotected_negative_ceiling']+=int(((ceil<0)&~prot).sum());notes['protected_cells']+=int(prot.sum())
        assert all(checks.values()),checks
    checks['all_1349448_raw_stamp_cells_checked_once']=offset==len(idx)==1349448
    assert all(checks.values()),checks
    out=report.parent/'CARRAND_RAW_STAMP_PREFIX_VERIFIED_v1.json'
    write_new_json(out,dict(passed=True,inputs=cfg['inputs'],checks=checks,cells=len(idx),maximum_absolute_errors=errors,field_min_max=ranges,diagnostics=notes,
        scope='Every saved raw field independently recomputed using fresh complete-component extrema from the original z13/reference arrays. Existing source protection and original floor/ceiling behavior retained; these raw prefixes are not final terrain.'))
    write_new_json(report,dict(passed=True,checks=checks,control=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))


if __name__=='__main__':
    local=Path(__file__).parent;seen=set();queue=[Path(__file__)]
    while queue:
        for node in ast.walk(ast.parse(queue.pop().read_text(encoding='utf-8'))):
            names=[node.module] if isinstance(node,ast.ImportFrom) and node.module else [a.name for a in node.names] if isinstance(node,ast.Import) else []
            for name in names:
                child=local/(name.split('.')[0]+'.py')
                if child.exists() and child not in seen:seen.add(child);queue.append(child)
    raise SystemExit(run(__file__,PROFILE,worker,extra_sources=tuple(sorted(seen))))
