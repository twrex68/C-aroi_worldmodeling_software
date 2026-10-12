"""Stream a conservative whole-native source-domain envelope and its groups.

Bounding rectangles are deliberately overinclusive; they never supply heights.
This bounds initial source grouping, not later absorbed pass pockets or fits.
"""
import ast
import io
import zipfile
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
from adopt_saral_feature_cuts_v2 import read
from carrand_source_context_v1 import Members,Components

PROFILE=PKG/'profiles/carrand_global_growth_support_v1.json'


def envelope(values,y0,boxes):
    c=values['cls'];lid=values['lake_id'];bits=values['protect'];district=values['district']
    wet=np.isin(c,(0,1,2,3))|(lid>0)
    held=((bits&np.uint8(0xbf))>0)|wet
    support=district>0
    for b in boxes:
        a,z=max(y0,b[0]),min(y0+len(c),b[1])
        if a<z:support[a-y0:z-y0,b[2]:b[3]]=True
    # All original stamp/margin and possible released-pass cells are included.
    # Plain/valley cells can only gain source uplift in the bounded assignments.
    return ((~held)&(np.isin(c,(4,5,6,11))|(support&np.isin(c,(8,9,12))))) | (np.isin(c,(7,9))&~wet)


def worker(report):
    cfg=load_json(PROFILE)
    for k,v in cfg['inputs'].items():assert file_identity(ROOT/v['path'])['sha256']==v['sha256'],k
    docs={k:read(cfg['inputs'][k]) for k in ('support','membership','regions','holes','args','carried_1','carried_2')}
    args=docs['args']['sheets']['lp']['stageC']['args'];assert '--canyons' not in args
    boxes=[r['bbox'] for r in docs['membership']['components'] if r['accepted']]
    boxes += [r['native_bbox'] for r in docs['regions']['all_region_bounds']]
    for key in ('inventory_land','legacy_land'):
        boxes += [r['bbox'] for r in docs['support']['components'][key]['records'] if r['label']!=8]
    accepted=set(docs['holes']['accepted_labels']);boxes += [r[3:7] for r in docs['holes']['components'] if r[0] in accepted]
    boxes=sorted({tuple(b) for b in boxes})
    tree=ast.parse((ROOT/cfg['inputs']['driver']['path']).read_text(encoding='utf-8'))
    constant=next(n for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='GROUP_PX' for t in n.targets))
    radius=int(ast.literal_eval(constant.value));assert radius==4
    yy,xx=np.mgrid[-radius:radius+1,-radius:radius+1];disk=yy*yy+xx*xx<=radius*radius
    carried=[docs['carried_1'],docs['carried_2']];wins=[r['bbox'] for r in carried]
    paths={k:ROOT/v['path'] for k,v in cfg['inputs'].items()}
    src=Members(dict(cls=(paths['partition'],'cls'),lake_id=(paths['partition'],'lake_id'),protect=(paths['aux'],'protect'),district=(paths['districts'],'lp')))
    h,w=src.shape;assert w%8==0
    builder=Components(w,wins);coverage=[np.zeros((b[1]-b[0],b[3]-b[2]),bool) for b in wins]
    written=0;source_cells=0;buffer=None;start=0;end=0
    dest=report.parent/'CARRAND_GLOBAL_GROWTH_ENVELOPE_v1.npz'
    with zipfile.ZipFile(dest,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as archive:
        with archive.open('packed_initial_source_domain_upper.npy','w',force_zip64=True) as payload:
            np.lib.format.write_array_header_1_0(payload,dict(descr=np.dtype('uint8').str,fortran_order=False,shape=(h,w//8)))
            for y in range(0,h,64):
                stop=min(h,y+64);lo=max(0,y-radius);hi=min(h,stop+radius)
                if buffer is not None:
                    buffer={k:v[lo-start:].copy() for k,v in buffer.items()};start=lo
                else:start=lo
                more=src.rows(hi-end)
                buffer=more if buffer is None else {k:np.concatenate((buffer[k],more[k]),axis=0) for k in buffer}
                end=hi
                possible=envelope(buffer,start,boxes);core=possible[y-start:stop-start]
                near=ndi.binary_dilation(possible,structure=disk)[y-start:stop-start]
                builder.add(near,y,np.zeros(near.shape,np.float32),core.astype(np.float32))
                source_cells+=int(core.sum());payload.write(np.packbits(core,axis=1,bitorder='little').tobytes());written+=len(core)
                for b,a in zip(wins,coverage):
                    ya,yb=max(y,b[0]),min(stop,b[1])
                    if ya<yb:a[ya-b[0]:yb-b[0]]=core[ya-y:yb-y,b[2]:b[3]]
    src.close();assert written==h
    stats,labels=builder.finish([0,h,0,w]);records={r['label']:r for r in stats['records']};checks={};targets=[]
    for row,upper,lab in zip(carried,coverage,labels):
        p=ROOT/row['payload']['path'];assert file_identity(p)['sha256']==row['payload']['sha256']
        with np.load(p,allow_pickle=False) as f:
            dom=~f['protect']&(f['u_shape']>0)&(np.isin(f['cls'],(4,5,6,11))|f['lem_extra'])
            stamps=f['lone_stamp_label']
            checks[row['id']+'_upper_envelope_covers_actual_source_domain']=not bool((dom&~upper).any())
            for label in (100,103,108):
                m=stamps==label
                if not m.any():continue
                ids=np.unique(lab[m]);assert len(ids)==1 and ids[0]>0
                record=records[int(ids[0])]
                targets.append(dict(lone=label,conservative_initial_group=int(ids[0]),dilated_envelope_cells=record['px'],
                    dilated_group_bbox=record['bbox'],source_rectangle_with_24_cell_buffer=[max(0,record['bbox'][0]-24),min(h,record['bbox'][1]+24),max(0,record['bbox'][2]-24),min(w,record['bbox'][3]+24)],
                    support_is_upper_bound=True,exact_driver_group=False,full_pass_preparation_covered=False,complete_fit_groups_proven=False))
    checks['all_three_targets_have_whole_native_upper_group']=sorted(r['lone'] for r in targets)==[100,103,108]
    checks['streamed_every_native_row']=written==h
    checks['finite_source_branch_bounds_and_no_lp_canyon_flag']='--canyons' not in args
    assert all(checks.values()),checks
    compact=[dict(label=r['label'],cells=r['px'],bbox=r['bbox'],first=r['first']) for r in stats['records']]
    out=report.parent/'CARRAND_GLOBAL_GROWTH_SUPPORT_v1.json'
    write_new_json(out,dict(passed=True,inputs=cfg['inputs'],checks=checks,native_shape=[h,w],bound_rectangles=len(boxes),
        upper_source_domain_cells=source_cells,dilated_envelope_cells=stats['pixels'],global_upper_groups=stats['n_components'],groups=compact,targets=targets,
        payload=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest)),
        array_schema=dict(member='packed_initial_source_domain_upper',dtype='uint8',shape=[h,w//8],bit_order='little',unpacked_shape=[h,w],meaning='Conservative source growth eligibility, not actual uplift, height, protection or water.'),
        scope='Whole-native conservative initial source-domain support. Original stamp/margin classes, authored fjord district, accepted lone-cluster and regional rectangles, all nonmain island rectangles and accepted hole rectangles bound source eligibility; all nonwater pass classes are allowed. Exact current domains are covered in both saved cores. Rectangular supersets can overconnect groups. Actual driver absorbed pass pockets, whole fit statistics, source fields and height evolution are not proven by this envelope.'))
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
