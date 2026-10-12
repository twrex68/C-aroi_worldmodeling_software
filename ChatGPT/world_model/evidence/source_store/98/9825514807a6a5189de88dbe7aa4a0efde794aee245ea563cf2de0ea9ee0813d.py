"""Independently reconstruct the retained global envelope's target topology."""
import ast
import gc
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
from adopt_saral_feature_cuts_v2 import read
from carrand_source_context_v1 import Members
from inspect_carrand_source_support_v1 import member_crops

PROFILE=PKG/'profiles/carrand_global_growth_support_verified_v1.json'


def worker(report):
    cfg=load_json(PROFILE);docs={k:read(r) for k,r in cfg['inputs'].items()};checks={};metrics=[]
    refined=docs['refined'];targets=refined['targets'];box=targets[0]['source_rectangle_with_24_cell_buffer']
    assert all(t['source_rectangle_with_24_cell_buffer']==box for t in targets)
    path=ROOT/refined['payload']['path'];assert file_identity(path)['sha256']==refined['payload']['sha256']
    byte_box=[box[0],box[1],box[2]//8,(box[3]+7)//8];packed=member_crops(path,'packed_initial_source_domain_upper',[byte_box])[0]
    offset=box[2]-byte_box[2]*8;mask=np.unpackbits(packed,axis=1,bitorder='little')[:,offset:offset+box[3]-box[2]].astype(bool);del packed
    # Independent integer-disk dilation: union of horizontal intervals at each
    # vertical offset. The producer uses binary_dilation with a disk struct.
    near=np.zeros_like(mask)
    for dy in range(-4,5):
        half=int(np.sqrt(16-dy*dy));horizontal=ndi.maximum_filter1d(mask,size=2*half+1,axis=1,mode='constant',cval=0)
        if dy<0:near[:dy]|=horizontal[-dy:]
        elif dy>0:near[dy:]|=horizontal[:-dy]
        else:near|=horizontal
    del horizontal
    lab,n=ndi.label(near,np.ones((3,3),bool));del near
    seeds={}
    for key in ('carried_1','carried_2'):
        row=docs[key];p=ROOT/row['payload']['path'];assert file_identity(p)['sha256']==row['payload']['sha256']
        b=row['bbox']
        with np.load(p,allow_pickle=False) as f:
            labels=f['lone_stamp_label'];dom=~f['protect']&(f['u_shape']>0)&(np.isin(f['cls'],(4,5,6,11))|f['lem_extra'])
            for label in (100,103,108):
                flat=np.flatnonzero((labels==label)&dom)
                if flat.size:
                    seeds[label]=[int(flat[0]//labels.shape[1]+b[0]),int(flat[0]%labels.shape[1]+b[2])]
        del labels,dom
    groups=set()
    for t in targets:
        y,x=seeds[t['lone']];ident=int(lab[y-box[0],x-box[2]]);assert ident>0;groups.add(ident)
        m=lab==ident;ys=np.flatnonzero(m.any(axis=1));xs=np.flatnonzero(m.any(axis=0))
        bbox=[int(ys[0]+box[0]),int(ys[-1]+box[0]+1),int(xs[0]+box[2]),int(xs[-1]+box[2]+1)]
        count=int(m.sum());closed=not (m[0].any() or m[-1].any() or m[:,0].any() or m[:,-1].any())
        checks['mountain_'+str(t['lone'])+'_monolithic_group_exact']=bbox==t['dilated_group_bbox'] and count==t['dilated_envelope_cells']
        checks['mountain_'+str(t['lone'])+'_component_closed_inside_full_known_mask']=closed
        metrics.append(dict(lone=t['lone'],seed_native_yx=[y,x],dilated_group_bbox=bbox,dilated_group_cells=count,possible_source_cells=int((m&mask).sum())))
    checks['three_targets_share_same_initial_envelope_component']=len(groups)==1
    del lab,mask,m;gc.collect()
    # Verify packing, membership remaps and totals across every native row.
    for key,raw_member,packed_member,refname,mapfn in (
        ('lones','provisional_candidate_component','packed_accepted_cluster','accepted_membership',lambda f:f['accepted_final_id'][f['provisional_to_final']]),
        ('land','provisional_land_component','packed_nonmain_land','nonmain_land',lambda f:(f['provisional_to_final']!=0)&(f['provisional_to_final']!=docs['land']['mainland_component']))):
        doc=docs[key];raw=doc['payloads']['provisional_labels'];keep=doc['payloads'][refname]
        for r in (raw,keep):assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
        with np.load(ROOT/keep['path'],allow_pickle=False) as f:mapping=mapfn(f)
        src=Members({'label':(ROOT/raw['path'],raw_member)});packed=Members({'bits':(ROOT/keep['path'],packed_member)})
        equal=True;count=0;h,w=src.shape
        for y in range(0,h,47):
            size=min(47,h-y);expected=mapping[src.rows(size)['label']]
            actual=np.unpackbits(packed.rows(size)['bits'],axis=1,count=w,bitorder='little').astype(bool)
            equal &= np.array_equal(actual,expected);count+=int(actual.sum())
        src.close();packed.close()
        checks[key+'_entire_native_bitpack_matches_component_remap']=equal
        checks[key+'_whole_native_retained_total_exact']=count==doc['accepted_cells' if key=='lones' else 'nonmain_land_cells']
        del expected,actual,mapping
    # Different strip length from both producers, using the saved bit fields.
    r0=docs['coarse']['payload'];r1=refined['payload']
    for r in (r0,r1):assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
    packed=Members({'a':(ROOT/r0['path'],'packed_initial_source_domain_upper'),'b':(ROOT/r1['path'],'packed_initial_source_domain_upper')})
    added=removed=total=0;table=np.unpackbits(np.arange(256,dtype=np.uint8)[:,None],axis=1).sum(axis=1)
    for y in range(0,refined['native_shape'][0],47):
        v=packed.rows(min(47,refined['native_shape'][0]-y));a,b=v['a'],v['b']
        added+=int(table[b&~a].sum());removed+=int(table[a&~b].sum());total+=int(table[b].sum())
    packed.close()
    checks['refinement_whole_native_subset_and_counts_exact']=added==0 and removed==refined['removed_false_possible_cells'] and total==refined['upper_source_domain_cells']
    assert all(checks.values()),checks
    out=report.parent/'CARRAND_GLOBAL_GROWTH_SUPPORT_VERIFIED_v1.json'
    write_new_json(out,dict(passed=True,inputs=cfg['inputs'],checks=checks,targets=metrics,
        source_rectangle=box,source_rectangle_cells=(box[1]-box[0])*(box[3]-box[2]),
        scope='Independent monolithic topology of the saved conservative initial-growth envelope, plus every native membership/remap bit and refinement subset count. Source masks do not certify actual prepared driver groups or complete upland fit support. No height solver or hydraulic gate ran.'))
    write_new_json(report,dict(passed=True,checks=checks,control=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))


if __name__=='__main__':
    local=Path(__file__).parent;seen=set();queue=[Path(__file__)]
    while queue:
        for node in ast.walk(ast.parse(queue.pop().read_text(encoding='utf-8'))):
            names=[node.module] if isinstance(node,ast.ImportFrom) and node.module else [a.name for a in node.names] if isinstance(node,ast.Import) else []
            for name in names:
                child=local/(name.split('.')[0]+'.py')
                if child.exists() and child not in seen:seen.add(child);queue.append(child)
    raise SystemExit(run(__file__,PROFILE,worker,extra_sources=tuple(sorted(seen))))
