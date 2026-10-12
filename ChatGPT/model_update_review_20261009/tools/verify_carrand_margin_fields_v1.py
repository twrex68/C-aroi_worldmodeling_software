"""Independent complete sparse margin arithmetic and earlier Saral replay."""
import ast
from pathlib import Path
import numpy as np
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
from adopt_saral_feature_cuts_v2 import read,arrays
PROFILE=PKG/'profiles/carrand_margin_fields_verified_v1.json'

def worker(report):
    cfg=load_json(PROFILE)
    for k,r in cfg['inputs'].items():assert file_identity(ROOT/r['path'])['sha256']==r['sha256'],k
    ddoc=read(cfg['inputs']['donors']);d=arrays(ddoc['payload']);h,w=ddoc['native_shape'];idx=d['margin_native_index'];yy,xx=np.divmod(idx,w)
    docs=[read(cfg['inputs'][f'part_{i}']) for i in (1,2)];parts=[arrays(p['payload']) for p in docs]
    actual={k:np.concatenate([a[k] for a in parts]) for k in parts[0]};del parts
    checks=dict(complete_exact_membership=np.array_equal(actual['native_index'],idx),exact_holes=np.array_equal(actual['hole_enclosed'],d['hole_enclosed']))
    textures={}
    for name in ('seed','margin','start','warp_y','warp_x'):
        assert read(cfg['inputs'][name+'_verified'])['passed']
        a=arrays(read(cfg['inputs'][name])['payload']);assert np.array_equal(a['native_index'],idx);textures[name]=a['values'];del a
    with np.load(ROOT/cfg['inputs']['district_data']['path'],allow_pickle=False) as f:district=f['district']
    ly=np.clip(np.rint(yy+textures['warp_y']/ddoc['dy_km']),0,h-1).astype(np.int64)
    lx=np.clip(np.rint(xx+textures['warp_x']/ddoc['dx_km']),0,w-1).astype(np.int64)
    bg=district[np.minimum(ly//96,district.shape[0]-1),np.minimum(lx//96,district.shape[1]-1)]
    checks['all_warped_family_lookups_exact']=np.array_equal(bg,actual['district_family_warped'])
    registry={r['range_id']:r for r in read(cfg['inputs']['ranges'])['ranges']}
    ruled={r['range_id']:r for r in read(cfg['inputs']['ruled'])['ranges'] if r['sheet']=='lp'}
    table=d['source_table_row'];owner=d['source_owner'][table];hint=bg==5
    for rid,row in ruled.items():
        if row.get('family_code')==10 and row.get('front_bearing_deg') is not None:
            sel=owner==rid;cy,cx=registry[rid]['centroid_yx'];theta=np.deg2rad(row['front_bearing_deg'])
            hint[sel]|=(yy[sel]-cy)*-np.cos(theta)+(xx[sel]-cx)*np.sin(theta)<0
    hint&=~d['hole_enclosed'];checks['all_hinterland_decisions_exact']=np.array_equal(hint,actual['hinterland'])
    distance=d['range_distance_km'];t=np.clip(distance/150.,0,1);smooth=t*t*(3-2*t)
    u=np.where(hint,.5*(1.-smooth),.3*np.exp(-distance/25.));u=np.where(bg==13,.5*u,u)
    u*=np.where(hint,1.+.30*textures['margin'],1.+.50*textures['margin']);u=np.clip(u,0,None).astype(np.float32)
    checks['all_uplift_values_exact']=np.array_equal(u,actual['u_shape'])
    checks['all_k_acc_dm_values_exact']=all(np.array_equal(actual[k],np.where(hint,*values).astype(np.float32)) for k,values in
        [('k_mult',(.5,2.)),('acc_crit_km2',(16.,12.)),('d_mult',(1.,1.3))])
    ref=np.load(ROOT/cfg['inputs']['reference']['path'],mmap_mode='r',allow_pickle=False);base=np.asarray(ref[yy,xx]).astype(np.float64)
    nearest=d['source_ceiling'][table].astype(np.float64);cap=np.where(np.isfinite(nearest),base+np.where(hint,.6,.35)*(nearest-base),base+300.)
    cap=np.maximum(cap,base+50.).astype(np.float32)
    checks['all_source_ceilings_exact']=np.array_equal(cap,actual['ceiling'])
    start=(base+5.*textures['seed']+15.*textures['start']).astype(np.float32)
    checks['all_source_starts_exact']=np.array_equal(start,actual['z_start'])
    checks['all_source_families_exact']=np.array_equal(d['source_family'][table],actual['family'])
    old=arrays(read(cfg['inputs']['saral_prior'])['payload']);oldidx=old['native_yx'][:,0]*w+old['native_yx'][:,1];pos=np.searchsorted(idx,oldidx)
    checks['every_prior_saral_margin_present']=bool((pos<len(idx)).all() and np.array_equal(idx[pos],oldidx))
    errors={}
    for name in ('u_shape','k_mult','acc_crit_km2','d_mult','z_start','ceiling','family'):
        errors[name]=float(np.max(np.abs(actual[name][pos].astype(float)-old[name].astype(float))))
    checks['prior_saral_source_fields_replayed']=all(v<=(.00025 if k in ('z_start','ceiling') else 2e-6) for k,v in errors.items())
    assert all(checks.values()),checks
    out=report.parent/'CARRAND_MARGIN_FIELDS_VERIFIED_v1.json'
    write_new_json(out,dict(passed=True,inputs=cfg['inputs'],checks=checks,cells=len(idx),prior_saral_maximum_errors=errors,
        ordinary_zero_u_cells=int(((u==0)&~d['hole_enclosed']).sum()),hinterland_cells=int(hint.sum()),
        scope='Independent all-cell C29 margin formulas, source-family/background lookups, fixed donor fields and existing Saral prefix replay. Before enclosed-hole overrides and later source precedence.'))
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
