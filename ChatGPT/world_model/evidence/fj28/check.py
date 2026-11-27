"""Independently reopen every S13 vertex and attribute, then reconcile historical shore contacts."""
import argparse
from collections import Counter
import gzip
import json
import os
from pathlib import Path
import re
import tempfile
import traceback

import numpy as np
from scipy import ndimage

from cearoi_native_geom_v1 import NativeTransform
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json
from build import COLD, CONTROL, E, FRAME, HERE, INK, MODEL, POLICY, RF, save, ship


def crossed_by_segments(point, starts, ends, identifiers, lower, upper):
    """Exact intersection of the closed donor pixel footprint with each candidate native line segment."""
    left=point-.5;right=point+.5
    fits=(lower[:,0]<=right[0])&(upper[:,0]>=left[0])&(lower[:,1]<=right[1])&(upper[:,1]>=left[1])
    seq=np.flatnonzero(fits)
    if not len(seq):
        return []
    origin=starts[seq]; delta=ends[seq]-origin
    enter=np.zeros(len(seq));leave=np.ones(len(seq))
    for ax in (0,1):
        along=delta[:,ax]!=0.
        near=np.full(len(seq),-np.inf);far=np.full(len(seq),np.inf)
        a=(left[ax]-origin[along,ax])/delta[along,ax]
        b=(right[ax]-origin[along,ax])/delta[along,ax]
        near[along]=np.minimum(a,b);far[along]=np.maximum(a,b)
        enter=np.maximum(enter,near);leave=np.minimum(leave,far)
    return np.unique(identifiers[seq[enter<=leave]]).tolist()


def run(args):
    data=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=data)
    policy=load_json(POLICY);store=Path(policy['destination'])
    build=load_json(HERE/'build_r3/out/BUILD.json')
    assert file_identity(store/build['index_release'])['sha256']==build['index_sha256']
    index=load_json(store/'restart/fjords/s13/network.json')
    assert index['registry_sha256']==declared.record()['registry_sha256']
    # Python's independent source parse and direct object equality verify that the delivered contract can be reconstructed.
    with (data/CONTROL).open(encoding='utf-8') as stream:
        raw=json.load(stream)
    source=raw.pop('features')
    with gzip.open(store/'restart/fjords/s13/source-attributes.json.gz','rt',encoding='utf-8') as f:
        assert json.load(f)==raw
    del raw
    with np.load(store/'drainage/fjords/s13/parent-roots.npz') as z:
        parent=z['parent_index']; root=z['root_index']
    ids={row['id']:i for i,row in enumerate(source)}
    roles=[];red_far={};ranges=[];starts=[];ends=[];subids=[];nvertices=0
    north=1.e30;south=-1.e30;west=1.e30;east=-1.e30;extreme={}
    direct_mouths=[]; by_plate=Counter(); origin_counts=Counter(); generated=Counter()
    total_files=0
    manifest=load_json(store/build['index_release'])
    for rel,identity in manifest['files'].items():
        assert file_identity(store/rel)==identity
        total_files+=1
    for chunk in index['chunks']:
        frozen=load_json(store/chunk['release'])
        for rel,identity in frozen['files'].items():
            assert file_identity(store/rel)==identity
            total_files+=1
        npz=next(k for k in frozen['files'] if k.endswith('.npz'))
        extras=next(k for k in frozen['files'] if k.endswith('.gz'))
        with gzip.open(store/extras,'rt',encoding='utf-8') as f:
            attrs=json.load(f)
        with np.load(store/npz) as z:
            v=z['native_yx']; offsets=z['feature_offsets']; parent_c=z['parent_index'];ep=z['endpoint_class_lake_ids']
        assert offsets[0]==0 and offsets[-1]==len(v)==chunk['vertices']
        assert len(attrs)==chunk['stop']-chunk['first']
        for local_row,base in enumerate(attrs):
            i=chunk['first']+local_row
            other=source[i]
            geom=v[offsets[local_row]:offsets[local_row+1]]
            coords=other.pop('centreline_native')
            assert base==other
            np.testing.assert_array_equal(geom,np.asarray([[p['y'],p['x']] for p in coords]))
            nvertices+=len(geom)
            parent_name=base.get('r136_2c',{}).get('parent_id') or base.get('joins')
            assert int(parent[i])==parent_c[local_row]==(ids[parent_name] if parent_name else -1)
            steps=0; j=i
            while parent[j]>=0:
                j=parent[j];steps+=1;assert steps<=8
            assert root[i]==j
            if base['order']=='trunk':
                role='red_main'
                component=geom
                if component[:,1].min()<west:
                    west=component[:,1].min();extreme['west']=component[np.argmin(component[:,1])].copy()
                if component[:,1].max()>east:
                    east=component[:,1].max();extreme['east']=component[np.argmax(component[:,1])].copy()
                direct_mouths.append((i,geom[0].copy(),ep[local_row,0]))
            elif 'author' in base['tier'].lower():
                text=base['provenance'].lower()
                if 'red component' in text:
                    role='red_side'
                elif 'orange' in text and ('own branch' in text or 'own sub-branch' in text):
                    role='orange_side'
                elif 'orange' in text:
                    role='orange_main'
                else:
                    raise AssertionError(text[:200])
            else:
                role=base['tier']
                assert role in ('generated_secondary','generated_tertiary')
                generated[role.removeprefix('generated_')]+=1
            if not role.startswith('generated'):
                origin_counts[role]+=1
                match=re.search(r'plate (LP-F\d+)',base['provenance'],re.I)
                if match:
                    by_plate[match.group(1).upper()]+=1
            roles.append(role)
            if len(geom)>1:
                starts.append(geom[:-1]);ends.append(geom[1:]);subids.append(np.full(len(geom)-1,i,np.int32))
    source_ids=list(ids)
    del source
    starts=np.concatenate(starts);ends=np.concatenate(ends);which=np.concatenate(subids)
    lower=np.minimum(starts,ends);upper=np.maximum(starts,ends)
    assert nvertices==index['vertices'] and len(parent)==118580
    independent=load_json(E/'fb28/plan_r3/out/SOURCE.json')
    target=Counter()
    for plate in independent['per_plate'].values():
        target.update(plate['authored_controls'])
    assert origin_counts==target and sum(target.values())==23183 and origin_counts['red_main']==1239
    assert generated=={'secondary':21019,'tertiary':74378}
    # Geometry ordered along the current native sheet, tested independently of the old wet/land baseline.
    ledger=load_json(MODEL/'obligations/records/out/LEDGER.json')['inputs']['partition']
    with np.load(data/ledger['path']) as z:
        cls,lake=z['cls'],z['lake_id']
    with np.load(data/RF/'fjord_districts_20261002_v1/fjord_districts.npz') as z:
        district=z['lp'].astype(bool)
    with np.load(store/'drainage/fjords/s13/shore-faces.npz') as z:
        dyx,wyx,klass=z['dry_yx'].astype(int),z['wet_yx'].astype(int),z['water_class']
        fkm=z['face_length_km'];assert np.all(fkm>0)
    assert np.all(np.abs(dyx-wyx).sum(axis=1)==1) and (cls[tuple(dyx.T)]>=4).all() and district[tuple(dyx.T)].all()
    assert not lake[tuple(dyx.T)].any() and (cls[tuple(wyx.T)]<=1).all() and np.array_equal(klass,cls[tuple(wyx.T)])
    # Orthogonal dry-to-marine edge counts, reconstructed in one sheet-wide pass without using any saved face locations.
    dry=(cls>=4)&(lake==0)&district;marine=(cls<=1)
    neigh=ndimage.convolve(marine.astype(np.uint8),np.array([[0,1,0],[1,0,1],[0,1,0]],np.uint8),mode='constant',cval=0)
    assert int(neigh[dry].sum())==len(dyx)==len(np.unique(np.ravel_multi_index(dyx.T,cls.shape).astype(np.int64)*4+
        np.select([(dyx[:,0]<wyx[:,0]),(dyx[:,0]>wyx[:,0]),(dyx[:,1]<wyx[:,1])],[0,1,2],default=3)))
    plates=[p for p in load_json(data/INK/'REGISTRY.json') if p['sheet']=='lp']
    coverage=np.zeros(len(dyx),bool);unsigned=np.zeros(len(dyx),bool);regions={}
    for p in plates:
        b=p['native_bbox'];y,x=dyx.T
        hit=(y>=b['y0'])&(y<b['y0']+b['h'])&(x>=b['x0'])&(x<b['x0']+b['w'])
        returned=(data/INK/(Path(p['file']).stem+' marked.png')).is_file()
        target=coverage if returned else unsigned;target|=hit
        regions[p['id']]=dict(returned=returned,saltwater_faces_in_box=int(hit.sum()),coastline_km_in_box=float(fkm[hit].sum()))
    with gzip.open(store/'drainage/fjords/r120/archived-screen.json.gz','rt') as z:
        historical=json.load(z)
    assert historical==load_json(COLD)
    r120=[];overlap=Counter();receivers=Counter()
    for candidate in historical['candidates']:
        if not candidate['selected']:
            continue
        y,x=candidate['y'],candidate['x']
        labels=crossed_by_segments(np.array([y,x]),starts,ends,which,lower,upper)
        unique_roles=sorted({roles[i] for i in labels})
        has_author=any(not k.startswith('generated') for k in unique_roles)
        has_generated=any(k.startswith('generated') for k in unique_roles)
        key=('both' if has_author and has_generated else 'authored_only' if has_author else 'generated_only' if has_generated else 'neither')
        overlap[key]+=1
        ring=cls[y-1:y+2,x-1:x+2]
        side=int((np.array([ring[0,1],ring[2,1],ring[1,0],ring[1,2]])<=1).sum())
        receivers[side]+=1
        r120.append(dict(id=candidate['id'],native_yx=[y,x],signed_native_class=int(cls[y,x]),saltwater_faces=side,
            authored_or_generated_in_original_donor_cell=unique_roles,overlap_feature_ids=[source_ids[i] for i in labels]))
    tr=NativeTransform.from_json(data/FRAME)
    west_pt=np.array(tr.latlon(*extreme['west']));east_pt=np.array(tr.latlon(*extreme['east']))
    lat1,lon1=np.deg2rad(west_pt);lat2,lon2=np.deg2rad(east_pt)
    span=float(2*10512.07*np.arcsin(np.sqrt(np.sin((lat2-lat1)/2)**2+np.cos(lat1)*np.cos(lat2)*np.sin((lon2-lon1)/2)**2)))
    actual=Counter(); distinct=Counter(); geometry_mouths=[]
    for i,point,state in direct_mouths:
        y,x=np.floor(point+.5).astype(int)
        assert state[0]==cls[y,x] and state[1]==lake[y,x]
        support=np.argwhere(np.isin(cls[y-1:y+2,x-1:x+2],[0,1,2,3])|(lake[y-1:y+2,x-1:x+2]>0))
        mode='on_native_water' if cls[y,x]<=3 or lake[y,x]>0 else 'dry_with_water_in_neighbor_ring' if len(support) else 'dry_no_water_in_neighbor_ring'
        actual[mode]+=1;distinct[(y,x)]+=1
        geometry_mouths.append(dict(feature_id=source_ids[i],native_yx=point.tolist(),partition_class=int(cls[y,x]),lake_id=int(lake[y,x]),support=mode))
    result=dict(status='PASS',features=len(ids),vertices=nvertices,source_authored_counts=dict(origin_counts),
        independent_original_raster_counts={k:sum(p['authored_controls'].get(k,0) for p in independent['per_plate'].values()) for k in ('red_main','red_side','orange_main','orange_side')},
        generated=generated,files_verified=total_files,shoreline_native_faces=len(dyx),shoreline_km=float(fkm.sum()),
        original_returned_plate_coverage=dict(plates=regions,faces_in_returned_union=int(coverage.sum()),faces_in_only_pristine_f6=int((~coverage&unsigned).sum()),
            faces_outside_all_six=int((~coverage&~unsigned).sum())),
        westernmost_drawn_main_point_latlon=west_pt.tolist(),easternmost_drawn_main_point_latlon=east_pt.tolist(),
        distance_between_drawn_main_extremes_km=span,primary_receiving_geometry=actual,distinct_primary_start_native_cells=len(distinct),
        historic_r120_same_donor_overlap=overlap,historic_r120_saltwater_face_count=receivers,
        scope='Coincidence in the historical donor pixel is an overlap diagnostic. Individual drawn paths and extracted branch counts do not give a count of regional fjord systems.',
        index_release=build['index_release'],index_sha256=build['index_sha256'])
    args.work.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=args.work) as t:
        g=Path(t)/'geometry.json';c=Path(t)/'candidates.json';d=Path(t)/'readback.json'
        save(g,geometry_mouths);save(c,r120);save(d,result)
        receipt=ship('lp-fjord-network-verified-v1',{'drainage/fjords/s13/current-primary-mouths.json':g,
            'drainage/fjords/r120/authored-donor-overlap.json':c,'restart/fjords/s13/verification.json':d},
            dict(features=len(ids),vertices=nvertices,independent_input_proof=True),policy,args.work)
    save(args.out/'CHECK.json',dict(**result,verification_release=receipt['release'],verification_sha256=receipt['release_sha256']))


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
