"""Bind the author's local visual judgment to the reviewed fork footprint and bulk export."""
import argparse
from collections import Counter
import csv
import hashlib
import io
import json
import os
from pathlib import Path
import traceback
import numpy as np
import rasterio
from rasterio.warp import transform
from cearoi_native_geom_v1 import NativeTransform
from world_model.obligations import declared
from world_model.safe_io import load_json,file_identity
from world_model.evidence.ra30.build import dump,replace

HERE=Path(__file__).resolve().parent
EV=HERE.parent
ROOT=HERE.parents[3]
ACTIVE=ROOT/'ChatGPT/world_model/obligations'
IDENTIFIER='OBL-D125-LP-F3-531-FORK-RAKE-MARKS'
PRIOR_DIGEST='acc4ed95cfa3449c317002b4c4e0bbaddd9dfe3eb17be1e8481212b2f3cbabfa'
FRAME='v3_new_world/modeling/intermediates/rf1/c1/refit_drymatched_20260918/lp/candidate_transform.json'


def locator(data):
    previous=load_json(EV/'fv31/build_r8/out/BUILD.json')
    delivered=load_json(EV/'fv31/export_r2/out/PUBLISHED.json')
    store=Path(load_json(EV/'rg28/EXTERNAL_RETENTION.json')['destination'])
    path=Path(delivered['terrain']).relative_to(store).as_posix()
    assert file_identity(store/path)==load_json(store/delivered['manifest'])['files'][path]==previous['candidate_identity']
    with rasterio.open(store/path) as ds:
        assert list(ds.bounds)==previous['bounds'] and (ds.height,ds.width)==tuple(previous['shape'])
        b=ds.bounds
        x=np.linspace(b.left,b.right,ds.width+1)
        y=np.linspace(b.bottom,b.top,ds.height+1)
        xx=np.r_[x,x,np.full(y.shape,b.left),np.full(y.shape,b.right)]
        yy=np.r_[np.full(x.shape,b.bottom),np.full(x.shape,b.top),y,y]
        lon,lat=transform(ds.crs,'+proj=longlat +R=10512070 +no_defs',xx.tolist(),yy.tolist())
    tf=NativeTransform.from_json(data/FRAME)
    lat0,lon0=tf.latlon(0,0)
    lat1,lon1=tf.latlon(1,1)
    row=(np.array(lat)-lat0)/(lat1-lat0)
    col=(np.array(lon)-lon0)/(lon1-lon0)
    # Include each native cell whose support touches the reviewed projected tile.
    bbox=[int(np.floor(row.min()+.5)),int(np.floor(col.min()+.5)),
          int(np.floor(row.max()+.5))+1,int(np.floor(col.max()+.5))+1]
    return dict(type='bbox',yxyx=bbox,note='Enclosing native LP cells of the 26 by 22 km FV31 v4 review crop. The exact scope is its projected 50 m footprint around trunk 531 and arm o1605.')


def bind(out):
    data=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=data)
    source=HERE/'RULING.md'
    rel=source.relative_to(ROOT).as_posix()
    quotes=[(i,s[2:]) for i,s in enumerate(source.read_text(encoding='utf-8').splitlines(),1) if s.startswith('> ')]
    assert len(quotes)==1
    line,quote=quotes[0]
    reg=ACTIVE/'REGISTRY.json'
    table=ACTIVE/'REGISTRY.csv'
    before=reg.read_bytes()
    before_csv=table.read_bytes()
    assert hashlib.sha256(before).hexdigest()==declared.record()['registry_sha256']==PRIOR_DIGEST
    doc=json.loads(before)
    rows=doc['obligations']
    assert len(rows)==427 and all(r['source_id']!='D-125' for r in rows)
    loc=locator(data)
    prior_row=next(r for r in rows if r['source_id']=='D-124')
    assert loc['yxyx']==prior_row['locator']['yxyx']
    evidence=[EV/'fv31/REPORT.md',EV/'fv31/build_r8/out/BUILD.json',EV/'fv31/map_r7/out/MAP.json',EV/'fv31/check_r7/out/CHECK.json',EV/'fv31/export_r2/out/PUBLISHED.json']
    row=dict(obligation_id=IDENTIFIER,source_id='D-125',date='2026-11-27',sheets=['lp'],source_file=rel,
             source_line=line,author_verbatim=quote,status='CURRENT',amended_by=None,carrier='STANDING_RULE',
             named_artifacts=[rel,*[p.relative_to(ROOT).as_posix() for p in evidence]],place='LP-F3 fork between main fjord 531 and orange branch o1605, FV31 revised v4 panel',
             decision='Use the reviewed v4 relief and level of detail as the local baseline for further refinement of the remaining artificial rake marks and artifacts.',
             values=['about 85% of the desired terrain relief and detail on the FV31 v4 panel','slightly unnatural raking marks and other artifacts remain'],
             locator=loc,status_reason='Specific local assessment of FV31 v4. D-124 and D-122 retain their historical assessments of earlier terrain versions.',
             carrier_evidence='The v4 review terrain, comparison and source identity bind this assessment to the local fork.',
             cited_in_governing=['D-125','D-124','D-122','D-118','R25-4'])
    rows.append(row)
    doc['meta']['counts']=dict(status=Counter(r['status'] for r in rows),carrier=Counter(r['carrier'] for r in rows if r['carrier']),
        with_machine_locator=sum(bool(r['locator']) for r in rows),current_by_sheet=Counter(s for r in rows if r['status']=='CURRENT' for s in r['sheets']))
    newline='\r\n' if b'\r\n' in before else '\n'
    blob=((json.dumps(doc,ensure_ascii=False,indent=1)+'\n').replace('\n',newline)).encode()
    fields=next(csv.reader(io.StringIO(before_csv.decode())))
    tail=io.StringIO(newline='')
    writer=csv.DictWriter(tail,fieldnames=fields,extrasaction='ignore',lineterminator='\r\n' if b'\r\n' in before_csv else '\n')
    writer.writerow(dict(row,sheets='lp',values='; '.join(row['values']),has_locator=True))
    assert before_csv.endswith(b'\n')
    projection=before_csv+tail.getvalue().encode()
    assert len(list(csv.DictReader(io.StringIO(projection.decode()))))==len(rows)
    assert json.loads(blob)['obligations'][:-1]==json.loads(before)['obligations']
    digest=hashlib.sha256(blob).hexdigest()
    prior=EV/'br31'
    carry=load_json(prior/'CARRY_OVER_LP.json')
    manifest=load_json(prior/'BINDING_INPUTS.json')
    assert manifest['registry_sha256']==PRIOR_DIGEST
    dump(HERE/'CARRY_OVER_LP.json',dict(carry,registry_sha256=digest,prior_inventory_sha256=file_identity(prior/'CARRY_OVER_LP.json')['sha256'],
          additional_author_controls=[*carry.get('additional_author_controls',[]),IDENTIFIER]))
    files={p.relative_to(ROOT).as_posix():file_identity(p)['sha256'] for p in (source,HERE/'CARRY_OVER_LP.json',*evidence)}
    dump(HERE/'BINDING_INPUTS.json',dict(manifest,registry_sha256=digest,prior_manifest_sha256=file_identity(prior/'BINDING_INPUTS.json')['sha256'],
         files={**manifest['files'],**files},fjord_obligations=[*manifest['fjord_obligations'],IDENTIFIER],current_f3_fork_visual_rule=rel))
    previous=load_json(prior/'OBLIGATIONS_READBACK.json')
    dump(HERE/'OBLIGATIONS_READBACK.json',dict(previous,binding_inputs_sha256=file_identity(HERE/'BINDING_INPUTS.json')['sha256'],
         scope=previous['scope']+" D-125 records the author's 85% assessment of the FV31 v4 fork relief. Further refinement addresses the remaining rake marks and artifacts."))
    assert reg.read_bytes()==before and table.read_bytes()==before_csv
    replace(reg,blob)
    try:replace(table,projection)
    except Exception:
        replace(reg,before)
        raise
    assert reg.read_bytes()==blob and table.read_bytes()==projection
    dump(out/'REGISTERED.json',dict(status='PASS',id=IDENTIFIER,registry_sha256=digest,csv_sha256=file_identity(table)['sha256'],
         prior_rows=427,rows=len(rows),locator=loc,author_verbatim=quote))


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--out',required=True,type=Path)
    a,_=p.parse_known_args()
    a.out.mkdir(exist_ok=True,parents=True)
    try:bind(a.out)
    except Exception:
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
