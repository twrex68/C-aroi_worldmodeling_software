"""C29 range fields through fabric/protection/starts; later hole fill remains."""
import faulthandler
faulthandler.enable(all_threads=True)
import argparse
import ast
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
from carrand_bounded_job_v1 import ROOT, PKG, load_json, file_identity, write_new_json, run
from adopt_saral_feature_cuts_v2 import read, arrays
from inspect_carrand_source_support_v1 import member_crops
import carrand_noise_from_moments_v1 as noise
import build_carrand_families_v1 as families
import build_carrand_fabric_v1 as fabric
import build_carrand_initial_stamps_v2 as stamps
import cearoi_native_geom_v1 as geometry


def source_api(path):
    tree=ast.parse(path.read_text(encoding='utf-8'))
    names={'SEED','NOISE_WL_KM','CARVE'}
    nodes=[n for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id in names for t in n.targets)]
    nodes += [n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='aniso_noise']
    env=dict(np=np,ndimage=ndi);exec(compile(ast.Module(nodes,[]),str(path)+'[range-carving]','exec'),env)
    return env


def worker(report,profile):
    print('range_prefix_worker_started', flush=True)
    cfg=load_json(profile);paths={k:ROOT/r['path'] for k,r in cfg['inputs'].items()}
    for k,p in paths.items():assert file_identity(p)['sha256']==cfg['inputs'][k]['sha256'],k
    registry=read(cfg['inputs']['registry']);pre=read(cfg['inputs']['raw_geometry']);bases=read(cfg['inputs']['bases'])
    assert read(cfg['inputs']['geometry_verified'])['passed'] and bases['passed']
    by_id={r['range_id']:r for r in registry['ranges']};by_base={r['range_id']:r for r in bases['ranges']}
    atlas={r['range_id']:r for r in read(cfg['inputs']['atlas'])['sheets']['lp']['ranges']}
    envelopes=read(cfg['inputs']['v13_report'])['envelopes'];shape=registry['native_shape'];h,w=shape
    native=geometry.NativeTransform.from_json(paths['transform'])
    geom=read(cfg['inputs']['provinces']);px=(geom['dy_km']+geom['dx_km'])/2
    api=source_api(paths['source']);fabric_code=fabric.source_fabric(paths['source']);start_code=stamps.extract_source_blocks(paths['source'])['start']
    z13=np.load(paths['z13'],mmap_mode='r',allow_pickle=False);reference=np.load(paths['reference'],mmap_mode='r',allow_pickle=False)
    with np.load(paths['structure'],allow_pickle=False) as f:coherence=f['coherence'].astype(np.float32)
    lows=np.zeros(bases['components']['n_components']+1,np.float64)
    for r in bases['components']['records']:lows[r['label']]=r['z13_min']
    checks={};rows=[]
    for rawrow in pre['ranges']:
        rid=rawrow['range_id'];rec=by_id[rid];b=rec['bbox'];raw=arrays(rawrow['payload']);base=arrays(by_base[rid]['payload'])
        idx=raw['native_index'];gy,gx=np.divmod(idx,w);ly,lx=gy-b[0],gx-b[2];count=len(idx)
        assert np.array_equal(idx,base['native_index'])
        del raw['q'],raw['p']
        sampled={};replays={}
        for name,normal,statskey,member,block in [('seed','value','noise','seed_noise',8),('fabric','unit','fabric_noise','fabric_clipped_2',4)]:
            prior=read(cfg['inputs'][name+'_reference']);stats=prior[statskey]
            assert all(c['passed'] for c in prior['checks'])
            boxes=[b]+[r['bbox'] for r in prior['windows']]
            vals,measure=noise.sample(shape,boxes,stats,normal,block)
            errs=[]
            for val,r in zip(vals[1:],prior['windows']):
                expected=arrays(r['payload'])[member]
                if name=='fabric':val=np.clip(val,-2,2)
                errs.append(float(np.max(np.abs(val-expected))))
            sampled[name]=vals[0][ly,lx].copy();del vals
            checks[f'range_{rid}_{name}_prior_windows_replayed']=max(errs)<=2e-6
            replays[name]=dict(maximum_error=max(errs),sampling=measure)
        family=rec['family_code'];cv=api['CARVE'].get(family,api['CARVE'][1])
        k=np.full(count,cv[5],np.float32)
        if cv[2]>0:
            axis=float(atlas.get(rid,{}).get('axis_bearing_deg',0.))
            bearing={'across':axis+90.,'along':axis}.get(cv[4],axis)
            nz=api['aniso_noise']((b[1]-b[0],b[3]-b[2]),bearing,api['NOISE_WL_KM']/px,cv[3] if cv[4]!='none' else 1.,
                noise.base.seeds.rng(api['SEED'],'lp','uplift_field_v2','carve',rid))
            k*=(1.+cv[2]*np.clip(nz[ly,lx],-2,2)).astype(np.float32);del nz
        bits=member_crops(paths['aux'],'protect',[b])[0][ly,lx]
        lake=member_crops(paths['partition'],'lake_id',[b])[0][ly,lx]
        protect=((bits&np.uint8(0xbf))>0)|(lake>0)
        env=dict(np=np,u=raw['raw_u_shape'].copy(),k=k,acc=np.full(count,cv[0],np.float32),dm=np.full(count,cv[1],np.float32),
            mtn_all=np.ones(count,bool),family=np.full(count,family,np.uint8),fab=sampled['fabric'],
            coh=np.clip(families.block_lookup(coherence,gy,gx),0,1),protect=protect)
        exec(fabric_code,env)
        ref=np.array(reference[gy,gx]);zz=np.array(z13[gy,gx]);zs=ref.copy()
        exec(start_code,dict(np=np,z13=zz,zs=zs,lo=lows,lab=base['range_stamp_label'],mask=np.ones(count,bool),protect=protect,noise5=5.*sampled['seed']))
        lat,_=native.latlon(gy.astype(np.float64),gx.astype(np.float64))
        tp=1.-.15*np.clip((lat-55.)/(84.9-55.),0,1)-.15*np.clip((-lat-60.)/(75.-60.),0,1)
        ceiling=(np.float32(envelopes[str(rid)])*tp).astype(np.float32)
        zs=np.where(~protect&(zs<np.minimum(ref,.5)),np.minimum(ref,.5),zs).astype(np.float32)
        fields=dict(native_index=idx,u_shape=env['u'],k_mult=env['k'],acc_crit_km2=env['acc'],d_mult=env['dm'],
            family=env['family'],z_start=zs,ceiling=ceiling,source_protect=protect,range_stamp_label=base['range_stamp_label'])
        checks[f'range_{rid}_all_numeric_fields_finite']=all(np.isfinite(v).all() for v in fields.values())
        checks[f'range_{rid}_unprotected_u_positive']=bool((fields['u_shape'][~protect]>0).all())
        checks[f'range_{rid}_protected_source_terms_exact']=bool((fields['u_shape'][protect]==0).all() and
            (fields['k_mult'][protect]==1).all() and (fields['acc_crit_km2'][protect]==0).all() and
            (fields['d_mult'][protect]==1).all() and np.array_equal(zs[protect],ref[protect]))
        assert all(checks.values()),checks
        dest=report.parent/f'RANGE_{rid:02d}_SOURCE_PREFIX_v1.npz'
        with dest.open('xb') as f:np.savez_compressed(f,**fields)
        rows.append(dict(range_id=rid,cells=count,protected_cells=int(protect.sum()),replay=replays,
            u_min_max=[float(env['u'].min()),float(env['u'].max())],start_min_max_m=[float(zs.min()),float(zs.max())],
            ceiling_min_max_m=[float(ceiling.min()),float(ceiling.max())],
            payload=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
        del raw,base,fields,env,sampled,k,zs,ceiling,ref,zz
    dest=report.parent/'CARRAND_RANGE_SOURCE_PREFIX_v1.json'
    write_new_json(dest,dict(passed=True,inputs=cfg['inputs'],checks=checks,ranges=rows,
        source_stage='C29 immediately before ordinary margins and enclosed-hole smoothing',fresh_stage_c_complete=False,driver_ready=False,
        scope='Whole native range source geometry, original complete-rectangle anisotropic noise, verified global seed/fabric moments, protected terms, full class-component starts and original latitude-tapered ceilings. Hole smoothing, base rise, current datum carry and final source/driver integration remain.'))
    write_new_json(report,dict(passed=True,checks=checks,control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))


if __name__=='__main__':
    parser=argparse.ArgumentParser(add_help=False);parser.add_argument('--report',type=Path,required=True);parsed,_=parser.parse_known_args()
    stem=parsed.report.parent.stem if parsed.report.name=='worker.json' else parsed.report.stem
    profile=PKG/'profiles'/(stem+'.json');assert stem.startswith('carrand_range_prefix_') and profile.exists()
    local=Path(__file__).parent;seen=set();queue=[Path(__file__)]
    while queue:
        for node in ast.walk(ast.parse(queue.pop().read_text(encoding='utf-8'))):
            names=[node.module] if isinstance(node,ast.ImportFrom) and node.module else [a.name for a in node.names] if isinstance(node,ast.Import) else []
            for name in names:
                child=local/(name.split('.')[0]+'.py')
                if child.exists() and child not in seen:seen.add(child);queue.append(child)
    seen.update(Path(m.__file__) for m in (noise.base.seeds,geometry,families.districts))
    raise SystemExit(run(__file__,profile,lambda report:worker(report,profile),extra_sources=tuple(sorted(seen))))
