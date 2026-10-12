"""Run original plateau-contract loop on complete selected island bodies."""
import ast
import sys
from types import SimpleNamespace
import numpy as np
from scipy import ndimage
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from adopt_saral_feature_cuts_v2 import read,arrays
from carrand_fjord_sparse_v1 import noise_points
sys.path.insert(0,str(ROOT/'v3_new_world/modeling/scripts'))
import cearoi_sheet_geom_v2 as SG
import cearoi_s12_sheet_geom_v1 as SGEO
import cearoi_noise_v1 as NZ
import cearoi_seeds_v1 as SS


def source_api(path):
    tree=ast.parse(path.read_text(encoding='utf-8'));decl=[]
    for n in tree.body:
        if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and (t.id.startswith('ISL18_') or t.id in ('SEED','REGION_GROUP0')) for a in n.targets for t in ast.walk(a)):decl.append(n)
        elif isinstance(n,ast.FunctionDef) and n.name in ('smoothstep','_plateau_guard_km','_sdf_taper_mask'):decl.append(n)
    decl.append(next(n for n in ast.walk(tree) if isinstance(n,ast.FunctionDef) and n.name=='isl_noise18'))
    loop=next(n for n in ast.walk(tree) if isinstance(n,ast.For) and ast.unparse(n.iter)=="ic18['contract']")
    return compile(ast.Module(decl,[]),str(path)+'[plateau-api]','exec'),compile(ast.Module([loop],[]),str(path)+'[whole-plateau-loop]','exec')


def worker(report,profile):
    cfg=load_json(profile)
    for key,ref in cfg['inputs'].items():assert file_identity(ROOT/ref['path'])['sha256']==ref['sha256'],key
    args=read(cfg['inputs']['args'])['sheets']['lp']['stageC']['args']
    assert '--island-contract-keep-fjord' in args and '--island-contract-region-taper' in args
    assert '"--support-taper", "8"' in (ROOT/cfg['inputs']['chain']['path']).read_text(encoding='utf-8')
    doc=read(cfg['inputs']['support']);assert read(cfg['inputs']['support_verified'])['passed']
    data=arrays(doc['payload']);selected=np.isin(data['inventory_body'],cfg['bodies']);data={k:v[selected] for k,v in data.items()};del selected
    records={r['label']:r for r in doc['contract_bodies']};assert all(k in records for k in cfg['bodies'])
    inventory={r['body']:r for r in read(cfg['inputs']['inventory'])['islands'] if r.get('sheet')=='lp' and r.get('body') is not None}
    h,w=doc['native_shape'];idx=data['native_index'];target=(data['final_type']==3)&(data['final_group']==25000+data['inventory_body']);outidx=idx[target]
    assert len(outidx)<=210000
    seed=noise_points([h,w],outidx,read(cfg['inputs']['seed_reference'])['noise'],'value') if len(outidx) else np.array([],np.float32)
    reference=np.load(ROOT/cfg['inputs']['reference']['path'],mmap_mode='r',allow_pickle=False)
    assert (SG.REFIT/'lp/candidate_transform.json').resolve()==(ROOT/cfg['inputs']['transform']['path']).resolve()
    geom=SGEO.sheet_geom('lp',h,w).geom_rows(np.arange(h,dtype=float),w/2.,np.arange(w,dtype=float))
    gy=np.hypot(np.asarray(geom['gyy'],float),np.asarray(geom['gxy'],float));gx=np.hypot(np.asarray(geom['gyx'],float),np.asarray(geom['gxx'],float));del geom
    areas=np.asarray(SG.sheet_geom('lp').area_km2(np.arange(h),np.full(h,w/2.)),float)
    api,loop=source_api(ROOT/cfg['inputs']['source']['path'])
    mapping={'u':'u_shape','k':'k_mult','acc':'acc_crit_km2','dm':'d_mult','zs':'z_start','upl_mean':'upl_mean','upl_peak':'upl_peak'}
    out={k:np.empty(len(outidx),np.float32) for k in mapping.values()};out['upl_group']=data['final_group'][target].astype(np.int32)
    rows=[];skipped=[];tapers=[];checks={};core_indices=[];ring_indices=[]
    for body in cfg['bodies']:
        rec=records[body];bb=rec['bbox'];b=[max(0,bb[0]-1),min(h,bb[1]+1),max(0,bb[2]-1),min(w,bb[3]+1)];shape=(b[1]-b[0],b[3]-b[2]);take=np.flatnonzero(data['inventory_body']==body)
        yy,xx=np.divmod(idx[take],w);ly,lx=yy-b[0],xx-b[2];mask=np.zeros(shape,bool);mask[ly,lx]=True
        cls=np.zeros(shape,np.uint8);cls[ly,lx]=data['cls'][take];free=np.zeros(shape,bool);free[ly,lx]=data['source_free'][take]
        protected=np.zeros(shape,bool);protected[ly,lx]=data['source_protect'][take]
        types=np.zeros(shape,np.uint8);groups=np.zeros(shape,np.int32);pt=data['final_type'][take].copy();pg=data['final_group'][take].copy();assigned=pg==25000+body
        pt[assigned]=np.where(data['prior_lone_group'][take][assigned]>0,2,0);pg[assigned]=data['prior_lone_group'][take][assigned]
        types[ly,lx]=pt;groups[ly,lx]=pg
        fields={k:np.zeros(shape,np.float32) for k in (*mapping.keys(),'ceiling')};fields.update(family=np.zeros(shape,np.uint8),upl_type=types,upl_group=groups,protect=protected)
        local_ids=idx[take][assigned];output_positions=np.searchsorted(outidx,local_ids);assert np.array_equal(outidx[output_positions],local_ids)
        sy,sx=np.divmod(local_ids,w);noise5=np.zeros(shape,np.float32);noise5[sy-b[0],sx-b[2]]=5.*seed[output_positions]
        objs=[None]*body;objs[body-1]=(slice(bb[0]-b[0],bb[1]-b[0]),slice(bb[2]-b[2],bb[3]-b[2]))
        def area_sl(sl):return np.repeat(areas[b[0]+sl[0].start:b[0]+sl[0].stop,None],sl[1].stop-sl[1].start,axis=1)
        scope=dict(np=np,ndimage=ndimage,NZ=NZ,SS=SS,slug='lp',H=shape[0],W=shape[1],ic18={'contract':[(body,inventory[body])],'st':{body:{'cy':rec['centroid_yx'][0],'cx':rec['centroid_yx'][1]}},'area_sl':area_sl},objs18=objs,lab18=np.where(mask,body,0),gyy9=gy,gxx9=gx,
            cls=cls,z_rec=reference[b[0]:b[1],b[2]:b[3]],noise5=noise5,rng_c=cls==4,lone_c=cls==5,free_=free,
            a=SimpleNamespace(island_contract_keep_fjord=True,island_contract_region_taper=True,support_taper=8.),ic_rows=[],ic_skip=[],support_taper_reports=[],**fields)
        exec(api,scope);exec(loop,scope)
        expected=np.zeros(shape,bool);expected[sy-b[0],sx-b[2]]=True
        owned=(scope['upl_type']==3)&(scope['upl_group']==25000+body)
        checks[str(body)+'_complete_source_membership_exact']=np.array_equal(owned,expected)
        assert checks[str(body)+'_complete_source_membership_exact']
        if len(local_ids):
            assert len(scope['ic_rows'])==1
            for source,key in mapping.items():out[key][output_positions]=scope[source][sy-b[0],sx-b[2]]
            assert np.all(scope['family'][owned]==1) and np.array_equal(scope['ceiling'][owned],scope['upl_peak'][owned])
        else:assert not scope['ic_rows'] and len(scope['ic_skip'])==1
        for row in scope['ic_rows']:
            row['centres_yx']=[[y+b[0],x+b[2]] for y,x in row['centres_yx']];row['bbox_yxyx']=[bb[0],bb[2],bb[1],bb[3]];row['cell_metric_km']=[float(scope['dyl']),float(scope['dxl'])];rows.append(row)
        skipped.extend(scope['ic_skip']);tapers.extend(scope['support_taper_reports'])
        del scope,fields,mask,cls,free,protected,types,groups,noise5,expected,owned
    checks.update(all_bodies_built_or_explicitly_skipped=len(rows)+len(skipped)==len(cfg['bodies']),all_fields_finite=all(np.isfinite(v).all() for v in out.values()),original_group_membership_exact=True,
        seed_starts_exact=np.array_equal(out['z_start'],reference.ravel()[outidx]+5.*seed),island_u_positive=bool((out['u_shape']>0).all()))
    assert all(checks.values()),checks
    dest=report.parent/'CARRAND_CONTRACT_ISLAND_NUMERIC_v1.npz'
    with dest.open('xb') as f:np.savez_compressed(f,native_index=outidx,**out)
    assert dest.stat().st_size<7*1024*1024
    control=report.parent/'CARRAND_CONTRACT_ISLAND_NUMERIC_v1.json'
    write_new_json(control,dict(passed=True,inputs=cfg['inputs'],checks=checks,bodies=cfg['bodies'],cells=len(outidx),islands=rows,skipped=skipped,tapers=tapers,constants=dict(family=1,upl_type=3),aliases=dict(ceiling='upl_peak'),unchanged_source_fields=['source_protect'],payload=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest)),
        scope='Original complete island plateau-contract loop with original global centroids, true cell areas, per-island noise normalization, seeds, 8 km support taper and region/fjord precedence. No cropped body or reselected plateau layout. Independent numerical verification and source assembly remain.'))
    write_new_json(report,dict(passed=True,checks=checks,control=dict(path=control.relative_to(ROOT).as_posix(),**file_identity(control))))
