"""Constrain a local grade taper against every parent and candidate crossing."""
import numpy as np
from scipy.ndimage import binary_dilation
from world_model.canyon_crossings import grade_jump
from world_model.canyon_geologic_shelves import project_adjustment
from world_model.canyon_gullies import contributing_cells
from world_model.canyon_wall_rounding import first_trunk_labels


def eligible(z, receiver, area, wall, wet, q, contact, spacing, thickness, labels, trunk):
    i = np.flatnonzero((area >= 24) & (area <= 2400))
    j = receiver[i]
    k = receiver[j]
    xy = np.indices(z.shape).reshape(2,-1)
    d1 = 50*np.hypot(*(xy[:,j]-xy[:,i]))
    d2 = 50*np.hypot(*(xy[:,k]-xy[:,j]))
    dry = (~wet) & (q <= contact)
    valid = ((d1>0) & (d1<71) & (d2>0) & (d2<71) & (i!=k) &
             dry.flat[i] & dry.flat[j] & dry.flat[k] & wall.flat[j] &
             (labels[j]!=0) & (trunk[j]==0))
    spans = np.floor(q.flat[i]/spacing) != np.floor(q.flat[k]/spacing)
    spans |= np.floor((q.flat[i]-thickness)/spacing) != np.floor((q.flat[k]-thickness)/spacing)
    return tuple(a[valid & spans] for a in (i,j,k,d1,d2))


def upstream_of(receiver, order, nodes):
    upstream = np.zeros(receiver.size, bool)
    upstream[nodes] = True
    for donor in order:
        upstream[donor] |= upstream[receiver[donor]]
    return upstream


def constrained_taper(model, z, wall, editable_region, guard, rec, order, special,
                      trunk, samples, adjustment, frozen, raw_basins, downstream_order):
    labels = first_trunk_labels(rec, order, trunk)
    area = contributing_cells(rec, order)
    q = model.material_coordinate_m
    wet = np.isfinite(model.water_stage_m)
    args = (model.cap_contact_m, model.layer_spacing_m, model.cap_thickness_m)
    original = eligible(z, rec, area, wall, wet, q, *args, labels, trunk)
    jumps = abs(grade_jump(z, original))
    sharp = original[0][jumps >= .30]
    np.testing.assert_array_equal(sharp, frozen[0])
    tails = np.zeros(rec.size, bool)
    tails[original[0]] = True
    for donor in order[::-1]:
        if tails[donor]:
            tails[rec[donor]] = True
    log = []
    for iteration in range(24):
        shift, guard, membership_iterations, labels = project_adjustment(
            z, adjustment, editable_region, guard, rec, order, special, trunk,
            samples, model.outlets, raw_basins, downstream_order)
        # Reproduce the actual checkpoint bedrock-plus-cover arithmetic here.
        new = (model.bedrock_m + shift) + model.cover_m
        raw = raw_basins(new, model.outlets)[0]
        raw[special] = rec[special]
        new_order = downstream_order(raw)
        new_labels = first_trunk_labels(raw,new_order,trunk)
        current = eligible(new,raw,contributing_cells(raw,new_order),wall,wet,q+shift,
                           *args,new_labels,trunk)
        excess = abs(grade_jump(new,original))-jumps > 1.e-10
        changed_tail = tails & (rec != raw)
        current_jump = abs(grade_jump(new,current))
        new_id = ~np.isin(current[0],original[0])
        bad_new = (new_id & (current_jump > abs(grade_jump(z,current))+1.e-10))
        bad_new |= (current_jump >= .30) & ~np.isin(current[0],sharp)
        log.append(dict(failed_original=int(excess.sum()), altered_tail_edges=int(changed_tail.sum()),
                        failed_new=int(bad_new.sum()),catchment_iterations=membership_iterations))
        if not (excess.any() or changed_tail.any() or bad_new.any()):
            return shift,guard,log,labels,dict(all_parent_triples=len(jumps),
                full_route_cells=int(tails.sum()),all_candidate_triples=len(current_jump),
                new_eligible_donors=int(new_id.sum()),newly_sharp_donors=0,
                max_all_parent_worsening=float(np.max(abs(grade_jump(new,original))-jumps,initial=0)))
        lock = changed_tail.copy()
        for column in original[:3]:
            lock[column[excess]] = True
        if bad_new.any():
            for column in current[:3]:
                lock[column[bad_new]] = True
            # A newly eligible donor can come from contributing-area transfer
            # remotely. Restore every shifted edge feeding such a donor.
            selected = current[0][bad_new]
            upstream = upstream_of(rec,order,selected) | upstream_of(raw,new_order,selected)
            lock |= upstream & (rec!=raw)
        guard = guard | binary_dilation(lock.reshape(z.shape),structure=np.ones((3,3),bool))
    raise RuntimeError("No feasible crossing taper within the projection limit")
