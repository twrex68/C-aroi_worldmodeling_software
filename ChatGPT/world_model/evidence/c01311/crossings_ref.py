"""Independent sampling on incoming and outgoing C-011 receiver edges."""
import numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter


def crossing_measurements(parent_archive, parent, candidate, original_wall, area, verify, principals):
    z, _, rec, stage, ports = parent
    cz = candidate[0]
    with np.load(parent_archive, allow_pickle=False) as f:
        import json
        q = (f["bedrock_m"] - f["displacement_m"] - f["datum_m"]).ravel()
        contact = f["cap_contact_m"].ravel()
        meta = json.loads(str(f["metadata"]))
    valid = ~np.isfinite(stage.ravel()) & (q <= contact)
    ridge = original_wall.ravel()
    trunks = np.zeros(rec.size, dtype=bool)
    for start in principals:
        trunks[verify.route(rec,start,ports)] = True
    walk = rec.copy()
    walk[trunks] = np.flatnonzero(trunks)
    for unused in range(int(np.ceil(np.log2(rec.size)))):
        walk = walk[walk]
    ids = np.arange(rec.size)
    inc, middle, end = ids, rec, rec[rec]
    y, x = np.unravel_index(ids, z.shape)
    dy, dx = y - y[rec], x - x[rec]
    adjacent = (np.maximum(np.abs(dy), np.abs(dx)) == 1)
    spans = np.hypot(dy, dx) * 50.
    keep = (valid & valid[middle] & valid[end] & ridge[middle] & (area.ravel() >= 24) & (area.ravel() <= 2400)
            & trunks[walk[middle]] & ~trunks[middle] & adjacent & adjacent[middle] & (inc != end))
    strata = meta["layer_spacing_m"]
    across = np.zeros(rec.size, dtype=bool)
    for shift in (0., meta["cap_thickness_m"]):
        level = np.floor((q - shift) / strata)
        across |= level != level[end]
    initial = np.flatnonzero(keep & across)
    def grade_jump(surface, starts):
        height = surface.ravel()
        mid = middle[starts]
        return np.abs((height[starts]-height[mid])/spans[starts] - (height[mid]-height[end[starts]])/spans[mid])
    selected = initial[grade_jump(z,initial) >= .30]
    if not selected.size:
        raise ValueError("No C-011 crossing met the registered thresholds")
    mid, last = middle[selected], end[selected]
    a, b = grade_jump(z, selected), grade_jump(cz, selected)
    crossing_mask = np.zeros(z.shape, dtype=bool)
    crossing_mask.flat[mid] = True
    outside = distance_transform_edt(~crossing_mask) > 10
    broad = np.abs(gaussian_filter(cz,20.) - gaussian_filter(z,20.))[64:-64,64:-64]
    summary = dict(count=int(selected.size), unique_midpoints=int(np.unique(mid).size),
                   parent_mean=float(a.mean()),candidate_mean=float(b.mean()),
                   improved=int(np.count_nonzero(b<a)), worsened=int(np.count_nonzero(b>a)), same=int(np.count_nonzero(b==a)),
                   changed_outside_10_cells=int(np.count_nonzero(cz[outside] != z[outside])),
                   broad_p99_abs_delta_m=float(np.percentile(broad,99)), broad_max_abs_delta_m=float(broad.max()))
    arrays = dict(source=selected, middle=mid, downstream=last, parent_jump=a, candidate_jump=b)
    return summary, arrays

