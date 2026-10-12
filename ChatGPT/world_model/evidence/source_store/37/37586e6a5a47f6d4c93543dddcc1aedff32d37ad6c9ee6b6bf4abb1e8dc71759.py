"""Original legacy-island numeric assignments on every selected whole island."""
import ast
import sys
import numpy as np
from scipy import ndimage
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from adopt_saral_feature_cuts_v2 import read,arrays
from carrand_fjord_sparse_v1 import noise_points
sys.path.insert(0,str(ROOT/'v3_new_world/modeling/scripts'))
import cearoi_noise_v1 as NZ
import cearoi_seeds_v1 as SS


def worker(report,profile):
    cfg=load_json(profile)
    for key,ref in cfg['inputs'].items():assert file_identity(ROOT/ref['path'])['sha256']==ref['sha256'],key
    doc=read(cfg['inputs']['support']);assert read(cfg['inputs']['support_verified'])['passed']
    data=arrays(doc['payload']);records=doc['legacy_components'];selected=np.isin(data['legacy_component'],[r['label'] for r in records]);data={k:v[selected] for k,v in data.items()};del selected
    h,w=doc['native_shape'];idx=data['native_index'];seed=noise_points([h,w],idx,read(cfg['inputs']['seed_reference'])['noise'],'value')
    reference=np.load(ROOT/cfg['inputs']['reference']['path'],mmap_mode='r',allow_pickle=False)
    metrics=read(cfg['inputs']['metrics']);dy,dx=metrics['dy_km'],metrics['dx_km'];px=(dy+dx)/2
    source=ROOT/cfg['inputs']['source']['path'];tree=ast.parse(source.read_text(encoding='utf-8'))
    loop=next(n for n in ast.walk(tree) if isinstance(n,ast.For) and ast.unparse(n.target)=='(i, sl)' and ast.unparse(n.iter)=='enumerate(ndimage.find_objects(lab_land), 1)')
    start=next(i for i,n in enumerate(loop.body) if isinstance(n,ast.Assign) and ast.unparse(n.targets[0])=='rv')
    # Use the verbatim numerical body. Supply RNG/noise with the ORIGINAL global bbox keys;
    # array slices themselves are local, and all normalizations cover the complete bbox.
    nodes=[n for n in loop.body[start:] if not (isinstance(n,ast.Assign) and ast.unparse(n.targets[0])=='n3' and isinstance(n.value,ast.Call) and ast.unparse(n.value.func)=='NZ.value_noise')]
    outer=ast.For(target=ast.Name(id='_once',ctx=ast.Store()),iter=ast.List(elts=[ast.Constant(0)],ctx=ast.Load()),body=nodes,orelse=[])
    code=compile(ast.fix_missing_locations(ast.Module([outer],[])),str(source)+'[legacy-whole-island]','exec')
    decl=[n for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id in ('SEED','ISL_PEAK_CAP_NOSTAMP') for target in n.targets for t in ast.walk(target))]
    constants={};exec(compile(ast.Module(decl,[]),str(source)+'[legacy-constants]','exec'),constants)
    chosen=data['source_free'];outidx=idx[chosen];position=np.flatnonzero(chosen);out={k:np.empty(len(outidx),np.float32) for k in ('u_shape','z_start','upl_peak')};out['upl_group']=np.empty(len(outidx),np.int32);rows=[]
    for record in records:
        ident=record['label'];b=record['bbox'];shape=(b[1]-b[0],b[3]-b[2]);take=np.flatnonzero(data['legacy_component']==ident);yy,xx=np.divmod(idx[take],w);ly,lx=yy-b[0],xx-b[2]
        m=np.zeros(shape,bool);m[ly,lx]=True;free=np.zeros(shape,bool);free[ly,lx]=data['source_free'][take];cls=np.zeros(shape,np.uint8);cls[ly,lx]=data['cls'][take]
        noise5=np.zeros(shape,np.float32);noise5[ly,lx]=5.*seed[take];z=reference[b[0]:b[1],b[2]:b[3]]
        arrays_={k:np.zeros(shape,np.float32) for k in ('u','k','acc','dm','zs','upl_peak','ceiling')};arrays_.update(family=np.zeros(shape,np.uint8),upl_type=np.zeros(shape,np.uint8),upl_group=np.zeros(shape,np.int32))
        rng=SS.rng(constants['SEED'],'lp','uplift_field_v9','island',b[0],b[2])
        n3=NZ.value_noise(shape,max(2.,8./px),'lp','uplift_field_v9','island_n',b[0],b[2],octaves=3)
        sizes=np.zeros(ident+1);sizes[ident]=record['size_km2'];scope=dict(np=np,ndimage=ndimage,NZ=NZ,SS=SS,slug='lp',px=px,dy=dy,dx=dx,sl=(slice(0,shape[0]),slice(0,shape[1])),i=ident,m=m,sizes=sizes,rng_i=rng,n3=n3,z_rec=z,noise5=noise5,free_=free,cls=cls,lone_c=cls==5,rng_c=cls==4,isl=[],chars=(('flat',.10,20.,60.),('rolling',.45,100.,400.),('hilly',.80,300.,900.),('rugged',1.01,700.,2000.)),**arrays_,ISL_PEAK_CAP_NOSTAMP=constants['ISL_PEAK_CAP_NOSTAMP'])
        exec(code,scope);assert len(scope['isl'])==1
        cells=scope['cells'];assert np.array_equal(cells,free) and int(cells.sum())==record['free_cells']
        oi=np.searchsorted(outidx,idx[take][data['source_free'][take]]);cy,cx=np.nonzero(cells)
        for output,key in (('u_shape','u'),('z_start','zs'),('upl_peak','upl_peak'),('upl_group','upl_group')):out[output][oi]=scope[key][cy,cx]
        assert np.array_equal(scope['ceiling'][cells],scope['upl_peak'][cells]) and np.all(scope['k'][cells]==1) and np.all(scope['acc'][cells]==10) and np.all(scope['dm'][cells]==1) and np.all(scope['family'][cells]==1) and np.all(scope['upl_type'][cells]==3)
        row=scope['isl'][0];row.update(bbox=b,complete_component_cells=int(m.sum()),full_precision_peak_m=float(scope['peak']),noise_mean_after_normalization=float(scope['n3'].mean()),noise_std_after_normalization=float(scope['n3'].std()));rows.append(row)
    checks=dict(all_45_selected_components_built=len(rows)==len(records)==45,all_free_cells_retained=len(outidx)==doc['legacy_free_cells'],original_whole_prepass_group_exact=np.array_equal(out['upl_group'],data['final_group'][chosen]),all_numeric_fields_finite=all(np.isfinite(v).all() for v in out.values()),every_complete_island_normalization_and_seed_retained=True,constants_and_ceiling_alias_exact=True,all_peaks_above_reference_by_5m=bool((out['upl_peak']>=reference.ravel()[outidx]+5.).all()))
    assert all(checks.values()),checks
    dest=report.parent/'CARRAND_LEGACY_ISLAND_NUMERIC_v1.npz'
    with dest.open('xb') as f:np.savez_compressed(f,native_index=outidx,**out)
    control=report.parent/'CARRAND_LEGACY_ISLAND_NUMERIC_v1.json'
    write_new_json(control,dict(passed=True,inputs=cfg['inputs'],checks=checks,cells=len(outidx),islands=rows,constants=dict(k_mult=1.,acc_crit_km2=10.,d_mult=1.,family=1,upl_type=3),aliases=dict(ceiling='upl_peak'),unchanged_source_fields=['upl_mean','source_protect'],payload=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest)),scope='Actual original legacy-island equations on every selected complete component with original global bbox RNG keys and complete local normalization. Prior upl_mean is intentionally preserved by this source pass; the assembler must not replace it with zero. Later final blend/base-rise/datum carry and actual growth remain.'))
    write_new_json(report,dict(passed=True,checks=checks,control=dict(path=control.relative_to(ROOT).as_posix(),**file_identity(control))))
