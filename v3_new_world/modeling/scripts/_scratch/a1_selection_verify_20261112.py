"""Independent saved-frame and source-context census checks; no placement.

Direct original-payload comparison and slice painting avoid the producer's
registration assignment, integral rectangle count and difference-grid union.
"""
from pathlib import Path
import argparse, hashlib, json, sys, traceback
import numpy as np
from scipy import ndimage
from pyproj import CRS
import rasterio
R=Path(__file__).resolve().parents[4]; B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);O=ap.parse_args().out;O.mkdir()
sys.excepthook=lambda k,v,t:(O/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
apath=B/'a1_selection_confirmation_20261112/out/APPROVAL.json'
mpath=B/'a1_selection_register_20261112/out/MANIFEST.json'
cpath=B/'sc12/out/REPORT.json';approval,manifest,census=map(read,(apath,mpath,cpath))
assert manifest['approval_sha256']==census['approval_sha256']==sha(apath)
assert census['registration_sha256']==sha(mpath)
assert approval['author_reply_verbatim']=='Confirm Kansas mask'
rows=[];frames_seen=set()
for reg,group in zip(manifest['groups'],census['groups'],strict=True):
    assert sha(R/reg['payload'])==reg['sha256'] and sha(R/group['payload'])==group['sha256']
    with np.load(R/reg['payload']) as f:z=f['height_m'];eligible=f['eligible'];custody=f['custody'];valid=f['valid']
    with np.load(R/group['payload']) as f:
        labels=f['labels'];rec=f['receivers'].reshape(z.shape);route=f['routing_height_m'];strict_saved=f['strict_union'];observed_saved=f['observed_union']
        for key,value in [('eligible',eligible),('valid',valid),('custody',custody)]:np.testing.assert_array_equal(f[key],value)
    assert not np.any(eligible&~valid) and np.isfinite(z[eligible]).all()
    claimed=np.zeros(z.shape,bool)
    for fi,item in enumerate(reg['frames']):
        frame=item['frame'];assert frame in approval['registered_frames'];assert frame['frame_id'] not in frames_seen;frames_seen.add(frame['frame_id'])
        assert CRS(frame['crs_wkt']).equals(CRS(reg['crs_wkt']))
        assert sha(R/frame['grid_path'])==frame['grid_sha256'] and sha(R/frame['mask_path'])==frame['mask_sha256']
        with np.load(R/frame['mask_path']) as f:mask=f[frame['mask_key']]
        if frame['height_key']:
            with np.load(R/frame['grid_path']) as f:original=f[frame['height_key']]
        else:
            with rasterio.open(R/frame['grid_path']) as f:original=f.read(1)
        y,x=item['offset_yx'];h,w=mask.shape;sl=np.s_[y:y+h,x:x+w]
        assert reg['transform'][2]+25*x==frame['transform'][2] and reg['transform'][5]-25*y==frame['transform'][5]
        assert not claimed[sl][mask].any();claimed[sl]|=mask
        np.testing.assert_array_equal(z[sl][mask],original[mask]);assert (custody[sl][mask]==fi).all()
    np.testing.assert_array_equal(claimed,eligible)
    safe=ndimage.minimum_filter(eligible.astype(np.uint8),size=5,mode='constant',cval=0).astype(bool)
    ids=labels.ravel();rr=rec.ravel();active=np.flatnonzero(ids>0);dest=rr[active];assert (dest>=0).all()
    assert np.all(route.ravel()[active]>route.ravel()[dest])
    outgoing=active[ids[dest]!=ids[active]]
    counts=np.bincount(ids[outgoing],minlength=int(ids.max())+1)
    assert (counts[1:]==1).all()
    roots=np.zeros(len(counts),np.int64);roots[ids[outgoing]]=outgoing
    all_edges=np.flatnonzero(rr>=0);outside=(ids[rr[all_edges]]>0)&(ids[all_edges]!=ids[rr[all_edges]])
    assert not outside.any(), 'A retained core has outside contributors'
    strict_union=np.zeros(z.shape,bool);observed_union=np.zeros(z.shape,bool);strict_labels=[]
    observed_labels={v['label'] for v in group['observed_context_candidates']};expected_observed=set()
    objects=ndimage.find_objects(labels)
    for label,sl in enumerate(objects,start=1):
        core=labels[sl]==label;root=int(roots[label])
        ry,rx=divmod(int(rr[root]),z.shape[1]);ys,xs=sl
        a,b,c,d=min(ys.start,ry)-48,max(ys.stop,ry+1)+48,min(xs.start,rx)-48,max(xs.stop,rx+1)+48
        if a>=0 and c>=0 and b<=z.shape[0] and d<=z.shape[1] and safe[sl][core].all():expected_observed.add(label)
    assert expected_observed==observed_labels
    for item in group['observed_context_candidates']:
        label=item['label'];a,b,c,d=item['bbox_yxyx'];sl=np.s_[a:b,c:d];core=labels[sl]==label
        assert int(core.sum())==item['core_cells'] and safe[sl][core].all()
        assert ndimage.label(core,np.ones((3,3),bool))[1]==1
        observed_union[sl]|=safe[sl]
        if eligible[sl].all():strict_labels.append(label);strict_union[sl]|=safe[sl]
    assert strict_labels==[v['label'] for v in group['strict_contexts']]
    np.testing.assert_array_equal(strict_union,strict_saved);np.testing.assert_array_equal(observed_union,observed_saved)
    row=dict(source=group['source_id'],group=group['group_index'],admitted_km2=int(eligible.sum())/1600,strict_km2=int(strict_union.sum())/1600,observed_km2=int(observed_union.sum())/1600,complete_branch_count=len(objects),observed_contexts=len(observed_labels))
    assert row['admitted_km2']==group['admitted_km2'] and row['strict_km2']==group['strict_union_safe_km2'] and row['observed_km2']==group['observed_union_safe_km2']
    rows.append(row);print(json.dumps(row),flush=True)
assert frames_seen=={f['frame_id'] for f in approval['registered_frames']}
assert sum(r['admitted_km2'] for r in rows)==8133.145625
result=dict(passed=True,approval_sha256=sha(apath),registration_sha256=sha(mpath),census_sha256=sha(cpath),rows=rows,admitted_km2=sum(r['admitted_km2'] for r in rows),strict_context_union_safe_km2=sum(r['strict_km2'] for r in rows),observed_context_union_safe_km2=sum(r['observed_km2'] for r in rows),limitations=['Census verifies source-side candidate support, not feasible target arrangement or morphology.','Safe-centre unions are not exhaustive target-coverage bounds. Physical use still needs an exact placement ledger.'])
(O/'REPORT.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
