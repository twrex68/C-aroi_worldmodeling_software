"""Measure post-saddle component and complete D47 preparation dependencies."""
import ast
import numpy as np
from scipy import ndimage as ndi
from carrand_bounded_job_v1 import ROOT, load_json, file_identity, write_new_json
from launch_carrand_scoped_worker_v4 import bound


def worker(report, profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    source=load_json(bound(cfg['inputs']['regional_source']));assert source['passed']
    with np.load(bound(source['payload']),allow_pickle=False) as f:a={k:f[k] for k in f.files}
    applied=load_json(bound(cfg['inputs']['saddle_application']));verified=load_json(bound(cfg['inputs']['saddle_verified']))
    assert applied['passed'] and verified['passed'] and verified['saddle_application_verified']
    assert verified['inputs']['saddle_application']==cfg['inputs']['saddle_application']
    assert applied['inputs']['regional_source']==cfg['inputs']['regional_source']
    with np.load(bound(applied['payload']),allow_pickle=False) as f:post={k:f[k] for k in f.files}
    box=source['native_bbox'];h,w=source['native_shape'];owned=post['post_saddle_selected'];dom=post['dom']
    for target,key in dict(z_start='zs',ceiling='ceil',u_shape='u',k_mult='km',d_mult='dmf',acc_crit_km2='accf',family='fam',driver_protect='prot',driver_outlets='outl').items():a[target]=post[key]
    tree=ast.parse(bound(cfg['inputs']['driver']).read_text(encoding='utf-8'))
    constants={n.targets[0].id:ast.literal_eval(n.value) for n in tree.body
        if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) and n.targets[0].id in ('GROUP_PX','BUFFER_PX','ISO_MIN')}
    assert constants['GROUP_PX']==4 and constants['BUFFER_PX']==24
    lab,_=ndi.label(ndi.distance_transform_edt(~dom)<=constants['GROUP_PX'],np.ones((3,3),bool))
    labels=np.unique(lab[owned]);assert len(labels)==1 and labels[0]>0
    actual=(lab==labels[0])&dom;assert np.array_equal(actual,owned)
    yy,xx=np.where(owned);pad=constants['BUFFER_PX']
    native=[max(0,int(yy.min()+box[0])-pad),min(7572,int(yy.max()+box[0])+1+pad),
            max(0,int(xx.min()+box[2])-pad),min(8192,int(xx.max()+box[2])+1+pad)]
    assert native[0]>=box[0] and native[1]<=box[1] and native[2]>=box[2] and native[3]<=box[3]
    cut=(slice(native[0]-box[0],native[1]-box[0]),slice(native[2]-box[2],native[3]-box[2]))
    core_owned=owned[cut];um=dom&(a['upl_type']>0)
    groups=[]
    for ident in np.unique(a['upl_group'][um&owned]):
        m=um&owned&(a['upl_group']==ident)
        groups.append(dict(group=int(ident),cells=int(m.sum()),types=np.unique(a['upl_type'][m]).tolist()))
    contacts={}
    for klass,key in ((5,'lones'),(6,'hills')):
        ll,n=ndi.label(a['cls']==klass,np.ones((3,3),bool));close=ndi.binary_dilation(um,np.ones((3,3),bool),iterations=3)
        selected=set(int(k) for k in np.unique(ll[close&owned]) if k>0);rows=[]
        for k in selected:
            m=ll==k;ys,xs=np.where(m)
            rows.append(dict(local_id=k,cells=int(m.sum()),owned_cells=int((m&owned).sum()),
                bbox=[int(ys.min()+box[0]),int(ys.max()+box[0]+1),int(xs.min()+box[2]),int(xs.max()+box[2]+1)],
                touches_source_buffer_edge=bool(m[0].any() or m[-1].any() or m[:,0].any() or m[:,-1].any())))
        contacts[key]=rows
    context=[max(0,native[0]-96),min(7572,native[1]+96),max(0,native[2]-96),min(8192,native[3]+96)]
    # Reuse all already-preserved source cells; export only the outer ring.
    rects=[[context[0],box[0],context[2],context[3]],[box[1],context[1],context[2],context[3]],
           [box[0],box[1],context[2],box[2]],[box[0],box[1],box[3],context[3]]]
    tiles=[]
    for b in rects:
        for y in range(b[0],b[1],128):
            for x in range(b[2],b[3],384):
                bb=[y,min(y+128,b[1]),x,min(x+384,b[3])]
                tiles.append(dict(id=f'fit_context_{len(tiles):03d}',bbox=bb,cells=(bb[1]-bb[0])*(bb[3]-bb[2])))
    parts=[dict(part=i//8+1,tiles=tiles[i:i+8]) for i in range(0,len(tiles),8)]
    payload=report.parent/'CARRAND_FIT_REGION_PREPARATION_SUPPORT_v2.npz'
    with payload.open('xb') as f:np.savez_compressed(f,native_bbox=np.asarray(native),source_bbox=np.asarray(box),
        packed_owned=np.packbits(core_owned,axis=1,bitorder='little'),packed_upland=np.packbits(um[cut],axis=1,bitorder='little'))
    held=load_json(bound(cfg['inputs']['held_passes']))
    overlapping=[r for r in held['components'] if r['padded_bbox'][0]<context[1] and r['padded_bbox'][1]>context[0]
                 and r['padded_bbox'][2]<context[3] and r['padded_bbox'][3]>context[2]]
    geometry=load_json(bound(cfg['inputs']['held_geometry']))
    geometry_labels=sorted(r['global_label'] for r in geometry['records'])
    checks=dict(actual_post_saddle_ownership_exact=True,original_driver_buffer_used=True,owned_cells_preserved=int(core_owned.sum())==applied['counts']['post_saddle_selected'],
        all_source_fixed_cells_held=not bool((owned&a['fixed']).any()),finite_source_heights=bool(np.isfinite(a['z_start']).all()),
        source_floors_met=bool((a['z_start']>=a['carrand_minimum_land_height_m']-.002).all()),
        entire_extended_context_has_all_original_held_effects=sorted(r['label'] for r in overlapping)==geometry_labels,
        saddle_application_independently_verified=True,
        outer_context_complements_preserved_source=sum(t['cells'] for t in tiles)+owned.size==(context[1]-context[0])*(context[3]-context[2]))
    dest=report.parent/'CARRAND_FIT_REGION_PREPARATION_SUPPORT_v2.json'
    write_new_json(dest,dict(passed=all(checks.values()),checks={k:bool(v) for k,v in checks.items()},inputs=cfg['inputs'],
        initial_region=source['initial_region'],native_bbox=native,native_shape=list(core_owned.shape),source_bbox=box,
        source_cells=owned.size,owned_cells=int(owned.sum()),proposed_context_bbox=context,missing_context_cells=sum(t['cells'] for t in tiles),
        tiles=tiles,parts=parts,held_pass_overlaps=overlapping,groups=groups,stamp_contacts=contacts,
        family_rough_cells={str(k):int((owned&(a['family']==k)&~um).sum()) for k in (3,5,18)},
        upland_type_cells={str(int(k)):int((owned&(a['upl_type']==k)).sum()) for k in np.unique(a['upl_type'][owned])},
        payload=dict(path=payload.relative_to(ROOT).as_posix(),**file_identity(payload)),
        full_driver_prepared=False,complete_nonlocal_operands_verified=False,terrain_grown=False,
        scope='Actual complete post-saddle component and original 24-cell tile buffer measured, with applied/verified held effects. A 96-cell outer context ring is scheduled, reusing the preserved source buffer and exact saddle overlay. This is the finite-context starting extent; whole stamps/groups, nearest donors, global noise normalization and subsequent D47 operators still require proof.'))
    write_new_json(report,dict(passed=all(checks.values()),control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
