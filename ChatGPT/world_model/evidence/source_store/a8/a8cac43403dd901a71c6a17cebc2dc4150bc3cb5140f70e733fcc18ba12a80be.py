"""Independent nearest distances and whole native group support for preparation."""
def worker(report,profile):
    import gc
    import hashlib
    import numpy as np
    from scipy import ndimage as ndi
    from scipy.spatial import cKDTree
    from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
    from launch_carrand_scoped_worker_v5 import bound
    def identity(p):return dict(path=p.relative_to(ROOT).as_posix(),**file_identity(p))
    def digest(a):return hashlib.sha256(memoryview(np.ascontiguousarray(a)).cast('B')).hexdigest()
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    spatial=load_json(bound(cfg['inputs']['spatial_contexts']));groups=load_json(bound(cfg['inputs']['global_groups']))
    verified=load_json(bound(cfg['inputs']['global_groups_verified']))
    assert spatial['passed'] and spatial['all_local_spatial_gates_passed'] and groups['passed'] and verified['passed']
    assert verified['inputs']['postpass']==cfg['inputs']['global_groups']
    with np.load(bound(groups['payloads']['type']),allow_pickle=False) as f:gt=f['upl_type']
    with np.load(bound(groups['payloads']['group']),allow_pickle=False) as f:gg=f['upl_group']
    assert gt.shape==gg.shape==(7572,8192)
    all_counts=np.bincount(gg.ravel());type3_counts=np.bincount(gg[gt==3],minlength=len(all_counts))
    assert all(int(all_counts[r['group']])==r['cells'] for r in groups['groups'])
    records={r['group']:r for r in groups['groups']}
    binding=load_json(bound(cfg['inputs']['source_binding']));part=binding['inputs']['partition'];pp=ROOT/part['path']
    pi=file_identity(pp);assert pi['sha256']==part['sha256'];partition=dict(path=part['path'],**pi)
    with np.load(bound(partition),allow_pickle=False) as f:whole_cls=f['cls']
    step=(2.246173509136839+1.8429919900679752)/2
    density=ndi.gaussian_filter(np.isin(whole_cls,(5,6)).astype(np.float32),max(1.,15/step));maximum=float(density.max())
    rows=[];checks={};water_queries=clock_queries=group_checks=0
    for row in spatial['regions']:
        label=row['initial_region'];b=row['native_bbox'];cb=row['core_bbox'];h,w=b[1]-b[0],b[3]-b[2]
        src=load_json(bound(row['control']));assert src['local_spatial_checks_complete']
        with np.load(bound(row['payload']),allow_pickle=False) as f:
            a={k:f[k] for k in ('cls','u_shape','post_saddle_domain','upl_type','upl_group','candidate_growth_own','effective_water')}
        with np.load(bound(row['geometry']),allow_pickle=False) as f:g={k:f[k] for k in f.files}
        sl=(slice(b[0],b[1]),slice(b[2],b[3]));core=np.zeros((h,w),bool);core[cb[0]-b[0]:cb[1]-b[0],cb[2]-b[2]:cb[3]-b[2]]=True
        yy,xx=np.ogrid[:h,:w];omitted=np.full((h,w),np.inf)
        if b[0]>0:omitted=np.minimum(omitted,yy+1)
        if b[1]<7572:omitted=np.minimum(omitted,h-yy)
        if b[2]>0:omitted=np.minimum(omitted,xx+1)
        if b[3]<8192:omitted=np.minimum(omitted,w-xx)
        dom=a['post_saddle_domain'];um=dom&(a['upl_type']>0)
        local=dict(registration=g['native_bbox'].tolist()==b,global_type_exact=np.array_equal(a['upl_type'],gt[sl]),global_group_exact=np.array_equal(a['upl_group'],gg[sl]),original_partition_classes_exact=np.array_equal(a['cls'],whole_cls[sl]),original_global_density_exact=np.array_equal(g['stamp_density'],density[sl]/max(maximum,1e-6)),global_density_max_exact=src['whole_sheet_stamp_density_max']==maximum,packed_um_exact=np.array_equal(um,np.unpackbits(g['packed_um'],axis=1,count=w,bitorder='little').astype(bool)))
        radius=int(4*(10/step)+.5);needed=ndi.binary_dilation(core,np.ones((3,3),bool),iterations=radius)
        near=ndi.binary_dilation(um,np.ones((3,3),bool),iterations=3);plateau=np.zeros((h,w),bool)
        for klass,key in ((5,'lones'),(6,'hills')):
            labels,_=ndi.label(a['cls']==klass,np.ones((3,3),bool))
            selected=np.unique(labels[core&dom&(a['cls']==klass)]);selected=selected[selected>0]
            touched=np.intersect1d(selected,np.unique(labels[near]));touched=touched[touched>0]
            plateau|=np.isin(labels,touched)&dom
        local['plateau_clock_mask_exact']=np.array_equal(plateau,np.unpackbits(g['packed_plateau_stamp'],axis=1,count=w,bitorder='little').astype(bool))
        donor_records={}
        for key,mask,queries in (('water',a['effective_water'],needed&um&(a['upl_type']==1)),('upland',um,core&plateau)):
            points=np.column_stack(np.nonzero(queries));donors=np.column_stack(np.nonzero(mask))
            count=len(points)
            record=dict(queries=count,minimum_omitted_clearance=None)
            if count:
                assert len(donors)
                tree=cKDTree(donors);distance,_=tree.query(points,k=1,workers=1)
                qy,qx=points.T;ny=g[key+'_row'][qy,qx]-b[0];nx=g[key+'_col'][qy,qx]-b[2]
                valid=(ny>=0)&(ny<h)&(nx>=0)&(nx<w)
                assert valid.all()
                d2=(ny-qy).astype(np.int64)**2+(nx-qx).astype(np.int64)**2
                local[key+'_independent_nearest_distance']=bool(np.all(np.abs(distance**2-d2)<1e-8))
                local[key+'_actual_donor_membership']=bool(mask[ny,nx].all())
                clearance=omitted[qy,qx]-distance
                local[key+'_all_omitted_donors_strictly_farther']=bool((clearance>0).all())
                # Original EDT tie choice is replayed separately from the KD-tree distance oracle.
                _,indices=ndi.distance_transform_edt(~mask,return_indices=True)
                local[key+'_original_tie_choice_exact']=np.array_equal(ny,indices[0,qy,qx]) and np.array_equal(nx,indices[1,qy,qx])
                record['minimum_omitted_clearance']=float(clearance.min());del tree,indices
            donor_records[key]=record
        water_queries+=donor_records['water']['queries'];clock_queries+=donor_records['upland']['queries']
        group_rows=[]
        for gid in np.unique(a['upl_group'][needed&um&(a['upl_type']==3)]):
            gid=int(gid);members=(a['upl_group']==gid)&(a['upl_type']==3)
            rec=records[gid];gb=rec['bbox']
            complete=int(members.sum())==int(type3_counts[gid]) and b[0]<=gb[0] and gb[1]<=b[1] and b[2]<=gb[2] and gb[3]<=b[3]
            active=members&dom;assert active.any()
            ids=a['upl_group'][um&(a['upl_type']==3)];values=a['u_shape'][um&(a['upl_type']==3)]
            gmax=np.zeros(int(ids.max())+1,np.float32);np.maximum.at(gmax,ids,values)
            independent=np.float32(np.max(a['u_shape'][active]))
            exact=gmax[gid].tobytes()==independent.tobytes()
            local['group_%d_complete_native_members'%gid]=complete;local['group_%d_original_max_exact'%gid]=exact
            gy,gx=np.nonzero(members);idx=(gy.astype(np.int64)+b[0])*8192+gx+b[2]
            group_rows.append(dict(group=gid,native_members=int(members.sum()),active_members=int(active.sum()),global_bbox=gb,maximum_float32=float(independent),maximum_float32_bytes=independent.tobytes().hex(),membership_sha256=digest(idx),complete=bool(complete),maximum_exact=bool(exact)))
        group_checks+=len(group_rows)
        local={k:bool(v) for k,v in local.items()};assert all(local.values()),(label,local)
        rows.append(dict(initial_region=label,native_bbox=b,core_bbox=cb,source=row['control'],payload=row['payload'],geometry=row['geometry'],checks=local,donors=donor_records,island_groups=group_rows))
        checks['region_%03d'%label]=True
        del a,g,omitted,core,um,dom,needed,plateau,near,labels;gc.collect()
    dest=report.parent/'CARRAND_GROWTH_GEOMETRY_VERIFIED_v1.json'
    write_new_json(dest,dict(passed=True,checks=checks,inputs=cfg['inputs'],partition=partition,regions=rows,water_queries=water_queries,plateau_clock_queries=clock_queries,island_group_context_checks=group_checks,original_partition_density_replay_exact=True,nearest_donor_geometry_verified=True,whole_island_group_maxima_verified=True,global_current_class_density_equivalence_verified=False,full_driver_prepared=False,new_erosion_admitted=False,scope='KD-tree nearest-distance oracle plus original EDT tie replay for all used water and plateau-clock donors, strictly farther omitted support. Whole native group membership proves the original type3 group maxima have complete source support. Density matches original full partition globally normalized values; equivalence of current full-sheet class edits remains separate.'))
    write_new_json(report,dict(passed=True,control=identity(dest)))
