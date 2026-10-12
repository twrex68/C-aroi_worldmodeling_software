"""Evaluate fresh C29 stamp/fabric/start and fjord source fields for contact domains.

Whole-component reductions and global textures are supplied as verified inputs.
Later lone/island/pass rules, blending, base rise and current datum carry remain.
"""
import ast
import io
from pathlib import Path
import numpy as np
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
from adopt_saral_feature_cuts_v2 import read,arrays
import build_carrand_initial_stamps_v2 as initial
import build_carrand_fabric_v1 as fabric
import build_carrand_fjord_fields_v1 as fjord
import build_carrand_families_v1 as family

PROFILE=PKG/'profiles/carrand_contact_fjord_fields_v1.json'


def constants(path):
    tree=ast.parse(path.read_text(encoding='utf-8'))
    names={'HILL_ACC','HILL_D','HILL_K','FJ_MEAN','FJ_PEAK'}
    nodes=[n for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id in names for
            target in n.targets for t in ast.walk(target))]
    scope={};exec(compile(ast.Module(nodes,[]),str(path)+'[source-constants]','exec'),scope)
    assert names.issubset(scope)
    return {k:scope[k] for k in names}


def worker(report):
    cfg=load_json(PROFILE);paths={k:ROOT/r['path'] for k,r in cfg['inputs'].items()}
    for k,p in paths.items():assert file_identity(p)['sha256']==cfg['inputs'][k]['sha256'],k
    docs={k:read(cfg['inputs'][k]) for k in ('support','families','holes','stamp_textures','upland_textures','geometry')}
    assert all(d['passed'] for d in docs.values())
    blocks=initial.extract_source_blocks(paths['source']);fabric_code=fabric.source_fabric(paths['source'])
    fjord_code=fjord.equations(paths['source']);api=family.source_api(paths['source']);c=constants(paths['source'])
    assert max(c['FJ_PEAK'])==2500.
    checks={};outputs=[];records=[]
    for win in docs['support']['domains']:
        name=win['id'];raw=arrays(win['payload'])
        f={key:arrays(next(r for r in docs[key]['domains'] if r['id']==name)['payload']) for
           key in ('families','holes','stamp_textures','upland_textures','geometry')}
        cls=raw['cls'];z13=raw['z13'];ref=raw['reference'];lid=raw['lake_id'];shape=cls.shape
        prot=((raw['raw_protect']&np.uint8(0xbf))>0)|np.isin(cls,(0,1,2,3))|(lid>0)
        lone=cls==5;hill=cls==6;stamps=np.isin(cls,(4,5,6));hole=f['holes']['hole_enclosed'];geo=f['geometry'];fj=geo['eligible_fjord']
        # The margin branch's only local writes can be to holes (no ranges or
        # class-11 cells here). Every such field is subsequently overwritten
        # by the real fjord branch. Do not use this specialization elsewhere.
        checks[name+'_no_range_or_margin_cells']=not np.any(np.isin(cls,(4,11)))
        checks[name+'_all_holes_overwritten_by_fjord']=not np.any(hole&~fj)
        assert checks[name+'_no_range_or_margin_cells'] and checks[name+'_all_holes_overwritten_by_fjord'], {
            'domain':name,'unresolved_holes':int(np.count_nonzero(hole&~fj))}
        u=np.zeros(shape,np.float32);k=np.ones(shape,np.float32);acc=np.zeros(shape,np.float32);dm=np.ones(shape,np.float32)
        zs=ref.copy();ceiling=np.full(shape,np.inf,np.float32);noise5=5.*f['stamp_textures']['seed']
        for kind,code in (('lone_stamp',5),('hill_stamp',6)):
            mask=cls==code;lab=raw[kind+'_label'];stats=docs['support']['components'][kind]
            lo=np.zeros(stats['n_components']+1,np.float32);hi=lo.copy();top=lo.copy()
            for r in stats['records']:lo[r['label']]=r['z13_min'];hi[r['label']]=r['z13_max'];top[r['label']]=r['reference_max']
            scope=dict(np=np,z13=z13,u=u,lo_l=lo,hi_l=hi,lab_l=lab,lone_c=mask,lo_h=lo,hi_h=hi,lab_h=lab,hill_c=mask)
            exec(blocks['lone' if code==5 else 'hill'],scope)
            exec(blocks['start'],dict(np=np,z13=z13,zs=zs,lo=lo,lab=lab,mask=mask,protect=prot,noise5=noise5))
            ceiling[mask]=top[lab[mask]] if code==5 else ref[mask]+100.
            if code==5:
                checks[name+'_all_lone_summits_above_fjord_bound']=bool(np.all(top[lab[mask]]>max(c['FJ_PEAK'])))
        fam=f['families']['family'].copy()
        acc[lone]=np.array([api['CARVE'].get(i,api['CARVE'][1])[0] for i in range(256)],np.float32)[fam[lone]]
        dm[lone]=np.array([api['CARVE'].get(i,api['CARVE'][1])[1] for i in range(256)],np.float32)[fam[lone]]
        acc[hill]=c['HILL_ACC'];dm[hill]=c['HILL_D'];k[hill]=c['HILL_K']
        scope=dict(np=np,mtn_all=stamps,family=fam,fab=f['stamp_textures']['fabric'],coh=f['families']['coherence'],
                   u=u,k=k,acc=acc,dm=dm,protect=prot)
        exec(fabric_code,scope);u=scope['u']
        land=~np.isin(cls,(0,1,2))&(lid==0)&~prot
        zs=np.where(land&(zs<np.minimum(ref,.5)),np.minimum(ref,.5),zs).astype(np.float32)
        out=dict(u=u,k=k,acc_crit_km2=acc,d_mult=dm,family=fam,z_start=zs,ceiling=ceiling,
            source_protect=prot,glacial=f['families']['glacial'],lone_target=np.where(lone,ceiling,0.).astype(np.float32),
            upl_type=np.zeros(shape,np.uint8),upl_group=np.zeros(shape,np.int32),upl_mean=np.zeros(shape,np.float32),upl_peak=np.zeros(shape,np.float32),
            hole_enclosed=hole,lem_extra=hole&(cls==12),pass_col=np.zeros(shape,bool),native_bbox=np.asarray(win['bbox'],np.int32))
        mapping={'u':'u','k':'k','acc':'acc_crit_km2','dm':'d_mult','family':'family','zs':'z_start','ceiling':'ceiling','upl_type':'upl_type','upl_group':'upl_group','upl_mean':'upl_mean','upl_peak':'upl_peak'}
        before={key:out[key][~fj].copy() for key in mapping.values()}
        def unit_noise(km,key):
            assert (km,key) in ((25.,'fjord'),(20.,'fjord_k'))
            return f['upland_textures'][key]
        scope=dict(np=np,reg9=geo['region'],tt9=geo['t'],ww9=geo['w'],cls=cls,
            free_=~prot&~np.isin(cls,(0,1,2,4,5))&(lid==0),FJ_MEAN=c['FJ_MEAN'],FJ_PEAK=c['FJ_PEAK'],
            dwat=geo['water_distance_km'],st_=geo['stamp_density_normalized'],unit_noise=unit_noise,CARVE=api['CARVE'],z_rec=ref,noise5=noise5)
        scope.update({key:out[value] for key,value in mapping.items()});exec(fjord_code,scope)
        checks[name+'_actual_fjord_eligibility_exact']=np.array_equal(scope['fj'],fj)
        checks[name+'_outside_fjord_unchanged']=all(np.array_equal(out[key][~fj],value) for key,value in before.items())
        checks[name+'_protected_start_and_u_preserved']=np.array_equal(out['z_start'][prot],ref[prot]) and not np.any(out['u'][prot])
        checks[name+'_fjord_mean_peak_order']=bool(np.all(out['upl_peak'][fj]>=out['upl_mean'][fj]))
        checks[name+'_all_active_fields_finite']=all(np.isfinite(out[key][fj]).all() for key in mapping.values())
        outputs.append(out)
        records.append(dict(id=name,bbox=win['bbox'],fjord_cells=int(fj.sum()),overwritten_holes=int(hole.sum()),
            fjord_mean_target_m=[float(out['upl_mean'][fj].min()),float(out['upl_mean'][fj].max())],
            fjord_peak_target_m=[float(out['upl_peak'][fj].min()),float(out['upl_peak'][fj].max())]))
    assert all(checks.values()),checks
    encoded=[]
    for out in outputs:
        buf=io.BytesIO();np.savez_compressed(buf,**out);encoded.append(buf.getvalue())
    assert sum(map(len,encoded))<7*1024*1024,'Source field output exceeds bounded allowance'
    for rec,data in zip(records,encoded):
        dest=report.parent/(rec['id']+'_before_lone_fields_v1.npz')
        with dest.open('xb') as f:f.write(data)
        rec['payload']=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))
    out=report.parent/'CARRAND_CONTACT_BEFORE_LONE_FIELDS_v1.json'
    write_new_json(out,dict(passed=True,checks=checks,inputs=cfg['inputs'],domains=records,current_source_complete=False,
        scope='Actual C29 stamp/fabric/seeded-start and fjord source equations evaluated with full-component extrema and native-global textures. All local margin writes are proven overwritten by fjord assignments. Lone/island/pass rules, source blending/base-rise and current datum carry remain; do not pass this prefix to the terrain driver.'))
    write_new_json(report,dict(passed=True,checks=checks,control=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))


if __name__=='__main__':
    local=Path(__file__).parent;seen=set();queue=[Path(__file__)]
    while queue:
        for node in ast.walk(ast.parse(queue.pop().read_text(encoding='utf-8'))):
            names=[node.module] if isinstance(node,ast.ImportFrom) and node.module else [a.name for a in node.names] if isinstance(node,ast.Import) else []
            for name in names:
                child=local/(name.split('.')[0]+'.py')
                if child.exists() and child not in seen:seen.add(child);queue.append(child)
    seen.update((Path(fabric.legacy.__file__),Path(fabric.seeds.__file__),Path(family.districts.__file__)))
    raise SystemExit(run(__file__,PROFILE,worker,extra_sources=tuple(sorted(seen))))
