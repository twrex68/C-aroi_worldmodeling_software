"""Bounded inventory of the real native upstream field and source references."""
from pathlib import Path
import zipfile
import numpy as np
from scipy import ndimage as ndi
import survey_carrand_relief_v1 as survey
import inventory_carrand_v4 as inv
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json
PROFILE=PKG/'profiles/carrand_source_support_inspection_v1.json'


def member_crops(path,member,boxes):
    """Scan one primitive C-order member once; retain only requested windows."""
    with zipfile.ZipFile(path) as archive,archive.open(member+'.npy') as stream:
        shape,dtype=inv.npy_header(stream,np)
        arrays=[np.empty((b[1]-b[0],b[3]-b[2]),dtype) for b in boxes]
        for y in range(shape[0]):
            raw=stream.read(shape[1]*dtype.itemsize)
            if len(raw)!=shape[1]*dtype.itemsize:raise ValueError('Truncated member')
            for b,a in zip(boxes,arrays):
                if b[0]<=y<b[1]:a[y-b[0]]=np.frombuffer(raw,dtype)[b[2]:b[3]]
        if stream.read(1):raise ValueError('Extra member bytes')
    return arrays


def worker(report):
    cfg=load_json(PROFILE);inputs=cfg['inputs'];p=lambda k:ROOT/inputs[k]['path']
    for k,v in inputs.items():
        if file_identity(p(k))['sha256']!=v['sha256']:raise ValueError('Input '+k)
    with np.load(p('mask'),allow_pickle=False) as a:mask=a['water_feature_id']
    with np.load(p('crop'),allow_pickle=False) as a:cls=a['cls'];land=a['land_final']
    with np.load(p('scaffold'),allow_pickle=False) as a:idx=a['native_plain_index'];codes=a['native_plain_lake_code'];sidx=a['native_shore_index'];sc=a['native_shore_lake_code']
    support=load_json(p('control'));box=cfg['bbox_y0_y1_x0_x1'];y0,y1,x0,x1=box;h,w=mask.shape
    upl=member_crops(p('field'),'upl_type',[box])[0]
    extra=member_crops(p('field'),'lem_extra',[box])[0]
    active=member_crops(p('field'),'u_shape',[box])[0]>0
    feature=(upl>0)|extra|np.isin(cls,(4,5,6))
    records=[];windows=[]
    for code,name in enumerate(('carrand','wuran','osul','saral'),1):
        sel=codes==code;ii=idx[sel]
        records.append(dict(lake=name,controls=int(sel.sum()),feature_controls=int(feature.ravel()[ii].sum()),active_controls=int(active.ravel()[ii].sum()),upland_type_counts={str(int(k)):int(v) for k,v in zip(*np.unique(upl.ravel()[ii],return_counts=True))}))
        anchor=support['lakes'][code-1]['example_sectors'][1]['native_index'];cy,cx=divmod(anchor,w);cy+=y0;cx+=x0
        windows.append(dict(id=name+'_shore',bbox=[cy-64,cy+64,cx-64,cx+64]))
    # A real nonplain shoreline: do not test feature carry on fabricated mountains.
    candidates=sidx[np.isin(cls.ravel()[sidx],(4,5,6))]
    if not len(candidates):raise ValueError('Missing nonplain shoreline')
    cy,cx=divmod(int(candidates[len(candidates)//2]),w);cy+=y0;cx+=x0
    windows.append(dict(id='carrand_feature_shore',bbox=[cy-64,cy+64,cx-64,cx+64]))
    for win in windows:
        ya=max(y0,min(y1-128,win['bbox'][0]));xa=max(x0,min(x1-128,win['bbox'][2]))
        win['bbox']=[ya,ya+128,xa,xa+128]
    boxes=[v['bbox'] for v in windows]
    for win,b in zip(windows,boxes):
        yA,yB,xA,xB=b;sl=(slice(yA-y0,yB-y0),slice(xA-x0,xB-x0))
        win['arrays']=dict(cls=cls[sl].copy(),land=land[sl].copy(),water_feature_id=mask[sl].copy(),
            z_reference=survey.read_crop(p('reference'),b))
    for key in cfg['field_members']:
        arrays=member_crops(p('field'),key,boxes)
        for win,a in zip(windows,arrays):win['arrays'][key]=a
    artifacts={}
    for win in windows:
        dest=report.with_name(win['id']+'.npz');arrays=win.pop('arrays')
        with dest.open('xb') as f:np.savez_compressed(f,**arrays,native_bbox=np.array(win['bbox'],np.int32))
        win['payload']={'path':dest.relative_to(ROOT).as_posix(),**file_identity(dest)}
        win['feature_cells']=int(np.count_nonzero((arrays['upl_type']>0)|arrays['lem_extra']|np.isin(arrays['cls'],(4,5,6))))
        artifacts[dest.name]=file_identity(dest)
    out=report.with_name('CARRAND_SOURCE_SUPPORT_INSPECTION_v1.json')
    write_new_json(out,dict(inputs=inputs,lakes=records,windows=windows,scope='Native source-boundary fixtures from the historical v20 field. This is input evidence, not a C25 rebuild or a terrain solve.'))
    for k,v in inputs.items():
        if file_identity(p(k))['sha256']!=v['sha256']:raise ValueError('Changed input '+k)
    write_new_json(report,dict(passed=True,artifacts=artifacts,inspection={'path':out.relative_to(ROOT).as_posix(),**file_identity(out)}))


if __name__=='__main__':raise SystemExit(bounded.run(__file__,PROFILE,worker,extra_sources=(Path(survey.__file__),Path(inv.__file__))))
