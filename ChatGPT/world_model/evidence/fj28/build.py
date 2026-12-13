"""Transfer exact active LP fjord controls, shoreline faces and the separately dated R120 drainage inventory."""
import argparse
from collections import Counter
import gzip
import json
import os
from pathlib import Path
import tempfile
import time
import traceback

import numpy as np

from cearoi_native_geom_v1 import NativeTransform
from world_model.obligations import declared
from world_model.lp_production_store import publish
from world_model.safe_io import file_identity,load_json

HERE=Path(__file__).resolve().parent
E=HERE.parent
MODEL=E.parent
POLICY=E/'rg28/EXTERNAL_RETENTION.json'
REVIEW=Path('Review/overlays and ai output')
CONTROL=REVIEW/'S13_compositions/control_LPF-b1_full.json'
INK=REVIEW/'S13_fjord_marking'
RET=Path('v3_new_world/modeling/intermediates/archive_s12_20260925/session_ce718594_20261004_06/builder_RET')
COLD=Path('F:/Cearoi_archive/archive_s12_20260925/session_4a6a0a52_20261001_03/agent_F/fjord_ext/dry/lp_a1500b200/fjord_extension.json')
RF=Path('v3_new_world/modeling/intermediates/rf1')
FRAME=RF/'c1/refit_drymatched_20260918/lp/candidate_transform.json'
CHUNK=4096


def save(path,value):
    path.write_text(json.dumps(value,indent=2,allow_nan=False)+'\n',encoding='utf-8')


def zipped(path,value):
    with path.open('wb') as dest, gzip.GzipFile(filename='', mode='wb', fileobj=dest,mtime=0,compresslevel=4) as gz:
        gz.write(json.dumps(value,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode('utf-8'))


def ship(batch,files,summary,policy,work):
    pairs={name:(p,file_identity(p)) for name,p in files.items()}
    for i in range(60):
        try:
            outcome=publish(Path(policy['destination']),batch,pairs,summary,policy,work)
        except OSError as exc:
            if getattr(exc,'winerror',None) not in (32,33) or i==59:
                raise
            time.sleep(.2)
        else:
            return dict(release=outcome['manifest'],release_sha256=outcome['sha256'],files={k:v[1] for k,v in pairs.items()})


def coast_faces(cls,lake,district,transform):
    dry=(cls>=4)&(lake==0)&district
    result=[]
    for dy,dx in ((1,0),(-1,0),(0,1),(0,-1)):
        ys=slice(max(0,-dy),min(len(cls),len(cls)-dy)); xs=slice(max(0,-dx),min(cls.shape[1],cls.shape[1]-dx))
        rs=slice(ys.start+dy,ys.stop+dy); cs=slice(xs.start+dx,xs.stop+dx)
        y,x=np.where(dry[ys,xs]&(cls[rs,cs]<=1))
        y,x=y+ys.start,x+xs.start
        result.append(np.column_stack((y,x,y+dy,x+dx)))
    result=np.concatenate(result).astype(np.uint16)
    y,x,v,w=result.astype(int).T
    lat,lon=transform.latlon((y+v)/2.,(x+w)/2.)
    sy,sx=transform.step_km(lat)
    length=np.where(y==v,sy,sx)
    return dict(dry_yx=result[:,:2],wet_yx=result[:,2:],water_class=cls[v,w],mid_lat_deg=lat,mid_lon_deg=lon,
                face_length_km=length)


def points(f):
    return np.asarray([(p['y'],p['x']) for p in f['centreline_native']],np.float64)


def nearest(point,line):
    if len(line)==1:
        return float(np.linalg.norm(point-line[0]))
    v=line[1:]-line[:-1];diff=point-line[:-1];den=np.einsum('ij,ij->i',v,v)
    t=np.divide(np.einsum('ij,ij->i',diff,v),den,out=np.zeros_like(den),where=den>0).clip(0.,1.)
    return float(np.linalg.norm(diff-t[:,None]*v,axis=1).min())


def location(cls,lake,yx):
    pos=np.floor(np.asarray(yx)+.5).astype(int)
    if np.any(pos<0) or np.any(pos>=cls.shape):
        return -1,-1
    return int(cls[tuple(pos)]),int(lake[tuple(pos)])


def run(args):
    data=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=data)
    policy=load_json(POLICY);args.work.mkdir(parents=True,exist_ok=True)
    ctrl=data/CONTROL; control_id=file_identity(ctrl)['sha256']
    assert control_id=='6bcdb052972b936a12403a0f3b3a2dacb491945c5eab5b37a11b45eba255794c'
    ledger=load_json(MODEL/'obligations/records/out/LEDGER.json')['inputs']['partition']
    assert file_identity(data/ledger['path'])['sha256']==ledger['sha256']
    with np.load(data/ledger['path']) as z:
        cls,lake=z['cls'],z['lake_id']
    dfile=data/RF/'fjord_districts_20261002_v1/fjord_districts.npz'
    assert file_identity(dfile)['sha256']=='8e5e2e3a5721a8027445e8001c1f74bd37f4af9b7bf14a46a55d5e0e7da91736'
    with np.load(dfile) as z:
        district=z['lp'].astype(bool)
    transform=NativeTransform.from_json(data/FRAME)
    faces=coast_faces(cls,lake,district,transform)
    archive=load_json(ctrl,max_bytes=266625647)
    raw=archive.pop('features')
    assert len(raw)==118580
    ids={f['id']:i for i,f in enumerate(raw)}
    assert len(ids)==len(raw)
    paths=[points(f) for f in raw]
    parents=np.full(len(raw),-1,np.int32)
    role=Counter();receiver=Counter();leafends=Counter(); distances=[]; types=Counter(); assignments=Counter()
    lengths=[];spatial=[];roots=[]; batches=[]; total_points=0
    lo=np.array([1.e15,1.e15]);hi=-lo
    for a in range(0,len(raw),CHUNK):
        b=min(a+CHUNK,len(raw)); metadata=[];offset=[0];geometry=[];bounds=[];codes=[]
        residual_a=[];residual_b=[];terminals=[]
        for i in range(a,b):
            f=raw[i]; path=paths[i]; n=len(path)
            assert n>=1 and np.isfinite(path).all()
            assert all(set(p)=={'y','x'} for p in f['centreline_native'])
            ob=f.get('r136_2c',{}); parent=ob.get('parent_id') or f.get('joins')
            if f.get('joins') and ob.get('parent_id'):
                assert f['joins']==ob['parent_id']
            if parent:
                assert parent in ids and parent!=f['id']
                parents[i]=ids[parent]
                d0=nearest(path[0],paths[parents[i]]);d1=nearest(path[-1],paths[parents[i]])
                leafends['closer_to_parent_first' if d0<d1 else 'closer_to_parent_last_or_tied']+=1
                distances.append(min(d0,d1))
            else:
                roots.append(i);d0=d1=np.nan
                receiver[str(ob.get('receiving_kind'))]+=1
                c,l=location(cls,lake,path[0])
                assignments[f'current_class_{c}']+=1
                lengths.append(float(ob.get('total_length_km',0.)))
            role[f['order']]+=1
            types[f['tier']]+=1
            vmin,vmax=path.min(axis=0),path.max(axis=0);lo=np.minimum(lo,vmin);hi=np.maximum(hi,vmax)
            residual_a.append(d0);residual_b.append(d1)
            endpoints=[location(cls,lake,path[0]),location(cls,lake,path[-1])]
            terminals.append(endpoints)
            geometry.append(path);offset.append(offset[-1]+n);bounds.append([*vmin,*vmax])
            metadata.append({k:v for k,v in f.items() if k!='centreline_native'})
        total_points+=offset[-1]
        bounds=np.asarray(bounds)
        with tempfile.TemporaryDirectory(dir=args.work) as tmp:
            folder=Path(tmp);m=folder/'attributes.json.gz';g=folder/'geometry.npz'
            zipped(m,metadata)
            np.savez_compressed(g,native_yx=np.concatenate(geometry),feature_offsets=np.asarray(offset,np.int32),
                parent_index=parents[a:b],bbox_ymin_xmin_ymax_xmax=bounds,
                endpoint_class_lake_ids=np.asarray(terminals,np.int32),
                first_endpoint_to_parent_native_cells=np.asarray(residual_a),last_endpoint_to_parent_native_cells=np.asarray(residual_b))
            prefix=f'drainage/fjords/s13/chunks/{a:06d}'
            batches.append(ship(f'lp-fjord-network-{a:06d}',{prefix+'/geometry.npz':g,prefix+'/attributes.json.gz':m},
                dict(first_index=a,stop_index=b,vertices=offset[-1],source_sha256=control_id),policy,args.work))
            spatial.append(dict(first=a,stop=b,vertices=offset[-1],bbox=[*bounds[:,:2].min(axis=0),*bounds[:,2:].max(axis=0)],
                release=batches[-1]['release']))
    # Resolve all parent links to exactly one top-level root; detect cycles.
    ancestors=np.arange(len(parents),dtype=np.int32)
    for depth in range(64):
        up=parents[ancestors]; go=up>=0
        if not go.any():
            break
        ancestors[go]=up[go]
    else:
        raise ValueError('Cycle in LP fjord hierarchy')
    assert set(np.unique(ancestors))==set(roots)
    archived=file_identity(COLD)
    assert archived['sha256']=='f9b7016a267eb70fc0c7d8c8b4153e04d90cf05949b2c72b30f31702625d0100'
    old=load_json(COLD); cand=old['candidates']; selected=[c for c in cand if c['selected']]
    assert (len(cand),sum(c['eligible'] for c in cand),len(selected))==(496,400,160)
    branch_n=vertex_n=0; src_native=Counter(); r120_rows=[]
    for c in selected:
        src_native[str(location(cls,lake,[c['y'],c['x']])[0])]+=1
        for branch in c['tree']:
            branch_n+=1; vertex_n+=len(branch['stations'])
        r120_rows.append(dict(id=c['id'],y=c['y'],x=c['x'],current_class=int(cls[c['y'],c['x']]),
            in_detailed_fjord_outline=bool(district[c['y'],c['x']]),branch_count=len(c['tree'])))
    previous=load_json(data/RET/'code/r137_fjordfix_result.json')['LP']
    plates=load_json(data/INK/'REGISTRY.json');controls={}
    ink_hash=[]
    for plate in (p for p in plates if p['sheet']=='lp'):
        pn=plate['id']; clean=data/INK/plate['file']; mark=clean.with_name(clean.stem+' marked.png')
        assert file_identity(clean)['sha256']==plate['sha256']
        controls[f'restart/fjords/s13/plates/{pn}-pristine.png']=clean
        rec=dict(id=pn,native_bbox=plate['native_bbox'],pristine_sha256=plate['sha256'],returned=mark.is_file())
        if mark.is_file():
            controls[f'restart/fjords/s13/plates/{pn}-marked.png']=mark
            rec['marked_sha256']=file_identity(mark)['sha256']
        ink_hash.append(rec)
    assert len(ink_hash)==6 and [p['id'] for p in ink_hash if not p['returned']]==['LP-F6']
    controls['restart/fjords/s13/plate-registration.json']=data/INK/'REGISTRY.json'
    controls['restart/fjords/s13/merged-source-crosswalk.json']=data/RET/'merged/LP_merge_report.json'
    controls['restart/fjords/s13/r145-attributes-audit.json']=data/REVIEW/'S13_compositions/diff_report_r145c.json'
    controls['restart/fjords/s13/r137-receivers.json']=data/RET/'code/r137_fjordfix_result.json'
    tree_counts=np.bincount(ancestors,minlength=len(parents))
    ss_lat,ss_lon=transform.latlon(np.array([lo[0],hi[0]]),np.array([lo[1],hi[1]]))
    summary=dict(features=len(raw),vertices=total_points,orders=role,tiers=types,parent_links=int((parents>=0).sum()),
        root_count=len(roots),maximum_parent_depth=depth,primary_receiver_markers=receiver,primary_first_native_class=assignments,
        root_length_ge_100km=int((np.asarray(lengths)>=100).sum()),root_length_ge_500km=int((np.asarray(lengths)>=500).sum()),
        root_length_ge_1000km=int((np.asarray(lengths)>=1000).sum()),max_root_length_km=max(lengths),
        feature_native_bounds=[*lo,*hi],feature_latitude_bounds=sorted(ss_lat.tolist()),feature_longitude_bounds=sorted(ss_lon.tolist()),
        coastline_native_faces=len(faces['dry_yx']),detailed_saltwater_coastline_km=float(faces['face_length_km'].sum()),
        coastline_receivers={str(v):int(n) for v,n in zip(*np.unique(faces['water_class'],return_counts=True))},
        adjacency_diagnostics=dict(endpoint_nearest=leafends,exact_distances_native_zero=int((np.asarray(distances)<1.e-8).sum()),
            one_native_cell_or_less=int((np.asarray(distances)<=1.).sum()),furthest_nearest_native_cells=max(distances)),
        r120_separate_generation=dict(screened=len(cand),eligible=400,selected=160,branch_paths=branch_n,station_rows=vertex_n,
            current_native_mouth_classes=src_native,family='Historical coast-reaching catchment screen at 1,500 km² with 200 km² tributaries; never add as separately drawn trunks.',
            source_sha256=archived['sha256']),plate_lineage=ink_hash,
        r137_after_receiver_repair={'previous':previous['old_count'],'remaining_historical_flags':previous['new_count']})
    meta=dict(schema='lp-fjord-composition-network-v1',source_sha256=control_id,profile_order='Original full R145 source order, zero-based across shards.',
        field_units='Paths and diagnostic endpoint separations are in LP native pixel coordinates. Attribute records retain all original widths, depths, source tiers, receiving rules, component and plate IDs.',
        status='Geographic controls only. Root records are extraction paths and are not a count of separately drawn regional main channels. Preserve parent IDs and evaluate wet/dry/mouth controls against current terrain and hydrology.',
        historical_r120='Original selected station trees are preserved separately in native coordinates for reconciliation with authored controls. They have no independent additive placement authority wherever superseded.',
        d119='The two revised R13 exceptional mouth openings use their dedicated native controls and offshore work. That pair does not bound the full network.',
        registry_sha256=declared.record()['registry_sha256'],partition_sha256=ledger['sha256'],signed_fjord_mask_sha256=file_identity(dfile)['sha256'],
        registration_sha256=file_identity(data/FRAME)['sha256'],**summary,chunks=spatial)
    with tempfile.TemporaryDirectory(dir=args.work) as tmp:
        folder=Path(tmp);m=folder/'index.json';save(m,meta)
        topo=folder/'hierarchy.npz';np.savez_compressed(topo,parent_index=parents,root_index=ancestors,descendant_count_inclusive=tree_counts)
        cfile=folder/'coast.npz';np.savez_compressed(cfile,**faces)
        hist=folder/'r120.json.gz';zipped(hist,old)
        attrs=folder/'source-attributes.json.gz';zipped(attrs,archive)
        audit=folder/'selected.json';save(audit,r120_rows)
        controls.update({'drainage/fjords/s13/shore-faces.npz':cfile,'drainage/fjords/s13/parent-roots.npz':topo,
            'restart/fjords/s13/source-attributes.json.gz':attrs,'drainage/fjords/r120/archived-screen.json.gz':hist,
            'drainage/fjords/r120/current-mouth-lookup.json':audit,'restart/fjords/s13/network.json':m})
        ready=ship('lp-fjord-network-index-v1',controls,dict(features=len(raw),vertices=total_points,coast_faces=len(faces['wet_yx']),geometry_shards=len(batches)),policy,args.work)
    save(args.out/'BUILD.json',dict(status='PASS',**summary,source_sha256=control_id,batch_count=len(batches),index_release=ready['release'],index_sha256=ready['release_sha256']))


if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('root','work','out'):
        p.add_argument('--'+k,type=Path,required=True)
    args=p.parse_args();args.out.mkdir(parents=True,exist_ok=True)
    try:
        run(args)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
