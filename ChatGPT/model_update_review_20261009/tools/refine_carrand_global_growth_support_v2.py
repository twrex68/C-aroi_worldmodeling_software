"""Replace rectangular source bounds with exact whole-native memberships."""
import ast
import zipfile
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
from adopt_saral_feature_cuts_v2 import read,arrays
from carrand_source_context_v1 import Members,Components

PROFILE=PKG/'profiles/carrand_global_growth_support_v2.json'


def worker(report):
    cfg=load_json(PROFILE);paths={k:ROOT/r['path'] for k,r in cfg['inputs'].items()}
    for k,p in paths.items():assert file_identity(p)['sha256']==cfg['inputs'][k]['sha256'],k
    docs={k:read(cfg['inputs'][k]) for k in ('upper','lones','land','holes','carried_1','carried_2')}
    assert all(docs[k]['passed'] for k in ('upper','lones','land','holes','carried_1','carried_2'))
    regions=[]
    for key in cfg['region_inputs']:
        r=read(cfg['inputs'][key]);assert all(x['passed'] for x in r['checks'])
        a=arrays(r['payload']);regions.append((r['region']['native_bbox'],a['m']>.01));del a
    checks={'all_eight_complete_regions_present':len(regions)==8}
    accepted=set(docs['holes']['accepted_labels']);hole_boxes=[r[3:7] for r in docs['holes']['components'] if r[0] in accepted]
    def upper(values,y0):
        c=values['cls'];wet=np.isin(c,(0,1,2,3))|(values['lake_id']>0);held=((values['protect']&np.uint8(0xbf))>0)|wet
        source=(values['district']>0)|values['lones']|values['nonmain']
        for b,m in regions:
            lo,hi=max(y0,b[0]),min(y0+len(c),b[1])
            if lo<hi:source[lo-y0:hi-y0,b[2]:b[3]]|=m[lo-b[0]:hi-b[0]]
        for b in hole_boxes:
            lo,hi=max(y0,b[0]),min(y0+len(c),b[1])
            if lo<hi:source[lo-y0:hi-y0,b[2]:b[3]]=True
        return (~held&(np.isin(c,(4,5,6,11))|(source&np.isin(c,(8,9,12)))))|(np.isin(c,(7,9))&~wet)
    source=Members(dict(cls=(paths['partition'],'cls'),lake_id=(paths['partition'],'lake_id'),protect=(paths['aux'],'protect'),district=(paths['districts'],'lp')))
    packed_refs={'lones':(docs['lones']['payloads']['accepted_membership'],'packed_accepted_cluster'),
                 'nonmain':(docs['land']['payloads']['nonmain_land'],'packed_nonmain_land'),
                 'previous':(docs['upper']['payload'],'packed_initial_source_domain_upper')}
    for ref,member in packed_refs.values():assert file_identity(ROOT/ref['path'])['sha256']==ref['sha256']
    packed=Members({k:(ROOT/r['path'],member) for k,(r,member) in packed_refs.items()})
    h,w=source.shape;assert packed.shape==(h,w//8)
    wins=[docs[k] for k in ('carried_1','carried_2')];boxes=[r['bbox'] for r in wins]
    builder=Components(w,boxes);crops=[np.zeros((b[1]-b[0],b[3]-b[2]),bool) for b in boxes]
    radius=4; yy,xx=np.mgrid[-radius:radius+1,-radius:radius+1];disk=yy*yy+xx*xx<=radius*radius
    buf=None;start=end=0;total=removed=added=0
    dest=report.parent/'CARRAND_GLOBAL_GROWTH_ENVELOPE_v2.npz'
    with zipfile.ZipFile(dest,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as archive:
        with archive.open('packed_initial_source_domain_upper.npy','w',force_zip64=True) as stream:
            np.lib.format.write_array_header_1_0(stream,dict(descr=np.dtype('uint8').str,fortran_order=False,shape=(h,w//8)))
            for y in range(0,h,64):
                stop=min(h,y+64);lo=max(0,y-radius);hi=min(h,stop+radius)
                if buf is not None:buf={k:v[lo-start:].copy() for k,v in buf.items()}
                start=lo;more=source.rows(hi-end)
                for k,a in packed.rows(hi-end).items():more[k]=np.unpackbits(a,axis=1,count=w,bitorder='little').astype(bool)
                buf=more if buf is None else {k:np.concatenate((buf[k],more[k])) for k in buf};end=hi
                possible=upper(buf,start);core=possible[y-start:stop-start];old=buf['previous'][y-start:stop-start]
                added+=int((core&~old).sum());removed+=int((old&~core).sum());total+=int(core.sum())
                near=ndi.binary_dilation(possible,structure=disk)[y-start:stop-start]
                builder.add(near,y,np.zeros(near.shape,np.float32),core.astype(np.float32))
                stream.write(np.packbits(core,axis=1,bitorder='little').tobytes())
                for b,a in zip(boxes,crops):
                    ya,yb=max(y,b[0]),min(stop,b[1])
                    if ya<yb:a[ya-b[0]:yb-b[0]]=core[ya-y:yb-y,b[2]:b[3]]
    source.close();packed.close();stats,labels=builder.finish([0,h,0,w]);records={r['label']:r for r in stats['records']};targets=[]
    checks['refined_domain_is_subset_of_original_envelope']=added==0
    for r,mask,lab in zip(wins,crops,labels):
        a=arrays(r['payload']);dom=~a['protect']&(a['u_shape']>0)&(np.isin(a['cls'],(4,5,6,11))|a['lem_extra'])
        checks[r['id']+'_actual_source_domain_still_covered']=not bool((dom&~mask).any())
        for lone in (100,103,108):
            m=a['lone_stamp_label']==lone
            if not m.any():continue
            ids=np.unique(lab[m]);assert len(ids)==1 and ids[0]>0
            rec=records[int(ids[0])];b=rec['bbox']
            targets.append(dict(lone=lone,initial_upper_group=int(ids[0]),dilated_envelope_cells=rec['px'],dilated_group_bbox=b,
                source_rectangle_with_24_cell_buffer=[max(0,b[0]-24),min(h,b[1]+24),max(0,b[2]-24),min(w,b[3]+24)],
                exact_driver_group=False,full_pass_preparation_covered=False,complete_fit_groups_proven=False))
        del a
    checks['all_three_targets_measured']=sorted(r['lone'] for r in targets)==[100,103,108]
    assert all(checks.values()),checks
    control=report.parent/'CARRAND_GLOBAL_GROWTH_SUPPORT_v2.json'
    write_new_json(control,dict(passed=True,inputs=cfg['inputs'],checks=checks,native_shape=[h,w],
        upper_source_domain_cells=total,removed_false_possible_cells=removed,added_cells=added,
        dilated_envelope_cells=stats['pixels'],global_upper_groups=stats['n_components'],
        groups=[dict(label=r['label'],cells=r['px'],bbox=r['bbox'],first=r['first']) for r in stats['records']],targets=targets,
        payload=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest)),
        array_schema=dict(member='packed_initial_source_domain_upper',packed_shape=[h,w//8],bitorder='little'),
        scope='Whole-native initial source eligibility envelope using exact accepted lone-cluster masks, every complete rough-region membership and exact nonmain land. Still conservative for zero-uplift margins, island recipe eligibility, enclosed-hole rectangles and pass classes. Does not prove actual prepared driver groups, absorbed pass pockets, complete fitting groups or drainage boundaries. No terrain is carved.'))
    write_new_json(report,dict(passed=True,checks=checks,control=dict(path=control.relative_to(ROOT).as_posix(),**file_identity(control))))


if __name__=='__main__':
    local=Path(__file__).parent;seen=set();queue=[Path(__file__)]
    while queue:
        for node in ast.walk(ast.parse(queue.pop().read_text(encoding='utf-8'))):
            names=[node.module] if isinstance(node,ast.ImportFrom) and node.module else [a.name for a in node.names] if isinstance(node,ast.Import) else []
            for name in names:
                child=local/(name.split('.')[0]+'.py')
                if child.exists() and child not in seen:seen.add(child);queue.append(child)
    raise SystemExit(run(__file__,PROFILE,worker,extra_sources=tuple(sorted(seen))))
