"""Run original complete-island and complete-pass equations on contact domains."""
import ast
import io
from pathlib import Path
from types import SimpleNamespace
import sys
import numpy as np
from scipy import ndimage as ndi
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
from adopt_saral_feature_cuts_v2 import read,arrays
sys.path.insert(0,str(ROOT/'v3_new_world/modeling/scripts'))
import cearoi_sheet_geom_v2 as SG
import cearoi_s12_sheet_geom_v1 as SGEO
import cearoi_noise_v1 as NZ
import cearoi_seeds_v1 as SS

PROFILE=PKG/'profiles/carrand_contact_island_pass_fields_v1.json'
MAPPING={'u':'u','k':'k','acc':'acc_crit_km2','dm':'d_mult','family':'family','zs':'z_start','ceiling':'ceiling',
    'upl_type':'upl_type','upl_group':'upl_group','upl_mean':'upl_mean','upl_peak':'upl_peak','protect':'source_protect','lem_extra':'lem_extra'}


def source_blocks(path):
    tree=ast.parse(path.read_text(encoding='utf-8'))
    constants=[]
    for n in tree.body:
        if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and (t.id.startswith('ISL18_') or t.id in ('SEED','REGION_GROUP0','PASS_NEAR_PX')) for a in n.targets for t in ast.walk(a)):constants.append(n)
        elif isinstance(n,ast.FunctionDef) and n.name in ('smoothstep','_plateau_guard_km','_sdf_taper_mask'):constants.append(n)
    constants.append(next(n for n in ast.walk(tree) if isinstance(n,ast.FunctionDef) and n.name=='isl_noise18'))
    loop=next(n for n in ast.walk(tree) if isinstance(n,ast.For) and isinstance(n.iter,ast.Subscript) and isinstance(n.iter.value,ast.Name) and n.iter.value.id=='ic18' and isinstance(n.iter.slice,ast.Constant) and n.iter.slice.value=='contract')
    fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and any(isinstance(s,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='pass_col' for t in s.targets) for s in n.body))
    start=next(i for i,n in enumerate(fn.body) if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='pass_col' for t in n.targets))
    end=next(i for i,n in enumerate(fn.body[start:],start) if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='fb_rep' for t in n.targets))
    return tuple(compile(ast.Module(nodes,[]),str(path)+'['+label+']','exec') for label,nodes in (
        ('island-api',constants),('complete-island-loop',[loop]),('complete-pass-and-upland-finalization',fn.body[start:end])))


def apply_islands(path,raw,before,seed,box,context,component_records,native_shape,taper=8.):
    api,loop,_=source_blocks(path);out={k:v.copy() for k,v in before.items()};h,w=raw['cls'].shape
    nh,nw=native_shape;geometry=SGEO.sheet_geom('lp',nh,nw);g=geometry.geom_rows(np.arange(nh,dtype=float),nw/2.,np.arange(nw,dtype=float))
    gy=np.hypot(np.asarray(g['gyy'],float),np.asarray(g['gxy'],float));gx=np.hypot(np.asarray(g['gyx'],float),np.asarray(g['gxx'],float));del g
    area_rows=np.asarray(SG.sheet_geom('lp').area_km2(np.arange(nh),np.full(nh,nw/2.)),float)
    def area_sl(sl):return np.repeat(area_rows[box[0]+sl[0].start:box[0]+sl[0].stop,None],sl[1].stop-sl[1].start,axis=1)
    objs=[None]*max(component_records);st={};contract=[]
    for row in context['islands']:
        b=row['body'];r=component_records[b];bb=r['bbox'];st[b]={'cy':r['centroid_yx'][0],'cx':r['centroid_yx'][1]}
        objs[b-1]=(slice(bb[0]-box[0],bb[1]-box[0]),slice(bb[2]-box[2],bb[3]-box[2]))
        if row['eligible']:
            assert row['lake_island'] and row['excluded_from_plain_pool']
            contract.append((b,row['inventory_row']))
        else:assert row['legacy_px']<12,'Unresolved noncontract legacy island'
    cls=raw['cls'];scope=dict(np=np,ndimage=ndi,NZ=NZ,SS=SS,slug='lp',H=h,W=w,
        ic18={'contract':contract,'st':st,'area_sl':area_sl},objs18=objs,lab18=raw['inventory_land_label'],gyy9=gy,gxx9=gx,
        cls=cls,z_rec=raw['reference'],noise5=5.*seed,rng_c=cls==4,lone_c=cls==5,
        free_=(raw['lake_id']==0)&~np.isin(cls,(0,1,2,4,5))&~before['source_protect'],
        a=SimpleNamespace(island_contract_keep_fjord=True,island_contract_region_taper=True,support_taper=taper),
        ic_rows=[],ic_skip=[],support_taper_reports=[])
    scope.update({k:out[v] for k,v in MAPPING.items()});exec(api,scope);exec(loop,scope)
    for row in scope['ic_rows']:
        row['centres_yx']=[[y+box[0],x+box[2]] for y,x in row['centres_yx']]
        bb=row['bbox_yxyx'];row['bbox_yxyx']=[bb[0]+box[0],bb[1]+box[2],bb[2]+box[0],bb[3]+box[2]]
    return out,dict(built=scope['ic_rows'],skipped=scope['ic_skip'],tapers=scope['support_taper_reports'])


def worker(report):
    cfg=load_json(PROFILE);paths={k:ROOT/r['path'] for k,r in cfg['inputs'].items()}
    for k,p in paths.items():assert file_identity(p)['sha256']==cfg['inputs'][k]['sha256'],k
    docs={k:read(cfg['inputs'][k]) for k in ('support','fields','context','stamp_textures')}
    assert all(d['passed'] for d in docs.values())
    chain=paths['chain'].read_text(encoding='utf-8');assert '"--support-taper", "8"' in chain
    components={r['label']:r for r in docs['support']['components']['inventory_land']['records']}
    _,_,pass_code=source_blocks(paths['source']);rows=[];encoded=[];checks={}
    for win in docs['fields']['domains']:
        name=win['id'];before=arrays(win['payload']);raw=arrays(next(r for r in docs['support']['domains'] if r['id']==name)['payload'])
        ctx=next(r for r in docs['context']['domains'] if r['id']==name);labels=arrays(ctx['payload'])['pass_component']
        seed=arrays(next(r for r in docs['stamp_textures']['domains'] if r['id']==name)['payload'])['seed']
        out,islands=apply_islands(paths['source'],raw,before,seed,win['bbox'],ctx,components,docs['support']['native_shape'])
        island_mask=(out['upl_type']==3)&(out['upl_group']>=25000)
        checks[name+'_island_cell_counts_match_context']=int(island_mask.sum())==sum(r['contract_cells'] for r in ctx['islands'] if r['eligible'])
        checks[name+'_islands_preserve_other_source_cells']=all(np.array_equal(out[k][~island_mask],v[~island_mask]) for k,v in before.items() if k!='native_bbox')
        upm=out['upl_type']>0;distance,(yy,xx)=ndi.distance_transform_edt(~upm,return_indices=True)
        y,x=np.indices(upm.shape);omitted=np.minimum.reduce((y+1,upm.shape[0]-y,x+1,upm.shape[1]-x))
        pc=labels>0
        checks[name+'_pass_nearest_source_certified']=bool(np.all(distance[pc]<omitted[pc]))
        assert checks[name+'_pass_nearest_source_certified']
        donors={key:out[key][yy[pc],xx[pc]].copy() for key in ('u','k','acc_crit_km2','d_mult','family','upl_type','upl_group','upl_mean','upl_peak','ceiling')}
        scope=dict(np=np,ndimage=ndi,H=upm.shape[0],W=upm.shape[1],cls=raw['cls'],z_rec=raw['reference'],noise5=5.*seed,
            a=SimpleNamespace(release_upland_passes=True),PASS_NEAR_PX=6,upl_rep={},outlets=np.isin(raw['cls'],(0,1,2)))
        scope.update({k:out[v] for k,v in MAPPING.items()});exec(pass_code,scope)
        out['pass_col']=scope['pass_col'];out['lem_extra']=scope['lem_extra']
        checks[name+'_complete_original_pass_selected']=np.array_equal(out['pass_col'],pc)
        checks[name+'_pass_fields_match_complete_nearest_donors']=all(np.array_equal(out[k][pc],v) for k,v in donors.items())
        checks[name+'_protected_cells_retained_except_released_pass']=all(np.array_equal(out[k][before['source_protect']&~pc],v[before['source_protect']&~pc]) for k,v in before.items() if k not in ('native_bbox','lem_extra'))
        out['pass_donor_y']=np.where(pc,yy+win['bbox'][0],-1).astype(np.int32)
        out['pass_donor_x']=np.where(pc,xx+win['bbox'][2],-1).astype(np.int32)
        buf=io.BytesIO();np.savez_compressed(buf,**out);encoded.append(buf.getvalue())
        rows.append(dict(id=name,bbox=win['bbox'],islands=islands,island_cells=int(island_mask.sum()),pass_cells=int(pc.sum()),
            pass_components=[r['label'] for r in ctx['pass_components']],
            pass_max_nearest_distance_px=float(distance[pc].max()) if pc.any() else None,
            pass_min_omitted_source_margin_px=float((omitted-distance)[pc].min()) if pc.any() else None))
    assert all(checks.values()),checks
    assert sum(map(len,encoded))<7*1024*1024
    for row,data in zip(rows,encoded):
        dest=report.parent/(row['id']+'_before_blend_fields_v1.npz')
        with dest.open('xb') as f:f.write(data)
        row['payload']=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))
    control=report.parent/'CARRAND_CONTACT_BEFORE_BLEND_FIELDS_v1.json'
    write_new_json(control,dict(passed=True,inputs=cfg['inputs'],checks=checks,domains=rows,
        scope='Actual C29 source through original complete-island contract and complete-pass release, with inherited 8 km bounded support taper. Final family blending, stamp-base rise, current datum/lake-ID carry and full driver groups remain.'))
    write_new_json(report,dict(passed=True,checks=checks,control=dict(path=control.relative_to(ROOT).as_posix(),**file_identity(control))))


if __name__=='__main__':
    roots=(Path(__file__).parent,ROOT/'v3_new_world/modeling/scripts');seen=set();queue=[Path(__file__)]
    while queue:
        for node in ast.walk(ast.parse(queue.pop().read_text(encoding='utf-8'))):
            names=[node.module] if isinstance(node,ast.ImportFrom) and node.module else [a.name for a in node.names] if isinstance(node,ast.Import) else []
            for name in names:
                child=next((r/(name.split('.')[0]+'.py') for r in roots if (r/(name.split('.')[0]+'.py')).exists()),None)
                if child is not None and child not in seen:seen.add(child);queue.append(child)
    raise SystemExit(run(__file__,PROFILE,worker,extra_sources=tuple(sorted(seen))))
