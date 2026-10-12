"""C29 fjord numerical assignments over complete initial source membership."""
import faulthandler
faulthandler.enable(all_threads=True)
import argparse
import ast
from pathlib import Path
import numpy as np
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
from adopt_saral_feature_cuts_v2 import read,arrays
import carrand_fjord_sparse_v1 as sparse
import carrand_fjord_source_v1 as geometry
import build_carrand_fjord_fields_v1 as source_fields
from build_carrand_contact_fjord_fields_v1 import constants


def worker(report,profile):
    cfg=load_json(profile);paths={k:ROOT/r['path'] for k,r in cfg['inputs'].items()}
    for k,p in paths.items():assert file_identity(p)['sha256']==cfg['inputs'][k]['sha256'],k
    doc=read(cfg['inputs']['support']);assert read(cfg['inputs']['support_verified'])['passed']
    h,w=doc['native_shape'];lo,hi=cfg['slice'];idx=sparse.indices(doc,lo,hi);yy,xx=np.divmod(idx,w);n=len(idx);checks={}
    seed=sparse.noise_points([h,w],idx,read(cfg['inputs']['seed_reference'])['noise'],'value')
    stats=read(cfg['inputs']['fjord_noise'])['noise'];noise1=sparse.noise_points([h,w],idx,stats['fjord'],'unit');noise_k=sparse.noise_points([h,w],idx,stats['fjord_k'],'unit')
    g=read(cfg['inputs']['provinces']);dy,dx=g['dy_km'],g['dx_km'];gy,gx=geometry.metric_rows(paths['transform'],paths['erosion_metric'],[h,w])
    coord=sparse.coordinate_t(doc['axis'],gy,gx,idx,w);weight=sparse.taper(doc,idx,dy,dx)
    dwat,water_proof,donor=sparse.water_geometry(doc,idx,gy,gx);del donor
    dens,peak=sparse.density(paths['partition'],[h,w],idx,doc['stamp_density_sigma_px']);checks['whole_native_density_max_exact']=peak==doc['stamp_density_global_max']
    dens/=max(peak,1e-6)
    ref=np.load(paths['reference'],mmap_mode='r',allow_pickle=False)[yy,xx]
    raw=read(cfg['inputs']['raw_stamps']);hill=arrays(raw['stamps']['hill']['payload'])['native_index'];pos=np.searchsorted(hill,idx);is_hill=pos<len(hill);is_hill[is_hill]&=hill[pos[is_hill]]==idx[is_hill]
    cls=np.where(is_hill,6,12).astype(np.uint8);assert set(doc['eligible_classes'])=={'6','12'}
    api=source_fields.families.source_api(paths['source']);c=constants(paths['source'])
    def unit_noise(km,key):
        assert (km,key) in ((25.,'fjord'),(20.,'fjord_k'))
        return noise1 if key=='fjord' else noise_k
    scope=dict(np=np,reg9=np.ones(n,np.uint8),tt9=coord,ww9=weight,cls=cls,free_=np.ones(n,bool),FJ_MEAN=c['FJ_MEAN'],FJ_PEAK=c['FJ_PEAK'],
        dwat=dwat,st_=dens,unit_noise=unit_noise,CARVE=api['CARVE'],z_rec=ref,noise5=5.*seed)
    for key in ('u','k','acc','dm','zs','ceiling','upl_mean','upl_peak'):scope[key]=np.full(n,np.nan,np.float32)
    for key,dtype in (('family',np.uint8),('upl_type',np.uint8),('upl_group',np.int32)):scope[key]=np.zeros(n,dtype)
    exec(source_fields.equations(paths['source']),scope)
    fields=dict(native_index=idx,u_shape=scope['u'],k_mult=scope['k'],z_start=scope['zs'],upl_group=scope['upl_group'],upl_mean=scope['upl_mean'],upl_peak=scope['upl_peak'])
    checks['actual_source_eligibility_everywhere']=bool(scope['fj'].all())
    checks['constant_source_assignments_exact']=bool((scope['family']==8).all() and (scope['upl_type']==1).all() and (scope['acc']==api['CARVE'][8][0]).all() and (scope['dm']==api['CARVE'][8][1]).all())
    checks['ceiling_exact_alias_of_upl_peak']=np.array_equal(scope['ceiling'],scope['upl_peak'])
    checks['every_numeric_field_finite']=all(np.isfinite(v).all() for v in fields.values())
    checks['all_u_positive_and_targets_ordered']=bool((scope['u']>0).all() and (scope['upl_peak']>=scope['upl_mean']).all())
    witnesses=[];mapping=dict(u_shape='u',k_mult='k',z_start='z_start',upl_group='upl_group',upl_mean='upl_mean',upl_peak='upl_peak')
    for row in read(cfg['inputs']['previous_fields'])['domains']:
        b=row['bbox'];sel=(yy>=b[0])&(yy<b[1])&(xx>=b[2])&(xx<b[3]);count=int(sel.sum())
        if count:
            old=arrays(row['payload']);errs={key:float(np.max(np.abs(fields[key][sel]-old[member][yy[sel]-b[0],xx[sel]-b[2]]))) for key,member in mapping.items()}
            checks[row['id']+'_previous_fjord_fields_exact']=max(errs.values())==0.;witnesses.append(dict(id=row['id'],cells=count,maximum_errors=errs))
    assert all(checks.values()),checks
    dest=report.parent/'CARRAND_FJORD_NUMERIC_v1.npz'
    with dest.open('xb') as f:np.savez_compressed(f,**fields)
    assert dest.stat().st_size<7*1024*1024
    out=report.parent/'CARRAND_FJORD_NUMERIC_v1.json'
    write_new_json(out,dict(passed=True,inputs=cfg['inputs'],checks=checks,slice=cfg['slice'],cells=n,lone_summit_overrides_included=False,
        constants=dict(family=8,upl_type=1,acc_crit_km2=api['CARVE'][8][0],d_mult=api['CARVE'][8][1],source_protect=False),aliases=dict(ceiling='upl_peak'),
        field_min_max={key:[float(v.min()),float(v.max())] for key,v in fields.items() if key!='native_index'},water_context=water_proof,prior_witnesses=witnesses,
        payload=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest)),source_complete=False,driver_ready=False,
        scope='Exact initial fjord assignments at every point in this declared ordinal batch of complete source membership. Whole-region axis and global normalization retained. Constants/alias explicitly reconstruct omitted redundant fields. Whole-component lone-summit overrides and later source operations remain.'))
    write_new_json(report,dict(passed=True,checks=checks,control=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))


if __name__=='__main__':
    parser=argparse.ArgumentParser(add_help=False);parser.add_argument('--report',type=Path,required=True);parsed,_=parser.parse_known_args()
    stem=parsed.report.parent.stem if parsed.report.name=='worker.json' else parsed.report.stem
    profile=PKG/'profiles'/(stem+'.json');assert stem.startswith('carrand_fjord_numeric_') and profile.exists()
    roots=(Path(__file__).parent,ROOT/'v3_new_world/modeling/scripts');seen=set();queue=[Path(__file__)]
    while queue:
        for node in ast.walk(ast.parse(queue.pop().read_text(encoding='utf-8'))):
            names=[node.module] if isinstance(node,ast.ImportFrom) and node.module else [a.name for a in node.names] if isinstance(node,ast.Import) else []
            for name in names:
                child=next((r/(name.split('.')[0]+'.py') for r in roots if (r/(name.split('.')[0]+'.py')).exists()),None)
                if child is not None and child not in seen:seen.add(child);queue.append(child)
    raise SystemExit(run(__file__,profile,lambda report:worker(report,profile),extra_sources=tuple(sorted(seen))))
