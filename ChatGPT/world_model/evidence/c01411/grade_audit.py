"""All original crossings and a fresh candidate graph scan. No producer imports."""
import json
import numpy as np

TOL = 1.e-10


def jumps(z, triples):
    height = z.ravel()
    y,x = np.unravel_index(triples,z.shape)
    d = 50 * np.hypot(np.diff(y,axis=1),np.diff(x,axis=1))
    valid = np.all((d>0) & (d<=50*np.sqrt(2)+1.e-12),axis=1) & (triples[:,0] != triples[:,2])
    g = np.divide(-np.diff(height[triples],axis=1),d,out=np.full(d.shape,np.nan),where=d>0)
    return np.abs(g[:,1]-g[:,0]), valid


def scan(fields, path, wall, area, principal, verify):
    z, _, rec, stage, ports = fields
    trunk = np.zeros(rec.size,dtype=bool)
    for h in principal:
        trunk[verify.route(rec,h,ports)] = True
    out = rec.copy()
    out[trunk] = np.flatnonzero(trunk)
    for _ in range(int(np.ceil(np.log2(rec.size)))):
        out = out[out]
    with np.load(path, allow_pickle=False) as f:
        q = (f["bedrock_m"]-f["displacement_m"]-f["datum_m"]).ravel()
        contact = f["cap_contact_m"].ravel()
        meta = json.loads(str(f["metadata"]))
    valid = ~np.isfinite(stage.ravel()) & (q<=contact)
    sources = np.flatnonzero(valid & (area.ravel()>=24) & (area.ravel()<=2400))
    mid = rec[sources]
    end = rec[mid]
    keep = valid[mid] & valid[end] & wall.ravel()[mid] & trunk[out[mid]] & ~trunk[mid]
    triples = np.column_stack([sources[keep],mid[keep],end[keep]])
    strips = np.floor(q / meta["layer_spacing_m"])
    ceilings = np.floor((q-meta["cap_thickness_m"]) / meta["layer_spacing_m"])
    i,_,k = triples.T
    _,d8 = jumps(z, triples)
    return triples[d8 & ((strips[i]!=strips[k]) | (ceilings[i]!=ceilings[k]))]


def row_ids(triples, size):
    # Python tuples avoid arithmetic overflow when encoding native IDs.
    return {tuple(row) for row in triples.tolist()}


def max_increase(delta):
    return float(np.max(delta,initial=0.))


def audit(parent_fields, candidate_fields, parent_path, candidate_path, wall, parent_area, candidate_area,
          principal, verify, frozen, archived, out):
    zp = parent_fields[0]
    zc = candidate_fields[0]
    rc = candidate_fields[2]
    cstage = candidate_fields[3].ravel()
    all_old = scan(parent_fields,parent_path,wall,parent_area,principal,verify)
    all_new = scan(candidate_fields,candidate_path,wall,candidate_area,principal,verify)
    oldjump,_ = jumps(zp,all_old)
    sharp = oldjump>=.30
    fixedjump,_ = jumps(zc,all_old)
    donor = all_old[:,0]
    real = np.column_stack([donor, rc[donor], rc[rc[donor]]])
    routedjump, adjacent = jumps(zc,real)
    matched = np.all(real==all_old,axis=1)
    valid = adjacent & np.all(~np.isfinite(cstage[real]),axis=1)
    frozen_values = np.column_stack([frozen[k] for k in ("source","middle","downstream")])
    original_ids = all_old[sharp]
    with np.load(archived, allow_pickle=False) as history:
        same = len(original_ids)==752 and np.array_equal(original_ids,frozen_values)
        for axis,key in enumerate(("source","middle","downstream")):
            same = same and np.array_equal(original_ids[:,axis],history[key])
        same = same and np.array_equal(frozen["parent_jump"],history["parent_jump"]) and np.allclose(oldjump[sharp],history["parent_jump"],atol=1.e-14,rtol=0)
        prior_losses = history["candidate_jump"] > history["parent_jump"] + TOL
    baseline_geometry_jump,_ = jumps(zp,all_new)
    newjump,_ = jumps(zc,all_new)
    original_rows = row_ids(all_old,rc.size)
    fresh_geometry = np.array([tuple(row) not in original_rows for row in all_new.tolist()],dtype=bool)
    fresh_donor = ~np.isin(all_new[:,0],donor)
    fixed_delta = fixedjump-oldjump
    routed_delta = routedjump-oldjump
    new_delta = newjump-baseline_geometry_jump
    cases = {}
    for label,mask in (("registered",sharp),("subthreshold",~sharp),("all",np.ones(oldjump.shape,dtype=bool))):
        cases[label] = dict(count=int(mask.sum()),invalid_candidate_path=int((mask & ~valid).sum()),
                            rerouted=int((mask & ~matched).sum()),worsened_frozen=int((mask & (fixed_delta>TOL)).sum()),
                            worsened_routed=int((mask & (routed_delta>TOL)).sum()),
                            max_frozen_worsening=max_increase(fixed_delta[mask]),
                            max_routed_worsening=max_increase(routed_delta[mask & valid]),
                            frozen_violator_ids=donor[mask & (fixed_delta>TOL)].tolist(),
                            routed_violator_ids=donor[mask & ((routed_delta>TOL) | ~valid)].tolist())
    cases["candidate_scan"] = dict(all_eligible=int(len(all_new)), new_donor_count=int(fresh_donor.sum()),
                    new_donors_sharp=all_new[fresh_donor & (newjump>=.30),0].tolist(),
                    new_geometry_count=int(fresh_geometry.sum()),new_geometry_sharp=int(np.count_nonzero(fresh_geometry & (newjump>=.30))),
                    new_geometry_worsened=int(np.count_nonzero(fresh_geometry & (new_delta>TOL))),
                    new_geometry_violator_ids=all_new[fresh_geometry & (new_delta>TOL),0].tolist(),
                    max_increase_new_geometry=max_increase(new_delta[fresh_geometry]),
                    original_donors_no_longer_eligible=int(np.count_nonzero(~np.isin(donor,all_new[:,0]))))
    cases["prior_c013_losses"] = dict(count=int(prior_losses.sum()),
                    within_original_bound=int(np.count_nonzero(prior_losses & (fixed_delta[sharp]<=TOL))),
                    still_worsened=original_ids[prior_losses & (fixed_delta[sharp]>TOL),0].tolist())
    np.savez_compressed(out / "ALL-CROSSINGS.npz",original_triples=all_old,actual_triples=real,
            parent_jump=oldjump,fixed_candidate_jump=fixedjump,routed_candidate_jump=routedjump,
            candidate_scan_triples=all_new,candidate_scan_parent_geometry_jump=baseline_geometry_jump,
            candidate_scan_jump=newjump,candidate_only_geometry=fresh_geometry)
    checks = dict(original_c011_crossing_cohort_exact=bool(same),
            original_c011_crossing_profile_grades_nonincreasing=bool(np.all(fixed_delta[sharp]<=TOL)),
            original_c011_crossing_receivers_exact=bool(matched[sharp].all()),
            original_c011_routed_crossing_grades_nonincreasing=bool(np.all(valid[sharp] & (routed_delta[sharp]<=TOL))),
            original_c011_all_crossing_grades_nonincreasing=bool(np.all(valid & (fixed_delta<=TOL) & (routed_delta<=TOL))),
            all_original_crossing_receivers_exact=bool(matched.all()),
            candidate_only_crossing_geometry_nonincreasing=bool(np.all(new_delta[fresh_geometry]<=TOL)),
            no_new_sharp_crossing_donors=not bool(np.any(fresh_donor & (newjump>=.30))))
    numbers = {"parent":{"max_frozen_crossing_worsening":0., "routed_crossing_grade_jump_mean":float(oldjump[sharp].mean())},
               "candidate":{"max_frozen_crossing_worsening":max_increase(fixed_delta[sharp]),
                          "routed_crossing_grade_jump_mean":float(routedjump[sharp].mean()) if valid[sharp].all() else None}}
    return checks, dict(absolute_tolerance_m_per_m=TOL,cohorts=cases), numbers

