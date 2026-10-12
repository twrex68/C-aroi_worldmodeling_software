"""Independent saved-field checks for the current contact source prefix."""
import ast
from pathlib import Path
import numpy as np
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
from adopt_saral_feature_cuts_v2 import read,arrays

PROFILE=PKG/'profiles/carrand_contact_source_prefix_verified_v1.json'


def worker(report):
    cfg=load_json(PROFILE)
    for k,r in cfg['inputs'].items():assert file_identity(ROOT/r['path'])['sha256']==r['sha256'],k
    docs={k:read(cfg['inputs'][k]) for k in ('support','fields','fjords','families','stamp_textures','membership')}
    checks={};metrics=[];retained=[]
    current=ast.parse((ROOT/cfg['inputs']['source']['path']).read_text(encoding='utf-8'))
    prior=ast.parse((ROOT/cfg['inputs']['previous_source']['path']).read_text(encoding='utf-8'))
    for name in ('_family_warp_field',):
        a=next(n for n in current.body if isinstance(n,ast.FunctionDef) and n.name==name)
        b=next(n for n in prior.body if isinstance(n,ast.FunctionDef) and n.name==name)
        checks[name+'_current_source_exact']=ast.dump(a,include_attributes=False)==ast.dump(b,include_attributes=False)
    for row in docs['fields']['domains']:
        name=row['id'];out=arrays(row['payload']);raw=arrays(next(r for r in docs['support']['domains'] if r['id']==name)['payload'])
        family=arrays(next(r for r in docs['families']['domains'] if r['id']==name)['payload'])
        tex=arrays(next(r for r in docs['stamp_textures']['domains'] if r['id']==name)['payload'])
        m=arrays(next(r for r in docs['membership']['domains'] if r['id']==name)['payload'])
        fj=arrays(next(r for r in docs['fjords']['domains'] if r['id']==name)['payload'])
        cls=raw['cls'];shape=cls.shape;water=np.isin(cls,(0,1,2))|(raw['lake_id']>0)
        protected=((raw['raw_protect']&np.uint8(0xbf))>0)|np.isin(cls,(0,1,2,3))|(raw['lake_id']>0)
        checks[name+'_native_array_shapes']=all(v.shape==shape for k,v in out.items() if k!='native_bbox')
        checks[name+'_original_source_protection_exact']=np.array_equal(protected,out['source_protect'])
        checks[name+'_protected_source_levels_exact']=np.array_equal(out['z_start'][protected],raw['reference'][protected])
        checks[name+'_protected_process_fields_held']=bool(np.all(out['u'][protected]==0) and np.all(out['acc_crit_km2'][protected]==0) and np.all(out['d_mult'][protected]==1) and np.all(out['k'][protected]==1))
        checks[name+'_no_water_upland']=not bool(np.any((out['upl_type']>0)&water))
        for key in ('u','k','acc_crit_km2','d_mult','z_start','lone_target','upl_mean','upl_peak'):
            checks[name+'_'+key+'_finite']=bool(np.isfinite(out[key]).all())
        checks[name+'_upland_target_and_ceiling_order']=bool(np.all(out['upl_peak'][out['upl_type']>0]>=out['upl_mean'][out['upl_type']>0]) and np.array_equal(out['ceiling'][out['upl_type']>0],out['upl_peak'][out['upl_type']>0]))
        expected_type=fj['upl_type'].copy();expected_type[m['eligible_lone_upland']]=2
        checks[name+'_exact_modifier_precedence']=np.array_equal(expected_type,out['upl_type'])
        checks[name+'_fjords_unchanged_by_lone_pass']=all(np.array_equal(v[fj['upl_type']==1],out[k][fj['upl_type']==1]) for k,v in fj.items() if k!='native_bbox')
        errors=[]
        for r in docs['support']['components']['lone_stamp']['records']:
            mask=(raw['lone_stamp_label']==r['label'])&~protected
            if not mask.any():continue
            lo=np.float32(r['z13_min']);hi=np.float32(r['z13_max'])
            p=np.clip((raw['z13'][mask]-lo)/np.maximum(hi-lo,1.),0,1)
            expected=(.15+.85*p**1.5).astype(np.float32)
            fabric_mask=np.isin(family['family'][mask],(1,8,10,11))
            expected[fabric_mask]*=(1.+.12*np.clip(tex['fabric'][mask][fabric_mask],-2,2)*(.5+.5*family['coherence'][mask][fabric_mask]))
            z=(lo+.12*(raw['z13'][mask]-lo)+5.*tex['seed'][mask]).astype(np.float32)
            z=np.maximum(z,np.minimum(raw['reference'][mask],.5))
            errors.append([float(np.max(np.abs(out['u'][mask]-expected))),float(np.max(np.abs(out['z_start'][mask]-z)))])
            checks[name+'_lone_'+str(r['label'])+'_global_ceiling_exact']=bool(np.all(out['ceiling'][mask]==np.float32(r['reference_max'])) and np.all(out['lone_target'][mask]==np.float32(r['reference_max'])))
        maxerr=np.max(errors,axis=0).tolist()
        checks[name+'_independent_lone_equations_exact']=max(maxerr)==0
        checks[name+'_no_unfilled_enclosed_gap']=bool(np.all(out['upl_type'][out['hole_enclosed']]>0))
        metrics.append(dict(id=name,cells=int(cls.size),source_protected_cells=int(protected.sum()),
            active_fjord_cells=int(np.count_nonzero(out['upl_type']==1)),active_lone_upland_cells=int(np.count_nonzero(out['upl_type']==2)),
            independent_lone_uplift_max_error=maxerr[0],independent_lone_start_max_error_m=maxerr[1]))
        retained.append((row,out))
    (ra,a),(rb,b)=retained;ba,bb=ra['bbox'],rb['bbox'];ov=[max(ba[0],bb[0]),min(ba[1],bb[1]),max(ba[2],bb[2]),min(ba[3],bb[3])]
    assert ov[0]<ov[1] and ov[2]<ov[3]
    sa=(slice(ov[0]-ba[0],ov[1]-ba[0]),slice(ov[2]-ba[2],ov[3]-ba[2]))
    sb=(slice(ov[0]-bb[0],ov[1]-bb[0]),slice(ov[2]-bb[2],ov[3]-bb[2]))
    checks['all_independently_saved_overlap_fields_exact']=all(np.array_equal(v[sa],b[k][sb]) for k,v in a.items() if k!='native_bbox')
    passed=all(checks.values())
    out=report.parent/'CARRAND_CONTACT_SOURCE_PREFIX_VERIFIED_v1.json'
    write_new_json(out,dict(passed=passed,checks=checks,inputs=cfg['inputs'],measurements=metrics,overlap_bbox=ov,
        scope='Reopened saved source fields checked for native registration, exact overlap, independent lone start/uplift equations, full-component summits, protected-source values and fjord/lone precedence. These source levels precede current lake datum carry; no completed driver or hydraulic terrain claimed.'))
    write_new_json(report,dict(passed=passed,checks=checks,verification=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))


if __name__=='__main__':
    local=Path(__file__).parent;seen=set();queue=[Path(__file__)]
    while queue:
        for node in ast.walk(ast.parse(queue.pop().read_text(encoding='utf-8'))):
            names=[node.module] if isinstance(node,ast.ImportFrom) and node.module else [a.name for a in node.names] if isinstance(node,ast.Import) else []
            for name in names:
                child=local/(name.split('.')[0]+'.py')
                if child.exists() and child not in seen:seen.add(child);queue.append(child)
    raise SystemExit(run(__file__,PROFILE,worker,extra_sources=tuple(sorted(seen))))
