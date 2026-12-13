"""Reopen both releases, check source heights, wet pathways, dry receivers and native relief independently."""
from fjord_site import *
from faces import towards_face
from world_model.evidence.fs34.view import render
from PIL import Image
from chart import inverse
from cearoi_metric_v1 import gc_km


def dry_receivers(z,prior,offset):
    """Recheck former dry sinks and original strongest downhill choices on the spherical chart metric."""
    size=prior.shape[1];y,x=np.mgrid[1:size-1,1:size-1]
    lat,lon=inverse(y+.5+offset[0]*size,x+.5+offset[1]*size)
    start=z[0,1:-1,1:-1];old_best=np.zeros(start.shape);new_best=np.zeros(start.shape)
    dry=(prior[0,1:-1,1:-1]!=NO)&(prior[1,1:-1,1:-1]==NO);touch=np.zeros_like(dry)
    preexisting_diagonal=np.zeros_like(start);new_ground=np.zeros_like(start)
    for dy,dx in [(i,j) for i in (-1,0,1) for j in (-1,0,1) if i or j]:
        dest=(slice(1+dy,size-1+dy),slice(1+dx,size-1+dx))
        lt,ln=inverse(y+.5+dy+offset[0]*size,x+.5+dx+offset[1]*size)
        length=1000.*gc_km(lat,lon,lt,ln);old=prior[0][dest]!=NO;new=z[0][dest]!=NO
        if dy and dx:
            old&=(prior[0,1+dy:size-1+dy,1:-1]!=NO)|(prior[0,1:-1,1+dx:size-1+dx]!=NO)
            new&=(z[0,1+dy:size-1+dy,1:-1]!=NO)|(z[0,1:-1,1+dx:size-1+dx]!=NO)
        # During overland drainage the terminal wet surface is the receiving level.
        bh=np.where(prior[1][dest]!=NO,prior[1][dest],prior[0][dest])
        zh=np.where(z[1][dest]!=NO,z[1][dest],z[0][dest])
        old_best=np.maximum(old_best,np.where(old,(start-bh)/length,0.))
        introduced=new&~old
        new_best=np.maximum(new_best,np.where(introduced,(start-zh)/length,0.));touch|=introduced
        preexisting_diagonal=np.maximum(preexisting_diagonal,np.where(introduced&(prior[0][dest]!=NO),(start-zh)/length,0.))
        new_ground=np.maximum(new_ground,np.where(introduced&(prior[0][dest]==NO),(start-zh)/length,0.))
    examine=touch&dry
    return dict(original_dry_donors=int(dry.sum()),new_adjacencies_tested=int(examine.sum()),
        lower_competing_receivers=int((examine&(new_best>old_best+1.e-7)).sum()),
        existing_signed_diagonal_exposed=int((examine&(preexisting_diagonal>old_best+1.e-7)).sum()),
        new_ground_competitors=int((examine&(new_ground>old_best+1.e-7)).sum()))


def saved_dry_graph(d,base,rc):
    heads=check.signed_valley('lp-fjord-exposed-thalwegs-v3','exposed-thalwegs-50m-v3.npz')
    coords=heads['grid_rc']-np.array(rc)*SIZE;targets=heads['terminal_water_grid_rc']-np.array(rc)*SIZE
    inside=((coords>=0)&(coords<SIZE)).all(1);nodes=np.flatnonzero(inside);y,x=coords[inside].T
    np.testing.assert_array_equal(d[0,y,x],heads['height_m'][inside].astype('float32'))
    assert np.all(d[1,y,x]==NO)
    ends=heads['dry_receiver_index'];sinks=heads['terminal_index']
    assert np.all(ends[nodes]>=-1)
    seen={};miss=[];limit=0
    for node in nodes:
        path=[];q=node
        while q not in seen and ends[q]>=0:
            path.append(q);q2=ends[q];assert heads['height_m'][q2]<heads['height_m'][q]
            assert np.max(abs(coords[q]-coords[q2]))==1 and sinks[q2]==sinks[q];q=q2
        terminal=sinks[q]
        if q in seen:assert terminal==seen[q]
        else:
            assert np.max(abs(coords[q]-targets[terminal]))==1
            seen[q]=terminal
        limit=max(limit,len(path))
        for j in path:seen[j]=terminal
    reached=np.unique(sinks[nodes]);local=reached[((targets[reached]>=0)&(targets[reached]<SIZE)).all(1)]
    yy,xx=targets[local].T
    for j,ry,cx in zip(local,yy,xx):
        if d[1,ry,cx]!=heads['terminal_water_stage_m'][j]:miss.append(int(j))
    return dict(signed_route_starts=int(len(nodes)),distinct_original_water_terminals=int(len(reached)),native_water_terminals_in_chart=int(len(local)),
        changed_terminal_stage=miss,examined_global_route_nodes=len(seen),replayed_longest_unmemoized_route=limit)


def roughness(d,previous,frozen):
    result={};rock=d[0]
    for label,mask in [('signed',frozen),('apron',((d[0]!=NO)&(d[1]==NO)&~frozen&(nd.distance_transform_edt(~frozen)<=30)))]:
        samples=[];priors=[];coords=[];peak=-1.
        for dy,dx in [(0,1),(1,0)]:
            left=np.s_[:SIZE-dy,:SIZE-dx];right=np.s_[dy:,dx:]
            good=mask[left]&mask[right];edges=np.abs(rock[left]-rock[right])
            if good.any():
                samples.extend(edges[good]);priors.extend(abs(previous[0][left][good]-previous[0][right][good]))
                pos=np.unravel_index(np.argmax(np.where(good,edges,-1)),edges.shape)
                if float(edges[pos])>peak:peak=float(edges[pos]);coords=[list(map(int,pos)),[int(pos[0]+dy),int(pos[1]+dx)]]
        if samples:result[label]=dict(native_edges=len(samples),step_p50_p95_p99_max_m=np.percentile(samples,[50,95,99,100]).tolist(),
                previous_native_steps_m=np.percentile(priors,[50,95,99,100]).tolist(),steepest_pair=coords)
    return result


def run(a):
    recs,raw,canon,cid,tf,region,curr=sources();rows=[]
    doc=max(HERE.glob('carve_r*/out/BUILT.json'),key=lambda p:int(p.parents[1].name[7:]))
    floors=check.signed_valley('lp-fjord-revised-795-dry-valley-v1','revised-795-dry-valley-50m.npz')
    banks=check.signed_valley('lp-fjord-revised-795-dry-flanks-v1','revised-795-dry-flanks-50m.npz')
    for rec in load_json(doc)['products']:
        tag=str(rec['parent'].split('_')[-1]);rc=tuple(rec['tile'])
        priorrec=recs[tag];prev=slice_chart(priorrec,region)[0]
        d,aff,crs,base,ref,land,detail,m=slice_chart(rec,region)
        manifest=load_json(STORE/rec['staged_release'])
        for k in ('terrain','ownership','candidate_restart'):
            assert manifest['files'][rec[k]]==file_identity(STORE/rec[k])
        wet=d[1]!=NO;dry=(d[0]!=NO)&~wet;known=base[0]!=NO
        outside=land&~detail&(ref[0]==NO);fixed=(known&~m['ordinary_released'])&(ref[0]==NO)
        np.testing.assert_array_equal(fixed,m['fixed']);np.testing.assert_array_equal(d[:,outside],base[:,outside])
        np.testing.assert_array_equal(d[:,ref[0]!=NO],ref[:,ref[0]!=NO])
        for mask in (m['fixed'],m['drawn_pins']&(ref[0]==NO),known&(base[1]==NO),m['shelf']&(ref[0]==NO)):
            np.testing.assert_array_equal(d[:,mask],base[:,mask])
        assert d.shape==(2,320,320) and aff.a==50 and aff.e==-50
        assert not np.any(land&detail&(d[0]==NO)) and not np.any(wet&(d[1]!=0.))
        assert not np.any(wet&~known&(d[0]>=0.)) and not np.any(dry&~known&(d[0]<=0.))
        labels,_=nd.label(wet);exits=np.unique(np.r_[labels[0],labels[-1],labels[:,0],labels[:,-1],labels[(base[1]!=NO)|(ref[0]!=NO)]])
        orphan=int((wet&~known&~np.isin(labels,exits[exits!=0])).sum())
        signed_hits={}
        for label,coords,height,stage in [('floor',floors['dry_grid_rc'],floors['dry_height_m'],NO),('flank',banks['grid_rc'],banks['height_m'],NO),('inlet',floors['inlet_grid_rc'],floors['inlet_bed_m'],0.)]:
            yy,xx=(coords-np.array(rc)*SIZE).T;inside=(yy>=0)&(yy<SIZE)&(xx>=0)&(xx<SIZE)
            np.testing.assert_array_equal(d[0,yy[inside],xx[inside]],height[inside].astype('float32'));assert np.all(d[1,yy[inside],xx[inside]]==stage)
            signed_hits[label]=int(inside.sum())
        with rasterio.open(STORE/rec['terrain']) as ds:
            previous_profiles=check.routes(rec,ds,d,base,raw,tf)
            revised_profiles=check.routes(rec,ds,d,base,canon,tf)
        hydro={}
        if tag=='763':
            r,c,z,s=station_cells(rec['parent'],raw,tf,aff,maximum_level=0.)
            inspected=(s>=284225.)&(base[1,r,c]==0.)
            assert inspected.any()
            inside=labels[r[inspected],c[inspected]]
            hydro=dict(previously_wet_subtidal_stations=int(inspected.sum()),wet_at_exact_native_cell=int(wet[r[inspected],c[inspected]].sum()),
                distinct_four_connected_water_lobes=np.unique(inside).tolist(),signed_chainage_m=[float(s[inspected].min()),float(s[inspected].max())],
                deepest_and_shallowest_tested_bed_m=[float(d[0,r[inspected],c[inspected]].min()),float(d[0,r[inspected],c[inspected]].max())])
        downstream=dry_receivers(d,base,rc)
        downstream['actual_signed_routes']=saved_dry_graph(d,base,rc) if tag=='763' else {}
        checked,shifted=routing_limit(d,base,(base[0]!=NO)&(base[1]==NO))
        downstream['historical_d8_full_neighbours']=dict(checked=checked,changed=shifted)
        adjacent={}
        for side,dy,dx in DIRECTIONS:
            other=curr.get((rc[0]+dy,rc[1]+dx))
            if other:
                assert side in rec.get('seam_controls',{}),('unsigned surrounding join',side)
                with rasterio.open(STORE/other['terrain']) as src:
                    np.testing.assert_array_equal(towards_face(src.read(),side)[:,:,-1],m['neighbour_'+side])
                allowed=~m['face_fixed_'+side]
                np.testing.assert_array_equal(towards_face(d,side)[:,:,:8][:,allowed],m['face_'+side][:,allowed])
                adjacent[side]=other['terrain']
        view=render(a.out,dict(terrain=rec['terrain'],release=rec['staged_release']),tag+'-relief.png')
        if tag=='763':
            with Image.open(a.out/(tag+'-relief.png')) as im:im.crop((142,271,227,320)).resize((340,196),Image.Resampling.NEAREST).save(a.out/'763-inlet-head.png')
        audit=roughness(d,prev,known&(base[1]==NO))
        colours=np.full((SIZE,SIZE,3),[160,173,151],dtype=np.uint8);colours[wet]=[113,193,203];colours[fixed&wet]=[45,65,105];colours[(known&(base[1]==NO))]=[158,97,137]
        Image.fromarray(colours).save(a.out/(tag+'-ownership.png'))
        failures=[]
        if orphan:failures.append('Disconnected new water')
        if tag=='795' and downstream['lower_competing_receivers']:failures.append('Original dry routes divert')
        # The exposed-thalweg contract samples direct diagonals. They are genuine
        # signed neighbours even if the old partial DEM omitted both orthogonals.
        # Completing the DEM exposes those same pre-existing cells. New competing
        # terrain must pass both direct D8 and the more restrictive corner sensitivity.
        if tag=='763' and downstream['new_ground_competitors']:failures.append('New terrain takes an older raw drainage path')
        if shifted or downstream['actual_signed_routes'].get('changed_terminal_stage'):failures.append('Historical route failed')
        if hydro and (hydro['wet_at_exact_native_cell']!=hydro['previously_wet_subtidal_stations'] or len(hydro['distinct_four_connected_water_lobes'])!=1 or min(hydro['distinct_four_connected_water_lobes'])<=0):
            failures.append('Shallow head route not exactly wet and four-connected')
        rows.append(dict(tag=tag,identity=rec['identity'],source=rec['terrain'],numerical_pass=not failures,failures=failures,
            adjacent=adjacent,fixed=int(fixed.sum()),signed_dry=int((known&(base[1]==NO)).sum()),new_dry=int((dry&~known).sum()),new_wet=int((wet&~known).sum()),
            unsupported_cells=int((d[0]==NO).sum()),signed_hits=signed_hits,original_profiles=previous_profiles,canonical_profiles=revised_profiles,
            restored_head=hydro,original_dry_native_drainage=downstream,isolated_new_wet_cells=orphan,edge_roughness=audit,view=view))
    save(a.out/'READBACK.json',dict(constructed=str(doc.relative_to(HERE)),registry=declared.record()['registry_sha256'],results=rows))
if __name__=='__main__':dispatch(run)
