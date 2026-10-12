"""Re-read complete original lone components and certify all nine contacts.

The retained windows include source context, not finished/current terrain.
Global component identities, full membership and source extrema are checked
against the prior whole-sheet scan before later source/driver work can use them.
"""
import ast
from pathlib import Path
import numpy as np
from scipy import ndimage
from carrand_bounded_job_v1 import ROOT, PKG, load_json, file_identity, write_new_json, run
from adopt_saral_feature_cuts_v2 import read, arrays
import inspect_carrand_source_support_v1 as crops
import survey_carrand_relief_v1 as survey_read

PROFILE=PKG/'profiles/carrand_contact_components_v1.json'


def worker(report):
    cfg=load_json(PROFILE)
    for ref in cfg['inputs'].values():
        assert file_identity(ROOT/ref['path'])['sha256']==ref['sha256'], ref['path']
    context=read(cfg['inputs']['context']); survey=read(cfg['inputs']['survey']); probes=arrays(survey['payload'])
    selected=[r for r in context['components']['lone_stamp']['records'] if r['label'] in cfg['component_labels']]
    assert sorted(r['label'] for r in selected)==sorted(cfg['component_labels'])
    shape=context['native_shape']; guard=cfg['guard_cells']
    boxes=[[max(0,r['bbox'][0]-guard),min(shape[0],r['bbox'][1]+guard),
            max(0,r['bbox'][2]-guard),min(shape[1],r['bbox'][3]+guard)] for r in selected]
    cls=crops.member_crops(ROOT/cfg['inputs']['partition']['path'],'cls',boxes)
    lake=crops.member_crops(ROOT/cfg['inputs']['partition']['path'],'lake_id',boxes)
    bits=crops.member_crops(ROOT/cfg['inputs']['aux']['path'],'protect',boxes)
    masks=[]; results=[]; outputs=[]
    checks=dict(all_three_global_components_complete=True, original_component_extrema_exact=True,
                all_nine_contacts_mapped=True, all_contact_cells_originally_unprotected=True,
                all_contact_cells_not_water=True)
    for row,box,cc,ll,bb in zip(selected,boxes,cls,lake,bits):
        labels,n=ndimage.label(cc==5,np.ones((3,3),bool))
        y0,y1,x0,x1=box; gy,gx=divmod(row['first'],shape[1]); target=labels[gy-y0,gx-x0]
        assert target>0
        mask=labels==target; yy,xx=np.nonzero(mask)
        z13=survey_read.read_crop(ROOT/cfg['inputs']['z13']['path'],box)
        ref=survey_read.read_crop(ROOT/cfg['inputs']['reference']['path'],box)
        bbox=[int(yy.min()+y0),int(yy.max()+y0+1),int(xx.min()+x0),int(xx.max()+x0+1)]
        complete=(int(mask.sum())==row['px'] and bbox==row['bbox'] and
                  int((yy+y0).sum())==row['sum_y'] and int((xx+x0).sum())==row['sum_x'] and
                  not (mask[0].any() or mask[-1].any() or mask[:,0].any() or mask[:,-1].any()))
        extrema=(float(z13[mask].min())==row['z13_min'] and float(z13[mask].max())==row['z13_max'] and
                 float(ref[mask].max())==row['reference_max'])
        checks['all_three_global_components_complete'] &= complete
        checks['original_component_extrema_exact'] &= extrema
        edge_ids=np.unique(np.r_[labels[0],labels[-1],labels[:,0],labels[:,-1]])
        outputs.append(dict(cls=cc,legacy_lake_id=ll,raw_protect=bb,z13=z13,reference=ref,
            target_lone=mask,native_bbox=np.asarray(box,np.int32)))
        masks.append(mask)
        results.append(dict(label=row['label'],native_bbox=box,component_bbox=bbox,component_cells=int(mask.sum()),
            complete_component=bool(complete),original_extrema_exact=bool(extrema),global_record=row,
            context_cells=int(cc.size),context_class_counts={str(int(k)):int(v) for k,v in zip(*np.unique(cc,return_counts=True))},
            additional_lone_components=int(n-1),other_lone_components_touching_context_edge=int(np.count_nonzero(edge_ids)),
            current_source_complete=False,current_postfit_terrain_complete=False))
    contacts=[]; unique=set()
    for i,link in enumerate(survey['links']):
        if not link['lone_stamp_contacts']:
            continue
        p=f'link_{i:03d}_'; m=(probes[p+'cls']==5)&(probes[p+'child_profile_fraction']<1)
        y,x=np.nonzero(m); y+=link['bbox'][0]; x+=link['bbox'][2]
        hits=[]
        for j,(row,box,mask) in enumerate(zip(selected,boxes,masks)):
            iy,ix=y-box[0],x-box[2]
            within=(iy>=0)&(iy<mask.shape[0])&(ix>=0)&(ix<mask.shape[1])
            hit=np.zeros(len(y),bool); hit[within]=mask[iy[within],ix[within]]
            hits.append(hit)
        membership=np.stack(hits)
        checks['all_nine_contacts_mapped'] &= bool((membership.sum(axis=0)==1).all() and len(y)==link['lone_stamp_contacts'])
        labels=[]
        for j,hit in enumerate(hits):
            if not hit.any():continue
            labels.append(selected[j]['label']);box=boxes[j];iy,ix=y[hit]-box[0],x[hit]-box[2]
            checks['all_contact_cells_originally_unprotected'] &= bool(np.all((bits[j][iy,ix]&np.uint8(0xbf))==0))
            checks['all_contact_cells_not_water'] &= bool(np.all(lake[j][iy,ix]==0))
            unique.update((y[hit]*shape[1]+x[hit]).tolist())
        contacts.append(dict(id=link['id'],component_labels=labels,cells=len(y),native_yx=np.stack((y,x),axis=1).tolist()))
    checks['all_nine_contacts_mapped'] &= len(contacts)==9
    assert all(checks.values()),checks
    for row,out in zip(results,outputs):
        path=report.parent/f"lone_{row['label']}_source_context_v1.npz"
        with path.open('xb') as f:np.savez_compressed(f,**out)
        row['payload']=dict(path=path.relative_to(ROOT).as_posix(),**file_identity(path))
    result=dict(passed=all(checks.values()),checks={k:bool(v) for k,v in checks.items()},inputs=cfg['inputs'],
        components=results,contacts=contacts,unique_contact_cells=len(unique),guard_cells=guard,
        scope='Exact original membership and whole-component extrema for three lone mountains, with guarded raw source arrays retained. Nine append-link contacts certified against component identities. Current source modifiers, datum carry, terrain growth/fitting and summit clearance remain required.')
    path=report.parent/'CARRAND_CONTACT_COMPONENTS_v1.json';write_new_json(path,result)
    write_new_json(report,dict(passed=result['passed'],checks=result['checks'],unique_contact_cells=len(unique),
        context=dict(path=path.relative_to(ROOT).as_posix(),**file_identity(path))))


if __name__=='__main__':
    local=Path(__file__).parent;seen=set();queue=[Path(__file__)]
    while queue:
        for node in ast.walk(ast.parse(queue.pop().read_text(encoding='utf-8'))):
            names=[node.module] if isinstance(node,ast.ImportFrom) and node.module else [a.name for a in node.names] if isinstance(node,ast.Import) else []
            for name in names:
                child=local/(name.split('.')[0]+'.py')
                if child.exists() and child not in seen:seen.add(child);queue.append(child)
    raise SystemExit(run(__file__,PROFILE,worker,extra_sources=tuple(sorted(seen))))
