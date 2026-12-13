"""Independent receiver, elevation control and shape readback for continuous r3."""
import itertools
import json
import os
from pathlib import Path

import numpy as np
from scipy.ndimage import label
from scipy.spatial import cKDTree
from world_model.evidence.va112.audit import drainage
from world_model.evidence.va112.growth_audit import identity
from world_model.evidence.wa33.common import dispatch, write
from world_model.obligations import declared


MOVES = np.array([(dy,dx) for dy,dx in itertools.product((-1,0,1),repeat=2) if dy or dx])


def lattice_noise(xx,yy,seed):
    i,j=np.floor(xx).astype(int),np.floor(yy).astype(int)
    u,v=xx-i,yy-j
    u,v=u*u*(3.-2.*u),v*v*(3.-2.*v)
    def corner(x,y):
        h=np.sin(x*127.1+y*311.7+seed*53.13)*43758.5453123
        return 2.*(h-np.floor(h))-1.
    return (1.-v)*((1.-u)*corner(i,j)+u*corner(i+1,j))+v*((1.-u)*corner(i,j+1)+u*corner(i+1,j+1))


def path_for(record):
    key=record['i']; basin,which=divmod(key,19)
    a,b=np.array([record['start_xy'],record['end_xy']])
    length=np.linalg.norm(b-a)
    t=np.linspace(0.,1.,max(8,int(length/25.)+1))
    path=a+t[:,None]*(b-a)
    if which==0:
        phase, amplitude=basin+.3,.055
    else:
        branch, kind=divmod(which-1,3)
        phase, amplitude=(basin*10.+branch+.7,.19) if kind==0 else (basin*20.+branch*2.+kind-1+.2,.18)
    field=lattice_noise(2.4*t,np.full(t.shape,phase),53.)
    path[:,1]+=np.sin(np.pi*t)**2*length*amplitude*field
    return path


def d8(data,z,roots,axis):
    raw=data['raw_receiver'].ravel(); rec=data['receiver'].ravel()
    h=z.ravel(); ny,nx=z.shape
    ids=np.arange(z.size); active=raw>=0
    assert np.array_equal(rec,np.where(roots.ravel(),-1,raw))
    assert (active|roots.ravel()).all() and np.all(raw[~active]==-1)
    delta_x=raw[active]%nx-ids[active]%nx; delta_y=raw[active]//nx-ids[active]//nx
    assert np.all(np.maximum(abs(delta_x),abs(delta_y))==1)
    slopes=drainage(z).reshape(8,-1).max(axis=0)
    step=(h[active]-h[raw[active]])/np.hypot(delta_x,delta_y)
    assert np.all(step>0.) and np.all(slopes[~active]<=0.)
    np.testing.assert_array_equal(step,slopes[active])
    counts=np.ones(z.size,np.int64); sink=np.full(z.size,-1,np.int64)
    reverse=np.argsort(-h,kind='stable')
    for p in reverse:
        if rec[p]>=0:
            counts[rec[p]]+=counts[p]
    for p in reverse[::-1]:
        sink[p]=sink[rec[p]] if rec[p]>=0 else p
    assert np.array_equal(np.unique(sink),np.flatnonzero(roots))
    areas=counts*2500.
    receipt=np.where(roots.ravel(),areas,0.)
    np.testing.assert_array_equal(areas,data['area_m2'].ravel())
    np.testing.assert_array_equal(receipt,data['receiver_receipt_m2'].ravel())
    assert receipt.sum()==z.size*2500.
    groups=np.searchsorted([-3500.,3950.],axis[sink//nx])
    return dict(raw_terminal_count=int(np.count_nonzero(~active)),
                raw_links_along_boundary=int(np.count_nonzero(active&roots.ravel())),
                contact_count=int(np.count_nonzero(roots)),
                receiving_area_km2=float(receipt.sum()/1e6),
                outlet_count_receiving_land_runoff=int(np.count_nonzero(receipt>2500.)),
                outlets_gt_1km2=int(np.count_nonzero(receipt>1e6)),
                max_receipt_ym=float(axis[np.argmax(receipt)//nx]),
                max_receipt_km2=float(receipt.max()/1e6),
                outlet_strip_areas_km2=(np.bincount(groups,minlength=3)*.0025).tolist(),
                penultimate_row_contact_height_delta_m=np.percentile(z[:,-2]-z[:,-1],[0,50,100]).tolist()), sink.reshape(z.shape)


def mfd_process(initial,valley,saved):
    # This land-area proxy counts source cells and stops at every process floor
    # or dry local terminal. It is separate from the final m² runoff field.
    slopes=drainage(initial).reshape(8,-1)
    weights=np.maximum(slopes,0.)**1.1
    weights[:,valley.ravel()]=0.
    totals=weights.sum(axis=0)
    terminals=totals==0.
    counts=(~valley).ravel().astype(float)
    nx=valley.shape[1]
    for point in np.argsort(-initial.ravel(),kind='stable'):
        for direction in np.flatnonzero(weights[:,point]):
            dy,dx=MOVES[direction]
            counts[point+dy*nx+dx]+=counts[point]*weights[direction,point]/totals[point]
    np.testing.assert_allclose(counts,saved.ravel(),rtol=1e-10,atol=1e-9)
    assert np.isclose(counts[terminals].sum(),(~valley).sum())
    pool=terminals&~valley.ravel()
    return dict(supplied_native_cells=int((~valley).sum()),floor_receipt_cells=float(counts[valley.ravel()].sum()),
                dry_local_terminals=int(np.count_nonzero(pool)),dry_terminal_receipt_cells=float(counts[pool].sum()),
                field_units='native cell counts', stops='pre-F3 geometry process floors and local sinks')


def sections(paths,axis,z,datum,valley,fixed,sink):
    results=[]
    nx=len(axis)
    for basin,path in enumerate(paths):
        for target_x in (-6000.,-3000.,0.,3000.,6000.):
            col=int(np.argmin(abs(axis-target_x)))
            requested_y=np.interp(axis[col],path[::-1,0],path[::-1,1])
            row=int(np.argmin(abs(axis-requested_y)))
            start=row; end=row
            if valley[row,col]:
                while start>0 and valley[start-1,col]:start-=1
                while end<nx-1 and valley[end+1,col]:end+=1
            relief=z[:,col]-datum[:,col]
            sub50=relief<50.
            a=row; b=row
            if sub50[row]:
                while a>0 and sub50[a-1]:a-=1
                while b<nx-1 and sub50[b+1]:b+=1
            adj=relief[[row-1,row+1]]
            results.append(dict(trunk=basin,xy_m=[float(axis[col]),float(axis[row])],
                                center_stage_m=float(z[row,col]),cross_axis_50m_deviation_m=adj.tolist(),
                                center_is_fixed=bool(fixed[row,col]),
                                center_over_planned_floor_m=float(relief[row]),
                                actual_50m_flank_rise_above_center_m=(z[[row-1,row+1],col]-z[row,col]).tolist(),
                                floor_width_m=(end-start+1)*50 if valley[row,col] else 0,
                                width_below_stage_plus_50m=(b-a+1)*50 if sub50[row] else 0,
                                bank_heights_m=relief[[max(0,start-1),min(nx-1,end+1)]].tolist(),
                                reach_1km_off_center_stage_deviation_m=relief[[max(0,row-20),min(nx-1,row+20)]].tolist(),
                                receiving_contact_y_m=float(axis[sink[row,col]//nx])))
    return results


def fill_readback(z,formed,valley,fixed,datum,axis,core,ids,distance):
    delta=z-formed
    x,y=np.meshgrid(axis,axis)
    scopes={'physical':np.ones(z.shape,bool),'display_core':(abs(x)<=core)&(abs(y)<=core)}
    results={}
    for name,scope in scopes.items():
        splits={}
        for land,mask in [('all',scope),('valley',scope&valley)]:
            thresholds={str(bound):int(np.count_nonzero(mask&(delta>bound))) for bound in (1e-9,.1,1,10,50,100)}
            r,c=np.unravel_index(np.argmax(np.where(mask,delta,-1)),delta.shape)
            splits[land]=dict(counts=thresholds, worst=dict(xy_m=[float(axis[c]),float(axis[r])],
                    raise_m=float(delta[r,c]), formed_m=float(formed[r,c]), final_m=float(z[r,c]),
                    relative_to_intended_floor_m=float(z[r,c]-datum[r,c]), proximity_to_reach_m=float(distance[r,c]),
                    reach=int(ids[r,c]), fixed=bool(fixed[r,c]),valley=bool(valley[r,c])))
        results[name]=splits
    fringe=np.argwhere(valley&(delta!=0.))
    results['fringe_stage_raises']=[[float(axis[c]),float(axis[r]),float(delta[r,c]),int(ids[r,c])] for r,c in fringe]
    return results


def compare_sizes(saved):
    summary=[]
    for family,sizes in saved.items():
        if len(sizes)!=2:
            continue
        first,second=sorted(sizes)
        small=sizes[first]; big=sizes[second]
        axis=small['axis']; b=big['axis']; inds=np.searchsorted(b,axis)
        np.testing.assert_array_equal(b[inds],axis)
        scopes={'small_full':np.ones((len(axis),len(axis)),bool),'small_display_core':(abs(axis[:,None])<=first)&(abs(axis[None,:])<=first)}
        record={}
        for field in ('bank','valley','initial','floor','formed','height','change'):
            fine=small[field]; spread=big[field][np.ix_(inds,inds)]
            values=fine.astype(float)-spread
            record[field]={name:dict(same=int(np.count_nonzero(values[scope]==0.)),cells=int(scope.sum()),
                           max_absolute=float(np.max(abs(values[scope]))), p95_absolute=float(np.percentile(abs(values[scope]),95)),
                           materially_different_gt_1m=int(np.count_nonzero(abs(values[scope])>1))) for name,scope in scopes.items()}
        summary.append(dict(family=family,halves_m=[first,second],same_physical_domain=False,measurements=record))
    return summary


def main(args):
    assert declared.record()['declaration']['no_world_region']
    base=Path(os.environ.get('CEAROI_VA_INPUT','F:/LP-terrain/ChatGPT/world_model/evidence/tf111/continuous_r3/out'))
    manifest=base/'TERRAIN.json'
    meta=json.loads(manifest.read_bytes())
    for source in meta['sources']:
        path=Path(source['saved'])
        assert path.parent == base.resolve()/'producer' and identity(path)==source['sha256']
    audit=[]; shared_bank=None; chart={}; same_bank=True
    for sample in meta['records']:
        path=Path(sample['file']['path'])
        assert path.parent == base.resolve() and identity(path)==sample['file']['sha256']
        reaches=sample['network_records']; routes=[path_for(reach) for reach in reaches]
        assert len(routes)==sample['network_features']==57
        with np.load(path) as data:
            z,axis=data['height_m'],data['axis_m']; roots=data['roots']; valley=data['valley']
            x,y=np.meshgrid(axis,axis); formed=data['formed_m']; initial=data['initial_m']; bank=data['bank']
            assert z.shape==x.shape and np.isfinite(z).all() and np.all(np.diff(axis)==50.)
            assert valley.dtype==np.bool_ and np.array_equal(valley,bank>0.)
            if shared_bank is None:shared_bank=bank
            else:same_bank &= np.array_equal(shared_bank,bank)
            np.testing.assert_array_equal(roots,x==axis[-1])
            datum=350.-.009*x + .00035*y
            pts=np.column_stack((x.ravel(),y.ravel()))
            all_distance,nearest=cKDTree(np.concatenate(routes)).query(pts)
            ids=np.repeat(np.arange(len(routes)),[len(route) for route in routes])[nearest].reshape(z.shape)
            all_distance=all_distance.reshape(z.shape)
            dry='terrestrial_channel_width_share' in sample
            if dry:
                front=3200.+550.*lattice_noise(y/6200.,np.full(y.shape,.5),83.)
                taper=.5+.5*np.tanh((front-x)/1800.)
                bowl={'sharp_alpine':.00012,'canyon_mesa':.000085,'hill_plain':.000025}[sample['family']]
                datum=datum+bowl*np.minimum(all_distance,500.)**2*np.exp(-data['inland_m']/450.)*taper
            np.testing.assert_array_equal(datum,data['initial_floor_datum_m'])
            assert np.array_equal(formed[valley],datum[valley])
            approach=np.concatenate([route for route,reach in zip(routes,reaches) if reach['role']<=4])
            distance=cKDTree(approach).query(pts)[0].reshape(z.shape)
            all_reach=sample.get('all_reach_stage_controls',False)
            if all_reach:
                fixed=(all_distance<25.)|roots
                components,count=label(valley,np.ones((3,3),bool))
                attached=np.unique(components[(all_distance<25.)&valley])
                assert np.array_equal(attached,np.arange(1,count+1))
            else:
                fixed=(distance<(25. if dry else 70.))|roots
            np.testing.assert_array_equal(fixed,data['fixed'])
            expected=np.where(roots,formed,datum)
            np.testing.assert_array_equal(data['fixed_height_m'],np.where(fixed,expected,np.nan))
            np.testing.assert_array_equal(z[fixed],expected[fixed])
            np.testing.assert_array_equal(data['floor_stage_m'],np.where(valley,z,np.nan))
            delta=z-formed
            np.testing.assert_array_equal(data['valley_stage_adjustment_m'],np.where(valley,delta,0.))
            assert np.all(delta>=0.)
            grade=sample['final_grading']
            assert delta.max()==grade['max_raise_m'] and delta[valley].max()==grade['maximum_floor_change_m']
            assert np.count_nonzero(delta>1e-9)==grade['raised_cells']
            first_contact,sink=d8(data,z,roots,axis)
            process=mfd_process(initial,valley,data['mfd_process_area_cells' if dry else 'mfd_process_area_m2'])
            stations=sections([route for route,reach in zip(routes,reaches) if reach['role']==1],axis,z,datum,valley,fixed,sink)
            reach_fractions={}
            for role in (1,3,5):
                coverage=[]
                for reach,route in zip(reaches,routes):
                    if reach['role'] != role: continue
                    inside=route[np.all(abs(route)<=axis.max(),axis=1)]
                    if not len(inside): continue
                    coords=np.rint((inside-axis[0])/50.).astype(int)
                    yx=np.unique(coords[:,::-1],axis=0)
                    v=valley[yx[:,0],yx[:,1]]
                    stations_sink=sink[yx[:,0],yx[:,1]]//len(axis)
                    raises=delta[yx[:,0],yx[:,1]]
                    coverage.append(dict(id=reach['i'],inside_native_cells=len(yx),valley_cells=int(v.sum()),
                                         native_cells_raised=int(np.count_nonzero(raises)),max_raise_m=float(raises.max()),
                                         receiving_y_extent_m=[float(axis[stations_sink].min()),float(axis[stations_sink].max())]))
                reach_fractions[str(role)]=coverage
            gy,gx=np.gradient(z,50.); m=(x>=4000.)&(abs(y)<=6400.)
            final=formed-initial
            fill=fill_readback(z,formed,valley,fixed,datum,axis,sample['core_half_m'],ids,all_distance)
            chart.setdefault(sample['family'],{})[sample['core_half_m']]=dict(axis=axis, bank=bank, valley=valley, initial=initial,
                                                                              floor=datum, formed=formed,height=z,change=delta)
            audit.append(dict(family=sample['family'],core_half_m=sample['core_half_m'],total_native_cells=z.size,fixed_cell_count=int(fixed.sum()),
                              fixed_center_count=int(np.count_nonzero(fixed&~roots)),
                              valley_native_cells=int(valley.sum()),
                              valley_components_8neighbor=int(label(valley,np.ones((3,3),bool))[1]),
                              valley_raised_native_cells=int(np.count_nonzero(delta[valley])),
                              z_range_m=[float(z.min()),float(z.max())],
                              far_east_slope_p50_p90_deg=np.percentile(np.degrees(np.arctan(np.hypot(gy[m],gx[m]))),[50,90]).tolist(),
                              focus_and_rake_delta_m=[float(final.min()),float(final.max())],
                              first_contact=first_contact, process_mfd=process, grade=grade,
                              sections=stations,reach_floor_samples=reach_fractions,fill=fill))
            print(sample['family'],first_contact['outlet_count_receiving_land_runoff'],grade['raised_cells'],flush=True)
    write(args.out/'CONTINUOUS_AUDIT.json',dict(source=str(manifest),shared_bank_bit_exact=bool(same_bank),records=audit,
                                                different_domain_common_interiors=compare_sizes(chart)))


if __name__=='__main__':
    dispatch(main)
