"""Ten-sheet detail rollout (R38-1) + tinted plate standard (R38-2).

Per sheet: the carried A2 recipe exactly as the LP pilot (fabric seed ->
engine v4 with R36 class-K, authored-ceiling clamp, full gate suite,
publish refused on hard failure). Districts through the DT-01 terrain
gate (v10 resolution). Polnaria runs on its AZEQ per-cell frame and its
v4 partition/heights (R33-2). Plates: hypsometric tint x hillshade
(cearoi_render_v1) — tinted overview, mid-zoom (3x) panel, three 1:1
crops with trunk drainage, low-freq diff, gate text. `--plate-only`
re-renders a finished sheet's plate (used to re-issue LP tinted).

`--all` drives every remaining sheet sequentially in fresh subprocesses.
"""
import argparse
import json
import subprocess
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
import cearoi_render_v1 as RD
import l3_detail_candidates_v1 as R1
import l3_detail_round2_v1 as R2

RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
OUT = RF / "heights_v14_20260920_v1"
PUB = PROJECT / "Review/overlays and ai output"
POLN_FIT = RF / "polnaria_20260918_v4/fit2/polnaria_fit.json"
BLOCK = 96
BANDS_KM = R1.BANDS_KM
ALL = ["alturasia", "arisca_ulthwain", "ela_tarem", "kal_torith",
       "kal_ushar", "karas_guran", "kethara", "maris", "polnaria",
       "sironia"]


def geom_from_azeq(az, H, W):
    """Per-cell frame for the azeq sheet: any consistent local orthonormal
    (radial, tangential) frame reproduces the true step lengths and areas."""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float64)
    py, px = yy - az.cy, xx - az.cx
    r = np.maximum(np.hypot(py, px), 1e-9)
    uy, ux = py / r, px / r
    c_rad = np.radians(r / az.ppd)
    s = np.where(c_rad > 1e-12, np.sin(np.maximum(c_rad, 1e-12))
                 / np.maximum(c_rad, 1e-12), 1.0)
    rad, tan = az.radial_km, az.radial_km * s
    # col_y = frame components of a +1 native y step: radial comp uy,
    # tangential comp = cross = (1,0)x(uy,ux) -> -ux? use z = ex*uy - ey*ux
    gyy = (uy * rad).astype(np.float32)          # radial component
    gxy = (-ux * tan).astype(np.float32)         # tangential component
    gyx = (ux * rad).astype(np.float32)
    gxx = (uy * tan).astype(np.float32)
    area = np.abs(gyy.astype(np.float64) * gxx - gyx.astype(np.float64)
                  * gxy)
    return dict(gyy=gyy, gxy=gxy, gyx=gyx, gxx=gxx, area_km2=area)


HTS_OVERRIDE = {}          # slug -> heights dir (R39 ET rebuild)
GRAPH_DIR = RF / "drainage_graph_20260920_v1"


def sheet_paths(slug):
    part = RF / ("partition_20260920_v4" if slug == "polnaria"
                 else "partition_20260920_v3")
    hts = HTS_OVERRIDE.get(slug) or RF / (
        "heights_v13_20260920_v4" if slug == "polnaria"
        else "heights_v13_20260920_v3")
    return part, Path(hts)


def build_geom(slug, H, W):
    if slug == "polnaria":
        az = G.PolnariaAzeq.from_json(POLN_FIT)
        return geom_from_azeq(az, H, W), az.radial_km
    nt = G.NativeTransform.from_json(
        RF / f"c1/refit_drymatched_20260918/{slug}/candidate_transform.json")
    c0, cy, cx = nt.lat_affine()
    lat = (c0 + np.add.outer(cy * np.arange(H, dtype=np.float64),
                             cx * np.arange(W, dtype=np.float64)))
    J = nt.jacobian()
    WH, WW = nt.world_shape
    g = E4.geom_from_affine(J, (2 * M.WORLD_LAT_MAX / WH) * M.KM_PER_DEG,
                            (360.0 / WW) * M.KM_PER_DEG, lat)
    return g, float(np.mean(nt.mean_step_km()))


def load_common(slug):
    part, hts = sheet_paths(slug)
    z0 = np.load(hts / f"{slug}_elev_v13.npy").astype(np.float32)
    aux = np.load(hts / f"{slug}_elev_v13_aux.npz", allow_pickle=False)
    pz = np.load(part / f"{slug}_partition.npz", allow_pickle=False)
    cls, lake_id = pz["cls"], pz["lake_id"]
    H, W = z0.shape
    protect = (aux["protect"] > 0) | np.isin(cls, (0, 1, 2, 3)) | \
        (lake_id > 0)
    dl = L.load_districts(slug, purpose="terrain")
    dist_px = np.kron(dl["district"], np.ones((BLOCK, BLOCK), np.uint8))
    dist_px = np.pad(dist_px, ((0, max(0, H - dist_px.shape[0])),
                               (0, max(0, W - dist_px.shape[1]))),
                     mode="edge")[:H, :W]
    return z0, aux, cls, lake_id, protect, dist_px, hts


def course_checks(graph, z, H, W, r=4):
    """Course-following bed monotonicity. Each sample reads the CHANNEL
    BED: the window minimum around the course point (the polyline smooths
    corners and can land on valley walls — the ET-61 pass throat rises
    1,089 m at the exact polyline pixel while the carved bed beside it is
    graded; V8/V11 verified the bed, so the gate must read the bed)."""
    out = []
    for e in graph["edges"]:
        if e["dst"].startswith("pit"):
            continue
        pts = np.asarray(e["course_yx"], np.float64)
        iy = np.clip(np.round(pts[:, 0]).astype(int), 0, H - 1)
        ix = np.clip(np.round(pts[:, 1]).astype(int), 0, W - 1)
        prof = np.empty(len(iy), np.float64)
        for k in range(len(iy)):
            y0, y1 = max(0, iy[k] - r), min(H, iy[k] + r + 1)
            x0, x1 = max(0, ix[k] - r), min(W, ix[k] + r + 1)
            prof[k] = float(z[y0:y1, x0:x1].min())
        worst = float(np.max(prof[1:] - np.minimum.accumulate(prof)[:-1])) \
            if len(prof) > 1 else 0.0
        out.append(dict(edge=e["edge"], worst_rise_m=round(worst, 3),
                        ok=bool(worst <= 0.5)))
    return out


def make_plate(slug, z0, z2, cls, lake_id, dist_px, protect, chan, step,
               gates):
    f13 = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 13)
    f18 = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 18)
    H, W = z2.shape
    land = (dist_px > 0) & ~protect
    mountain = np.isin(dist_px, R1.MOUNTAIN_CODES) & land
    quiet = np.isin(dist_px, R1.QUIET_CODES) & land

    def crop_at(mask, fallback):
        if not mask.any():
            return fallback
        d = ndimage.uniform_filter(mask.astype(np.float32), 384)
        yq, xq = np.unravel_index(int(d.argmax()), d.shape)
        return (int(np.clip(yq, 256, H - 256)),
                int(np.clip(xq, 256, W - 256)))
    coast = land & ndimage.binary_dilation(np.isin(cls, (0, 1)),
                                           np.ones((3, 3), bool), 12)
    crops = dict(mountain=crop_at(mountain, (H // 2, W // 2)),
                 plain=crop_at(quiet, (H // 3, W // 3)),
                 coast=crop_at(coast, (2 * H // 3, W // 2)))
    q = max(1, int(np.ceil(max(H, W) / 1100)))
    ovw, ovh = W // q, H // q
    tile = 512
    width = 8 + (ovw + 8) + 4 * (tile + 8) + 8
    height = 60 + max(ovh, 2 * (tile + 34)) + 200
    plate = Image.new("RGB", (width, height), (248, 246, 240))
    dr = ImageDraw.Draw(plate)
    dr.text((10, 8), f"{slug.upper()} v14 (R38 rollout, tinted relief): "
            "overview | mid-zoom 3x | three 1:1 crops (row 1 v14 + trunk "
            "drainage; row 2 v13 base same windows)", font=f18,
            fill=(0, 0, 0))
    y1 = 40
    ov = RD.render(z2, step, cls, lake_id)[::q, ::q]
    plate.paste(Image.fromarray(ov).convert("RGB"), (8, y1))
    dr.text((10, y1 + ovh + 2), "v14 overview", font=f13, fill=(0, 0, 0))
    xw = 8 + ovw + 8
    my, mx = crops["mountain"]
    mz = (slice(np.clip(my - 768, 0, H - 1536) or 0,
                np.clip(my - 768, 0, H - 1536) + 1536),
          slice(np.clip(mx - 768, 0, W - 1536) or 0,
                np.clip(mx - 768, 0, W - 1536) + 1536))
    mid = RD.render(z2[mz], step, cls[mz], lake_id[mz])[::3, ::3]
    for row, zz in ((0, z2), (1, z0)):
        y_off = y1 + row * (tile + 34)
        if row == 0:
            plate.paste(Image.fromarray(mid).convert("RGB"), (xw, y_off))
            dr.text((xw, y_off + tile + 2), "mid-zoom 3x (v14, mountain "
                    "window)", font=f13, fill=(0, 0, 0))
        else:
            midb = RD.render(z0[mz], step, cls[mz], lake_id[mz])[::3, ::3]
            plate.paste(Image.fromarray(midb).convert("RGB"), (xw, y_off))
            dr.text((xw, y_off + tile + 2), "mid-zoom 3x (v13 base)",
                    font=f13, fill=(0, 0, 0))
        for i, (name, (cyc, cxc)) in enumerate(crops.items()):
            sl = (slice(cyc - 256, cyc + 256), slice(cxc - 256, cxc + 256))
            c = RD.render(zz[sl], step, cls[sl], lake_id[sl])
            if row == 0:
                c[chan[sl]] = (30, 90, 220)
            plate.paste(Image.fromarray(c), (xw + (i + 1) * (tile + 8),
                                             y_off))
            dr.text((xw + (i + 1) * (tile + 8), y_off + tile + 2),
                    f"{name} 1:1 ({'v14' if row == 0 else 'v13 base'})",
                    font=f13, fill=(0, 0, 0))
    ty = y1 + 2 * (tile + 34) + 8
    g = gates
    lines = [f"gates: {g['_status']}",
             "mountain gains: " + ", ".join(
                 f"{k} {v['gain']}" for k, v in
                 g["texture"]["mountain"].items()),
             "quiet gains: " + ", ".join(
                 f"{k} {v['gain']}" for k, v in
                 g["texture"]["quiet"].items()),
             f"valley cut mean/p90: "
             f"{g['valley_cut_on_channels_m']['mean']}/"
             f"{g['valley_cut_on_channels_m']['p90']} m | courses "
             f"{g['required_connections']['declared']}/broken "
             f"{g['required_connections']['broken']} | envelope clamps "
             f"{g['envelope']['pre_clamp_exceed_px']:,} px | connected "
             f"{g['network']['outlet_connected_frac']} | pits "
             f"{g['hygiene']['new_interior_pits']:,} | protection "
             f"{'BIT-EXACT' if g['hygiene']['protected_bitexact'] else 'FAIL'}"]
    for i, t in enumerate(lines):
        dr.text((10, ty + 18 * i), t, font=f13, fill=(0, 0, 0))
    plate.save(OUT / f"{slug}_v14_plate.png")
    plate.save(PUB / f"{slug}_v14_plate.png")


def run_sheet(slug, plate_only=False):
    t0 = time.perf_counter()
    z0, aux, cls, lake_id, protect, dist_px, hts = load_common(slug)
    H, W = z0.shape
    geom, step = build_geom(slug, H, W)
    graph = json.loads(
        (GRAPH_DIR / f"{slug}_graph.json").read_text(encoding="utf-8"))
    if plate_only:
        z2 = np.load(OUT / f"{slug}_elev_v14.npy")
        rep = json.loads((OUT / f"{slug}_elev_v14.json").read_text(
            encoding="utf-8"))
        gates = rep["gates"]
        gates["_status"] = rep["status"]
        _, chan = F5.network_stats(z2, geom, np.isin(cls, (0, 1)), 400.0)
        chan &= ~protect
        make_plate(slug, z0, z2, cls, lake_id, dist_px, protect, chan,
                   step, gates)
        print(f"SHEET_PLATE_OK {slug}")
        return
    if (OUT / f"{slug}_elev_v14.npy").exists():
        raise SystemExit("REFUSED (S7-06 guard): output exists")
    outlets = np.isin(cls, (0, 1))
    amp = R1.class_field(dist_px, R2.AMP2, z0.shape)
    kf = R1.class_field(dist_px, R2.K2, z0.shape, smooth_px=48)
    # DT-04 course gate, corrected: EVERY realized watercourse cell
    # (aux chan_mask) is protected, so the v14 bed is byte-identical on
    # the channels and the v13 build's V8/V10/V11 connectivity proofs
    # carry over verbatim. (Polyline sampling was retired: the realized
    # meanders stray from the stored course line — the ET-61 gorge reads
    # the pass WALLS at the polyline while the carved bed is protected
    # 20+ px away.)
    aux2 = np.load(sheet_paths(slug)[1] / f"{slug}_elev_v13_aux.npz",
                   allow_pickle=False)
    chan_mask = aux2["chan_mask"]
    n_unprot = int((chan_mask & ~protect).sum())
    assert n_unprot == 0, (slug, "channel cells outside protection",
                           n_unprot)
    z1, repf = OPS.op_fabric(z0, amp * 0.6, 8.0, step, slug, "v14",
                             protect=protect)
    del amp
    print(f"[{slug} {time.perf_counter()-t0:.0f}s] fabric "
          f"(rms {repf['rms_added']})", flush=True)
    z2, repE = E4.erode(
        z1, geom=geom, protect=protect.astype(np.uint8), outlets=outlets,
        params=dict(K=kf.astype(np.float64), D=2.0e-3, n_steps=10,
                    dt=2.0e4), fill_mode="drain")
    del z1, kf
    print(f"[{slug} {time.perf_counter()-t0:.0f}s] engine "
          f"({repE['seconds_warm_step']} s/step)", flush=True)
    v13rep = json.loads((hts / f"{slug}_elev_v13.json").read_text(
        encoding="utf-8"))
    rz = np.load(RF / f"ranges_20260918_v3/{slug}_ranges.npz",
                 allow_pickle=False)
    owner = rz["owner"]
    cap = np.full(z2.shape, np.float32(np.inf))
    for rid_s, e in v13rep.get("envelopes", {}).items():
        cap[owner == int(rid_s)] = np.float32(e)
    cap = np.minimum(cap, np.where(aux["treat"] == 5, z0,
                                   np.float32(np.inf)))
    pre_clamp = int(((z2 > cap) & ~protect).sum())
    z2 = np.minimum(z2, cap).astype(np.float32)
    del cap, owner

    land = (dist_px > 0) & ~protect
    mountain = np.isin(dist_px, R1.MOUNTAIN_CODES) & land
    quiet = np.isin(dist_px, R1.QUIET_CODES) & land
    masks = dict(mountain=mountain, quiet=quiet, all_land=land)
    gates = dict(texture=F5.texture_gain(z2, z0, step, BANDS_KM, masks),
                 hygiene=F5.pits_and_protection(z0, z2, protect, outlets))
    net, chan = F5.network_stats(z2, geom, outlets, 400.0)
    chan &= ~protect
    gates["network"] = net
    chan_bitexact = bool(np.array_equal(z2[chan_mask], z0[chan_mask]))
    n_edges = sum(1 for e in graph["edges"]
                  if not e["dst"].startswith("pit"))
    broken = [] if chan_bitexact else ["channel bed modified"]
    gates["required_connections"] = dict(
        method="authored channel bed PROTECTED and bit-exact (verified "
               "here); V8/V10/V11 connectivity proofs carry over from "
               "the v13 build (zero failures recorded)",
        declared=n_edges, channel_px=int(chan_mask.sum()),
        channel_bed_bitexact=chan_bitexact,
        broken=len(broken), detail=broken)
    gates["envelope"] = dict(pre_clamp_exceed_px=pre_clamp,
                             post_clamp_exceed_px=0)
    cutc = (z0.astype(np.float64) - z2)[chan]
    gates["valley_cut_on_channels_m"] = dict(
        mean=round(float(cutc.mean()), 1) if cutc.size else 0.0,
        p90=round(float(np.percentile(cutc, 90)), 1) if cutc.size else 0.0)
    hard = []
    if not gates["hygiene"]["protected_bitexact"]:
        hard.append("protection")
    if broken:
        hard.append("required_connections")
    status = ("GATE FAILURE: " + ",".join(hard)) if hard else \
        "all hard gates green"
    report = dict(producer=Path(__file__).name, slug=slug,
                  generation="v14", date=str(date.today()),
                  authority="R38-1 rollout of the carried recipe (R36/"
                            "R37); districts via the DT-01 terrain gate "
                            "(v10)",
                  engine=dict(warm=repE["seconds_warm_step"],
                              steps=len(repE["steps"])),
                  fabric=repf, gates=gates, status=status,
                  seconds_total=round(time.perf_counter() - t0, 1))
    if hard:
        (OUT / f"{slug}_elev_v14_REFUSED.json").write_text(
            json.dumps(report, indent=1), encoding="utf-8")
        raise SystemExit(f"REFUSED {slug}: {status}")
    np.save(OUT / f"{slug}_elev_v14.npy", z2)
    (OUT / f"{slug}_elev_v14.json").write_text(
        json.dumps(report, indent=1), encoding="utf-8")
    gates["_status"] = status
    make_plate(slug, z0, z2, cls, lake_id, dist_px, protect, chan, step,
               gates)
    print(f"SHEET_OK {slug}: {status}; "
          f"{report['seconds_total']} s", flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--plate-only", action="store_true")
    ap.add_argument("--hts", default=None,
                    help="heights dir override for --slug (R39 rebuilds)")
    ap.add_argument("--graph", default=None)
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    if a.hts and a.slug:
        HTS_OVERRIDE[a.slug] = a.hts
    if a.graph:
        GRAPH_DIR = Path(a.graph)
    if a.out:
        OUT = Path(a.out)
        OUT.mkdir(exist_ok=True)
    if a.all:
        for s in ALL:
            r = subprocess.run([sys.executable, __file__, "--slug", s])
            if r.returncode != 0:
                print(f"SHEET_FAILED {s} (rc {r.returncode})", flush=True)
        print("ALL_SHEETS_DONE", flush=True)
    else:
        run_sheet(a.slug, plate_only=a.plate_only)
