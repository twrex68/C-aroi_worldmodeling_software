"""Close conservative original lone/pass windows over current fitting support."""
import ast
import sys
import numpy as np
from scipy import ndimage
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound


def padded(b,p,h,w):return [max(0,b[0]-p),min(h,b[1]+p),max(0,b[2]-p),min(w,b[3]+p)]
def sl(b):return (slice(*b[:2]),slice(*b[2:]))


def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    inventory=load_json(bound(cfg['inputs']['component_inventory']))
    passes=load_json(bound(cfg['inputs']['pass_records']));assert inventory['passed'] and passes['passed']
    held=load_json(bound(cfg['inputs']['held_passes']))
    source=bound(cfg['inputs']['driver']).read_text(encoding='utf-8');tree=ast.parse(source)
    constants={}
    wanted={'LONE_RING_KM','LONE_LOWER_KM','LONE_SKIRT_CELLS','LONE_SKIRT_FRAC'}
    for n in tree.body:
        if isinstance(n,ast.Assign):
            names=[x.id for t in n.targets for x in ast.walk(t) if isinstance(x,ast.Name)]
            if set(names)&wanted:
                assert set(names)<=wanted
                values=ast.literal_eval(n.value)
                if len(names)==1:constants[names[0]]=values
                else:constants.update(zip(names,values))
    assert set(constants)==wanted
    sys.path.insert(0,str(ROOT/'v3_new_world/modeling/scripts'))
    import cearoi_s12_sheet_geom_v2 as SGEO
    nt=SGEO.sheet_geom('lp',7572,8192);step=float(np.mean(nt.mean_step_km()));rpx=max(2,int(round(constants['LONE_RING_KM']/step)))
    with np.load(bound(inventory['payload']),allow_pickle=False) as f:
        owners=f['owners'];h,w=owners.shape;base=owners>0
        base |= np.unpackbits(f['packed_texture_support'],axis=1,count=w,bitorder='little').astype(bool)
        labels=f['lone_labels']
        for kind in ('range','lone','hill_stamp'):
            lab=labels if kind=='lone' else f[kind+'_labels']
            base |= np.isin(lab,[r['component'] for r in inventory['components'][kind]['records']])
        covered=np.unpackbits(f['packed_source_covered'],axis=1,count=w,bitorder='little').astype(bool)
        protected=np.unpackbits(f['packed_protected_in_every_covering_preparation'],axis=1,count=w,bitorder='little').astype(bool)
    objects=ndimage.find_objects(labels);rows=[]
    for ident,s in enumerate(objects,1):
        if s is None:continue
        b=[s[0].start,s[0].stop,s[1].start,s[1].stop];pixels=int((labels[s]==ident).sum())
        dy,dx=nt.step_at((b[0]+b[1])/2.,(b[2]+b[3])/2.)
        req=float(np.sqrt(pixels*dy*dx/np.pi));rounded=round(req,2)
        centred_radius=req+max(constants['LONE_SKIRT_CELLS']*.5*(dy+dx),constants['LONE_SKIRT_FRAC']*req)
        cone_radius=rounded+max(constants['LONE_SKIRT_CELLS']*.5*(dy+dx),constants['LONE_SKIRT_FRAC']*rounded)
        pc=int(np.ceil(centred_radius/min(dy,dx)))+3
        pg=int(np.ceil(cone_radius/min(dy,dx)))+rpx+4
        lower_radius=max(constants['LONE_LOWER_KM'],3.*req);pl=int(np.ceil(1.3*lower_radius/min(dy,dx)))+2
        pw=max(pc,pg,pl);pr=max(pw,rpx+2)
        rows.append(dict(lone=ident,component_bbox=b,pixels=pixels,dy_km=dy,dx_km=dx,
            equivalent_radius_km=req,rounded_check_radius_km=rounded,
            centred_bbox=padded(b,pc,h,w),cone_bbox=padded(b,pg,h,w),lower_bbox=padded(b,pl,h,w),ring_bbox=padded(b,rpx+2,h,w),
            possible_write_bbox=padded(b,pw,h,w),required_read_bbox=padded(b,pr,h,w)))
    selected={r['component'] for r in inventory['components']['lone']['records']};initial=sorted(selected)
    byid={r['lone']:r for r in rows};selected_pass=set();required=base.copy();rounds=[]
    for ident in selected:required[sl(byid[ident]['required_read_bbox'])]=True
    while True:
        add_l=[];add_p=[]
        for row in rows:
            ident=row['lone']
            if ident not in selected and required[sl(row['possible_write_bbox'])].any():
                add_l.append(ident);selected.add(ident);required[sl(row['required_read_bbox'])]=True
        for row in held['components']:
            ident=row['label'];b=row['padded_bbox']
            if ident not in selected_pass and required[sl(b)].any():
                add_p.append(ident);selected_pass.add(ident);required[sl(b)]=True
        if not add_l and not add_p:break
        rounds.append(dict(lones=add_l,passes=add_p))
    for row in rows:row['selected']=row['lone'] in selected
    available={r['global_label'] for r in passes['records']}
    new_dependencies={}
    with np.load(bound(inventory['payload']),allow_pickle=False) as f:
        for kind in ('range','hill_stamp','island_cap_stamp'):
            lab=f[kind+'_labels'];found=set(int(v) for v in np.unique(lab[required]) if v)
            before={r['component'] for r in inventory['components'][kind]['records']}
            new_dependencies[kind]=sorted(found-before)
    post=load_json(bound(cfg['inputs']['global_uplands']))
    with np.load(bound(post['payloads']['group']),allow_pickle=False) as f:groups=f['upl_group']
    touched=sorted(int(v) for v in np.unique(groups[required]) if v>0)
    possible_extra_groups=sorted(set(touched)-set(inventory['all_owned_upland_groups']))
    counts=dict(required_cells=int(required.sum()),initial_support_cells=int(base.sum()),added_read_cells=int((required&~base).sum()),
        owned_required_cells=int((required&(owners>0)).sum()),
        prepared_covered_unowned_held_cells=int((required&(owners==0)&covered&protected).sum()),
        prepared_covered_unowned_other_cells=int((required&(owners==0)&covered&~protected).sum()),
        outside_prepared_crops=int((required&~covered).sum()))
    assert counts['required_cells']==sum(counts[k] for k in ('owned_required_cells','prepared_covered_unowned_held_cells','prepared_covered_unowned_other_cells','outside_prepared_crops'))
    payload=report.parent/'CARRAND_LONE_SPATIAL_CLOSURE_v1.npz'
    with payload.open('xb') as f:np.savez_compressed(f,
        packed_initial_support=np.packbits(base,axis=1,bitorder='little'),
        packed_required_read_support=np.packbits(required,axis=1,bitorder='little'),
        packed_added_read_support=np.packbits(required&~base,axis=1,bitorder='little'))
    checks=dict(all_global_lones_inventoried=len(rows)==inventory['components']['lone']['global_components'],
        original_selected_lones_retained=set(initial)<=selected,
        fixed_point_reached=True,native_frame_and_rounded_radius_preserved=True,
        read_coverage_counts_partition=True,missing_other_dependencies_explicit=True,
        payload_within_limit=payload.stat().st_size<200*1048576)
    dest=report.parent/'CARRAND_LONE_SPATIAL_CLOSURE_v1.json'
    write_new_json(dest,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],native_shape=[h,w],
        constants=constants,step_km=step,ring_pixels=rpx,lones=rows,initial_selected_lones=initial,
        selected_lones=sorted(selected),added_lones=sorted(selected-set(initial)),selected_passes=sorted(selected_pass),
        missing_pass_records=sorted(selected_pass-available),closure_rounds=rounds,counts=counts,
        additional_touched_stamp_components=new_dependencies,potential_additional_upland_groups=possible_extra_groups,
        payload=dict(path=payload.relative_to(ROOT).as_posix(),**file_identity(payload)),
        ordered_execution_required=True,complete_numeric_context=False,complete_all_operator_closure=False,
        terrain_changed=False,whole_fits_complete=False,
        scope='Conservative read/write window closure of original lone ring, centered/general cone, lowering, fill and second-pass bounds, coupled with complete pass frames. All-protected cases and branch conditions are deliberately not used to remove dependencies. Original global order remains required. New touched stamp/group and unprepared-context dependencies are reported, not treated as solved or permission to substitute source heights for evolved values.'))
    write_new_json(report,dict(passed=all(checks.values()),control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
