"""Check retained source fields against actual C29 and D47 source operators."""
import ast
import gc
from pathlib import Path
from types import SimpleNamespace
import numpy as np
from scipy import ndimage as ndi
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
from adopt_saral_feature_cuts_v2 import read,arrays
from build_carrand_contact_island_pass_fields_v1 import apply_islands,MAPPING

PROFILE=PKG/'profiles/carrand_contact_source_finish_verified_v2.json'


def assigns(node,name):
    return isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id==name for a in node.targets for t in ast.walk(a))


def operator_blocks(source,driver):
    tree=ast.parse(source.read_text(encoding='utf-8'));d=ast.parse(driver.read_text(encoding='utf-8'))
    blend=next(n for n in ast.walk(tree) if isinstance(n,ast.If) and any(assigns(c,'blend_mask') for c in n.body))
    rise=None
    for n in ast.walk(tree):
        for _,v in ast.iter_fields(n):
            if not isinstance(v,list):continue
            starts=[i for i,c in enumerate(v) if isinstance(c,ast.AST) and assigns(c,'sbr_dist_km')]
            if not starts:continue
            start=starts[0];end=next(i for i,c in enumerate(v[start:],start) if assigns(c,'lone_target'))
            rise=v[start:end+1]
    assert rise
    guard=next(n for n in ast.walk(d) if assigns(n,'ceil') and ast.unparse(n.value)=='np.where(UM & np.isfinite(ceil), np.maximum(ceil, zs + 1.0), ceil)')
    dom=next(n for n in ast.walk(d) if assigns(n,'dom') and 'DOMAIN_CLS' in ast.unparse(n.value))
    dc=next(n for n in d.body if assigns(n,'DOMAIN_CLS'))
    return (compile(ast.Module([blend],[]),str(source)+'[actual-family-blend]','exec'),
            compile(ast.Module(rise,[]),str(source)+'[actual-stamp-base-rise]','exec'),
            compile(ast.Module([dc,dom,guard],[]),str(driver)+'[actual-domain-ceiling-guard]','exec'))


def cut(inner,outer):return (slice(inner[0]-outer[0],inner[1]-outer[0]),slice(inner[2]-outer[2],inner[3]-outer[2]))


def worker(report):
    cfg=load_json(PROFILE);paths={k:ROOT/r['path'] for k,r in cfg['inputs'].items()}
    for k,p in paths.items():assert file_identity(p)['sha256']==cfg['inputs'][k]['sha256'],k
    docs={k:read(cfg['inputs'][k]) for k in ('support','prefix','island_pass','context','stamp_textures','fields','base_support','provinces')}
    assert all(docs[k]['passed'] for k in ('support','prefix','island_pass','context','stamp_textures','fields','base_support'))
    blend_code,rise_code,guard_code=operator_blocks(paths['source'],paths['driver'])
    dy,dx=docs['provinces']['dy_km'],docs['provinces']['dx_km'];checks={};metrics=[]
    components={r['label']:r for r in docs['support']['components']['inventory_land']['records']}
    for row in docs['fields']['domains']:
        name=row['id'];ib=row['input_bbox'];cb=row['bbox'];core=cut(cb,ib);out=arrays(row['payload'])
        raw=arrays(next(r for r in docs['support']['domains'] if r['id']==name)['payload'])
        before=arrays(next(r for r in docs['island_pass']['domains'] if r['id']==name)['payload'])
        prefix=arrays(next(r for r in docs['prefix']['domains'] if r['id']==name)['payload'])
        seed=arrays(next(r for r in docs['stamp_textures']['domains'] if r['id']==name)['payload'])['seed']
        ctx=next(r for r in docs['context']['domains'] if r['id']==name)
        for island in ctx['islands']:
            if not island['eligible'] or island['contract_cells']<3:continue
            b=island['bbox'];tight=[b[0]-4,b[1]+4,b[2]-4,b[3]+4];sl=cut(tight,ib)
            rr={k:v[sl].copy() if k!='native_bbox' else np.asarray(tight,np.int32) for k,v in raw.items()}
            pp={k:v[sl].copy() if k!='native_bbox' else np.asarray(tight,np.int32) for k,v in prefix.items()}
            independent,_=apply_islands(paths['source'],rr,pp,seed[sl],tight,{'islands':[island]},components,docs['support']['native_shape'])
            mask=rr['inventory_land_label']==island['body']
            checks[name+'_island_'+str(island['body'])+'_independent_crop_exact']=all(np.array_equal(independent[k][mask],before[k][sl][mask]) for k in MAPPING.values() if k!='lem_extra')
            del independent,rr,pp
        passmask=before['pass_col'];upland=(before['upl_type']>0)&~passmask
        minimal=True;copied=True
        for y,x in np.argwhere(passmask):
            ny=int(before['pass_donor_y'][y,x]-ib[0]);nx=int(before['pass_donor_x'][y,x]-ib[2]);d2=(ny-y)**2+(nx-x)**2
            r=int(np.ceil(np.sqrt(d2)));sl=(slice(max(0,y-r),min(upland.shape[0],y+r+1)),slice(max(0,x-r),min(upland.shape[1],x+r+1)))
            py,px=np.nonzero(upland[sl]);py+=sl[0].start;px+=sl[1].start
            minimal &= bool(len(py)>0 and upland[ny,nx] and np.min((py-y)**2+(px-x)**2)==d2)
            copied &= all(before[k][y,x]==before[k][ny,nx] for k in ('u','k','acc_crit_km2','d_mult','family','upl_type','upl_group','upl_mean','upl_peak','ceiling'))
        checks[name+'_independent_pass_nearest_donors']=bool(minimal and copied)
        checks[name+'_original_pass_local_start']=np.array_equal(before['z_start'][passmask],(raw['reference']+5.*seed)[passmask])
        # Execute the source's blend itself, independently of the finishing helper.
        scope=dict(np=np,ndimage=ndi,a=SimpleNamespace(family_blend_km=12.),dy=dy,dx=dx,protect=before['source_protect'],
            mtn_all=np.isin(raw['cls'],(4,5,6)),upl_type=before['upl_type'],acc=before['acc_crit_km2'].copy(),
            dm=before['d_mult'].copy(),k=before['k'].copy(),zs=before['z_start'].copy())
        exec(blend_code,scope)
        for key,dest in (('acc','acc_crit_km2'),('dm','d_mult'),('k','k_mult')):checks[name+'_actual_blend_'+key+'_exact']=np.array_equal(scope[key][core],out[dest])
        blended_start=scope['zs'];del scope;gc.collect()
        srow=next(r for r in docs['base_support']['domains'] if r['id']==name);s=arrays(srow['payload']);shape=s['upland_source'].shape;sl=cut(ib,srow['bbox']);sc=cut(cb,srow['bbox'])
        zs=np.zeros(shape,np.float32);zs[sl]=blended_start;stamp=np.zeros(shape,bool);stamp[sl]=np.isin(raw['cls'],(4,5));lone=np.zeros(shape,bool);lone[sl]=raw['cls']==5
        ceiling=s['ceiling'].copy();target=np.zeros(shape,np.float32);target[sl]=before['lone_target']
        scope=dict(np=np,ndimage=ndi,H=shape[0],W=shape[1],dy=dy,dx=dx,sbr_upland_src=s['upland_source'],sbr_stamp=stamp,lone_c=lone,
            z_rec=s['reference_m'],ceiling=ceiling,zs=zs,lone_target=target,sbr_cfg={'radius_km':10.,'smooth_km':5.,'margin_m':100.})
        expected_protect=(prefix['source_protect'][core]&~before['pass_col'][core]).copy()
        expected_reference=raw['reference'][core].copy()
        del prefix,seed,raw,before,blended_start;gc.collect()
        exec(rise_code,scope)
        for key in ('z_start','ceiling','lone_target'):
            sourcekey='zs' if key=='z_start' else key
            checks[name+'_actual_base_rise_'+key+'_exact']=np.array_equal(scope[sourcekey][sc],out[key])
        checks[name+'_actual_nominal_rise_exact']=np.array_equal(scope['sbr_rise_nom'][sc].astype(np.float32),out['stamp_base_nominal_rise_m'])
        checks[name+'_actual_applied_rise_exact']=np.array_equal(np.where(stamp,scope['sbr_applied'],0.)[sc].astype(np.float32),out['stamp_base_applied_rise_m'])
        del scope,s,zs,stamp,lone,ceiling,target;gc.collect()
        checks[name+'_exact_source_protection_after_pass_release']=np.array_equal(out['protect'],expected_protect)
        checks[name+'_protected_levels_exact']=np.array_equal(out['z_start'][expected_protect],expected_reference[expected_protect])
        checks[name+'_water_never_upland']=not bool(((out['upl_type']>0)&(np.isin(out['cls'],(0,1,2))|(out['legacy_lake_id']>0))).any())
        for component in row['completed_target_lones']:
            count=int((out['lone_stamp_label']==component).sum());r=next(r for r in docs['support']['components']['lone_stamp']['records'] if r['label']==component)
            checks[name+'_target_'+str(component)+'_whole']=count==r['px']
        above=out['z_start']>out['ceiling'];checks[name+'_all_source_order_exceptions_are_released_passes']=not bool((above&~out['pass_col']).any())
        # This isolated actual guard proves the documented stage dependency,
        # not the intervening pre-raise, growth or final fitting.
        scope=dict(np=np,prot=out['protect'],u=out['u_shape'],cls=out['cls'],extra=out['lem_extra'],
            UM=(~out['protect'])&(out['u_shape']>0)&out['lem_extra']&(out['upl_type']>0),ceil=out['ceiling'].astype(float),zs=out['z_start'])
        exec(guard_code,scope)
        checks[name+'_released_passes_in_actual_driver_domain']=bool(scope['dom'][out['pass_col']].all())
        checks[name+'_actual_driver_guard_reconciles_source_exceptions']=bool(np.all(scope['ceil'][above]>=out['z_start'][above]+1.))
        metrics.append(dict(id=name,cells=int(out['cls'].size),pass_source_start_exceptions=int(above.sum()),
            complete_target_lones=row['completed_target_lones'],max_stamp_rise_m=row['max_stamp_rise_m'],planetary_cap_bind_cells=row['planetary_cap_bind_cells']))
        del scope,out,expected_reference,expected_protect;gc.collect()
    passed=all(checks.values());dest=report.parent/'CARRAND_CONTACT_SOURCE_FINISH_VERIFIED_v2.json'
    write_new_json(dest,dict(passed=passed,inputs=cfg['inputs'],checks=checks,measurements=metrics,
        scope='Saved complete-island fields are invariant to surrounding crop; brute local nearest-donor checks validate complete passes; actual C29 blend/base-rise expressions reproduce final source fields exactly. Actual D47 domain/ceiling guard is isolated, not a full driver run. Current lake datum carry, component fits, summit clearance and hydrology remain.'))
    write_new_json(report,dict(passed=passed,checks=checks,verification=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))


if __name__=='__main__':
    roots=(Path(__file__).parent,ROOT/'v3_new_world/modeling/scripts');seen=set();queue=[Path(__file__)]
    while queue:
        for node in ast.walk(ast.parse(queue.pop().read_text(encoding='utf-8'))):
            names=[node.module] if isinstance(node,ast.ImportFrom) and node.module else [a.name for a in node.names] if isinstance(node,ast.Import) else []
            for name in names:
                child=next((r/(name.split('.')[0]+'.py') for r in roots if (r/(name.split('.')[0]+'.py')).exists()),None)
                if child is not None and child not in seen:seen.add(child);queue.append(child)
    raise SystemExit(run(__file__,PROFILE,worker,extra_sources=tuple(sorted(seen))))
