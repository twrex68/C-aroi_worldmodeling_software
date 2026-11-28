"""Scoped copy of fa33/build.py tile construction with the added o893 marine face.

The production worker keeps its pinned source. The only model change here is
which part of the already solved marine component is retained in the output.
"""
import sys
from pathlib import Path

import numpy as np
from rasterio.transform import from_origin
from scipy import ndimage as nd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'fa33'))
from build import (HALO, NO, PITCH, SIZE, STORE, classified_bed, coastal_strip, carve,
    drain_new_depressions, fabric, fit as fit_bed, fit_local_bay, fixed_section,
    network_surface, pins, previous, recut, shelf)

def fit(geo, ds, approved, tile_rc, width, output_width):
    by,bx=tile_rc
    shape=(width+2*HALO,width+2*HALO)
    r,c=np.indices(shape)
    gy=by*SIZE-HALO;gx=bx*SIZE-HALO
    x=(gx+c+.5)*PITCH;y=-(gy+r+.5)*PITCH
    aff=from_origin(gx*PITCH,-gy*PITCH,PITCH,PITCH)
    sea,upland,reserved,fjord,native_sea=geo.surface(x,y)
    paths,features,excluded=geo.controls(x,y)
    if not paths:return None,'No submerged ordinary guides'
    if excluded:return None,'Shared halo with controlled inland, canonical overlap or revised-valley profiles'
    if np.any(reserved):return None,'Shared halo with fixed freshwater, cargo or revised-mouth footprint'
    old=previous(ds,aff,shape)
    shelf_input=shelf(STORE,aff,shape,ds.crs)
    shelf_cells=shelf_input[0]!=NO
    old[:,shelf_cells]=shelf_input[:,shelf_cells]
    oldwet=old[1]!=NO;fixed=old[0]!=NO
    if np.any(oldwet&(old[1]!=0)):return None,'Independent fixed inland stage'
    if np.any(fixed & ~oldwet):return None,'Verified upper dry valley or revised banks in halo'
    # Read the previous approved fork in the same physical grid. Its numerical
    # terrain and stages own their entire footprint.
    accepted=previous(approved,aff,shape)
    immutable=accepted[0]!=NO
    bank,target,weight,axis,spine=network_surface(x,y,paths,features)
    ordinary=classified_bed(STORE,aff,old,[f['i'] for f in features])
    ordinary &= ~shelf_cells
    anchor=pins(aff,shape,paths,features,geo.p,oldwet)
    protected=fixed & (~ordinary | anchor)
    required=protected | (native_sea & oldwet)
    bank=fixed_section(bank,old[0],protected)
    if required.any():
        margin=180.-nd.distance_transform_edt(~required)*PITCH
        bank=np.logaddexp(bank/145.,margin/145.)*145.
    wet,z,area,plane=carve(x,y,bank,sea,target,weight,axis,spine,upland,required)
    if required.any() and not np.all(wet[required]):raise ValueError('A signed or pre-existing marine water control is dry')
    z,bay,bay_distance,bay_datum=fit_local_bay(x,y,wet,z,paths,features,axis,oldwet)
    z=fit_bed(z,wet,protected,old[0])
    if not wet.any() or wet.all():return None,'No exposed rock/water contact on the expanded chart'
    change,flux,_=recut(z,wet,plane,area,upland,fabric(x,y))
    edge=np.zeros(shape,bool);edge[[0,-1]]=True;edge[:,[0,-1]]=True
    refined=np.where(wet,z,np.maximum(.001,z+change)).astype('float32')
    refined=drain_new_depressions(refined,z.astype('float32'),wet,edge)
    use=(fjord | (axis<2500.)) & ~reserved
    # The separate shelf constructor owns the offshore chart. Supply only the
    # marine approach beside a published fjord and dry relief in its district.
    if oldwet.any():
        near=nd.distance_transform_edt(~oldwet)*PITCH<1800.
        use &= (~native_sea | near)
        use |= wet & native_sea & near & ~reserved
    else:
        use &= ~native_sea
    use |= bay & ~reserved
    use |= (~wet) & ~reserved & (bay_distance<6000.) & (sea>-2000.)
    strip=coastal_strip(wet,bay,bay_distance,reserved) & ~use
    use |= strip
    native_ground,detailed=geo.d110.flags(x,y)
    use=np.where(native_ground,detailed & ~reserved,use)
    # The regional support mask can separate a naturally connected marine
    # component from the piece of coast that the tile is exporting. Carry the
    # modeled offshore face on the same physical grid and at the same stage.
    full_labels, _ = nd.label(wet & ~reserved)
    seaward = wet & native_sea & (sea > 0.)
    roots = np.unique(full_labels[seaward])
    marine_face = np.isin(full_labels, roots[roots > 0])
    owned = np.s_[HALO:HALO+output_width, HALO:HALO+output_width]
    prior_use = use.copy()
    use[owned] |= marine_face[owned]
    wet_stage=np.where(wet,0.,NO).astype('float32')
    # Keep assigned depths and stations exact. Ordinary atlas ownership was
    # established separately before replacing a prototype bed or bank.
    zfinal=np.where(use,refined,NO);stage=np.where(use,wet_stage,NO)
    protected|=(fixed & ~use)
    zfinal[protected]=old[0,protected];stage[protected]=old[1,protected]
    zfinal[immutable]=accepted[0,immutable];stage[immutable]=accepted[1,immutable]
    center=owned
    data=np.stack([zfinal[center],stage[center]]).astype('float32')
    chartwet=data[1]!=NO
    groups,_=nd.label(chartwet)
    exits=np.unique(np.r_[groups[0],groups[-1],groups[:,0],groups[:,-1],groups[oldwet[center]|immutable[center]]])
    unsupported=chartwet & ~np.isin(groups,exits[exits>0])
    assert not np.any(unsupported & (fixed[center]|immutable[center]))
    # Native shelf openings may terminate at the edge of available bed coverage.
    # Leave unconnected, unsounded water masked for the shelf join.
    data[:,unsupported]=NO
    added_face = ~prior_use[center] & marine_face[center] & (data[1] == 0.)
    face_seed = seaward[center] & (data[1] == 0.)
    fresh_land=(data[0]!=NO)&(data[1]==NO)&~fixed[center]&~immutable[center]
    new_wet=(data[1]!=NO)&~fixed[center]&~immutable[center]
    if fresh_land.sum()<200:return None,'No substantive new dry fjord wall in this tile'
    signed=~immutable[center]&protected[center]
    np.testing.assert_array_equal(data[:,signed],old[:,center[0],center[1]][:,signed])
    metrics=dict(dry_added=int(fresh_land.sum()),wet_added=int(new_wet.sum()),fixed_previous=int(signed.sum()),
        exact_approved=int(immutable[center].sum()),features=len(features),signed_traces=sum(f['role']<5 for f in features),
        max_height_m=float(data[0,fresh_land].max()),dry_change_p50_p95_m=np.percentile(abs(change[center][fresh_land]),[50,95]).tolist(),
        change50_cells=int(np.sum(abs(change[center][fresh_land])>.05)),active_cells=int((data[0]!=NO).sum()))
    released=(ordinary & ~protected & ~immutable)[center]
    metrics.update(regraded_bed=int(np.sum(released & (data[1]!=NO) & (data[0]!=old[0][center]))),
        former_wet_now_dry=int(np.sum(released & (data[1]==NO))),
        fixed_drawn_stations=int(np.sum(anchor[center])),geometry_refined=True,version=3,local_bay_water=int((bay[center] & (data[1]!=NO)).sum()),
        remaining_unbuilt=int((data[0]==NO).sum()),
        new_water_deferred_for_shelf_join=int(unsupported.sum()))
    masks=dict(ordinary_released=released,drawn_pins=anchor[center],fixed=signed)
    coast=strip[center] & fresh_land
    masks.update(shelf=shelf_cells[center],new_coastal_face=coast)
    metrics.update(retained_shelf_halo_cells=int(shelf_cells.sum()))
    masks.update(new_coastal_water=added_face, native_marine_seed=face_seed)
    return (data,from_origin(bx*SIZE*PITCH,-by*SIZE*PITCH,PITCH,PITCH),metrics,masks),'ok'


