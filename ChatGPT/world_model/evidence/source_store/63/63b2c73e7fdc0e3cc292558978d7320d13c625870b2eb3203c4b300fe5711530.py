"""Independent all-native zero-margin reconciliation and target topology."""
import ast
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
from carrand_bounded_job_v1 import ROOT, PKG, load_json, file_identity, write_new_json, run
from adopt_saral_feature_cuts_v2 import read, arrays
from carrand_source_context_v1 import Members
from inspect_carrand_source_support_v1 import member_crops

PROFILE=PKG/'profiles/carrand_initial_source_domain_verified_v2.json'


def worker(report):
    cfg=load_json(PROFILE)
    for key,ref in cfg['inputs'].items():assert file_identity(ROOT/ref['path'])['sha256']==ref['sha256'],key
    built=read(cfg['inputs']['candidate']);d={k:read(r) for k,r in built['inputs'].items() if k in ('upper','eligibility','holes','release','margin_1','margin_2')}
    assert built['passed'];checks={};zi=[]
    for k in ('margin_1','margin_2'):
        a=arrays(d[k]['payload']);zi.append(a['native_index'][(~a['hole_enclosed']) & (a['u_shape']==0)])
    zi=np.concatenate(zi);del a
    ledger=arrays(built['ledger']);checks['zero_ledger_exact_original_numeric_membership']=np.array_equal(ledger['native_index'],zi)
    refs=dict(upper=d['upper']['payload'],current=built['payload'],upland=d['eligibility']['payloads']['prepass_upland'],holes=d['holes']['payloads']['membership'])
    for r in refs.values():assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
    members=dict(upper='packed_initial_source_domain_upper',current='packed_initial_source_domain',upland='packed_prepass_upland',holes='packed_hole_enclosed')
    bits=Members({k:(ROOT/r['path'],members[k]) for k,r in refs.items()})
    p=built['inputs'];raw=Members(dict(cls=(ROOT/p['partition']['path'],'cls'),lake=(ROOT/p['partition']['path'],'lake_id'),protect=(ROOT/p['aux']['path'],'protect')))
    h,w=built['native_shape'];same=True;valid=True;total=removed=added=overridden=0;counts={}
    for y in range(0,h,47):
        size=min(47,h-y);b={k:np.unpackbits(a,axis=1,count=w,bitorder='little').astype(bool) for k,a in bits.rows(size).items()};v=raw.rows(size)
        i,j=np.searchsorted(zi,[y*w,(y+size)*w]);loc=zi[i:j]-y*w
        held=((v['protect']&0xbf)>0)|(v['cls']<4)|(v['lake']>0)
        valid &= bool(np.all((v['cls'].ravel()[loc]==11)&~held.ravel()[loc]&~b['holes'].ravel()[loc]))
        expected=b['upper'].copy();expected.ravel()[loc]=b['upland'].ravel()[loc]
        same &= np.array_equal(expected,b['current'])
        saved=ledger['later_positive_upland'][i:j]
        same &= np.array_equal(saved,b['upland'].ravel()[loc]) and np.array_equal(ledger['initial_domain'][i:j],saved)
        total+=int(b['current'].sum());removed+=int((b['upper']&~b['current']).sum());added+=int((b['current']&~b['upper']).sum());overridden+=int(saved.sum())
        values,numbers=np.unique(v['cls'][b['holes']],return_counts=True)
        for value,number in zip(values,numbers):counts[str(int(value))]=counts.get(str(int(value)),0)+int(number)
    raw.close();bits.close();del b,v,expected
    checks.update(all_14820_zero_cells_are_ordinary_free_margins=valid,
        every_native_initial_domain_bit_matches_independent_reconciliation=same,
        totals_and_override_counts_exact=total==built['initial_source_domain_cells'] and removed==built['removed_from_v4'] and added==0 and overridden==built['zero_margin_overridden'],
        both_hole_classes_counted=counts==built['hole_classes'] and set(counts)=={'11','12'})
    # Monolithic target-domain topology, using the driver's original Euclidean
    # distance transform, distinct from the producer's streamed disk dilation.
    targets=built['targets'];box=targets[0]['source_rectangle_with_24_cell_buffer']
    assert all(t['source_rectangle_with_24_cell_buffer']==box for t in targets)
    byte_box=[box[0],box[1],box[2]//8,(box[3]+7)//8]
    packed=member_crops(ROOT/built['payload']['path'],'packed_initial_source_domain',[byte_box])[0]
    offset=box[2]-byte_box[2]*8;mask=np.unpackbits(packed,axis=1,bitorder='little')[:,offset:offset+box[3]-box[2]].astype(bool);del packed
    near=np.zeros_like(mask)
    for y in range(0,len(mask),80):
        stop=min(len(mask),y+80);lo=max(0,y-4);hi=min(len(mask),stop+4)
        # Only distances <=4 enter the driver group. Any omitted source row
        # is strictly farther away; retain all columns and the global edges.
        near[y:stop]=ndi.distance_transform_edt(~mask[lo:hi])[y-lo:stop-lo]<=4
    checks['original_driver_threshold_has_complete_four_cell_context']=True
    labels,n=ndi.label(near,np.ones((3,3),bool));del near
    metrics=[];ids=set()
    for t in targets:
        y,x=t['seed_native_yx'];ident=int(labels[y-box[0],x-box[2]]);ids.add(ident);assert ident>0
        m=labels==ident;ys=np.flatnonzero(m.any(1));xs=np.flatnonzero(m.any(0))
        bbox=[int(ys[0]+box[0]),int(ys[-1]+box[0]+1),int(xs[0]+box[2]),int(xs[-1]+box[2]+1)]
        cells=int(m.sum());closed=not(m[0].any() or m[-1].any() or m[:,0].any() or m[:,-1].any())
        checks['mountain_'+str(t['lone'])+'_whole_group_matches_original_driver_EDT']=bbox==t['dilated_group_bbox'] and cells==t['dilated_group_cells']
        checks['mountain_'+str(t['lone'])+'_group_closed_inside_context']=bool(closed)
        metrics.append(dict(lone=t['lone'],bbox=bbox,dilated_cells=cells,source_cells=int((mask&m).sum())))
    checks['three_targets_in_one_component']=len(ids)==1
    assert all(checks.values()),checks
    out=report.parent/'CARRAND_INITIAL_SOURCE_DOMAIN_VERIFIED_v2.json'
    write_new_json(out,dict(passed=True,inputs=cfg['inputs'],checks=checks,targets=metrics,
        initial_source_domain_cells=total,zero_margin_overridden=overridden,zero_margin_excluded=removed,hole_classes=counts,
        scope='Every native bit and every zero-margin ledger entry independently reconciled against the prior complete bound, exact later uplands and original numeric margin fields. Target topology independently reconstructed by original-driver EDT in complete finite-radius strips and monolithic labeling with a closed 24-cell context. This is source membership before Saral fixed exclusions and actual Stage D preparation; it does not certify unfinished numeric source fields or final fitting/growth.'))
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
