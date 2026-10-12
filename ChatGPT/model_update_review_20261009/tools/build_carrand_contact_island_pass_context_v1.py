"""Prove whole-native island identities and pass components for source finishing."""
import ast
from pathlib import Path
import sys
import numpy as np
from scipy import ndimage as ndi
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
from adopt_saral_feature_cuts_v2 import read,arrays
from carrand_source_context_v1 import Members,Components
sys.path.insert(0,str(ROOT/'v3_new_world/modeling/scripts'))
import cearoi_sheet_geom_v2 as SG

PROFILE=PKG/'profiles/carrand_contact_island_pass_context_v1.json'


def worker(report):
    cfg=load_json(PROFILE);paths={k:ROOT/r['path'] for k,r in cfg['inputs'].items()}
    for k,p in paths.items():assert file_identity(p)['sha256']==cfg['inputs'][k]['sha256'],k
    docs={k:read(cfg['inputs'][k]) for k in ('support','fields','inventory','args')}
    support=docs['support'];wins=support['domains'];h,w=support['native_shape']
    assert support['passed'] and docs['fields']['passed']
    args=docs['args']['sheets']['lp']['stageC']['args']
    for flag in ('--island-uplands','--island-contract-lake-islands','--island-contract-keep-fjord','--release-upland-passes'):assert flag in args
    tree=ast.parse(paths['source'].read_text(encoding='utf-8'));names={'ISL_MAX_KM2','ISL_MIN_PX','ISL18_LAKE_SHARE','PASS_NEAR_PX'}
    nodes=[n for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id in names for a in n.targets for t in ast.walk(a))]
    c={};exec(compile(ast.Module(nodes,[]),str(paths['source'])+'[eligibility]','exec'),c)
    assert (c['ISL_MIN_PX'],c['PASS_NEAR_PX'],c['ISL18_LAKE_SHARE'])==(12,6,.5)
    records={k:{r['label']:r for r in support['components'][k]['records']} for k in ('inventory_land','legacy_land')}
    for key in records:assert len(records[key])==support['components'][key]['n_components']
    main=max(records['inventory_land'],key=lambda k:records['inventory_land'][k]['px'])
    areas=np.asarray(SG.sheet_geom('lp').area_km2(np.arange(h),np.full(h,w/2.)),float)
    # A conservative area bound proves the same largest body without replacing
    # its spherical-area selection by a pixel-count selection.
    assert np.all(areas>0)
    checks={'main_body_area_order_certified':records['inventory_land'][main]['px']*float(areas.min())>
        max(r['px'] for k,r in records['inventory_land'].items() if k!=main)*float(areas.max())}
    inv={int(r['body']):r for r in docs['inventory']['islands'] if r.get('sheet')=='lp' and r.get('body') is not None}
    checks['all_inventory_rows_direct_match']=all(b in records['inventory_land'] and b!=main and
        r['px']==records['inventory_land'][b]['px'] and r['bbox_yxyx']==[records['inventory_land'][b]['bbox'][j] for j in (0,2,1,3)] and
        np.linalg.norm(np.asarray(r['centroid_yx'])-records['inventory_land'][b]['centroid_yx'])<=1. for b,r in inv.items())
    checks['all_nonmain_bodies_have_inventory_rows']=set(inv)==set(records['inventory_land'])-{main}
    rows=[]
    for win in wins:
        name=win['id'];raw=arrays(win['payload']);f=arrays(next(r for r in docs['fields']['domains'] if r['id']==name)['payload'])
        box=win['bbox'];cls=raw['cls'];land=raw['inventory_land_label']>0;free=(raw['lake_id']==0)&~np.isin(cls,(0,1,2,4,5))&~f['source_protect']
        island_rows=[]
        for b in np.unique(raw['inventory_land_label']):
            b=int(b)
            if b in (0,main):continue
            r=inv[b];stat=records['inventory_land'][b];m=raw['inventory_land_label']==b;bb=stat['bbox']
            complete=bb[0]>=box[0]+3 and bb[1]<=box[1]-3 and bb[2]>=box[2]+3 and bb[3]<=box[3]-3 and int(m.sum())==stat['px']
            checks[name+'_body_'+str(b)+'_complete']=complete
            assert complete
            ring=ndi.binary_dilation(m,np.ones((3,3),bool),2)&~m&~land
            lake=((raw['lake_id'][ring]>0)|(cls[ring]==2));share=float(lake.mean()) if lake.size else 0.
            cells=m&free&np.isin(cls,(6,8,9,11,12))&~((f['upl_type']==2)&(f['upl_group']>=40000))&(f['upl_type']!=4)&(f['upl_type']!=1)
            legacy=np.unique(raw['legacy_land_label'][m]);assert len(legacy)==1 and legacy[0]>0
            legacy_stat=records['legacy_land'][int(legacy[0])]
            checks[name+'_body_'+str(b)+'_legacy_complete']=int((raw['legacy_land_label']==legacy[0]).sum())==legacy_stat['px']
            island_rows.append(dict(body=b,px=int(m.sum()),bbox=bb,eligible=bool(r.get('eligible')),ring_water_cells=int(lake.size),
                ring_lake_share=share,lake_island=share>c['ISL18_LAKE_SHARE'],legacy_component=int(legacy[0]),legacy_px=legacy_stat['px'],
                kept_fjord_cells=int((m&(f['upl_type']==1)).sum()),contract_cells=int(cells.sum()),
                excluded_from_plain_pool=share>c['ISL18_LAKE_SHARE'] or bool((m&(f['upl_type']==1)).any()),
                inventory_row=r))
        rows.append(dict(id=name,bbox=box,islands=island_rows,pass_cells=int((cls==7).sum())))
    # Stream the original entire class raster: cropped pass labels cannot decide
    # whether an unobserved part reaches an upland, or which cells are released.
    source=Members({'cls':(paths['partition'],'cls')});assert source.shape==(h,w)
    builder=Components(w,[r['bbox'] for r in wins])
    for y in range(0,h,64):
        cls=source.rows(min(64,h-y))['cls'];zero=np.zeros(cls.shape,np.uint8)
        builder.add(cls==7,y,zero,zero)
    source.close();stats,labels=builder.finish([0,h,0,w]);passes={r['label']:r for r in stats['records']}
    for row,win,lab in zip(rows,wins,labels):
        raw=arrays(win['payload']);checks[row['id']+'_pass_labels_cover_exact_class7']=np.array_equal(lab>0,raw['cls']==7)
        row['pass_components']=[]
        for p in np.unique(lab[lab>0]):
            stat=passes[int(p)];bb=stat['bbox'];box=row['bbox'];complete=int((lab==p).sum())==stat['px']
            halo=min(bb[0]-box[0],box[1]-bb[1],bb[2]-box[2],box[3]-bb[3])
            checks[row['id']+'_pass_'+str(p)+'_complete_with_selection_halo']=complete and halo>=c['PASS_NEAR_PX']
            row['pass_components'].append(dict(stat,available_halo=halo))
        dest=report.parent/(row['id']+'_island_pass_context_v1.npz')
        with dest.open('xb') as f:np.savez_compressed(f,pass_component=lab,native_bbox=np.asarray(row['bbox'],np.int32))
        row['payload']=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))
    assert all(checks.values()),checks
    out=report.parent/'CARRAND_CONTACT_ISLAND_PASS_CONTEXT_v1.json'
    write_new_json(out,dict(passed=True,inputs=cfg['inputs'],checks=checks,domains=rows,main_body=main,
        native_pass_components=stats,constants={k:c[k] for k in names},
        scope='Exact original island identities/eligibility and whole-native pass labels. Source island/pass assignments have not yet run.'))
    write_new_json(report,dict(passed=True,checks=checks,control=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))


if __name__=='__main__':
    roots=(Path(__file__).parent,ROOT/'v3_new_world/modeling/scripts');seen=set();queue=[Path(__file__)]
    while queue:
        for node in ast.walk(ast.parse(queue.pop().read_text(encoding='utf-8'))):
            names=[node.module] if isinstance(node,ast.ImportFrom) and node.module else [a.name for a in node.names] if isinstance(node,ast.Import) else []
            for name in names:
                child=next((r/(name.split('.')[0]+'.py') for r in roots if (r/(name.split('.')[0]+'.py')).exists()),None)
                if child is not None and child not in seen:seen.add(child);queue.append(child)
    raise SystemExit(run(__file__,PROFILE,worker,extra_sources=tuple(sorted(seen))))
