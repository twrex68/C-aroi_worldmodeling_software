"""OP-STRUCT v1 — structural direction fields (S8 plan Phase 4; handoff
§4.1; audit "shared structure first" rule). Measured from the FROZEN v13
terrain: ridge/fabric orientation as a block-level STRUCTURE TENSOR (audit:
line/tensor representation, never raw angle averaging).

Method, per sheet:
  native elevation gradients -> per-block gradient tensor restricted to
  structure evidence (mountain/hill treatment), metric-corrected by the
  per-block step lengths -> 3x3 evidence-weighted tensor smoothing ->
  ridge orientation (minor eigenvector, mod 180 deg), coherence
  ((l1-l2)/(l1+l2)) and evidence fraction per block. Blocks without
  evidence inherit the nearest measured block on the same landmass
  (source=transferred) - the fabric-transfer rule for quiet hinterlands and
  basin floors (fault trends parallel the adjacent front). Ocean: none.

Known approximation (recorded): orientations live in the scale-corrected
NATIVE frame; on rotated sheets the residual skew is a few degrees.
OP-CARVE consumes fabric LOCALLY (relative orientation), and
`north_offset_deg` per block gives the compass rotation; exact world
bearing is not load-bearing at this stage.

Per-instance aggregates (structure classes D01-D08): tensor-mean
orientation + coherence. Pending-pair evidence (contracts v2, R34-2):
orientation continuity across each pair's boundary band, and the plateau
uplift STEP measured from the v13 `plateau_uplift` field - the built
structural evidence for scarp-vs-ramp (sharp is supported where the step
exceeds 300 m = 2x the R19 hill-variance amplitude, a step ambient
variance cannot explain; basis recorded). D04? pairs stay author-facing:
their plates carry the fabric for the R31 confirmations.

AU: the author-marked triangle (`triangle_rc`) and the Y-system canon note
ride along as DATA (S8 handoff lesson 4 - never re-derive marks).

Outputs (`rf1/opstruct_20260920_v1/`): {slug}_struct.npz (tensor Jxx/Jxy/
Jyy, theta_deg, north_offset_deg, coherence, evidence_frac, source),
{slug}_struct.json (aggregates, pair evidence, provenance),
{slug}_struct_plate.png (orientation whiskers over classes; D04?
highlighted) - published for the author's D04 confirmations.
"""
import hashlib
import json
import sys
from datetime import date
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

PROJECT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PROJECT / "v3_new_world/modeling/scripts"))
import cearoi_native_geom_v1 as G

RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
V7 = RF / "districts_20260920_v7"
REFIT = RF / "c1/refit_drymatched_20260918"
POLN_FIT = RF / "polnaria_20260918_v4/fit2/polnaria_fit.json"
OUT = RF / "opstruct_20260920_v1"
PUB = PROJECT / "Review/overlays and ai output"
BLOCK = 96
EVIDENCE_MIN = 0.05
UPLIFT_STEP_SHARP_M = 300.0     # 2x the R19 hill variance (+/-150 m)
STRUCT_CLASSES = {"D01", "D02", "D03", "D04", "D06", "D07", "D08"}
CLASS_CODE = {1: "D01", 2: "D04", 3: "D05", 4: "D07", 5: "D08", 6: "D09",
              7: "D13", 8: "D15", 9: "D16", 10: "D02", 11: "D03",
              12: "D11", 13: "D12", 14: "D14", 15: "D17", 16: "D06"}


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def block_mean(a, w=None):
    H, W = a.shape
    Hb, Wb = H // BLOCK, W // BLOCK
    aa = a[:Hb * BLOCK, :Wb * BLOCK].reshape(Hb, BLOCK, Wb, BLOCK)
    if w is None:
        return aa.mean(axis=(1, 3))
    ww = w[:Hb * BLOCK, :Wb * BLOCK].reshape(Hb, BLOCK, Wb, BLOCK)
    s = (aa * ww).sum(axis=(1, 3))
    n = ww.sum(axis=(1, 3))
    return np.divide(s, n, out=np.zeros_like(s), where=n > 0), n


def tensor_theta_coh(Jxx, Jxy, Jyy):
    """Ridge orientation (deg, mod 180, from +x axis) and coherence."""
    grad_theta = 0.5 * np.degrees(np.arctan2(2 * Jxy, Jxx - Jyy))
    theta = (grad_theta + 90.0) % 180.0
    tr = Jxx + Jyy
    dif = np.sqrt(((Jxx - Jyy) / 2) ** 2 + Jxy ** 2)
    coh = np.divide(2 * dif, tr, out=np.zeros_like(tr), where=tr > 1e-30)
    return theta, coh


def steps_per_block(slug, lat_blk, Hb, Wb):
    yc = (np.arange(Hb) + 0.5) * BLOCK - 0.5
    xc = (np.arange(Wb) + 0.5) * BLOCK - 0.5
    if slug == "polnaria":
        az = G.PolnariaAzeq.from_json(POLN_FIT)
        yy, xx = np.meshgrid(yc, xc, indexing="ij")
        dy, dx = az.step_km(yy, xx)
        # north = radially outward on the south cap
        north = np.degrees(np.arctan2(-(yy - az.cy), (xx - az.cx)))
        return dy, dx, north % 360.0
    nt = G.NativeTransform.from_json(REFIT / slug / "candidate_transform.json")
    dy, dx = nt.step_km(lat_blk)
    c0, cy, cx = nt.lat_affine()
    # north = direction of increasing latitude in the scale-corrected frame
    ny, nx = cy / np.maximum(dy, 1e-9), cx / np.maximum(dx, 1e-9)
    north = np.degrees(np.arctan2(-ny, nx)) * np.ones_like(lat_blk)
    return dy, dx, north % 360.0


def main():
    OUT.mkdir(exist_ok=True)
    corr = json.loads((RF / "district_author_corrections_v1.json")
                      .read_text(encoding="utf-8"))
    contracts = json.loads((RF / "boundary_contracts_20260920_v2.json")
                           .read_text(encoding="utf-8"))
    slugs = ["alturasia", "arisca_ulthwain", "ela_tarem", "kal_torith",
             "kal_ushar", "karas_guran", "kethara", "lp", "maris",
             "polnaria", "sironia"]
    f14 = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 14)
    f18 = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 18)
    CLASSES_COL = {0: (205, 218, 228), 1: (140, 90, 60), 2: (185, 125, 75),
                   3: (196, 168, 120), 4: (150, 60, 130), 5: (220, 170, 90),
                   6: (188, 208, 150), 7: (110, 170, 200), 8: (90, 130, 170),
                   9: (150, 150, 130), 10: (110, 60, 50), 11: (150, 110, 45),
                   12: (214, 194, 150), 13: (170, 196, 160),
                   14: (60, 150, 150), 15: (205, 215, 120),
                   16: (175, 130, 110)}
    total_pairs = 0
    for slug in slugs:
        if (OUT / f"{slug}_struct.json").exists():
            raise SystemExit("REFUSED (S7-06 guard): output exists")
        hts = RF / ("heights_v13_20260920_v4" if slug == "polnaria"
                    else "heights_v13_20260920_v3")
        elev = np.load(hts / f"{slug}_elev_v13.npy")
        aux = np.load(hts / f"{slug}_elev_v13_aux.npz", allow_pickle=False)
        treat, uplift = aux["treat"], aux["plateau_uplift"]
        z7 = np.load(V7 / f"{slug}_districts.npz", allow_pickle=False)
        d, inst, lat_blk = z7["district"], z7["instance"], \
            z7["lat_blk"].astype(np.float64)
        Hb, Wb = d.shape
        rep7 = json.loads((V7 / f"{slug}_districts.json").read_text(
            encoding="utf-8"))

        gy, gx = np.gradient(elev.astype(np.float32))
        ev = np.isin(treat, (4, 5, 6)).astype(np.float32)   # range/lone/hill
        Jyy_b, n_ev = block_mean((gy * gy).astype(np.float64), ev)
        Jxy_b, _ = block_mean((gy * gx).astype(np.float64), ev)
        Jxx_b, _ = block_mean((gx * gx).astype(np.float64), ev)
        del gy, gx, elev
        ev_frac = n_ev / (BLOCK * BLOCK)
        dy_km, dx_km, north = steps_per_block(slug, lat_blk, Hb, Wb)
        Jyy_b /= np.maximum(dy_km, 1e-9) ** 2
        Jxy_b /= np.maximum(dy_km * dx_km, 1e-18)
        Jxx_b /= np.maximum(dx_km, 1e-9) ** 2
        # evidence-weighted 3x3 tensor smoothing (never angle averaging)
        w = n_ev
        sm = lambda a: ndimage.uniform_filter(a * w, 3) / \
            np.maximum(ndimage.uniform_filter(w, 3), 1e-9)
        Jyy_s, Jxy_s, Jxx_s = sm(Jyy_b), sm(Jxy_b), sm(Jxx_b)
        theta, coh = tensor_theta_coh(Jxx_s, Jxy_s, Jyy_s)

        landb = d > 0
        measured = landb & (ev_frac > EVIDENCE_MIN) & (w > 0)
        source = np.zeros((Hb, Wb), np.uint8)
        source[measured] = 1
        need = landb & ~measured
        if measured.any() and need.any():
            _, (iy, ix) = ndimage.distance_transform_edt(
                ~measured, return_indices=True)
            for arr in (Jyy_s, Jxy_s, Jxx_s):
                arr[need] = arr[iy[need], ix[need]]
            theta, coh = tensor_theta_coh(Jxx_s, Jxy_s, Jyy_s)
            source[need] = 2
        theta_world = (theta - north) % 180.0        # strike vs local north

        uplift_b = block_mean(uplift.astype(np.float64))
        del uplift, treat

        # ---- per-instance aggregates -------------------------------------------
        aggregates = []
        for r in rep7["instances"]:
            if r["class_id"] not in STRUCT_CLASSES:
                continue
            nid = int(r["district_instance_id"].split("E")[-1])
            m = (inst == nid) & (source == 1)
            n_meas = int(m.sum())
            if n_meas:
                t, c = tensor_theta_coh(float(Jxx_s[m].mean()),
                                        float(Jxy_s[m].mean()),
                                        float(Jyy_s[m].mean()))
                t, c = float(t), float(c)
            else:
                t = c = None
            aggregates.append(dict(
                id=r["district_instance_id"], class_id=r["class_id"],
                n_measured_blocks=n_meas,
                theta_native_deg=(round(t, 1) if t is not None else None),
                coherence=(round(c, 3) if c is not None else None),
                fabric_source=("measured" if n_meas else
                               "transferred (nearest structure)")))

        # ---- pending-pair evidence ----------------------------------------------
        pair_ev = []
        nid_of = {r["district_instance_id"]:
                  int(r["district_instance_id"].split("E")[-1])
                  for r in rep7["instances"]}
        for c in contracts["contracts"]:
            if c["sheet"] != slug or c["status"] == "resolved":
                continue
            ua, ub = nid_of[c["a"]], nid_of[c["b"]]
            band_a = (inst == ua) & ndimage.binary_dilation(
                inst == ub, np.ones((3, 3), bool), 1)
            band_b = (inst == ub) & ndimage.binary_dilation(
                inst == ua, np.ones((3, 3), bool), 1)
            if not band_a.any() or not band_b.any():
                continue
            ta, _ = tensor_theta_coh(float(Jxx_s[band_a].mean()),
                                     float(Jxy_s[band_a].mean()),
                                     float(Jyy_s[band_a].mean()))
            tb, _ = tensor_theta_coh(float(Jxx_s[band_b].mean()),
                                     float(Jxy_s[band_b].mean()),
                                     float(Jyy_s[band_b].mean()))
            dth = abs(float(ta) - float(tb)) % 180.0
            dth = min(dth, 180.0 - dth)
            step = abs(float(uplift_b[band_a].mean())
                       - float(uplift_b[band_b].mean()))
            kind = ("fault" if "fault/block" in c["review_category"] else
                    "scarp" if "scarp" in c["review_category"] else "d04")
            if "D04" in (c["class_a"], c["class_b"]):
                kind = "d04"
            rec = ("sharp-scarp-supported" if kind == "scarp"
                   and step >= UPLIFT_STEP_SHARP_M else
                   "ramp" if kind == "scarp" else
                   "fault-trend-available" if kind == "fault" else
                   "author-confirms-at-plate")
            pair_ev.append(dict(
                contract_id=c["contract_id"], a=c["a"], b=c["b"],
                kind=kind,
                orientation_continuity_deg=round(dth, 1),
                boundary_theta_a_deg=round(float(ta), 1),
                boundary_theta_b_deg=round(float(tb), 1),
                uplift_step_m=round(step, 1),
                recommendation=rec,
                basis=(f"sharp iff uplift step >= {UPLIFT_STEP_SHARP_M} m "
                       "= 2x R19 hill variance" if kind == "scarp" else
                       "shared tensor field, boundary-band continuity")))
        total_pairs += len(pair_ev)

        extras = {}
        if slug == "arisca_ulthwain":
            tri = next((rd["triangle_rc"] for rd in
                        corr["region_directives"]
                        if rd["sheet"] == slug and "triangle_rc" in rd), None)
            extras["au_canon_geometry"] = dict(
                triangle_rc=tri,
                note=("Y-shaped collision system with the triangular "
                      "high-plain hinterland inside the arms - CANON for "
                      "the AU structure (R31 addendum 2 / districts v3 "
                      "geometry note); encoded as data, never re-derived"))

        np.savez_compressed(
            OUT / f"{slug}_struct.npz",
            Jxx=Jxx_s.astype(np.float32), Jxy=Jxy_s.astype(np.float32),
            Jyy=Jyy_s.astype(np.float32),
            theta_deg=theta.astype(np.float32),
            theta_vs_north_deg=theta_world.astype(np.float32),
            north_offset_deg=north.astype(np.float32),
            coherence=coh.astype(np.float32),
            evidence_frac=ev_frac.astype(np.float32),
            uplift_blk_m=uplift_b.astype(np.float32), source=source)
        (OUT / f"{slug}_struct.json").write_text(json.dumps(dict(
            producer=Path(__file__).name, slug=slug, date=str(date.today()),
            authority=("Phase 4 OP-STRUCT (R32-2/R34-2): tensor fabric from "
                       "frozen v13; evidence classes treat 4/5/6; "
                       "transfer=nearest measured; skew approximation "
                       "recorded in the script docstring"),
            provenance=dict(
                elev=sha256_file(hts / f"{slug}_elev_v13.npy"),
                aux=sha256_file(hts / f"{slug}_elev_v13_aux.npz"),
                districts_v7=sha256_file(V7 / f"{slug}_districts.npz"),
                contracts_v2=sha256_file(
                    RF / "boundary_contracts_20260920_v2.json")),
            evidence_min_frac=EVIDENCE_MIN,
            uplift_step_sharp_m=UPLIFT_STEP_SHARP_M,
            n_measured_blocks=int((source == 1).sum()),
            n_transferred_blocks=int((source == 2).sum()),
            instance_fabric=aggregates, pending_pair_evidence=pair_ev,
            **extras), indent=1), encoding="utf-8")

        # ---- plate: orientation whiskers over classes ----------------------------
        up = 12
        img = np.zeros((Hb * up, Wb * up, 3), np.uint8)
        for code, col in CLASSES_COL.items():
            img[np.kron(d == code, np.ones((up, up), bool))] = col
        d04 = d == 2
        if d04.any():
            m = np.kron(d04, np.ones((up, up), bool))
            img[m & ~ndimage.binary_erosion(m, iterations=2)] = (255, 0, 0)
        im = Image.fromarray(img)
        dr = ImageDraw.Draw(im)
        for y in range(Hb):
            for x in range(Wb):
                if source[y, x] == 0 or coh[y, x] <= 0.02:
                    continue
                L = up * (0.25 + 0.65 * min(coh[y, x], 1.0)) / 2
                a = np.radians(theta[y, x])
                cxp, cyp = (x + 0.5) * up, (y + 0.5) * up
                dxp, dyp = L * np.cos(a), L * np.sin(a)
                colw = (10, 10, 10) if source[y, x] == 1 else (120, 120, 120)
                dr.line([cxp - dxp, cyp - dyp, cxp + dxp, cyp + dyp],
                        fill=colw, width=1)
        canvas = Image.new("RGB", (Wb * up + 430, max(Hb * up, 300)),
                           (248, 246, 240))
        canvas.paste(im, (0, 0))
        dr = ImageDraw.Draw(canvas)
        lx = Wb * up + 12
        dr.text((lx, 8), f"{slug.upper()} OP-STRUCT v1", font=f18,
                fill=(0, 0, 0))
        for i, t in enumerate([
                "Whiskers = ridge/fabric orientation (structure tensor),",
                "length = coherence. Black = measured (mnt/hill",
                "evidence); gray = transferred from nearest structure.",
                "RED OUTLINE = D04? trellis CANDIDATES - confirm or",
                "correct by ID (R31: D04 decisions arrive with these",
                "plates).",
                f"measured {int((source == 1).sum())} blk / transferred "
                f"{int((source == 2).sum())} blk;",
                f"{len(pair_ev)} pending pairs measured on this sheet."]):
            dr.text((lx, 40 + 19 * i), t, font=f14, fill=(20, 20, 20))
        canvas.save(OUT / f"{slug}_struct_plate.png")
        canvas.save(PUB / f"{slug}_struct_plate_v1.png")
        print(f"OPSTRUCT_OK {slug}: measured {int((source == 1).sum())}, "
              f"transferred {int((source == 2).sum())}, "
              f"{len(pair_ev)} pair evidences, "
              f"{sum(1 for a in aggregates if a['class_id'] == 'D04')} "
              "D04 candidates")
    print(f"OPSTRUCT_V1_OK: pair evidence for {total_pairs} pending "
          "contracts across the world")


if __name__ == "__main__":
    main()
