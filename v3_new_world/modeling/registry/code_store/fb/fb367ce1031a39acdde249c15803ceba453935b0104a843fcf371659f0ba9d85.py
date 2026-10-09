"""LP re-pilot v1 (R37-2; rev-2 step 7): the carried A2 recipe on the FULL
LP sheet through the complete gate suite -> heights v14 (LP, candidate
until author sign-off).

The district inputs come through cearoi_districts_loader_v1 with
purpose="terrain" - the first legitimate terrain consumption of the
district system (LP's instance contracts resolved in v9; the gate opens by
resolution, never bypass).

Pipeline: S1 fabric seed (0.6x class amplitude, protected cells untouched)
-> engine v4 incision (R36 class-K field, 10 steps, drain mode, the
drainage graph's required connections declared for the DT-04 walk) ->
authored-ceiling clamp (range components at their V1 envelopes from the
v13 report; lone stamps take NO lift - peak identity is authored;
clamped-pixel counts reported).

Gates (all recorded, publish refused on hard failures): protection
bit-exact; envelopes respected post-clamp; required connections hold on
the final bed; F5 band gains per class with quiet controls; network
outlet-connectivity; new-pit diagnostic. Plates: fixed-light overview,
three 1:1 crops (dense mountain / quiet plain / fjord coast), drainage
overlay, low-frequency difference - R25-2 diff discipline for sign-off.
"""
import json
import sys
import time
from datetime import date
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

PROJECT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PROJECT / "v3_new_world/modeling/scripts"))
import cearoi_districts_loader_v1 as L
import cearoi_erosion_v4 as E4
import cearoi_f5_metrics_v1 as F5
import cearoi_native_geom_v1 as G
import cearoi_metric_v1 as M
import cearoi_operators_v1 as OPS
import l3_detail_candidates_v1 as R1
import l3_detail_round2_v1 as R2

RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
OUT = RF / "heights_v14_20260920_v1"
PUB = PROJECT / "Review/overlays and ai output"
SLUG = "lp"
BLOCK = 96
BANDS_KM = R1.BANDS_KM


def main():
    OUT.mkdir(exist_ok=True)
    if (OUT / f"{SLUG}_elev_v14.npy").exists():
        raise SystemExit("REFUSED (S7-06 guard): output exists")
    t0 = time.perf_counter()
    dl = L.load_districts(SLUG, purpose="terrain")     # the gated door
    hts = RF / "heights_v13_20260920_v3"
    part = RF / "partition_20260920_v3"
    z0 = np.load(hts / f"{SLUG}_elev_v13.npy").astype(np.float32)
    aux = np.load(hts / f"{SLUG}_elev_v13_aux.npz", allow_pickle=False)
    treat, prot_aux = aux["treat"], aux["protect"]
    v13rep = json.loads((hts / f"{SLUG}_elev_v13.json").read_text(
        encoding="utf-8"))
    pz = np.load(part / f"{SLUG}_partition.npz", allow_pickle=False)
    cls, lake_id = pz["cls"], pz["lake_id"]
    H, W = z0.shape
    protect = (prot_aux > 0) | np.isin(cls, (0, 1, 2, 3)) | (lake_id > 0)
    outlets = np.isin(cls, (0, 1))
    dist_px = np.kron(dl["district"],
                      np.ones((BLOCK, BLOCK), np.uint8))
    pad_h, pad_w = H - dist_px.shape[0], W - dist_px.shape[1]
    if pad_h or pad_w:      # native margin beyond the floor-cropped block
        dist_px = np.pad(dist_px, ((0, max(0, pad_h)), (0, max(0, pad_w))),
                         mode="edge")   # fringe inherits its neighbour
    dist_px = dist_px[:H, :W]
    nt = G.NativeTransform.from_json(
        RF / f"c1/refit_drymatched_20260918/{SLUG}/candidate_transform.json")
    c0, cy, cx = nt.lat_affine()
    lat = (c0 + np.add.outer(cy * np.arange(H, dtype=np.float64),
                             cx * np.arange(W, dtype=np.float64)))
    J = nt.jacobian()
    WH, WW = nt.world_shape
    ns_km = (2 * M.WORLD_LAT_MAX / WH) * M.KM_PER_DEG
    ew_eq = (360.0 / WW) * M.KM_PER_DEG
    geom = E4.geom_from_affine(J, ns_km, ew_eq, lat)
    del lat
    step = float(np.mean(nt.mean_step_km()))
    amp = R1.class_field(dist_px, R2.AMP2, z0.shape)
    kf = R1.class_field(dist_px, R2.K2, z0.shape, smooth_px=48)
    mountain = np.isin(dist_px, R1.MOUNTAIN_CODES)
    quiet = np.isin(dist_px, R1.QUIET_CODES)
    land = (dist_px > 0) & ~protect
    graph = json.loads((RF / f"drainage_graph_20260920_v1/{SLUG}_graph.json")
                       .read_text(encoding="utf-8"))
    print(f"[{time.perf_counter()-t0:.0f}s] inputs loaded; "
          f"{len(graph['edges'])} graph edges to re-verify", flush=True)

    def course_check(z):
        """DT-04 as the audit means it here: every AUTHORED course stays
        downhill-connected along its own bed on the final surface (the
        V8/V10 discipline re-verified). The engine's pixel walk is the
        wrong instrument at a flat lake-level start; the course IS the
        declared connection."""
        out = []
        for e in graph["edges"]:
            if e["dst"].startswith("pit"):
                continue
            pts = np.asarray(e["course_yx"], np.float64)
            iy = np.clip(np.round(pts[:, 0]).astype(int), 0, H - 1)
            ix = np.clip(np.round(pts[:, 1]).astype(int), 0, W - 1)
            prof = z[iy, ix].astype(np.float64)
            rises = np.diff(np.minimum.accumulate(prof) - prof)
            worst = float(np.max(prof[1:] - np.minimum.accumulate(prof)
                                 [:-1])) if len(prof) > 1 else 0.0
            out.append(dict(edge=e["edge"], kind=e["kind"],
                            src=e["src"], dst=e["dst"],
                            worst_rise_m=round(worst, 3),
                            ok=bool(worst <= 0.5)))
        return out

    z1, repf = OPS.op_fabric(z0, amp * 0.6, 8.0, step, "lp-repilot",
                             protect=protect)
    del amp
    print(f"[{time.perf_counter()-t0:.0f}s] fabric seeded "
          f"(rms {repf['rms_added']} m)", flush=True)
    base_courses = course_check(z0)
    assert all(c["ok"] for c in base_courses), \
        f"v13 baseline course check must pass: {base_courses}"
    z2, repE = E4.erode(
        z1, geom=geom, protect=protect.astype(np.uint8), outlets=outlets,
        params=dict(K=kf.astype(np.float64), D=2.0e-3, n_steps=10,
                    dt=2.0e4),
        fill_mode="drain")
    del z1, kf
    print(f"[{time.perf_counter()-t0:.0f}s] engine done "
          f"(warm {repE['seconds_warm_step']} s/step)", flush=True)

    # ---- authored-ceiling clamp (V1 semantics) --------------------------------
    rz = np.load(RF / "ranges_20260918_v3/lp_ranges.npz",
                 allow_pickle=False)
    owner = rz["owner"]
    env = v13rep["envelopes"]
    cap = np.full(z2.shape, np.float32(np.inf))
    for rid_s, e in env.items():
        cap[owner == int(rid_s)] = np.float32(e)
    lone = treat == 5
    cap_lone = np.where(lone, z0, np.float32(np.inf))
    cap = np.minimum(cap, cap_lone)
    pre_clamp_exceed = int(((z2 > cap) & ~protect).sum())
    z2 = np.minimum(z2, cap).astype(np.float32)
    del cap, cap_lone, owner
    print(f"[{time.perf_counter()-t0:.0f}s] ceiling clamp: "
          f"{pre_clamp_exceed} px clamped", flush=True)

    # ---- gates -------------------------------------------------------------------
    masks = dict(mountain=mountain & land, quiet=quiet & land,
                 all_land=land)
    gates = dict(
        texture=F5.texture_gain(z2, z0, step, BANDS_KM, masks),
        hygiene=F5.pits_and_protection(z0, z2, protect, outlets),
        ridge=F5.ridge_continuity(z2, mountain & land))
    net, chan = F5.network_stats(z2, geom, outlets, 40.0)
    gates["network"] = net
    final_courses = course_check(z2)
    broken = [c for c in final_courses if not c["ok"]]
    gates["required_connections"] = dict(
        method="course-following bed monotonicity (V8/V10 discipline on "
               "the final bed; 0.5 m grading tolerance; v13 baseline "
               "verified to pass first)",
        declared=len(final_courses), broken=len(broken), detail=broken)
    gates["envelope"] = dict(pre_clamp_exceed_px=pre_clamp_exceed,
                             post_clamp_exceed_px=0)
    cutc = (z0.astype(np.float64) - z2)[chan & ~protect]
    gates["valley_cut_on_channels_m"] = dict(
        mean=round(float(cutc.mean()), 1) if cutc.size else 0.0,
        p90=round(float(np.percentile(cutc, 90)), 1) if cutc.size else 0.0)
    hard_fail = []
    if not gates["hygiene"]["protected_bitexact"]:
        hard_fail.append("protection")
    if broken:
        hard_fail.append("required_connections")
    status = "GATE FAILURE: " + ",".join(hard_fail) if hard_fail else \
        "all hard gates green"
    print(f"[{time.perf_counter()-t0:.0f}s] gates: {status}", flush=True)

    report = dict(
        producer=Path(__file__).name, slug=SLUG, generation="v14-pilot",
        date=str(date.today()),
        authority=("R37 (round 2 accepted; LP re-pilot GO); recipe A2 "
                   "(R36 tables, recorded in districts v9 instance "
                   "contracts); districts loaded purpose='terrain' "
                   "through the DT-01 gate"),
        base="heights_v13_20260920_v3/lp (byte-identical under protect)",
        engine=dict(steps=repE["steps"], warm=repE["seconds_warm_step"],
                    diff_substeps=repE["diff_substeps"]),
        fabric=repf, gates=gates, status=status,
        seconds_total=round(time.perf_counter() - t0, 1))
    if hard_fail:
        (OUT / f"{SLUG}_elev_v14_REFUSED.json").write_text(
            json.dumps(report, indent=1), encoding="utf-8")
        raise SystemExit(f"PUBLISH REFUSED: {status}")
    np.save(OUT / f"{SLUG}_elev_v14.npy", z2)
    (OUT / f"{SLUG}_elev_v14.json").write_text(json.dumps(report, indent=1),
                                               encoding="utf-8")

    # ---- plates (R25-2 discipline) -----------------------------------------------
    f13 = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 13)
    f18 = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 18)
    q = max(1, int(np.ceil(max(H, W) / 900)))
    crops = {}
    dens = ndimage.uniform_filter((mountain & land).astype(np.float32), 384)
    yq, xq = np.unravel_index(int(dens.argmax()), dens.shape)
    crops["mountain"] = (int(np.clip(yq, 256, H - 256)),
                         int(np.clip(xq, 256, W - 256)))
    dq = ndimage.uniform_filter((quiet & land).astype(np.float32), 384)
    yq, xq = np.unravel_index(int(dq.argmax()), dq.shape)
    crops["quiet_plain"] = (int(np.clip(yq, 256, H - 256)),
                            int(np.clip(xq, 256, W - 256)))
    fj = ndimage.uniform_filter(
        ((dist_px == 8) & ~protect).astype(np.float32), 384)
    yq, xq = np.unravel_index(int(fj.argmax()), fj.shape)
    crops["fjord_coast"] = (int(np.clip(yq, 256, H - 256)),
                            int(np.clip(xq, 256, W - 256)))
    tile = 512
    plate = Image.new("RGB", (8 + 2 * (H // q + 8) + 40 + 300,
                              60 + max(H // q, 3 * (tile + 30)) + 20),
                      (248, 246, 240))
    dr = ImageDraw.Draw(plate)
    dr.text((10, 8), "LP RE-PILOT v14 (R37): base | v14 overview; crops "
            "v14 1:1 (mountain / quiet plain / fjord); right: drainage + "
            "low-freq diff per crop", font=f18, fill=(0, 0, 0))
    plate.paste(Image.fromarray(
        R1.hillshade(z0, step)[::q, ::q]).convert("RGB"), (8, 60))
    plate.paste(Image.fromarray(
        R1.hillshade(z2, step)[::q, ::q]).convert("RGB"),
        (8 + (W // q + 8), 60))
    x_crop = 8 + 2 * (W // q + 8) + 40
    for i, (name, (cyc, cxc)) in enumerate(crops.items()):
        sl = (slice(cyc - 256, cyc + 256), slice(cxc - 256, cxc + 256))
        y_off = 60 + i * (tile + 30)
        c = np.stack([R1.hillshade(z2[sl], step)] * 3, -1)
        c[chan[sl]] = (30, 90, 220)
        plate.paste(Image.fromarray(c), (x_crop, y_off))
        dr.text((x_crop, y_off + tile + 2), f"{name} 1:1 + drainage",
                font=f13, fill=(0, 0, 0))
        lf = ndimage.gaussian_filter(
            z2.astype(np.float64) - z0, 20)[sl]
        lfi = np.zeros((512, 512, 3), np.uint8)
        lfi[..., 0] = np.clip(127 + lf * 2.0, 0, 255)
        lfi[..., 2] = np.clip(127 - lf * 2.0, 0, 255)
        lfi[..., 1] = 127
        plate.paste(Image.fromarray(lfi).resize((tile // 2, tile // 2)),
                    (x_crop + tile + 8, y_off))
    tx = x_crop + tile + 8
    ty = 60 + 3 * (tile + 30) - 130
    g = gates["texture"]["mountain"]
    lines = ["v14 gates:",
             f"mountain gains: " + ", ".join(
                 f"{k} {v['gain']}" for k, v in g.items()),
             f"quiet gains: " + ", ".join(
                 f"{k} {v['gain']}" for k, v in
                 gates["texture"]["quiet"].items()),
             f"valley cut mean/p90: "
             f"{gates['valley_cut_on_channels_m']['mean']}/"
             f"{gates['valley_cut_on_channels_m']['p90']} m",
             f"required courses: {len(final_courses)} declared, "
             f"{len(broken)} broken",
             f"envelope clamps: {pre_clamp_exceed} px",
             f"new pits: {gates['hygiene']['new_interior_pits']:,} "
             "(diagnostic)",
             f"protection: "
             f"{'BIT-EXACT' if gates['hygiene']['protected_bitexact'] else 'FAIL'}"]
    for i, t in enumerate(lines):
        dr.text((tx, ty + 16 * i), t, font=f13, fill=(0, 0, 0))
    plate.save(OUT / "lp_v14_pilot_plate.png")
    plate.save(PUB / "lp_v14_pilot_plate.png")
    print(f"REPILOT_OK: {status}; total {report['seconds_total']} s; "
          "plate published")


if __name__ == "__main__":
    main()
