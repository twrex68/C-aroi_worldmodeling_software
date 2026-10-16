"""Original-prefix geometry oracle and independent graph closure verification."""
import sys
import numpy as np
from scipy import ndimage
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound
from carrand_lone_extent_source_v1 import compiled


def box(s):return [s[0].start,s[0].stop,s[1].start,s[1].stop]
def sl(b):return (slice(*b[:2]),slice(*b[2:]))
def intersects(a,b):return a[0]<b[1] and b[0]<a[1] and a[2]<b[3] and b[2]<a[3]
def union(boxes):return [min(b[0] for b in boxes),max(b[1] for b in boxes),min(b[2] for b in boxes),max(b[3] for b in boxes)]


def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    doc=load_json(bound(cfg['inputs']['candidate']));assert doc['passed']
    inventory=load_json(bound(cfg['inputs']['component_inventory']));passes=load_json(bound(cfg['inputs']['pass_records']))
    held=load_json(bound(cfg['inputs']['held_passes']))
    with np.load(bound(inventory['payload']),allow_pickle=False) as f:
        labels=f['lone_labels'];owners=f['owners'];h,w=owners.shape
        base=(owners>0)|np.unpackbits(f['packed_texture_support'],axis=1,count=w,bitorder='little').astype(bool)
        for kind in ('range','lone','hill_stamp'):
            lab=labels if kind=='lone' else f[kind+'_labels']
            base |= np.isin(lab,[r['component'] for r in inventory['components'][kind]['records']])
        covered=np.unpackbits(f['packed_source_covered'],axis=1,count=w,bitorder='little').astype(bool)
        protected=np.unpackbits(f['packed_protected_in_every_covering_preparation'],axis=1,count=w,bitorder='little').astype(bool)
    with np.load(bound(cfg['inputs']['global_partition']),allow_pickle=False) as f:cls=f['cls']
    diagnosis=load_json(bound(cfg['inputs']['class_diagnostic']))
    with np.load(bound(diagnosis['payload']),allow_pickle=False) as f:
        assert f['explicit_island'].all();cls.ravel()[f['native_index']]=f['prepared_class']
    assert np.array_equal(cls==5,labels>0)
    objects=ndimage.find_objects(labels)
    sys.path.insert(0,str(ROOT/'v3_new_world/modeling/scripts'))
    import cearoi_s12_sheet_geom_v2 as SGEO
    nt=SGEO.sheet_geom('lp',7572,8192);step=float(np.mean(nt.mean_step_km()))
    assert step==doc['step_km']
    env=dict(np=np,ndimage=ndimage,S8_=np.ones((3,3),bool),H=h,W=w,nt=nt,y0w=0,x0w=0,lobj=objects,lab_l=labels,
        lp_rpx=doc['ring_pixels'],lp_rows={r['lone']:dict(base_fit=0.0) for r in doc['lones']})
    prefix=compiled(bound(cfg['inputs']['driver']).read_text(encoding='utf-8'),env)
    assert all(env[k]==v for k,v in doc['constants'].items())
    assert doc['ring_pixels']==max(2,int(round(env['LONE_RING_KM']/step)))
    nodes={};checked=[]
    for row in doc['lones']:
        i=row['lone'];s=objects[i-1];mask=labels[s]==i
        assert box(s)==row['component_bbox'] and int(mask.sum())==row['pixels']
        dy,dx=env['lp_step'](i);assert dy==row['dy_km'] and dx==row['dx_km']
        ring=box(env['lone_ring'](labels,i,s,cls,doc['ring_pixels'])[0])
        centered=box(env['lone_centred_cone'](i,s,mask,0.0))
        req=float(np.sqrt(mask.sum()*dy*dx/np.pi));rounded=round(req,2)
        general=box(env['lp_cone'](i,s,dict(r_eq_km=rounded),0.0,False,dy,dx,'extent-proof'))
        lower=box(env['lower_extent'](i))
        for key,b in (('ring_bbox',ring),('centred_bbox',centered),('cone_bbox',general),('lower_bbox',lower)):
            assert b==row[key],(i,key,b,row[key])
        assert req==row['equivalent_radius_km'] and rounded==row['rounded_check_radius_km']
        write=union([centered,general,lower]);read=union([write,ring])
        assert write==row['possible_write_bbox'] and read==row['required_read_bbox']
        nodes[('lone',i)]=(read,write);checked.append(i)
    assert checked==list(range(1,len(objects)+1))
    for r in held['components']:nodes[('pass',r['label'])]=(r['padded_bbox'],r['padded_bbox'])
    initial={r['component'] for r in inventory['components']['lone']['records']}
    assert sorted(initial)==doc['initial_selected_lones']
    selected={('lone',i) for i in initial}
    selected.update(k for k,(read,write) in nodes.items() if base[sl(write)].any())
    queue=list(selected);edges=0
    while queue:
        key=queue.pop();read=nodes[key][0]
        for other,(_,write) in nodes.items():
            if intersects(read,write):
                edges+=1
                if other not in selected:selected.add(other);queue.append(other)
    selected_l=sorted(i for kind,i in selected if kind=='lone');selected_p=sorted(i for kind,i in selected if kind=='pass')
    assert selected_l==doc['selected_lones'] and selected_p==doc['selected_passes']
    assert sorted(set(selected_l)-initial)==doc['added_lones']
    assert all(row['selected']==(row['lone'] in selected_l) for row in doc['lones'])
    required=base.copy()
    for k in selected:required[sl(nodes[k][0])]=True
    with np.load(bound(doc['payload']),allow_pickle=False) as f:
        for key,value in (('initial_support',base),('required_read_support',required),('added_read_support',required&~base)):
            assert np.array_equal(f['packed_'+key],np.packbits(value,axis=1,bitorder='little'))
    counts={k:0 for k in doc['counts']}
    for start in range(0,h,128):
        s=(slice(start,min(h,start+128)),slice(None));r=required[s];b=base[s];o=owners[s]>0;c=covered[s];p=protected[s]
        values=dict(required_cells=r,initial_support_cells=b,added_read_cells=r&~b,owned_required_cells=r&o,
            prepared_covered_unowned_held_cells=r&~o&c&p,prepared_covered_unowned_other_cells=r&~o&c&~p,outside_prepared_crops=r&~c)
        for key,value in values.items():counts[key]+=int(value.sum())
    assert counts==doc['counts']
    with np.load(bound(inventory['payload']),allow_pickle=False) as f:
        for kind,extra in doc['additional_touched_stamp_components'].items():
            lab=f[kind+'_labels'];found=set()
            for start in range(0,h,128):
                s=(slice(start,min(h,start+128)),slice(None));found.update(int(i) for i in np.unique(lab[s][required[s]]) if i)
            assert sorted(found-{r['component'] for r in inventory['components'][kind]['records']})==extra
    post=load_json(bound(cfg['inputs']['global_uplands']))
    with np.load(bound(post['payloads']['group']),allow_pickle=False) as f:groups=f['upl_group']
    touched=set()
    for start in range(0,h,128):
        s=(slice(start,min(h,start+128)),slice(None));touched.update(int(i) for i in np.unique(groups[s][required[s]]) if i>0)
    assert sorted(touched-set(inventory['all_owned_upland_groups']))==doc['potential_additional_upland_groups']
    missing=sorted(set(selected_p)-{r['global_label'] for r in passes['records']})
    assert missing==doc['missing_pass_records']
    checks=dict(all_global_lone_geometry_matches_original_prefixes=True,full_and_rounded_radius_rules_preserved=True,
        original_ring_and_native_edges_exact=True,independent_graph_fixed_point_exact=True,all_stored_masks_exact=True,
        coverage_partition_independently_counted=True,new_component_and_group_dependencies_exact=True,
        missing_pass_records_exact=True,no_complete_numeric_context_claim=not doc['complete_numeric_context'],
        no_all_operator_closure_claim=not doc['complete_all_operator_closure'],no_terrain_change_claim=not doc['terrain_changed'])
    dest=report.parent/'CARRAND_LONE_SPATIAL_CLOSURE_VERIFIED_v1.json'
    write_new_json(dest,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],original_geometry_prefixes=prefix,
        global_lones=len(checked),selected_lones=selected_l,added_lones=doc['added_lones'],selected_passes=selected_p,
        directed_dependency_edges_checked=edges,counts=counts,missing_pass_records=missing,
        additional_touched_stamp_components=doc['additional_touched_stamp_components'],potential_additional_upland_groups=doc['potential_additional_upland_groups'],
        complete_numeric_context=False,complete_all_operator_closure=False,terrain_changed=False,whole_fits_complete=False,
        scope='Real native component sizes passed through unedited original geometry prefixes, then an independent directed-graph fixed point and independently reconstructed spatial masks/counts. This qualifies conservative spatial dependency bounds only; actual original fit ordering and complete numerical state remain required.'))
    write_new_json(report,dict(passed=all(checks.values()),control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
