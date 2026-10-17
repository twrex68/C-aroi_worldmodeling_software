"""Independently replay original casts/domain equations and full component closure."""
import ast
import gc
import numpy as np
from scipy import ndimage as ndi
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound
from carrand_growth_saddle_sources_v1 import MAPPING,PASS_KEYS,RAW_KEYS,providers,overlap

def ref(path):return dict(path=path.relative_to(ROOT).as_posix(),**file_identity(path))
def exact(a,b):return a.dtype==b.dtype and a.shape==b.shape and a.tobytes()==b.tobytes()

def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    candidate=load_json(bound(cfg['inputs']['candidate']));complete=load_json(bound(cfg['inputs']['complete_sources']))
    assert candidate['passed'] and candidate['inputs']['complete_sources']==cfg['inputs']['complete_sources']
    source_rows=[dict(r,**{k:load_json(bound(r['control']))[k] for k in ('native_bbox','native_shape')}) for r in complete['regions']]
    ps,held=providers(cfg,source_rows);originals={r['initial_region']:r for r in source_rows}
    tree=ast.parse(bound(cfg['inputs']['driver']).read_text(encoding='utf-8'))
    casts=[n for n in ast.walk(tree) if isinstance(n,ast.Assign) and 2013<=n.lineno<=2015];assert len(casts)==9
    cast_code=compile(ast.Module(body=sorted(casts,key=lambda n:(n.lineno,n.col_offset)),type_ignores=[]),'<original global pass casts>','exec')
    codes=[compile(ast.Module(body=[next(n for n in ast.walk(tree) if isinstance(n,t) and n.lineno==line)],type_ignores=[]),'<original domain equation>','exec') for t,line in ((ast.Assign,2004),(ast.Assign,2058),(ast.AugAssign,2553))]
    inventory=load_json(bound(cfg['inputs']['inventory']))
    with np.load(bound(inventory['payload']),allow_pickle=False) as f:existing=f['owners']
    active=load_json(bound(cfg['inputs']['active_context']))
    with np.load(bound(active['payload']),allow_pickle=False) as f:need={k:f[k] for k in ('native_index','source_group','source_type','source_class')}
    needed=need['native_index'];coverage=np.zeros(len(needed),np.uint8);rows=[];all_ids=[];all_regions=[];all_components=[];checks={};field_checks=0
    yy,xx=np.mgrid[-4:5,-4:5];disk=yy*yy+xx*xx<=16
    for row in candidate['regions']:
        label=row['initial_region'];src=originals[label];doc=load_json(bound(row['control']));b=row['native_bbox'];h,w=src['native_shape']
        assert doc['passed'] and doc['source']==src['control'] and doc['source_payload']==src['payload'] and doc['payload']==row['payload']
        with np.load(bound(src['payload']),allow_pickle=False) as f:raw={k:f[k] for k in f.files}
        with np.load(bound(row['payload']),allow_pickle=False) as f:a={k:f[k] for k in f.files}
        assert set(a)==set(raw)|set(PASS_KEYS)|{'post_saddle_domain','initial_source_domain','candidate_growth_own'}
        env={v:raw[k].copy() for k,v in MAPPING.items()};env['np']=np;exec(cast_code,env)
        expected={k:env[v] for k,v in MAPPING.items()}
        expected.update({k:np.ones((h,w),np.float64) if k=='ps_wapp' else np.zeros((h,w),bool) for k in PASS_KEYS})
        support=np.zeros(h*w,np.uint8);contacts=[]
        for pi,p in enumerate(ps,1):
            for hp in p['passes']:
                cut=overlap(b,hp['padded_bbox'])
                if cut is None:continue
                gy,gx=np.mgrid[cut[0]:cut[1],cut[2]:cut[3]];native=gy.ravel()*8192+gx.ravel()
                loc=(native//8192-b[0])*w+native%8192-b[2];pw=p['bbox'][3]-p['bbox'][2]
                old=(native//8192-p['bbox'][0])*pw+native%8192-p['bbox'][2]
                assert ((support[loc]==0)|(support[loc]==pi)).all();support[loc]=pi;contacts.append(hp['label'])
                for k in RAW_KEYS:assert exact(raw[k].ravel()[loc],p['raw'][k].ravel()[old]),(label,hp['label'],k)
                for k,v in MAPPING.items():expected[k].ravel()[loc]=p['post'][v].ravel()[old]
                for k in PASS_KEYS:expected[k].ravel()[loc]=p['post'][k].ravel()[old]
        assert sorted(contacts)==doc['held_pass_contacts']==row['held_pass_contacts']==[p['label'] for p in held['components'] if overlap(b,p['padded_bbox'])]
        for k in raw:
            # Expanded raw contexts carry the PRE-saddle domain under this key.
            # Its before/after values are independently replayed by the original
            # AST below, rather than incorrectly asserted unchanged here.
            if k=='post_saddle_domain':continue
            assert exact(a[k],expected[k] if k in MAPPING else raw[k]),(label,k);field_checks+=1
        for k in PASS_KEYS:assert exact(a[k],expected[k]),(label,k);field_checks+=1
        e=dict(np=np,prot=raw['driver_protect'],u=raw['u_shape'],cls=raw['cls'],extra=raw['lem_extra'],DOMAIN_CLS=(4,5,6,11),saral_controls={'fixed':raw['fixed']},**{k:expected[k] for k in ('ps_rel','ps_crest','ps_spur')})
        exec(codes[0],e);before=e['dom'].copy();exec(codes[1],e);exec(codes[2],e);dom=e['dom']
        assert exact(before,a['initial_source_domain']) and exact(dom,a['post_saddle_domain'])
        lab,n=ndi.label(ndi.binary_dilation(dom,structure=disk),np.ones((3,3),bool));ids=np.unique(lab[raw['saved_own']&dom]);assert len(ids)>0 and ids[0]>0
        connected=np.isin(lab,ids);selected=connected&dom
        assert exact(selected,a['candidate_growth_own']) and not (connected[0].any() or connected[-1].any() or connected[:,0].any() or connected[:,-1].any())
        # An omitted source cell can dilate four cells into this rectangle;
        # eight-neighbour labeling can bridge one more. Keep the complete
        # selected dilated support beyond that entire five-cell strip.
        cy,cx=np.where(connected);margins=[]
        if b[0]>0:margins.append(int(cy.min())+1)
        if b[1]<7572:margins.append(h-int(cy.max()))
        if b[2]>0:margins.append(int(cx.min())+1)
        if b[3]<8192:margins.append(w-int(cx.max()))
        omitted_clearance=min(margins) if margins else None
        assert omitted_clearance is None or omitted_clearance>5,(label,omitted_clearance)
        del cy,cx
        assert not (selected&~raw['saved_own']&~expected['ps_rel']).any()
        assert not (raw['saved_own']&~selected&~(expected['ps_crest']|expected['ps_spur'])).any()
        assert not (selected&(expected['driver_protect']|raw['fixed'])).any()
        component_rows=[];component_key=np.zeros((h,w),np.int64)
        for ident in ids:
            y,x=np.where((lab==ident)&dom);first=int((y[0]+b[0])*8192+x[0]+b[2]);component_key[y,x]=first
            component_rows.append(dict(local_component=int(ident),cells=len(y),first_native_index=first,bbox=[int(y.min()+b[0]),int(y.max()+b[0]+1),int(x.min()+b[2]),int(x.max()+b[2]+1)]))
        assert component_rows==doc['components']
        y,x=np.where(selected);native=(y+b[0])*8192+x+b[2];assert not existing.ravel()[native].any()
        all_ids.append(native);all_regions.append(np.full(len(native),label,np.int16));all_components.append(component_key[y,x])
        lo,hi=np.searchsorted(needed,[b[0]*8192,b[1]*8192]);ix=np.arange(lo,hi);nx=needed[ix]%8192;ix=ix[(nx>=b[2])&(nx<b[3])]
        ny,nx=needed[ix]//8192-b[0],needed[ix]%8192-b[2];keep=selected[ny,nx];ix,ny,nx=ix[keep],ny[keep],nx[keep];coverage[ix]+=1
        for k,v in (('source_group','upl_group'),('source_type','upl_type'),('source_class','cls')):assert exact(need[k][ix],a[v][ny,nx])
        counts=dict(initial_candidate_cells=int(raw['saved_own'].sum()),post_saddle_candidate_cells=int(selected.sum()),added_cells=int((selected&~raw['saved_own']).sum()),removed_cells=int((raw['saved_own']&~selected).sum()),candidate_components=len(ids),all_buffer_domain_cells=int(dom.sum()),pass_support_cells=int((support>0).sum()))
        assert counts==doc['counts']==row['counts']
        assert exact(a['z_start'][raw['fixed']],raw['z_start'][raw['fixed']].astype(np.float32)) and (a['z_start']>=a['carrand_minimum_land_height_m']-.002).all()
        checks['region_%03d_independent_fields_domain_and_components'%label]=True;rows.append(dict(initial_region=label,source=src['control'],candidate=row['control'],counts=counts,components=component_rows,held_pass_contacts=contacts,omitted_source_clearance_cells=omitted_clearance))
        del raw,a,env,expected,e,lab,dom,selected,connected,component_key;gc.collect()
    index=np.concatenate(all_ids);region=np.concatenate(all_regions);component=np.concatenate(all_components);order=np.argsort(index);index=index[order];region=region[order];component=component[order]
    assert np.all(np.diff(index)>0) and (coverage==1).all() and len(needed)==504803
    counts=dict(regions=len(rows),source_cells=sum((r['native_bbox'][1]-r['native_bbox'][0])*(r['native_bbox'][3]-r['native_bbox'][2]) for r in candidate['regions']),initial_candidate_cells=sum(r['counts']['initial_candidate_cells'] for r in rows),post_saddle_candidate_cells=len(index),added_cells=sum(r['counts']['added_cells'] for r in rows),removed_cells=sum(r['counts']['removed_cells'] for r in rows),candidate_components=sum(r['counts']['candidate_components'] for r in rows),required_active_context_cells=len(needed),payload_bytes=sum(r['payload']['bytes'] for r in candidate['regions']))
    assert counts==candidate['counts']
    checks.update(original_cast_and_domain_AST_executed=True,all_payload_fields_bytes_and_dtypes_exact=True,independent_global_index_transfer_exact=True,independent_disk_component_closure_exact=True,all504803_required_source_identities_once=True,all_candidate_components_disjoint=True,all_omitted_source_dilation_and_adjacency_excluded=True,all_existing_fitting_targets_disjoint=True,all_counts_exact=True,no_erosion_admission=not candidate['new_erosion_admitted'])
    payload=report.parent/'CARRAND_GROWTH_COMPONENT_CANDIDATES_v2.npz'
    with payload.open('xb') as f:np.savez_compressed(f,native_index=index,initial_region=region,component_first_native_index=component)
    dest=report.parent/'CARRAND_GROWTH_POSTSADDLE_SOURCES_VERIFIED_v2.json'
    write_new_json(dest,dict(passed=True,checks=checks,inputs=cfg['inputs'],regions=rows,counts=counts,field_checks=field_checks,payload=ref(payload),actual_component_candidates_complete=True,source_saddle_phase_verified=True,full_driver_prepared=False,new_erosion_admitted=False,whole_fits_complete=False,scope='Every carried source field independently reconstructed with original AST casts and global-index gathers. Original domain equations and integer-disk grouping prove complete computation-only component candidates, disjointness from existing targets and exact coverage of all504803 required active source identities. Native transient preparation, complete nonlocal operands, working-grid proof and erosion admission remain pending.'))
    write_new_json(report,dict(passed=True,control=ref(dest)))
