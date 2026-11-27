"""Construct receiving-end-first width and bed controls from the complete signed LP fjord graph."""
import argparse
from collections import Counter
import gzip
import json
import os
from pathlib import Path
import re
import sys
import tempfile
import traceback
import numpy as np
from cearoi_native_geom_v1 import NativeTransform
from cearoi_metric_v1 import gc_km, RADIUS_KM, WORLD_LAT_MAX, unit_xyz, wrap_dlon
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json

HERE=Path(__file__).resolve().parent
E=HERE.parent
sys.path.insert(0,str(E/'fj28'))
# Name this dependency explicitly: both evidence rounds have a build.py.
from importlib.util import spec_from_file_location,module_from_spec
_spec=spec_from_file_location('fjord_network_release',E/'fj28/build.py')
release=module_from_spec(_spec);_spec.loader.exec_module(release)
BOUNDS=[0,0,7572,8192]
EXT='drainage/fjords/s13/shore-extensions-v1.json'
ROOTS='drainage/fjords/s13/parent-roots.npz'
ORDERS={'trunk':0,'branch':1,'gensec':2,'gentert':3}
SIGNSOURCE='ChatGPT/s12v2 audit/medium_handoff_v1/AUTHOR_REQUEST.txt'
QUERY='with the valley mouth being adjusted to 100m below sea level, and then the slope back up the valley being to reduce the depth 5m every 8-15km'

def metre_dist(tf,points):
    lat,lon=tf.latlon(points[:,0],points[:,1])
    return 1000*gc_km(lat[:-1],lon[:-1],lat[1:],lon[1:])

def diagnostic_stats(values):
    return dict(zip(('min','p10','median','p90','max'),np.percentile(values,[0,10,50,90,100]).tolist()))

def width_midpoints(tf, positions, distances):
    """Place every additional half-length width station on its original spherical source arc."""
    left=[];right=[];ratios=[]
    for coords,dist in zip(positions,distances):
        h=.5*dist[-1];k=np.searchsorted(dist,h)
        left.append(coords[k-1]);right.append(coords[k])
        ratios.append((h-dist[k-1])/(dist[k]-dist[k-1]))
    a,b=np.array(left),np.array(right)
    t=np.array(ratios)
    va=unit_xyz(*tf.latlon(*a.T));vb=unit_xyz(*tf.latlon(*b.T))
    angle=2*np.arcsin(np.linalg.norm(va-vb,axis=1)*.5)
    def arc_weight(frac):
        return frac*np.sinc(frac*angle/np.pi)/np.sinc(angle/np.pi)
    vec=arc_weight(1-t)[:,None]*va+arc_weight(t)[:,None]*vb
    newlat=np.degrees(np.arctan2(vec[:,2],np.hypot(vec[:,0],vec[:,1])))
    newlon=np.degrees(np.arctan2(vec[:,1],vec[:,0]))
    linear=a+t[:,None]*(b-a)
    lat,lon=tf.latlon(*linear.T)
    wh,ww=tf.world_shape
    delta=np.column_stack(((lat-newlat)*wh/(2*WORLD_LAT_MAX),wrap_dlon(newlon-lon)*ww/360))
    return linear+delta@np.linalg.inv(tf.jacobian()).T

def make_prefix(landing,source,metric):
    """Connect a parent station to the ink. Use a small Hermite tangent correction at the ink end."""
    start=source[0]
    delta=(start-landing)*metric
    length=float(np.linalg.norm(delta))
    if length<.000001:
        return np.empty((0,2))
    if length<1000 or len(source)<2:
        return np.array([landing])
    toward=(source[1]-start)*metric
    along=delta/length
    # Keep projected chainage monotonically increasing on the bridge. The cross-track tangent
    # component is bounded by the measured gap and only eases the meeting with surviving ink.
    sideways=toward-along*np.dot(toward,along)
    sideways/=max(np.linalg.norm(toward),1.)
    t=np.linspace(0.,1.,int(np.ceil(length/500.))+1)[:-1,None]
    return landing + t*(start-landing) + (length*(t**3-t**2)*sideways/metric)

def ancestry(parent):
    level=np.zeros(len(parent),int);cursor=np.arange(len(parent))
    while (parent[cursor]>=0).any():
        has=parent[cursor]>=0;level[has]+=1;cursor[has]=parent[cursor[has]]
        if level.max()>32:
            raise ValueError('Fjord parent cycle or unsupported source hierarchy')
    return level,cursor

def add_receiver_vertices(rows,ys,cs,src_arcs,targets,arc,tf,metric_source):
    """Split only the receiving source segments that acquired an explicit contact."""
    cuts={}
    for r in rows:
        i=int(r['feature_index'])
        receiver=int(r['receiver_feature_index'])
        q=np.array(r['receiver_point_yx'],float)
        p=ys[receiver]
        delta=np.diff(p,axis=0)
        denom=np.sum(delta*delta,axis=1)
        s=np.clip(np.sum((q-p[:-1])*delta,axis=1)/np.maximum(denom,1.e-20),0,1)
        error=np.linalg.norm(p[:-1]+s[:,None]*delta-q,axis=1)
        k=int(np.argmin(error))
        if error[k]>1.e-7:
            raise ValueError(('Receiver falls off source segment',i,receiver,float(error[k])))
        if s[k]<1.e-9:
            q=p[k]
        elif s[k]>1-1.e-9:
            q=p[k+1]
        else:
            cuts.setdefault(receiver,{}).setdefault(k,[]).append((float(s[k]),q))
        targets[i]=q
        arc[i]=src_arcs[receiver][k]+float(s[k])*(src_arcs[receiver][k+1]-src_arcs[receiver][k])
    for receiver,by_segment in cuts.items():
        p=ys[receiver];result=[]
        for k,start in enumerate(p[:-1]):
            result.append(start)
            for _,q in sorted(by_segment.get(k,[]),key=lambda item:item[0]):
                if not np.array_equal(result[-1],q):result.append(q)
        result.append(p[-1])
        v=np.array(result)
        ys[receiver]=v
        cs[receiver]=np.r_[0.,np.cumsum(metre_dist(tf,v))]
        src_arcs[receiver]=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(v,axis=0),axis=1))*metric_source]

def read_inputs(data,store,final):
    model=load_json(store/'restart/fjords/s13/network-production-v3.json')
    active_ref=load_json(store/'releases/lp-fjord-network-production-v3.json')
    for name,sign in active_ref['files'].items():
        assert file_identity(store/name)==sign
    for name,sign in model['active_files'].items():
        assert file_identity(store/name)==sign
    assert model['active_registry_sha256']==declared.record()['registry_sha256']
    index=load_json(store/model['geometry_index'])
    assert file_identity(data/release.FRAME)['sha256']==index['registration_sha256']
    tf=NativeTransform.from_json(data/release.FRAME)
    with np.load(store/ROOTS) as z: parent=z['parent_index'];root=z['root_index']
    with np.load(store/model['receiving_datum']) as z:
        np.testing.assert_array_equal(root,z['root_index'])
        stages=z['receiving_stage_m']
        arch_depth=z['source_depth_below_receiving_m'];lake=z['lake_directed_family']
    n=len(parent); children=np.flatnonzero(parent>=0)
    with np.load(store/model['directed_parent_stations']) as z:
        np.testing.assert_array_equal(z['feature_index'],children)
        np.testing.assert_array_equal(z['parent_index'],parent[children])
        assert not z['station_status'].any()
        targets=np.full((n,2),np.nan);targets[children]=z['target_native_yx']
        arc=np.full(n,np.nan);arc[children]=z['source_junction_arc_km']
    with gzip.open(store/'restart/fjords/s13/source-attributes.json.gz','rt',encoding='utf8') as stream:
        scale=json.load(stream)['mean_step_km']
    metric_source=(scale['dy']+scale['dx'])*.5
    ys=[];cs=[];src_arcs=[];width=np.zeros((n,3)); rate=np.zeros(n)
    names=[];plates=np.zeros(n,'uint8');order=np.zeros(n,'uint8');origin=np.zeros(n,'uint8');preorder=[]
    for chunk in index['chunks']:
        manifest=load_json(store/chunk['release'])
        for name,sign in manifest['files'].items():assert file_identity(store/name)==sign
        geom,=tuple(k for k in manifest['files'] if k.endswith('.npz'))
        attr,=tuple(k for k in manifest['files'] if k.endswith('.gz'))
        with np.load(store/geom) as z: coords=z['native_yx'];offsets=z['feature_offsets']
        metric=np.r_[0.,np.cumsum(metre_dist(tf,coords))]
        with gzip.open(store/attr,'rt',encoding='utf8') as stream: rows=json.load(stream)
        for j,record in enumerate(rows):
            i=chunk['first']+j;info=record['r136_2c']
            assert i==len(ys)
            a,b=offsets[j:j+2]
            p=coords[a:b];dist=metric[a:b]-metric[a]
            assert dist[-1]>0
            sta=record['stations']
            assert [s['frac'] for s in sta]==[0,.5,1.]
            w=np.array([s['width_km']*1000 for s in sta])
            src_arcs.append(np.r_[0.,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))*metric_source])
            if parent[i]>=0:
                assert sta[0]['label']=='head'
                w=w[::-1]
            else:
                assert sta[0]['label']=='mouth' and np.isclose(w[0],info['mouth_width_km']*1000)
            ys.append(p);cs.append(dist)
            names.append(record['id'])
            width[i]=w; rate[i]=info['backgrade_rate_m_per_km']/1000
            assert 5/15000<=rate[i]<=5/8000
            order[i]=ORDERS[record['order']]
            if record['tier']=='authored_stroke':
                match=re.search(r'plate LP-F([1-5])',record['provenance'],re.I)
                plates[i]=int(match[1]) if match else 0
                detail=record['provenance'].lower()
                if record['order']=='trunk': origin[i]=1
                elif 'red component' in detail:origin[i]=2
                elif 'own branch' in detail or 'own sub-branch' in detail:origin[i]=4
                else:origin[i]=3
            else:origin[i]=5 if order[i]==2 else 6
    assert len(ys)==n and len(set(names))==n
    level,cursor=ancestry(parent)
    np.testing.assert_array_equal(cursor,root)
    for i in np.argsort(level,kind='stable'):
        if not plates[i]:
            assert parent[i]>=0
            plates[i]=plates[parent[i]]
    assert plates.min()>=1 and plates.max()==5
    ext={};reversed_root=np.zeros(n,bool)
    source_parent=parent.copy();source_root=root.copy();source_vertex_count=sum(len(p) for p in ys)
    shore_ties=[]
    if final:
        shore_receipt=load_json(store/'releases/lp-fjord-shore-extensions-v1.json')
        assert file_identity(store/EXT)==shore_receipt['files'][EXT]
        rec=load_json(store/EXT)
        assert rec['active_registry_sha256']==declared.record()['registry_sha256']
        assert rec['source_index_sha256']==file_identity(store/'restart/fjords/s13/network-production-v3.json')['sha256']
        assert rec['source_receiving_sha256']==file_identity(store/model['receiving_datum'])['sha256']
        for row in rec['roots']:
            i=int(row['feature_index'])
            assert names[i]==row['id'] and parent[i]<0 and i not in ext and not lake[i]
            route=np.asarray(row['seaward_to_source_native_yx'],float)
            assert len(route)>0 and np.isfinite(route).all()
            end=row.get('source_mouth_end','first')
            assert end in ('first','last')
            reversed_root[i]=end=='last'
            np.testing.assert_allclose(route[-1],ys[i][-1 if reversed_root[i] else 0],atol=1.e-8,rtol=0)
            ext[i]=route[:-1];stages[root==i]=row['receiving_stage_m']
            if row.get('receiver_feature_index') is not None:
                j=int(row['receiver_feature_index'])
                assert j!=i and root[j]!=i and np.isfinite(stages[j]) and stages[j]==row['receiving_stage_m']
                np.testing.assert_allclose(route[0],row['receiver_point_yx'],atol=1.e-7,rtol=0)
                shore_ties.append(row);parent[i]=j
        add_receiver_vertices(shore_ties,ys,cs,src_arcs,targets,arc,tf,metric_source)
        level,root=ancestry(parent)
        for i in np.argsort(level,kind='stable'):
            if parent[i]>=0:
                stages[i]=stages[parent[i]]
                lake[i]=lake[parent[i]]
    return locals()

def build_profiles(inputs):
    g=inputs
    n=g['n']; ys=g['ys'];cs=g['cs'];parent=g['parent'];stage=g['stages']
    profiles=[None]*n
    midpoints=width_midpoints(g['tf'],ys,cs)
    parent_station=np.full(n,np.nan);source_st=np.zeros(n);rel=np.zeros(n)
    extended=np.zeros(n,bool);direct_distance=np.zeros(n);double_match=0
    # Keep the original plate vertices; supplemental width breakpoints and short junction
    # bridges receive their own physical chainage. Stage and root depth are independent controls.
    for i in np.argsort(g['level'],kind='stable'):
        p=ys[i];native_dist=cs[i];total=native_dist[-1];par=parent[i]
        if g['source_parent'][i]>=0 or g['reversed_root'][i]:
            p=p[::-1];d=total-native_dist[::-1]
        else:
            d=native_dist
        if par>=0:
            k=np.argmin(abs(g['src_arcs'][par]-g['arc'][i]))
            if not np.array_equal(ys[par][k],g['targets'][i]):
                hits=np.flatnonzero(np.all(ys[par]==g['targets'][i],axis=1))
                if len(hits):k=hits[np.argmin(abs(g['src_arcs'][par][hits]-g['arc'][i]))]
            assert abs(g['src_arcs'][par][k]-g['arc'][i])<=.005001
            target=ys[par][k]
            if not np.array_equal(target,g['targets'][i]): raise ValueError('Target does not match source vertex')
            base=cs[par][k]
            if g['source_parent'][par]>=0 or g['reversed_root'][par]:base=cs[par][-1]-base
            parent_station[i]=base+source_st[par]
            rel[i]=rel[par]+parent_station[i]*g['rate'][par]
            if i in g['ext']:
                prefix=g['ext'][i]
            elif np.array_equal(target,p[0]):
                prefix=np.empty((0,2))
            else:
                sy,sx=g['tf'].step_km(g['tf'].latlon(*(target+p[0])*.5)[0])
                prefix=make_prefix(target,p,1000*np.array([sy,sx]))
        else:
            rel[i]=-g['arch_depth'][i]
            prefix=g['ext'].get(i,np.empty((0,2)))
        if len(prefix):
            chain=np.vstack((prefix,p[:1]))
            cumulative=np.r_[0.,np.cumsum(metre_dist(g['tf'],chain))]
            direct_distance[i]=metre_dist(g['tf'],chain[[0,-1]])[0]
            source_st[i]=cumulative[-1];extended[i]=True
        # The 0, 0.5, 1 width controls must survive interpolation along retained geometric segments.
        half=total*.5;k=np.searchsorted(d,half)
        if d[k]-half>1.e-7 and half-d[k-1]>1.e-7:
            p=np.insert(p,k,midpoints[i],axis=0);d=np.insert(d,k,half)
        w=np.interp(d,[0.,half,total],g['width'][i])
        a=source_st[i]
        if len(prefix):
            p=np.vstack((prefix,p));d=np.r_[cumulative[:-1],a+d]
            w=np.r_[np.repeat(g['width'][i,0],len(prefix)),w]
        # Repeated source coordinates have no length and no independent width control.
        unique=np.r_[True,np.diff(d)>1.e-7]
        p=p[unique];d=d[unique];w=w[unique]
        assert len(d)>=2 and np.all(np.diff(d)>0) and np.all(w>0)
        profiles[i]=np.column_stack((p,d,w))
    off=np.r_[0,np.cumsum([len(p) for p in profiles])].astype(np.int32)
    lines=np.concatenate(profiles)
    slots=np.repeat(np.arange(n),np.diff(off))
    center_rel=rel[slots]+g['rate'][slots]*lines[:,2]
    absolute=stage[slots]+center_rel
    length=lines[off[1:]-1,2]
    wet_length=np.clip(-rel/g['rate'],0,length)
    # These categories describe the bed relative to its own local receiving water.
    wet_role=np.where(wet_length==length,1,np.where(wet_length==0,3,2)).astype('uint8')
    status=np.where(np.isfinite(stage),0,1).astype('uint8')
    fields=dict(feature_offsets=off,native_yx=lines[:,:2],chainage_m=lines[:,2],width_m=lines[:,3],floor_m=absolute,
        floor_relative_to_stage_m=center_rel,stage_m=stage,parent_index=parent,root_index=g['root'],plate=g['plates'],
        order=g['order'],source_role=g['origin'],status=status,feature_id=np.asarray(g['names']),rooted_chain_depth=g['level'].astype('uint8'),
        source_parent_index=g['source_parent'],source_root_index=g['source_root'],
        source_start_m=source_st,parent_station_m=parent_station,source_length_m=length-source_st,
        offshore_to_source_chord_m=direct_distance,wet_length_m=wet_length,wet_role=wet_role,
        source_root_reversed=g['reversed_root'],grade_m_per_km=g['rate']*1000,archive_source_mouth_depth_m=g['arch_depth'],mouth_floor_relative_m=rel,
        lake_directed_family=g['lake'])
    assert np.allclose(center_rel[off[:-1]],rel) and np.all(np.diff(off)>=2)
    area_est=float(np.sum(.5*(lines[1:,3]+lines[:-1,3])*np.where(slots[1:]==slots[:-1],np.diff(lines[:,2]),0)))/1.e6
    result=dict(features=n,vertices=len(lines),source_vertices=g['source_vertex_count'],new_fjord_receiver_ties=len(g['shore_ties']),
        source_plate_counts=dict(sorted(Counter(map(int,g['plates'])).items())),
        status_counts=dict(sorted(Counter(map(int,status)).items())),wet_role_counts=dict(sorted(Counter(map(int,wet_role)).items())),
        path_km=float(length.sum()/1000),source_km=float((length-source_st).sum()/1000),shore_and_junction_extension_km=float(source_st.sum()/1000),
        positive_extensions=int(extended.sum()),conditional_summed_footprint_km2=area_est,summed_wet_centreline_km=float(wet_length.sum()/1000),
        summed_dry_centreline_km=float((length-wet_length).sum()/1000),width_m=diagnostic_stats(lines[:,3]),maximum_depth_below_water_m=float(-center_rel.min()),
        source_relative_depth_versus_rebuilt_child_abs_difference_m=diagnostic_stats(abs(g['arch_depth'][parent>=0]+rel[parent>=0])),
        physical_rate_m_per_km=diagnostic_stats(g['rate']*1000),source_length_km=diagnostic_stats((length-source_st)/1000),
        longest_connector_m=float(source_st.max()),zero_length_paths=0)
    return fields,result

def run(args,final=True):
    data=Path(os.environ['CEAROI_ROOT']); declared.require_inside('lp',BOUNDS,root=data)
    policy=load_json(release.POLICY);store=Path(policy['destination'])
    assert QUERY in ' '.join((data/SIGNSOURCE).read_text(encoding='utf-8-sig').split())
    inputs=read_inputs(data,store,final)
    fields,summary=build_profiles(inputs)
    unavailable=np.unique(fields['root_index'][fields['status']==1])
    summary['unresolved_receivers']=[
        dict(feature_index=int(i),id=inputs['names'][i],plate=int(inputs['plates'][i]),
             assigned_family_features=int(np.count_nonzero(fields['root_index']==i)),
             source_endpoints_native_yx=inputs['ys'][i][[0,-1]].tolist(),
             disposition='Receiver has no verified wet contact. Hold absolute bed and water for its family.')
        for i in unavailable]
    tag='v1' if final else 'preview-v2'
    relative=f'drainage/fjords/s13/carve-profiles-{tag}.npz'
    ix=f'restart/fjords/s13/carve-profiles-{tag}.json'
    args.work.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=args.work) as tmp:
        folder=Path(tmp);tile=folder/'profiles.npz';index=folder/'index.json'
        np.savez_compressed(tile,**fields)
        notice=dict(schema='lp-fjord-carve-profiles-v1',mode='final' if final else 'provisional-before-shore-extension',
            profiles=relative,identity=file_identity(tile),upstream='restart/fjords/s13/network-production-v3.json',
            stage_source=inputs['model']['receiving_datum'],shore_extensions=EXT if final else None,
            shore_extension_identity=file_identity(store/EXT) if final else None,
            author_backgrade=dict(path=SIGNSOURCE,sha256=file_identity(data/SIGNSOURCE)['sha256'],words=QUERY),
            root_rulings=['R117-1','R136-1','R136-2','R136-3','R145-1','D-109','D-118','D-119','D-120'],
            reference_radius_km=RADIUS_KM,registry_sha256=declared.record()['registry_sha256'],
            scope='Controls for the 50 m downstream raster constructor. Use the qualified dispositions on cross-stage/water/protected overlaps before asserting physical cuts.',
            array_contract='Slot i has slice feature_offsets[i]:feature_offsets[i+1]. Upstream-ordered native_yx, physical chainage_m, full width_m and absolute floor_m have one value per vertex. Each child path starts exactly on its specified parent. Preserve source vertices beyond source_start_m. For status 0, endpoints with floor_m above stage_m become dry valley terrain; their roots and original drawn geometry continue.',
            status={'0':'current receiving stage known','1':'original sea-directed root awaits confirmed wet shore; absolute stages and beds are NaN'},
            wet_role={'1':'wholly submerged centreline','2':'centreline reaches local water surface and continues on dry ground','3':'entire centreline is above water'},
            source_role={'1':'red main','2':'red side','3':'orange main','4':'orange side','5':'generated secondary','6':'generated tertiary'},
            hierarchy='Root depths and grades come from R145c. Source child numeric floors were computed with the opposite sign and a mean native scale. Current floors inherit the actual parent bed at the recorded vertex after chainage recomputation. A shore or parent extension has the original receiving-end width until it meets the original line. The original source_parent_index and source_root_index preserve promoted orange paths before source-evidenced reconnections. parent_index, root_index and rooted_chain_depth record the current physical network.',
            path_model='Physical chainage uses great-circle distances at source vertices. Spherical interpolation places the width station exactly at half source length. Internal gap connections retain both ends and taper the cross-track arrival tangent over at most 500 m spacing on bridges longer than 1 km.',
            **summary)
        release.save(index,notice)
        rec=release.ship('lp-fjord-carve-profiles-'+tag,{relative:tile,ix:index},dict(features=summary['features'],vertices=summary['vertices'],index=ix,profiles=relative),policy,args.work)
        assert file_identity(store/relative)==notice['identity'] and load_json(store/ix)==json.loads(json.dumps(notice))
    release.save(args.out/'BUILD.json',dict(status='PASS',**summary,index=ix,profiles=relative,profile_sha256=notice['identity']['sha256'],release=rec['release'],release_sha256=rec['release_sha256']))

def parse():
    p=argparse.ArgumentParser()
    for k in ('root','work','out'):p.add_argument('--'+k,required=True,type=Path)
    args=p.parse_args();args.out.mkdir(parents=True,exist_ok=True);return args
if __name__=='__main__':
    args=parse()
    try:run(args)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
