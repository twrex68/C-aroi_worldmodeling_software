"""Recover signed dry stations with immediate floor detours and locally continuous receiving waters."""
import argparse
from collections import Counter,defaultdict
import os
from pathlib import Path
import traceback
import numpy as np
from scipy import sparse
from scipy.sparse.csgraph import connected_components
from world_model.lp_fjord_terrain import BLOCK,inverse,project
from world_model.lp_named_lake_controls import LAKE_IDS
from world_model.lp_production_store import publish
from world_model.obligations import declared
from world_model.safe_io import load_json,resolve_asset,file_identity
from inlet import atlas,HERE,E,SOURCE,save,NativeTransform
from heads import sampled,encode,CODE
from repair import path_graph,protected_dry,WetComponents,TILE as PRIOR
TILE='terrain/fjords/s13/exposed-thalwegs-50m-v3.npz'
INDEX='restart/fjords/s13/exposed-thalwegs-v3.json'

def bodies(base,water):
    native=np.zeros(water.cls.shape,np.uint8)
    hydro=load_json(E.parent/'profiles/lp_d109_water_and_high_plains_v1.json')
    proof=load_json(E/'bn26/probe_r2/out/GEOMETRY.json')['source_records']
    positive={}
    for name,code in LAKE_IDS.items():
        ref=hydro['lakes'][name]['bed_payload'];path=resolve_asset(base,ref['path']);assert file_identity(path)['sha256']==ref['sha256']
        y,x=proof[name]['origin_yx']
        with np.load(path) as z:native[y+z['cell_y'].astype(int),x+z['cell_x'].astype(int)]=code
        positive[int(code)]=float(hydro['lakes'][name]['design_surface_m'])
    return native,positive

def wet_block(by,bx,seg,water,named,datum):
    bed,win,other,alt,_=seg.render(by,bx);role,owners,_,_=water.roles(by,bx,bed,win,other,alt,seg.stage)
    owner=np.full(role.shape,-1,np.int32);owner[role==1]=owners
    yy,xx=np.indices((BLOCK,BLOCK));lat,lon=inverse(by*BLOCK+yy+.5,bx*BLOCK+xx+.5)
    y=(lat-water.y0)/water.dy;x=(lon-water.x0)/water.dx;i=np.floor(y+.5).astype(int);j=np.floor(x+.5).astype(int)
    cls=water.cls[i,j];code=named[i,j]
    # Datum 0 means mapped salt water. Each named inland lake has its own admitted stage. The
    # unqualified part of a connector, an unknown lake, or contested bank supplies no water proof.
    salt=(cls<=1);n=len(seg.stage);surface=np.full(role.shape,-1,np.int32)
    surface[salt&(role==0)]=n
    for value in datum:surface[(code==value)&np.isin(role,[0,2])]=n+value
    for face,mat,b,charts in water.r13:
        protect=(y>=b[0]-8)&(y<=b[2]+8)&(x>=b[1]-8)&(x<=b[3]+8)
        surface[protect]=-1
    surface[role==1]=owner[role==1]
    return role,owner,surface,cls,code

def local_water(grid,seg,water,p,named,datum):
    tiles,ix=np.unique(grid//BLOCK,axis=0,return_inverse=True)
    groups=np.argsort(ix,kind='stable');off=np.r_[0,np.cumsum(np.bincount(ix))]
    roles=np.full(len(grid),-1,np.int8);owner=np.full(len(grid),-1,np.int32);water_occ=np.full(len(grid),-1,np.int32)
    coarse=np.full(len(grid),-1,np.int16);lake=np.zeros(len(grid),np.uint8);comp=np.full(len(grid),-1,np.int32)
    stages=np.r_[seg.stage,np.array([0.]+[datum.get(i,np.nan) for i in range(1,max(datum)+1)])]
    roots=np.r_[p['root_index'],np.full(len(stages)-len(seg.stage),-1,np.int32)];w=WetComponents()
    for k,(by,bx) in enumerate(tiles):
        nodes=groups[off[k]:off[k+1]];yy,xx=(grid[nodes]%BLOCK).T
        role,own,surface,cls,code=wet_block(by,bx,seg,water,named,datum)
        coarse[nodes]=cls[yy,xx];lake[nodes]=code[yy,xx]
        roles[nodes]=role[yy,xx];owner[nodes]=own[yy,xx];water_occ[nodes]=surface[yy,xx]
        valid=surface>=0
        if np.any(valid):
            colors=w.add(by,bx,valid,surface[valid],stages,roots)
            comp[nodes]=colors[yy,xx]
    links=w.finalize();yes=comp>=0;comp[yes]=np.array([w.find(i) for i in range(len(w.parent))])[comp[yes]]
    return roles,owner,water_occ,coarse,lake,comp,links,w,stages

def buffers(p,tf,slots,centers,index):
    # Only runs held on v2 acquire nearby alternate floor cells. The 85 m radius stays within
    # the archived cross-section's flat trough floor, 100 m inboard of its bank.
    allkeys=[];allf=[];allk=[];allz=[];allperp=[]
    for fid in slots:
        restrict=index.get(int(fid))
        if not restrict:continue
        keep=centers[list(restrict)]
        vmin=keep.min(axis=0)-4;vmax=keep.max(axis=0)+4
        a,b=p['feature_offsets'][fid:fid+2];lp=p['native_yx'][a:b];rr,cc,scale=project(*tf.latlon(*lp.T))
        path=np.column_stack((rr,cc));width=p['width_m'][a:b];arc=p['chainage_m'][a:b];floor=p['floor_m'][a:b]
        keys=[];klist=[];zlist=[];perplist=[]
        for j,(l,r) in enumerate(zip(path,path[1:])):
            if max(floor[j:j+2])<=p['stage_m'][fid]:continue
            if np.any(np.maximum(l,r)<vmin)|np.any(np.minimum(l,r)>vmax):continue
            dy,dx=r-l;den=dy*dy+dx*dx
            if den<1.e-14:continue
            miny,minx=np.floor(np.minimum(l,r)).astype(int)-3;maxy,maxx=np.ceil(np.maximum(l,r)).astype(int)+4
            # A sparse strip along the segment avoids allocating its bounding diagonal rectangle.
            core=np.unique(np.floor(np.linspace(l,r,int(np.sqrt(den)*2)+2)).astype(int),axis=0)
            cq=np.column_stack((np.repeat(core[:,0],25),np.repeat(core[:,1],25)))
            shift=np.array([(y,x) for y in range(-2,3) for x in range(-2,3)])
            cq+=np.tile(shift,(len(core),1));cq=np.unique(cq,axis=0)
            pos=cq+.5-l;t=np.clip((pos[:,0]*dy+pos[:,1]*dx)/den,0.,1.)
            sc=scale[j]+t*(scale[j+1]-scale[j]);d=np.hypot(pos[:,0]-t*dy,pos[:,1]-t*dx)*50/sc
            w=width[j]+t*(width[j+1]-width[j]);h=floor[j]+t*(floor[j+1]-floor[j])
            use=(d<=np.minimum(85.,w/2-100.))&(h>p['stage_m'][fid])
            keys.append(encode(cq[use]));klist.append(arc[j]+t[use]*(arc[j+1]-arc[j]));zlist.append(h[use]);perplist.append(d[use])
        if not keys:continue
        ky=np.concatenate(keys);perp=np.concatenate(perplist)
        order=np.lexsort((perp,ky));take=order[np.r_[True,np.diff(ky[order])!=0]] if len(ky) else np.empty(0,int)
        allkeys.append(ky[take]);allf.append(np.full(len(take),fid,np.int32))
        allk.append(np.concatenate(klist)[take]);allz.append(np.concatenate(zlist)[take].astype(np.float32));allperp.append(perp[take])
    return tuple(map(np.concatenate,(allkeys,allf,allk,allz,allperp)))

def analyze_residuals(held,eligible,nbr,grid,own,levels,root,stage,role,occ,cls,lake,comp,links,pred,orig_native,different,protected):
    # The local lower continuation of a held cell can hit physical water, source ownership conflict,
    # an upstream-only source interval, or unmeasured terrain. Summarize per weak dry component.
    ix=np.flatnonzero(eligible);rid=np.full(len(grid),-1,np.int32);rid[ix]=np.arange(len(ix))
    a=np.repeat(ix,8);b=nbr[ix].ravel();v=b>=0;a,b=a[v],b[v]
    v=eligible[b]&(root[own[a]]==root[own[b]]);a,b=a[v],b[v]
    g=sparse.coo_matrix((np.ones(len(a),bool),(rid[a],rid[b])),shape=(len(ix),len(ix))).tocsr()
    _,labels=connected_components(g,directed=False)
    key=np.full(len(grid),-1,int);key[ix]=labels;counts=Counter();records=[]
    for group in np.unique(key[held]):
        lost=held[key[held]==group];members=ix[labels==group]
        boundary=np.unique(nbr[members]);boundary=boundary[boundary>=0];outside=boundary[~eligible[boundary]]
        rt=int(root[own[lost[0]]]);st=float(stage[own[lost[0]]]);active=occ[outside]>=0
        cats=Counter()
        for n in outside:
            if occ[n]>=0:
                if rt in links[comp[n]]:cats['same_receiving_water']+=1
                elif stage[occ[n]]==st:cats['same_stage_water_with_no_measured_link_to_the_required_root']+=1
                else:cats['water_at_a_different_signed_level']+=1
            elif lake[n]>0:cats['mapped_named_lake']+=1
            elif cls[n] in (2,3):cats['unsigned_inland_water_or_channel_datum']+=1
            elif role[n]>1:cats['protected_or_competing_fjord']+=1
            elif different[n]:cats['different_dry_root_collision']+=1
            elif protected[n]:cats['other_protected_footprint']+=1
        reason='signed_grade_or_discrete_station_order' if np.any(pred[members]>=-1) else (
          'water_at_a_different_signed_level' if cats['water_at_a_different_signed_level'] else
          'same_stage_water_without_a_proven_link' if cats['same_stage_water_with_no_measured_link_to_the_required_root'] else
          'unsigned_inland_water_or_channel_datum' if cats['unsigned_inland_water_or_channel_datum'] else
          'different_dry_root_collision' if cats['different_dry_root_collision'] else
          'protected_or_competing_fjord' if cats['protected_or_competing_fjord'] else 'no_qualified_downstream_intersection')
        counts[reason]+=len(lost);ys=orig_native[lost]
        records.append(dict(reason=reason,dry_centers=len(lost),source_root_index=rt,signed_water_level_m=st,
             native_yx_bounds=[*ys.min(axis=0).tolist(),*ys.max(axis=0).tolist()],source_features=np.unique(own[lost]).tolist(),
             height_range_m=[float(levels[lost].min()),float(levels[lost].max())],adjacent_evidence=dict(cats)))
    return dict(counts),sorted(records,key=lambda r:-r['dry_centers'])

def run(args):
    base=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=base)
    store,policy,seg,water,_,ident,key=atlas.get_inputs();tf=NativeTransform.from_json(base/atlas.FRAME)
    with np.load(store/SOURCE) as z:p={k:z[k] for k in ('feature_id','root_index','feature_offsets','native_yx','width_m','chainage_m','floor_m','stage_m','wet_role','wet_length_m','source_role','plate','status')}
    slots=np.flatnonzero((p['wet_role']>1)&(p['status']==0)&(p['root_index']!=np.flatnonzero(p['feature_id']=='LP_trunk_795').item()))
    with np.load(store/PRIOR) as v:
        prev=v['grid_rc'];prev_z=v['height_m'];priorheld=v['unconnected_grid_rc'];by_src=v['unconnected_source_feature']
    group=defaultdict(set)
    for j,f in enumerate(by_src):group[int(f)].add(j)
    f,rc,z,arc=sampled(p,tf,slots);orig=encode(rc);dry=z>p['stage_m'][f]
    side,sidef,sidearc,sidez,dist=buffers(p,tf,slots,priorheld,group)
    rows=(side+CODE//2)//CODE;side_rc=np.column_stack((rows,side-rows*CODE))
    # Preserve original sampled station heights at EVERY original dry centre. Introduce lateral
    # alternatives only in additional cells and only as needed to certify a previously held point.
    sidekeep=~np.isin(side,np.unique(orig[dry]));side,sidef,sidearc,sidez,dist=side[sidekeep],sidef[sidekeep],sidearc[sidekeep],sidez[sidekeep],dist[sidekeep]
    opt=np.r_[orig[dry],side];features=np.r_[f[dry],sidef];stations=np.r_[arc[dry],sidearc];levels=np.r_[z[dry],sidez];deviations=np.r_[np.zeros(dry.sum()),dist]
    allcent=np.unique(np.r_[orig,side]);codes=np.unique(np.concatenate([allcent+a*CODE+b for a in (-1,0,1) for b in (-1,0,1)]))
    rr=(codes+CODE//2)//CODE;grid=np.column_stack((rr,codes-rr*CODE)).astype(np.int32)
    native,datt=bodies(base,water);role,win,occ,cc,lake,comp,links,w,st=local_water(grid,seg,water,p,native,datt)
    dry_codes=np.unique(opt);platform=np.searchsorted(codes,dry_codes);protected=np.zeros(len(codes),bool)
    protected[platform]=protected_dry(store,base,tf,water,grid[platform])
    ix=np.searchsorted(codes,opt);order=np.lexsort((features,levels,ix));best=order[np.r_[True,np.diff(ix[order])!=0]];indices=ix[best]
    owner=np.full(len(grid),-1,np.int32);h=np.full(len(grid),np.inf,np.float32);station=np.full(len(grid),np.nan);deviation=np.zeros(len(grid),np.float32)
    owner[indices]=features[best];h[indices]=levels[best];station[indices]=stations[best];deviation[indices]=deviations[best]
    different=np.zeros(len(grid),bool);different[ix[p['root_index'][features]!=p['root_index'][owner[ix]]]]=True
    eligible=(owner>=0)&~protected&~different&(role==0)&(occ<0)
    pred,term,neighbors=path_graph(codes,grid,owner,h,eligible,p['root_index'],st,comp,links)
    marked=np.zeros(len(grid),bool);original=np.unique(np.searchsorted(codes,orig[dry]));marked[original[pred[original]>=-1]]=True
    for n in np.flatnonzero(marked):
        j=n
        while pred[j]>=0 and not marked[pred[j]]:
            j=pred[j];marked[j]=True
    origmask=np.zeros(len(grid),bool);origmask[original]=True
    ok=np.flatnonzero(marked);lo=np.full(len(grid),-1,np.int32);lo[ok]=np.arange(len(ok))
    old=np.searchsorted(codes,encode(prev));assert marked[old].all() and np.array_equal(prev_z,h[old]),(int((~marked[old]).sum()),len(old))
    down=pred[ok].copy();valid=down>=0;down[valid]=lo[down[valid]]
    assert (down[valid]>=0).all() and (h[ok[valid]]>h[ok[down[valid]]]).all()
    pair,termid=np.unique(np.column_stack((term[ok],p['root_index'][owner[ok]])),axis=0,return_inverse=True);target,required=pair.T
    wit=np.array([links[comp[q]][int(r)] for q,r in pair])
    assert np.array_equal(p['root_index'][wit[:,2]],required) and np.array_equal(st[occ[target]],st[wit[:,2]])
    missing=original[eligible[original]&(pred[original]==-2)]
    lat,lon=inverse(grid[:,0]+.5,grid[:,1]+.5);native_xy=np.column_stack(((lat-water.y0)/water.dy,(lon-water.x0)/water.dx))
    reason,details=analyze_residuals(missing,eligible,neighbors,grid,owner,h,p['root_index'],st,role,occ,cc,lake,comp,links,pred,native_xy,different,protected)
    sources=p['source_role'][owner[ok]]
    fields=dict(grid_rc=grid[ok],height_m=h[ok],feature=owner[ok],physical_source_station_m=station[ok],lateral_distance_from_center_m=deviation[ok],
        is_original_center_sample=origmask[ok],dry_receiver_index=down,terminal_index=termid.astype(np.int32),terminal_water_grid_rc=grid[target],
        terminal_water_owner=win[target],terminal_water_stage_m=st[occ[target]],terminal_water_source_code=occ[target],terminal_source_root=required,
        terminal_connected_witness_grid_rc=wit[:,:2].astype(np.int32),terminal_connected_witness_owner=wit[:,2].astype(np.int32),
        source_root=p['root_index'][owner[ok]],source_role=sources,plate=p['plate'][owner[ok]],measured_wet_blocks=np.array(w.block_records,np.int32),
        unconnected_grid_rc=grid[missing],unconnected_source_feature=owner[missing])
    fn=args.work/'final.npz';np.savez_compressed(fn,**fields)
    summary=dict(schema='lp-fjord-exposed-thalwegs-v3',supersedes=PRIOR,terrain=TILE,source=SOURCE,source_identity=ident,atlas_key=key,
       total_admitted=len(ok),ordinary_centers=int(origmask[ok].sum()),lateral_floor_step_cells=int((~origmask[ok]).sum()),
       prior_centers_preserved=len(old),recovered_original_centers=int(origmask[ok].sum())-len(old),prior_uncertified_centers=len(priorheld),
       unconnected_centers_remaining=len(missing),source_features_with_certified_terrain=len(set(owner[ok])),source_exposed_count=len(slots),
       physical_reasons=reason,groups=details,same_tree_fjord_witness='Actual installed bed at the saved witness on this root. Four-connected equal-stage physical water and signed native sea/named-lake occupancy link the terminal to that witness. Unsigned connector stages and D120 bodies cannot supply new water links.',
       unresolved_rule='Every outstanding centre is held. Group extents, water levels and observed adjacent obstacles appear below. Interpolated heights are not lowered to pass a divide.',
       source_roles=dict(Counter(map(int,sources))),plates=dict(Counter(map(int,fields['plate']))),wet_pairs=len(pair),installed_water_pairs=int((win[target]>=0).sum()),
       retained_named_or_salt_terminal_pairs=int((win[target]<0).sum()),native_water_codes={str(len(seg.stage)):'registered marine water at 0 m',**{str(len(seg.stage)+c):k for k,c in LAKE_IDS.items()}},
       full_centerline_bit_exact=True,maximum_lateral_displacement_m=float(deviation[ok].max()),diagnostic_scope='The 85 m lateral search is limited to the signed flat floor, 100 m or more inboard of both archived banks.')
    save(args.out/'FINAL.json',summary)
    receipt=publish(store,'lp-fjord-exposed-thalwegs-v3',{TILE:(fn,file_identity(fn)),INDEX:(args.out/'FINAL.json',file_identity(args.out/'FINAL.json'))},dict(physical_dry_cells=len(ok),original_centers=summary['ordinary_centers'],remaining=len(missing)),policy,args.work)
    save(args.out/'BUILD.json',dict(status='PASS',manifest=receipt['manifest'],sha256=receipt['sha256'],terrain=TILE,index=INDEX))
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    for k in ('out','work','root'):ap.add_argument('--'+k,type=Path,required=True)
    a=ap.parse_args();a.out.mkdir(exist_ok=True,parents=True);a.work.mkdir(exist_ok=True,parents=True)
    try:run(a)
    except Exception:(a.out/'FAILURE.txt').write_text(traceback.format_exc());raise
