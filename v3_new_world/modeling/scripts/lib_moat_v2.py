"""
lib_moat_v2.py -- parent-pinned v1 extension; [PROPOSED, builder_D47 scratch] shared helpers for the D47 stamp-moat
diagnosis (R129 / plan H13). Read-only against rf1; writes nothing outside this workspace.

Partition class codes (confirmed from l3_partition_v1.py:58-60, cross-checked against
l3_mountain_lem_v41.py:259 PASS_CLS = (7, 9)):
    0 ocean, 1 fjord_open, 2 lake, 3 channel, 4 range_mountain, 5 lone_mountain,
    6 hill, 7 pass_authored, 8 valley, 9 pass_corridor, 10 rift, 11 margin, 12 plain.
"""
from pathlib import Path

import numpy as np
from scipy import ndimage

import cearoi_sheet_geom_v2 as SG

RF = Path(__file__).resolve().parents[3] / "v3_new_world/modeling/intermediates/rf1"

CLS = {"ocean": 0, "fjord": 1, "lake": 2, "channel": 3, "range": 4, "lone": 5,
       "hill": 6, "pass_authored": 7, "valley": 8, "pass_corridor": 9, "rift": 10,
       "margin": 11, "plain": 12}
WATER_CODES = (CLS["ocean"], CLS["fjord"], CLS["lake"])
STAMP_CODES = (CLS["range"], CLS["lone"])


def mean_step_km(slug):
    """(dy, dx) km/px -- the sheet's own geometry module, R129/H13 physical-units contract."""
    return SG.sheet_geom(slug).mean_step_km()


def load_candidate(slug, elev_path, partition_dir, field_dir=None):
    """Loads the F80 candidate elevation + its partition cls array (+ field arrays if given)."""
    elev = np.load(elev_path, mmap_mode="r")
    part = np.load(RF / partition_dir / f"{slug}_partition.npz", allow_pickle=True)
    cls = part["cls"]
    out = dict(elev=np.asarray(elev), cls=cls, dy=None, dx=None)
    out["dy"], out["dx"] = mean_step_km(slug)
    if field_dir is not None:
        fpath = RF / field_dir / f"{slug}_uplift_field.npz"
        out["field"] = np.load(fpath, allow_pickle=True)
    return out


def stamp_components(cls, min_px=20):
    """Labels connected range/lone components (8-conn); drops specks < min_px [PROPOSED]."""
    stamp = np.isin(cls, STAMP_CODES)
    lab, n = ndimage.label(stamp, structure=np.ones((3, 3), bool))
    if n == 0:
        return lab, np.array([], dtype=int)
    sizes = np.bincount(lab.ravel())
    keep_ids = np.array([i for i in range(1, n + 1) if sizes[i] >= min_px])
    if min_px > 0:
        drop = np.isin(lab, [i for i in range(1, n + 1) if i not in keep_ids])
        lab = lab.copy()
        lab[drop] = 0
    return lab, keep_ids


def nearest_stamp_map(lab, dy, dx):
    """One EDT pass: for every non-stamp pixel, distance (km) to + label of the nearest stamp
    component. Mirrors l3_uplift_field_v20.py:433's own `distance_transform_edt(..., sampling=
    (dy,dx), return_indices=True)` pattern, applied once over the whole sheet rather than per
    range (same method, O(N) not O(N*components))."""
    not_stamp = lab == 0
    dist_km, (jy, jx) = ndimage.distance_transform_edt(not_stamp, sampling=(dy, dx), return_indices=True)
    nearest_label = lab[jy, jx]
    return dist_km, nearest_label


def component_slices_bbox(lab, comp_id, pad_px):
    ys, xs = np.nonzero(lab == comp_id)
    y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
    H, W = lab.shape
    return (max(0, y0 - pad_px), min(H, y1 + pad_px + 1), max(0, x0 - pad_px), min(W, x1 + pad_px + 1))


def ring_metrics_for_component(elev, cls, lab, comp_id, dy, dx,
                                collar_km=20.0, ann_lo_km=10.0, ann_hi_km=20.0,
                                pad_km=25.0, component_slice=None):
    """Ring metrics for ONE stamp component, computed on a local crop (fast path for per-site
    diagnosis / spot checks; the full-sheet detector uses the single global EDT instead, see
    lib_moat_v1.nearest_stamp_map). All thresholds [PROPOSED] per plan H13."""
    pad_px = int(np.ceil(pad_km / min(dy, dx))) + 2
    if component_slice is None:  # unchanged H13 path
        y0, y1, x0, x1 = component_slices_bbox(lab, comp_id, pad_px)
    else:
        sy, sx = component_slice
        if sy.start is None or sy.stop is None or sx.start is None or sx.stop is None:
            raise ValueError("component_slice needs bounded slices")
        y0, y1 = max(0, sy.start - pad_px), min(lab.shape[0], sy.stop + pad_px)
        x0, x1 = max(0, sx.start - pad_px), min(lab.shape[1], sx.stop + pad_px)
        if not np.any(lab[y0:y1, x0:x1] == comp_id):
            raise ValueError("component_slice misses component")
    sub_lab = lab[y0:y1, x0:x1]
    sub_cls = cls[y0:y1, x0:x1]
    sub_elev = elev[y0:y1, x0:x1]
    comp_mask = sub_lab == comp_id
    other_stamp = (sub_lab != 0) & ~comp_mask
    water = np.isin(sub_cls, WATER_CODES)

    # restrict the collar to the SAME landmass as the stamp (the connected land body containing
    # it), not any land within range_km -- otherwise a nearby but unrelated coastline (a strait,
    # a different island) can masquerade as "the ring minimum". [PROPOSED methodology choice,
    # needed after site 8 (island 25032) initially picked up the island's own beach at 2 m, 8 km
    # away, across a thin spit -- see the report's methodology note.]
    land_lab, _ = ndimage.label(~water, structure=np.ones((3, 3), bool))
    body_id = land_lab[comp_mask][0] if comp_mask.any() else 0
    same_body = land_lab == body_id

    dist = ndimage.distance_transform_edt(~comp_mask, sampling=(dy, dx))
    collar = (~comp_mask) & (~other_stamp) & (~water) & same_body & (dist <= collar_km)
    annulus = collar & (dist >= ann_lo_km) & (dist <= ann_hi_km)

    # stamp-edge base level: the component's own inner-perimeter elevation (its lowest contact
    # with the surrounding ground), via binary erosion of the component mask.
    eroded = ndimage.binary_erosion(comp_mask, structure=np.ones((3, 3), bool))
    perim = comp_mask & ~eroded
    if not perim.any():
        perim = comp_mask

    res = dict(comp_id=int(comp_id))
    if annulus.sum() < 5 or not collar.any():
        res["ok"] = False
        return res
    res["ok"] = True
    res["stamp_edge_p10_m"] = float(np.percentile(sub_elev[perim], 10))
    res["stamp_edge_median_m"] = float(np.median(sub_elev[perim]))
    res["surrounding_upland_p50_m"] = float(np.median(sub_elev[annulus]))
    ring_idx = np.argmin(np.where(collar, sub_elev, np.inf))
    ring_yx_local = np.unravel_index(ring_idx, sub_elev.shape)
    # the single-pixel absolute min is fragile (a thin tidal inlet or river mouth sharing the same
    # land body can sit at ~sea level well inside the collar without being "the moat" -- found on
    # site 8/row8 at a 2 m pixel 8 km out). Report it, but use the 0-15 km p05 as the robust
    # headline "ring minimum" for the depth call.
    res["ring_min_abs_m"] = float(sub_elev[ring_yx_local])
    res["ring_min_abs_dist_km"] = float(dist[ring_yx_local])
    res["ring_min_abs_yx"] = (int(ring_yx_local[0] + y0), int(ring_yx_local[1] + x0))
    near = collar & (dist <= 15.0)
    res["ring_min_m"] = float(np.percentile(sub_elev[near], 5)) if near.any() else res["ring_min_abs_m"]
    res["ring_min_dist_km"] = float(dist[near][np.argsort(sub_elev[near])[max(0, int(0.05 * near.sum()) - 1)]]) if near.any() else res["ring_min_abs_dist_km"]
    res["depth_below_upland_m"] = res["surrounding_upland_p50_m"] - res["ring_min_m"]
    res["depth_below_stamp_base_m"] = res["stamp_edge_p10_m"] - res["ring_min_m"]

    # ring width: radial-binned (1 km) mean profile from the stamp edge outward; width = distance
    # over which the binned mean stays below (surrounding - 15 m) [PROPOSED tolerance].
    bins = np.arange(0, collar_km + 1.0, 1.0)
    prof_mean = np.full(len(bins) - 1, np.nan)
    for i in range(len(bins) - 1):
        sel = collar & (dist >= bins[i]) & (dist < bins[i + 1])
        if sel.any():
            prof_mean[i] = float(np.mean(sub_elev[sel]))
    thr = res["surrounding_upland_p50_m"] - 15.0
    below = np.where(np.nan_to_num(prof_mean, nan=np.inf) < thr)[0]
    if below.size:
        # width = last contiguous-from-0 run below threshold, in km
        run_end = below[0]
        for b in below:
            if b == run_end:
                run_end = b + 1
            else:
                break
        res["ring_width_km"] = float(run_end)
    else:
        res["ring_width_km"] = 0.0
    res["radial_profile_bins_km"] = bins[:-1].tolist()
    res["radial_profile_mean_m"] = prof_mean.tolist()

    # The TRUE moat test (R129: mountain HIGH -> ring LOW -> plateau HIGH again) is non-monotonic:
    # a near-vs-far comparison alone cannot tell a real ring apart from an ordinary mountain-to-
    # plain taper (which is also "lower far away than near the peak" but never recovers). A moat
    # requires the profile to hit an interior local minimum and then RISE BACK by >= margin_m
    # [PROPOSED] before the collar ends.
    res["moat_azimuthal_mean"] = _moat_from_profile(bins[:-1], prof_mean, margin_m=30.0)

    # octant stratification: an elongated/irregular stamp (several of the named cases are long
    # ridges, not domes) can carry a real moat on only the side facing the raised plateau, while an
    # azimuthal mean that also covers the side facing open coast dilutes it to a plain monotonic
    # taper (found on row 8/island 25032). Direction is taken from the NEAREST stamp pixel to each
    # collar pixel (EDT indices), not one global centroid, so it follows the stamp's actual outline.
    _, (jy, jx) = ndimage.distance_transform_edt(~comp_mask, sampling=(dy, dx), return_indices=True)
    ang = (np.degrees(np.arctan2((np.arange(sub_elev.shape[1])[None, :] - jx) * dx,
                                  -(np.arange(sub_elev.shape[0])[:, None] - jy) * dy)) + 360.0) % 360.0
    octant = (ang / 45.0).astype(int) % 8
    OCT_NAME = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]
    oct_stats = {}
    for o in range(8):
        om = collar & (octant == o)
        om_near = om & (dist <= 15.0)
        om_ann = om & (dist >= ann_lo_km) & (dist <= ann_hi_km)
        if om_near.sum() < 10 or om_ann.sum() < 10:
            oct_stats[OCT_NAME[o]] = None
            continue
        near_p05 = float(np.percentile(sub_elev[om_near], 5))
        far_p50 = float(np.median(sub_elev[om_ann]))
        o_prof = np.full(len(bins) - 1, np.nan)
        for i in range(len(bins) - 1):
            sel = om & (dist >= bins[i]) & (dist < bins[i + 1])
            if sel.sum() >= 5:
                o_prof[i] = float(np.mean(sub_elev[sel]))
        oct_stats[OCT_NAME[o]] = dict(near_p05_m=near_p05, far_p50_m=far_p50, depth_m=far_p50 - near_p05,
                                       near_px=int(om_near.sum()), far_px=int(om_ann.sum()),
                                       moat=_moat_from_profile(bins[:-1], o_prof, margin_m=30.0))
    res["octant_profile"] = oct_stats
    res["any_octant_true_moat"] = any(v is not None and v["moat"]["is_moat"] for v in oct_stats.values())
    return res


def _moat_from_profile(bins_km, prof_m, margin_m=30.0):
    """Non-monotonic ring test on a 1D binned radial profile (distance-from-stamp -> mean
    elevation): a true moat is an interior local minimum that the profile RISES BACK from by at
    least margin_m before the window ends -- not just 'farther is lower than nearer', which is
    what an ordinary mountain-to-plain taper also looks like. margin_m [PROPOSED]."""
    prof = np.asarray(prof_m, dtype=np.float64)
    valid = np.where(~np.isnan(prof))[0]
    if valid.size < 3:
        return dict(is_moat=False, reason="insufficient data")
    v = prof[valid]
    min_local = int(np.argmin(v))
    min_val = float(v[min_local])
    min_km = float(bins_km[valid[min_local]])
    if min_local >= len(v) - 1:
        return dict(is_moat=False, reason="min at outer edge (monotonic taper, no recovery observed in window)",
                     min_m=min_val, min_km=min_km)
    recovery = float(np.max(v[min_local + 1:]) - min_val)
    return dict(is_moat=bool(recovery >= margin_m), min_m=min_val, min_km=min_km, recovery_m=recovery,
                reason=("recovers >= margin after an interior dip" if recovery >= margin_m
                        else "interior dip present but recovery below margin"))
