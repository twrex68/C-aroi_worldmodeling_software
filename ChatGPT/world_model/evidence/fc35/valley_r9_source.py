"""Generate an independently versioned dry 795 floor, talus and upland on the native square."""
import hashlib
import heapq
import tempfile
from fjord_site import *
from carve_site import regional_raw,nearest_field,smoothstep
from world_model.evidence.fs34.view import render
from build import HALO
from rasterio.transform import from_origin
from scipy.spatial import cKDTree

ACTIVE_PORTS=None
NORTH=64
NSHAPE=np.array([SIZE+NORTH,SIZE])

def native_diagnostic(path,bed):
    from PIL import Image
    dy,dx=np.gradient(bed.astype(float),50.,50.);light=(.42*dx+.57*dy+.70)/np.sqrt(1+dx*dx+dy*dy)
    intensity=np.clip(1+.64*(light-.70),.58,1.27)
    colours=np.array([[190,188,154],[169,170,138],[146,153,125],[143,143,124],[160,154,138],[187,179,160],[218,211,191]])
    rgb=np.stack([np.clip(np.interp(bed,[0,80,200,330,500,675,900],colours[:,k])*intensity,0,255).astype(np.uint8) for k in range(3)],axis=-1)
    Image.fromarray(rgb).save(path)


def verified_controls():
    floor=check.signed_valley('lp-fjord-revised-795-dry-valley-v1','revised-795-dry-valley-50m.npz')
    flanks=check.signed_valley('lp-fjord-revised-795-dry-flanks-v1','revised-795-dry-flanks-50m.npz')
    return floor,flanks


def coords_in(points,rc):
    co=points-(np.array(rc)*SIZE-[NORTH,0])
    return co,((co>=0)&(co<NSHAPE)).all(axis=1)


def physical_axes(raw,tf,af,shape):
    root=int(np.flatnonzero(raw['feature_id']=='LP_trunk_795')[0])
    fam=np.flatnonzero(raw['root_index']==root);assert len(fam)==76
    centres=[];major=[];used={}
    offsets=raw['feature_offsets']
    for feat in fam:
        lo,hi=offsets[feat:feat+2]
        ys,xs,_=project(*tf.latlon(*raw['native_yx'][lo:hi].T));length=raw['chainage_m'][lo:hi]
        s=np.unique(np.r_[length,np.arange(0.,length[-1],18.)]);xx=np.interp(s,length,xs)-af.c/50.;yy=np.interp(s,length,ys)+af.f/50.
        if len(xx)<3:continue
        # Fair the hand-drawn intervals; their bend positions and end junctions
        # remain at their original physical scale.
        q=np.minimum(np.arange(len(xx)),np.arange(len(xx))[::-1])
        taper=smoothstep(q/25.)
        xx+=(nd.gaussian_filter1d(xx,7)-xx)*taper
        yy+=(nd.gaussian_filter1d(yy,7)-yy)*taper
        y,x=np.floor(yy).astype(int),np.floor(xx).astype(int)
        on=(y>=0)&(y<shape[0])&(x>=0)&(x<shape[1])
        if on.any():
            points=np.column_stack([yy,xx]);centres.append(points);used[str(raw['feature_id'][feat])]=int(on.sum())
            if int(raw['source_role'][feat])<=4:major.append(points)
    # Centre-to-polyline distance is continuous below the 50 m grid pitch.
    # Using a row of raster stroke pixels as distance seeds leaves regular ticks.
    y,x=np.indices(shape,dtype=float);cells=np.column_stack([y.ravel()+.5,x.ravel()+.5])
    def distances(lines):
        segments=[(q[:-1],q[1:]) for q in lines]
        start=np.vstack([p[0] for p in segments]);end=np.vstack([p[1] for p in segments])
        vector=end-start;tree=cKDTree(.5*(start+end));result=np.empty(len(cells))
        for idx in np.array_split(np.arange(len(cells)),20):
            _,near=tree.query(cells[idx],k=4)
            rel=cells[idx,None,:]-start[near];line=vector[near]
            t=np.clip(np.sum(rel*line,axis=2)/np.maximum(np.sum(line*line,axis=2),1.e-12),0.,1.)
            result[idx]=np.sqrt(np.min(np.sum((rel-t[:,:,None]*line)**2,axis=2),axis=1))
        return result.reshape(shape)*50.
    return distances(centres),distances(major),used


def bent_connection(surface,base,eligible,floor,flanks,rc):
    """Fit one continuous dry thalweg between measured external inlet and outlet levels."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import dijkstra
    shape=surface.shape;yy,xx=np.indices(shape)
    heights=base[0]
    # One actual exterior donor needed a physical neighbour. Its eastern-face
    # coordinate comes from the independent whole-catchment trace, which follows
    # every old dry start. Start in the immediately adjacent cell.
    origin=np.array(rc)*SIZE-[NORTH,0];exterior_rc=np.array([-31137,21760])
    port=exterior_rc-origin-[0,1];py,px=map(int,port)
    raw_coords=np.vstack([floor['dry_grid_rc'],flanks['grid_rc']])
    raw_heights=np.r_[floor['dry_height_m'],flanks['height_m']]
    outside=np.flatnonzero((raw_coords==exterior_rc).all(axis=1));assert len(outside)==1
    exterior_z=float(raw_heights[outside[0]])
    start_z=min(float(heights[py,px]),exterior_z-.015) if eligible[py,px] else exterior_z-.015
    data=floor['dry_grid_rc'];receivers=floor['dry_receiver_index'];dest=data[np.maximum(receivers,0)].copy()
    dest[receivers<0]=floor['terminal_wet_grid_rc']
    outgoing=np.zeros(shape,bool)
    for xy,refs in [(data,dest),(flanks['grid_rc'],flanks['raw_receiver_grid_rc'])]:
        p,inward=coords_in(xy,rc);_,inend=coords_in(refs,rc);passed=inward&~inend
        outgoing[tuple(p[passed].T)]=True
    # Each distinct low cross section needs a natural outlet, not a row of
    # exact artificial sidewall heights around the rectangular output perimeter.
    marked=np.zeros(shape,bool)
    for side in (0,1,2,3):
        edge=(yy==0,yy==shape[0]-1,xx==0,xx==shape[1]-1)[side]
        connected,n=nd.label(nd.binary_dilation(outgoing&edge,iterations=4),structure=np.ones((3,3)))
        for i in range(1,n+1):
            on=outgoing&edge&(connected==i);p=np.argwhere(on)
            if len(p):
                y,x=p[np.argmin(heights[on])];marked[y,x]=True
    roots=marked&(heights<start_z-.15)
    if not roots.any():raise ValueError('No shoreward port below the retained ingress')
    # Dijkstra searches a finite-width real ice valley, preferring its broad
    # lowest terrain. The subcell spline below removes raster headings.
    corridor=nd.distance_transform_edt(~eligible)<18.
    sites=np.flatnonzero(corridor);rank=np.full(surface.size,-1,np.int32);rank[sites]=np.arange(len(sites));rank=rank.reshape(shape)
    cost=1.+np.maximum(0.,surface-start_z)*.12
    edges=[];ends=[];distances=[]
    for dy,dx in [(-1,0),(0,1),(1,1),(1,-1)]:
        sy,sx=np.where(corridor);ty,tx=sy+dy,sx+dx
        kept=(ty>=0)&(tx>=0)&(ty<shape[0])&(tx<shape[1]);sy,sx,ty,tx=sy[kept],sx[kept],ty[kept],tx[kept]
        kept=corridor[ty,tx];sy,sx,ty,tx=sy[kept],sx[kept],ty[kept],tx[kept]
        edges.append(rank[sy,sx]);ends.append(rank[ty,tx]);distances.append(.5*(cost[sy,sx]+cost[ty,tx])*np.hypot(dy,dx))
    graph=coo_matrix((np.concatenate(distances),(np.concatenate(edges),np.concatenate(ends))),shape=(len(sites),len(sites))).tocsr()
    dist,prev=dijkstra(graph,directed=False,indices=rank[py,px],return_predecessors=True)
    rp=np.argwhere(roots);j=np.argmin(dist[rank[tuple(rp.T)]])
    end=rp[j];n=rank[tuple(end)];nodes=[]
    while n!=-9999:
        nodes.append(sites[n]);n=prev[n]
    path=np.column_stack(np.unravel_index(nodes[::-1],shape)).astype(float)
    assert np.array_equal(path[0],port) and np.array_equal(path[-1],end)
    # Smooth real positions in metres, fixing the endpoints and leaving their
    # short approach graded. Multiple original gridded nearest-cell headings do
    # not become long straight lips across a sidewall.
    s=np.r_[0.,np.cumsum(np.hypot(*np.diff(path,axis=0).T))]
    station=np.arange(0.,s[-1],.23);station=np.r_[station,s[-1]]
    trend=np.column_stack([np.interp(station,s,path[:,i]) for i in range(2)])
    smoothing=np.minimum(1.,np.minimum(station,s[-1]-station)/9.)
    for ax in (0,1):
        trend[:,ax]+=smoothing*(nd.gaussian_filter1d(trend[:,ax],45.)-trend[:,ax])
    chain=np.r_[0.,np.cumsum(np.hypot(*np.diff(trend,axis=0).T))]
    exit_z=float(heights[tuple(end)]);bed=start_z+(exit_z-start_z)*chain/chain[-1]
    grid=np.column_stack([yy.ravel(),xx.ravel()])
    distance,idx=cKDTree(trend).query(grid);d=distance.reshape(shape)*50.;h=bed[idx].reshape(shape)
    # Bedrock shoulders rise from this physical longitudinal grade. A smooth
    # 1.5 km cross section keeps positive hills and rounded tributary mouths.
    cap=h+.019*d+.000070*d*d
    low=np.minimum(surface,cap)-2.*np.log1p(np.exp(-np.abs(surface-cap)/2.))
    fade=np.exp(-.5*(d/1250.)**2)
    cut=surface*(1.-fade)+low*fade
    tie=np.exp(-.5*(d/115.)**2)
    cut=cut*(1.-tie)+(h+.00009*d*d)*tie
    guide=np.zeros(shape,bool);levels=np.zeros(shape)
    p=np.rint(trend).astype(int)
    for loc,height in zip(p,bed):guide[tuple(loc)]=True;levels[tuple(loc)]=float(height)
    levels[tuple(port)]=start_z;levels[tuple(end)]=exit_z
    cut[guide]=levels[guide];marked[tuple(end)]=True
    return cut.astype('float32'),guide,levels,marked,dict(exterior_donor=exterior_rc.tolist(),exterior_m=exterior_z,start_rc=port.tolist(),end_rc=end.tolist(),start_m=start_z,end_m=exit_z,
        continuous_grade_m_per_km=(start_z-exit_z)*1000./(50.*chain[-1]),length_km=50.*chain[-1]/1000.,outlets=int(marked.sum()))


def drain_core(terrain,floor,flanks,rc,eligible,external,local_fall=None):
    # Every seed already descends from this square to a physical downstream
    # dry floor/bank immediately outside it. The global verifier follows the
    # resulting unconstrained eight-neighbour grades all the way to the inlet.
    seeds=np.zeros(terrain.shape,bool)
    parents=floor['dry_receiver_index'];target=floor['dry_grid_rc'][np.maximum(parents,0)].copy()
    target[parents<0]=floor['terminal_wet_grid_rc']
    for pos,dest,height in [(floor['dry_grid_rc'],target,floor['dry_height_m']),
        (flanks['grid_rc'],flanks['raw_receiver_grid_rc'],flanks['height_m'])]:
        here,inside=coords_in(pos,rc);_,other_in=coords_in(dest,rc)
        passed=inside&~other_in;yy,xx=here[passed].T;seeds[yy,xx]=True
        selected=ACTIVE_PORTS[yy,xx] if ACTIVE_PORTS is not None else np.ones(len(yy),bool)
        terrain[yy[selected],xx[selected]]=height[passed][selected]
    if ACTIVE_PORTS is not None:
        seeds&=ACTIVE_PORTS
    if not seeds.any():raise ValueError('No secured outflow from the dry valley square')
    h=terrain.copy();visited=seeds|external;parent=np.full(terrain.shape,-1,int);heap=[(float(h[y,x]),int(y),int(x)) for y,x in np.argwhere(visited)];heapq.heapify(heap)
    while heap:
        level,y,x=heapq.heappop(heap)
        for dy,dx in ((-1,-1),(-1,0),(-1,1),(0,-1),(0,1),(1,-1),(1,0),(1,1)):
            sy,sx=y+dy,x+dx
            if sy<0 or sx<0 or sy>=terrain.shape[0] or sx>=terrain.shape[1] or visited[sy,sx] or not eligible[sy,sx]:continue
            visited[sy,sx]=True
            fall=.012 if local_fall is None else float(local_fall[sy,sx])
            now=max(float(h[sy,sx]),level+fall*(1.41421356 if dx and dy else 1.))
            parent[sy,sx]=y*SIZE+x;h[sy,sx]=now;heapq.heappush(heap,(float(h[sy,sx]),sy,sx))
    if not np.all(visited[eligible]):raise ValueError('A part of this terrain has no route to the dry valley')
    return h,seeds,parent


def main(a):
    global ACTIVE_PORTS
    recs,raw,canonical,cid,tf,region,current=sources();floor,flanks=verified_controls()
    rec=recs['795'];rc=tuple(rec['tile']);d,aff,crs,base,ref,land,detail,m=slice_chart(rec,region)
    root=Path(os.environ['CEAROI_ROOT']);_,omitted,_=canonical_profiles();geo=mixed.ExactGeography(root,canonical);geo.denied=omitted
    with rasterio.open(STORE/MASTER) as master,rasterio.open(load_json(APPROVED)['terrain']) as app:
        native,prior_window,large=regional_raw(geo,master,app,rec)
        aff=from_origin(aff.c,aff.f+NORTH*50.,50.,50.)
        base=previous(master,aff,tuple(NSHAPE));ref=previous(app,aff,tuple(NSHAPE))
        land,detail=region.window(aff,tuple(NSHAPE))
        prefix=np.zeros((NORTH,SIZE),bool)
        for k in ('drawn_pins','shelf'):m[k]=np.vstack((prefix,m[k]))
        assert (rc[0]-1,rc[1]) not in current,'A distinct installed northern neighbour must be bound'
        d=np.full((2,*NSHAPE),NO,np.float32);d[:,base[0]!=NO]=base[:,base[0]!=NO]
    _,fl=coords_in(floor['dry_grid_rc'],rc);yn,inside=coords_in(flanks['grid_rc'],rc)
    inherited=np.zeros_like(d[0],bool)
    for coords in [floor['dry_grid_rc'],flanks['grid_rc']]:
        yy,valid=coords_in(coords,rc);inherited[tuple(yy[valid].T)]=True
    all_old=base[0]!=NO;protected=(all_old&~inherited)|(ref[0]!=NO)|(land&~detail)|m['drawn_pins']|m['shelf']
    assert np.array_equal(inherited,all_old) and not np.any(protected)
    assert not np.any(base[1]!=NO) and (land&detail).all()
    lateral,main_distance,used=physical_axes(raw,tf,large,prior_window.shape[1:])
    natural=nearest_field(native[0],native[0]!=NO)
    # The longitudinal reference was generated from D-121's one true outlet;
    # preserve its overall inland ascent while removing flattened patch boundaries.
    shape=lateral.shape;offset=np.array([rc[0]*SIZE-HALO,rc[1]*SIZE-HALO])
    floor_yx=floor['dry_grid_rc']-offset
    present=((floor_yx>=0)&(floor_yx<np.array(shape))).all(1)
    samples=np.zeros(shape,bool);samples[tuple(floor_yx[present].T)]=True
    h=np.zeros(shape);h[tuple(floor_yx[present].T)]=floor['dry_height_m'][present]
    lo=nd.gaussian_filter(nearest_field(h,samples),11.)
    # Rounded U-sections widen where neighbouring tributaries converge.
    distance=np.maximum(0.,.22*lateral+.78*(nd.gaussian_filter(lateral,5.)-80.))
    rock=natural-nd.gaussian_filter(natural,18.)
    lithology=nd.gaussian_filter(natural,11.)-nd.gaussian_filter(natural,45.)
    main_distance=np.maximum(0.,.22*main_distance+.78*(nd.gaussian_filter(main_distance,5.)-80.))
    main_rise=main_distance*(.041+.32*(-np.expm1(-main_distance/1050.)))
    minor_rise=.12*main_distance+distance*(.065+.36*(-np.expm1(-distance/775.)))
    shoulder=np.maximum(0.,np.minimum(main_rise,minor_rise)-5.*np.log1p(np.exp(-abs(main_rise-minor_rise)/5.)))
    z=lo+shoulder+(.58*rock+.32*lithology)*smoothstep(distance/570.)
    # Bedrock undulations still register through the glacial drift at the foot
    # of the wall. Limit the dry floodplain texture to metre-scale relief.
    drift=2.2*np.tanh((nd.gaussian_filter(natural,3.)-nd.gaussian_filter(natural,15.))/45.)
    z=lo-3.+5.*np.logaddexp(0.,(z-lo+3.)/5.)+drift*np.exp(-distance/540.)
    share=smoothstep((distance-750.)/2600.)
    z=(1.-share)*z+share*natural
    g=np.s_[HALO-NORTH:HALO+SIZE,HALO:HALO+SIZE];surface=np.maximum(.1,z[g])
    rr,cc=np.indices(surface.shape);boundary=np.minimum.reduce([rr,cc,NSHAPE[0]-1-rr,NSHAPE[1]-1-cc])*50.
    # Tie the unbuilt neighbouring portion of the old sparse floor at its geographic
    # face, carrying the offset on a smooth band into the new alluvial floor.
    # The old north edge is fully interior. Ties at the new perimeter are
    # fitted from a low-frequency floor field, and only hydrologic ports retain
    # literal synthetic elevations. Border cells are ordinary dry land here.
    edge=inherited&(boundary<=50.)
    differences=np.where(edge,base[0]-surface,0.)
    extrap=nd.gaussian_filter(nearest_field(differences,edge),6.)
    edge_distance=50.*nd.distance_transform_edt(~edge)
    surface+=extrap*(1.-smoothstep(boundary/875.))*np.exp(-.5*(edge_distance/265.)**2)
    # Literal source elevations return at the actual downstream exits.
    native_diagnostic(a.out/'raw-geology.png',natural[g]);native_diagnostic(a.out/'graded-valleys.png',z[g]);native_diagnostic(a.out/'existing-edge-fit.png',surface)
    surface=np.maximum(.1,surface).astype('float32')
    surface,guide,guide_levels,ACTIVE_PORTS,port_fit=bent_connection(surface,base,inherited,floor,flanks,rc)
    margin=50.*nd.distance_transform_edt(~inherited)
    external=np.zeros(surface.shape,bool);outside_rc=[];outz=[]
    for y,x in np.argwhere((boundary==0)&~inherited&(margin>700.)):
        destinations=[]
        for dy,dx in [(-1,0),(1,0),(0,-1),(0,1)]:
            ny,nx=y+dy,x+dx
            if 0<=ny<NSHAPE[0] and 0<=nx<NSHAPE[1]:continue
            zz=float(z[HALO-NORTH+ny,HALO+nx])
            if zz<surface[y,x]-.001:destinations.append((zz,ny,nx))
        if destinations:
            zz,ny,nx=min(destinations);external[y,x]=True;outside_rc.append([ny,nx]);outz.append(zz)
    # Where a bedrock sill dams a new tributary, cut a graded outlet through
    # the sill before raising the bed. Filling every depression to its spill level
    # produces flat terraces at the margins of otherwise steep cirques.
    initial=surface.copy();eligible=np.ones(surface.shape,bool);passes=[];openings=0
    for cycle in range(3):
        filled,seeds,parent=drain_core(surface,floor,flanks,rc,eligible,external)
        storage=filled-surface
        pockets,n=nd.label(storage>.7);cuts=np.zeros_like(surface)
        for j,rect in enumerate(nd.find_objects(pockets),1):
            member=pockets[rect]==j
            if member.sum()<5 or np.max(storage[rect][member])<2.:continue
            candidates=np.where(member,surface[rect],np.inf)
            a0,b0=np.unravel_index(np.argmin(candidates),candidates.shape)
            current=(rect[0].start+a0)*SIZE+rect[1].start+b0;path=[current]
            initial_level=float(surface.flat[current]);low=initial_level;distance=0.
            while parent.flat[current]>=0:
                next_id=int(parent.flat[current])
                distance+=50.*np.hypot(next_id//SIZE-current//SIZE,next_id%SIZE-current%SIZE)
                path.append(next_id);current=next_id
                if surface.flat[current]<initial_level-distance*.0007 or guide.flat[current]:break
            terminal=float(surface.flat[current]);up=max(initial_level,terminal+distance*.0007)
            if len(path)<3 or up>=np.max(filled[rect][member])-.2:continue
            points=np.array(path)
            fall=np.cumsum(np.r_[0.,50.*np.hypot(np.diff(points//SIZE),np.diff(points%SIZE))])
            profile=up+(terminal-up)*fall/max(fall[-1],1.)
            delta=surface.flat[points]-profile
            cuts.flat[points]=np.maximum(cuts.flat[points],delta.astype('float32'))
            openings+=1
        cuts[guide|seeds|external]=0.;line=cuts>.08
        if not line.any():break
        dd,near=nd.distance_transform_edt(~line,return_indices=True)
        amount=cuts[tuple(near)];width=np.clip(2.+amount/17.,2.,18.)
        relief=amount*np.exp(-.5*(dd/width)**2)
        smooth=nd.gaussian_filter(relief,2.)
        affected=~guide&~seeds&~external
        surface[affected]=np.maximum(.05,surface-np.maximum(cuts,smooth))[affected]
        passes.append(float(storage.max()))
    # Preserve the sub-kilometre bedrock structure in residual perched basins.
    # Spread the uplift into the adjacent slope and keep the low channel outlets
    # cut. A single horizontal fill would create conspicuous level shelves.
    for radius in (12.,8.,5.):
        level,seeds,parent=drain_core(surface,floor,flanks,rc,eligible,external)
        perched=level-surface
        high=nd.maximum_filter(perched,size=int(2*radius)+1)
        uplift=nd.gaussian_filter(high,radius*.68)
        factor=smoothstep(nd.distance_transform_edt(~(guide|seeds|external))/5.)
        surface+=.82*uplift*factor
    prefill=surface.copy()
    native_slope=np.hypot(*np.gradient(nd.gaussian_filter(natural[g],4.),50.))
    foothill=smoothstep((surface-lo[g]-3.)/85.)
    adjacent_scale=smoothstep(nd.distance_transform_edt(~(guide|seeds|external))/5.)
    fall=(.012+(1.1+4.9*native_slope/(.42+native_slope))*foothill*adjacent_scale).astype('float32')
    # Keep the outlet and its channel thalwegs explicit. In a perched bedrock
    # hollow the shortest connection now retains a locally measured hillslope
    # gradient instead of placing successive rows on the same horizontal plane.
    surface,seeds,parent=drain_core(surface,floor,flanks,rc,eligible,external,fall)
    corr=surface-prefill;blend=nd.gaussian_filter(corr,3.)-corr
    adjusted=surface+blend*.45*adjacent_scale
    surface,seeds,parent=drain_core(adjusted.astype('float32'),floor,flanks,rc,eligible,external,fall)
    # The surveyed exterior donor and the graded thalweg remain a continuous
    # declining chain after watershed conditioning; their exact new stage is dry.
    surface[guide]=guide_levels[guide]
    native_diagnostic(a.out/'lowered-outlets.png',prefill)
    native_diagnostic(a.out/'pre-drainage.png',initial);native_diagnostic(a.out/'conditioned-drainage.png',surface)
    out=np.stack([surface,np.full_like(surface,NO)])
    np.testing.assert_array_equal(out[:,protected],d[:,protected])
    with tempfile.TemporaryDirectory(dir=a.work) as tmp:
        work=Path(tmp);p=work/'terrain.tif';write(p,out,crs,aff);ident=file_identity(p)
        key='fjords/v6/dry-795-'+ident['sha256'][:14]+'-'+file_identity(HERE/'rebuild795.py')['sha256'][:8]
        raster='terrain/'+key+'/terrain.tif';restart='restart/'+key+'/source.json';mask='restart/'+key+'/source-mask.npz'
        contract=work/'r.json';ownership=work/'s.npz';np.savez_compressed(ownership,derivative=inherited,protected=protected,exit_seeds=seeds,retained_entry_channels=guide,upland_edge=external,outside_rc=np.asarray(outside_rc,int),outside_target_m=np.asarray(outz,float))
        origins={k:file_identity(EV/path) for k,path in [('present_day_graph','fd29/inlet.py'),('immediate_flank','fl29/banks.py')]}
        doc=dict(terrain=raster,ownership=mask,identity=ident,original_stage='exact dry',source_record=rec['candidate_restart'],tile=list(rc),shape=NSHAPE.tolist(),global_origin=(np.array(rc)*SIZE-[NORTH,0]).tolist(),
            registry=declared.record()['registry_sha256'],protected_cells=int(protected.sum()),superseded_dry_floor=int(fl.sum()),superseded_sidewall=int(inside.sum()),
            original_dry_samples=len(floor['dry_grid_rc']),source_water_samples=len(floor['inlet_grid_rc']),applied_axes=used,
            ordinary_frontier_connections=int(seeds.sum()),source_face_samples=int(edge.sum()),graded_port=port_fit,conditioned_cells=int((surface!=initial).sum()),
            fill_p50_p99_max=np.percentile(surface-prefill,[50,99,100]).tolist(),breached_outlets=openings,pre_breach_storage_max=passes,source_provenance=origins)
        save(contract,doc);files={name:(src,file_identity(src)) for name,src in [(raster,p),(mask,ownership),(restart,contract)]}
        release=publish(STORE,'candidate-795-dry-ground-'+ident['sha256'][:14]+'-'+file_identity(contract)['sha256'][:9],files,dict(registry=doc['registry'],scope='Versioned replacement for generated local dry 795 heights pending complete raw-drainage and relief review'),load_json(POLICY),work)
        doc.update(candidate_restart=restart,release=release['manifest'])
        save(a.out/'VALLEY.json',doc)
if __name__=='__main__':dispatch(main)
