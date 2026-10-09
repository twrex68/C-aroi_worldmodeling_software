"""S13 W2 round 4 (R131) -- build control version L2-a2 from L2-a1: artifact fixes, organic terrain-guided bends on
every authored centreline, and generated secondary/tertiary subordinate structure. Every object is tagged
provenance_tag in {authored_stroke, artifact_fix, generated_secondary, generated_tertiary, generated_L2_original}.
"""
import json

import numpy as np
from scipy import ndimage

import ws_common as C
import raster_lib as RL
import terrain_geom as TG
import layouts as L

HERE = C.WS
CORRIDOR_KM = 4.0
WAVELENGTH_MULT = 5.0   # [PROPOSED] mid of the brief's 3-8x local-width band
SEC_SPACING_KM = (15.0, 40.0)
SEC_LEN_KM = (10.0, 45.0)
SEC_NO_AUTHORED_RADIUS_KM = 20.0
TERT_LEN_KM = (5.0, 20.0)
TERT_PER_SEC = 1.0 / 2.5   # ~1 per 2-3 secondaries


def width_at_frac_fn(stations):
    fracs = [s["frac"] for s in stations]; widths = [s["width_km"] for s in stations]
    return lambda fr: float(np.interp(fr, fracs, widths))


def resample_adaptive(dense_pts, frac, target_spacing_km=4.0, min_v=7, max_v=22):
    total_km = None
    # approximate total length from frac (already 0..1) is not directly km; recompute via consecutive point deltas
    arr = np.array(dense_pts)
    # frac already monotonic 0..1 over n points; use point COUNT as a proxy sampling, picking
    n = len(arr)
    n_v = int(np.clip(n // max(1, int(target_spacing_km / 0.5)), min_v, max_v))
    idxs = np.linspace(0, n - 1, n_v).astype(int)
    return arr[idxs].tolist(), [frac[i] for i in idxs]


def build_width_stations(base_w, kind):
    if kind == "trunk":
        return [dict(frac=0.0, label="mouth", width_km=round(base_w * 1.6, 2)),
                dict(frac=0.5, label="mid", width_km=round(base_w, 2)),
                dict(frac=1.0, label="head", width_km=round(base_w * 0.55, 2))]
    else:
        return [dict(frac=0.0, label="head", width_km=round(base_w * 0.55, 2)),
                dict(frac=0.5, label="mid", width_km=round(base_w, 2)),
                dict(frac=1.0, label="junction (confluence)", width_km=round(base_w * 1.3, 2))]


def fix_trunk_mouth(feat, zD, geom, iy, ix):
    """Extends an authored trunk whose drawn mouth (frac=0) is far from the coast: least-cost path from the drawn
    endpoint to the nearest true coastline pixel (the EDT nearest-background index), prepended so the drawn part
    is unchanged and the new reach continues the same width taper (handled later by the normal station interp,
    since frac=0 simply moves to the new, farther-out point)."""
    y0, x0 = feat["centreline_local"][0]["y"], feat["centreline_local"][0]["x"]
    ty, tx = int(iy[int(round(y0)), int(round(x0))]), int(ix[int(round(y0)), int(round(x0))])
    ext = TG.least_cost_path(zD, geom, (y0, x0), (ty, tx), pad=20)
    ext_km = sum(np.hypot((ext[i][0] - ext[i - 1][0]) * geom.gyy(np.array([ext[i][0]]))[0],
                           (ext[i][1] - ext[i - 1][1]) * geom.gxx(np.array([ext[i][0]]))[0])
                 for i in range(1, len(ext)))
    new_verts = [list(p) for p in reversed(ext)] + [[p["y"], p["x"]] for p in feat["centreline_local"][1:]]
    return new_verts, round(float(ext_km), 2), (ty, tx)


def fix_orphan(orphan_feat, trunk_feat, zD, geom):
    """Connects the orphan branch to its parent trunk: least-cost path from the orphan's near end (frac=1, the
    forced 'confluence' end stored by build_l2a1.py) to the nearest point on the trunk's OWN centreline, replacing
    the orphan's old (forced, 150 px air-gap) confluence point with the new junction.
    SPECIAL CASE (component 565, found during this build): the orphan's OWN extracted centreline loops back on
    itself (y goes 1023->1161->1000->1141 across its 22 stored vertices) -- because round-3's diameter-path
    extraction ran on a BLOB-shaped paint mark (3897 px packed into a ~44 px bounding diagonal, not a clean line),
    so the two most-distant pixels it connected happen to require winding through the blob. Carrying that loop
    into L2-a2 as part of a 'fixed' branch would be worse than the original artifact. The orphan's OWN internal
    geometry is replaced here with a straight head-to-near-end chord (its drawn extent is tiny, <1 km, so this
    loses no real information) before appending the new terrain-following connection to the trunk."""
    far = (orphan_feat["centreline_local"][0]["y"], orphan_feat["centreline_local"][0]["x"])
    near = (orphan_feat["centreline_local"][-1]["y"], orphan_feat["centreline_local"][-1]["x"])
    trunk_pts = np.array([[p["y"], p["x"]] for p in trunk_feat["centreline_local"]])
    d = np.hypot(trunk_pts[:, 0] - near[0], trunk_pts[:, 1] - near[1])
    j = int(np.argmin(d))
    target = tuple(trunk_pts[j])
    conn = TG.least_cost_path(zD, geom, near, target, pad=20)
    conn_km = sum(np.hypot((conn[i][0] - conn[i - 1][0]) * geom.gyy(np.array([conn[i][0]]))[0],
                            (conn[i][1] - conn[i - 1][1]) * geom.gxx(np.array([conn[i][0]]))[0])
                  for i in range(1, len(conn)))
    new_verts = [list(far), list(near)] + [list(p) for p in conn[1:]]
    junction_frac_on_trunk = j / max(len(trunk_pts) - 1, 1)
    return new_verts, round(float(conn_km), 2), junction_frac_on_trunk


def main():
    ctx = C.load_context()
    geom = ctx["geom"]
    land = ctx["land_district"]
    cls = ctx["cls"]
    protect = ctx["protect"]
    H, W = land.shape
    zD = np.load(C.OUTD_B / f"{C.SLUG}_lem.npy").astype(np.float32)
    _, (iy, ix) = ndimage.distance_transform_edt(ctx["land_win"], return_indices=True)

    l2a1 = json.loads((HERE / "control_L2-a1_full.json").read_text(encoding="utf-8"))
    feats_by_id = {f["id"]: f for f in l2a1["features"]}

    fixes_report = {}

    # ---- artifact fix 1-2: extend comp11/comp36 trunks' mouths to the coast ----
    for fid in ("L2a1_trunk_11", "L2a1_trunk_36"):
        f = feats_by_id[fid]
        new_verts, ext_km, coast_pt = fix_trunk_mouth(f, zD, geom, iy, ix)
        f["centreline_local"] = [dict(y=p[0], x=p[1]) for p in new_verts]
        f["_artifact_fix"] = f"mouth extended {ext_km} km along a least-cost (elevation-weighted) path to the nearest true coastline pixel at native y={C.WIN['y0']+coast_pt[0]},x={C.WIN['x0']+coast_pt[1]}; the drawn part is unchanged from its inland end onward."
        fixes_report[fid] = dict(kind="mouth_extension", extension_km=ext_km, new_coast_native=[C.WIN["y0"] + coast_pt[0], C.WIN["x0"] + coast_pt[1]])

    # ---- artifact fix 3: connect orphan component 565's branch to its forced parent properly ----
    orphan_fid = None
    for f in l2a1["features"]:
        if f["kind"] == "tributary_valley" and "orange component 565" in f.get("provenance", ""):
            orphan_fid = f["id"]; break
    if orphan_fid:
        of = feats_by_id[orphan_fid]
        parent_id = of["joins"]
        new_verts, conn_km, jfrac = fix_orphan(of, feats_by_id[parent_id], zD, geom)
        of["centreline_local"] = [dict(y=p[0], x=p[1]) for p in new_verts]
        of["junction_frac_along_trunk"] = round(jfrac, 3)
        of["_artifact_fix"] = f"connected to {parent_id} by a {conn_km} km least-cost (elevation-weighted) path from its drawn near end (replacing the round-3 150 px forced air-gap join) to the trunk's own centreline at frac={jfrac:.2f}."
        fixes_report[orphan_fid] = dict(kind="orphan_connection", connection_km=conn_km, parent=parent_id, junction_frac=round(jfrac, 3))

    # ---- organic bends on EVERY authored trunk/branch (now including the 3 fixed ones' full new extent) ----
    # BUG FOUND (and fixed) during this build: a substring check on provenance text ("author stroke" not in ...)
    # false-positived on the 33 RETAINED L2-generated trunks, because build_l2a1.py's own retention note reads
    # "...no author stroke within 40 km of this trunk's mouth" -- which itself CONTAINS the substring "author
    # stroke". All 33 would have wrongly received organic bends, an authored_stroke tag, and generated secondaries
    # off them. Fixed by keying off the id PREFIX instead (L2a1_trunk_* = authored this round/last round; L2_trunk_*
    # = L2's original generator, confirmed disjoint: 38 vs 33 ids, matching the known authored/retained counts).
    def is_authored_id(fid):
        return fid.startswith("L2a1_trunk_")

    all_dev_km = []
    new_features = []
    for f in l2a1["features"]:
        if not is_authored_id(f["id"]):
            continue  # retained L2-generated systems get no bend (scope: authored centrelines only)
        kind_tag = "trunk" if f["kind"] == "trunk_valley" else "branch"
        verts = [(p["y"], p["x"]) for p in f["centreline_local"]]
        wfn = width_at_frac_fn(f["stations"])
        seed = C.seed_from_id("s13_w2_l2a2_bend", f["id"])
        bent_dense, fracs, dev = TG.organic_bend(verts, zD, geom, land, corridor_km=CORRIDOR_KM,
                                                   wavelength_mult=WAVELENGTH_MULT, width_at_frac_fn=wfn, seed=seed)
        all_dev_km.extend(dev)
        pts, fr = resample_adaptive(bent_dense, fracs)
        f2 = dict(f)
        f2["centreline_local"] = [dict(y=p[0], x=p[1]) for p in pts]
        f2["centreline_native"] = [dict(y=C.WIN["y0"] + p[0], x=C.WIN["x0"] + p[1]) for p in pts]
        f2["provenance_tag"] = "artifact_fix" if f["id"] in fixes_report else "authored_stroke"
        f2["provenance"] = f.get("provenance", "") + (f" ARTIFACT FIX: {f['_artifact_fix']}" if "_artifact_fix" in f else "") + \
            f" [PROPOSED R131] organic terrain-guided bend added within +-{CORRIDOR_KM} km (deflection toward lower pre-carve ground, wavelength ~{WAVELENGTH_MULT}x local width, amplitude tapered to 0 at both ends)."
        new_features.append(f2)

    # ---- carry forward L2's retained generated systems UNCHANGED ----
    for f in l2a1["features"]:
        if not is_authored_id(f["id"]):
            f2 = dict(f)
            f2["provenance_tag"] = "generated_L2_original"
            new_features.append(f2)

    # ---- generate secondaries off authored trunks, tertiaries off secondaries ----
    authored_trunks = [f for f in new_features if f["provenance_tag"] in ("authored_stroke", "artifact_fix") and f["kind"] == "trunk_valley"]
    authored_branches = [f for f in new_features if f["provenance_tag"] in ("authored_stroke", "artifact_fix") and f["kind"] == "tributary_valley"]

    secondaries = []
    tertiaries = []
    sec_counter = 0
    for tf in authored_trunks:
        verts = [(p["y"], p["x"]) for p in tf["centreline_local"]]
        ys_d, xs_d, frac_d, total_km = C.densify_polyline(verts, geom, step_km=0.5)
        if total_km < 5.0:
            continue
        rng = L.rng_for("l2a2_secondary", tf["id"])
        s = float(rng.uniform(0, SEC_SPACING_KM[1]))
        own_branch_km = []
        for b in authored_branches:
            if b.get("joins") != tf["id"]:
                continue
            jfr = b.get("junction_frac_along_trunk")
            if jfr is None:
                # not recorded by build_l2a1.py for a matched (non-orphan) branch -- find it: nearest point on
                # the (now-bent) trunk to the branch's own confluence end (frac=1, last vertex)
                cp = b["centreline_local"][-1]
                d2 = (ys_d - cp["y"]) ** 2 + (xs_d - cp["x"]) ** 2
                jfr = float(frac_d[int(np.argmin(d2))])
            own_branch_km.append(jfr * total_km)
        while s < total_km - 2.0:
            cand_km = s
            if any(abs(cand_km - bkm) < SEC_NO_AUTHORED_RADIUS_KM for bkm in own_branch_km):
                s += float(rng.uniform(*SEC_SPACING_KM))
                continue
            jf = cand_km / total_km
            k = int(np.argmin(np.abs(frac_d - jf)))
            jy, jx = float(ys_d[k]), float(xs_d[k])
            k2b = min(k + 3, len(ys_d) - 1); k2a = max(k - 3, 0)
            tdy, tdx = ys_d[k2b] - ys_d[k2a], xs_d[k2b] - xs_d[k2a]
            tn = np.hypot(tdy, tdx) or 1.0
            tdy, tdx = tdy / tn, tdx / tn
            side = 1 if (sec_counter % 2 == 0) else -1
            lat_ang = np.radians(float(rng.uniform(45, 85))) * side
            rdy = tdy * np.cos(lat_ang) - tdx * np.sin(lat_ang)
            rdx = tdy * np.sin(lat_ang) + tdx * np.cos(lat_ang)
            length_km = float(rng.uniform(*SEC_LEN_KM))
            dy_km, dx_km = geom.gyy(np.array([jy]))[0], geom.gxx(np.array([jy]))[0]
            head_y = jy + (length_km / dy_km) * rdy; head_x = jx + (length_km / dx_km) * rdx
            trimmed = L.truncate_to_valid([(jy, jx), (0.5 * (jy + head_y), 0.5 * (jx + head_x)), (head_y, head_x)], ctx, min_frac=0.3)
            s += float(rng.uniform(*SEC_SPACING_KM))
            if trimmed is None or len(trimmed) < 2:
                continue
            trimmed_hf = list(reversed(trimmed))  # head-first (frac0=head, frac1=junction), v7 convention
            ys_t, xs_t, frac_t, len_t = C.densify_polyline(trimmed_hf, geom, step_km=0.3)
            if len_t < 8.0:
                continue
            sec_counter += 1
            sid = f"{tf['id']}_sec_{sec_counter}"
            secondaries.append(dict(id=sid, kind="tributary_valley", process="fjord_glacial", joins=tf["id"],
                                     junction_frac_along_trunk=round(jf, 3), provenance_tag="generated_secondary",
                                     provenance=f"[PROPOSED generated R131] secondary off {tf['id']} at frac={jf:.2f} "
                                                 f"(no authored branch within {SEC_NO_AUTHORED_RADIUS_KM} km); spacing/"
                                                 f"length drawn from the brief's 15-40/10-45 km bands, seed={seed}.",
                                     centreline_native=[dict(y=C.WIN["y0"] + p[0], x=C.WIN["x0"] + p[1]) for p in trimmed_hf],
                                     centreline_local=[dict(y=p[0], x=p[1]) for p in trimmed_hf],
                                     length_km_measured=round(len_t, 1),
                                     stations=build_width_stations(2.2, "branch"), hanging=True,
                                     _dense=(ys_t, xs_t, frac_t, len_t)))

    # tertiaries off ~1 per 2-3 secondaries
    rng_t = L.rng_for("l2a2_tertiary", "global")
    for i, sf in enumerate(secondaries):
        if rng_t.uniform(0, 1) > TERT_PER_SEC:
            continue
        ys_t, xs_t, frac_t, len_t = sf.pop("_dense")
        if len_t < 6.0:
            sf.pop("_dense", None) if "_dense" in sf else None
            continue
        jf = float(rng_t.uniform(0.3, 0.8))
        k = int(np.argmin(np.abs(frac_t - jf)))
        jy, jx = float(ys_t[k]), float(xs_t[k])
        k2b = min(k + 3, len(ys_t) - 1); k2a = max(k - 3, 0)
        tdy, tdx = ys_t[k2b] - ys_t[k2a], xs_t[k2b] - xs_t[k2a]
        tn = np.hypot(tdy, tdx) or 1.0
        tdy, tdx = tdy / tn, tdx / tn
        side = 1 if (i % 2 == 0) else -1
        lat_ang = np.radians(float(rng_t.uniform(50, 90))) * side
        rdy = tdy * np.cos(lat_ang) - tdx * np.sin(lat_ang)
        rdx = tdy * np.sin(lat_ang) + tdx * np.cos(lat_ang)
        length_km = float(rng_t.uniform(*TERT_LEN_KM))
        dy_km, dx_km = geom.gyy(np.array([jy]))[0], geom.gxx(np.array([jy]))[0]
        head_y = jy + (length_km / dy_km) * rdy; head_x = jx + (length_km / dx_km) * rdx
        trimmed = L.truncate_to_valid([(jy, jx), (head_y, head_x)], ctx, min_frac=0.3)
        if trimmed is None or len(trimmed) < 2:
            continue
        trimmed_hf = list(reversed(trimmed))
        ys_q, xs_q, frac_q, len_q = C.densify_polyline(trimmed_hf, geom, step_km=0.3)
        if len_q < 4.0:
            continue
        tid = f"{sf['id']}_tert_1"
        tertiaries.append(dict(id=tid, kind="tributary_valley", process="fjord_glacial", joins=sf["id"],
                                junction_frac_along_trunk=round(jf, 3), provenance_tag="generated_tertiary",
                                provenance=f"[PROPOSED generated R131] tertiary off {sf['id']} at frac={jf:.2f}; "
                                            f"~1 per 2-3 secondaries, length band 5-20 km.",
                                centreline_native=[dict(y=C.WIN["y0"] + p[0], x=C.WIN["x0"] + p[1]) for p in trimmed_hf],
                                centreline_local=[dict(y=p[0], x=p[1]) for p in trimmed_hf],
                                length_km_measured=round(len_q, 1),
                                stations=build_width_stations(1.3, "branch"), hanging=True))
    for sf in secondaries:
        sf.pop("_dense", None)

    new_features.extend(secondaries)
    new_features.extend(tertiaries)

    design = dict(schema="cearoi_s13_control_design_v1", layout_id="L2-a2",
                  name="L2-a2: organic bends + subordinate structure on the author's sketch (R131)",
                  purpose="S13 W2 round 4 (R131): L2-a1 with the three artifact fixes, terrain-guided organic bends "
                           "on every authored centreline, and generated secondary/tertiary subordinate structure.",
                  sheet=C.SLUG, window=C.WIN, features=new_features,
                  fixes=fixes_report,
                  deviation_km_bend=dict(n=len(all_dev_km),
                                          median=round(float(np.median(all_dev_km)), 3) if all_dev_km else 0.0,
                                          p90=round(float(np.percentile(all_dev_km, 90)), 3) if all_dev_km else 0.0,
                                          max=round(float(np.max(all_dev_km)), 3) if all_dev_km else 0.0,
                                          corridor_km=CORRIDOR_KM),
                  l2_generated_trunks_total=l2a1["l2_generated_trunks_total"],
                  l2_generated_trunks_surviving=l2a1["l2_generated_trunks_surviving"])
    RL.assign_floor_depths(design, zD, geom)

    counts = {}
    for f in new_features:
        t = f.get("provenance_tag", "?")
        k = f["kind"]
        counts.setdefault(t, {}).setdefault(k, 0)
        counts[t][k] += 1
    design["counts_by_tier"] = counts

    (HERE / "control_L2-a2_full.json").write_text(json.dumps(design, indent=1), encoding="utf-8")
    print("fixes:", json.dumps(fixes_report, indent=1))
    print("deviation_km_bend:", design["deviation_km_bend"])
    print("counts_by_tier:", json.dumps(counts, indent=1))
    print("total features:", len(new_features))
    print("DONE")


if __name__ == "__main__":
    main()
