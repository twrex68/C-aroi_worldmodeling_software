"""S13 W0.5 proof 1 -- the driver's OWN pre-raise formula (l3_mountain_lem_v41.py lines ~2066-2094, the upl_type==1
"fjord plateau" branch) replicated at the design stations, to compare the MEASURED attenuation (control-minus-baseline
at the lem_start stage, divided by the z_start_edit design delta) against the formula's PREDICTED (1 - q1).

This does not re-run the driver. It recomputes q1(y,x) with the exact same inputs the driver reads (the cls partition,
the uplift field's upl_peak/u_shape/upl_type, the sheet geometry, and the SAME deterministic noise calls through
cearoi_noise_v1), using the two z_start fields (control=field_edited, baseline=RF original) only as the zs0 term in
pre = zs0 + max(upeak-zs0,0)*q1. upl_peak and the noise/geometry terms are IDENTICAL between control and baseline
(verified: field_edited's upl_peak == the RF field's upl_peak, bit-exact; only z_start differs) so q1 itself does not
depend on which run we are in.

NOT reproduced here (reported separately as a caveat, not folded into "predicted"): the v28 --fjord-detail start-relief
add-on. It is confirmed a no-op for this run's actual flags (--fjord-detail-set 'rel=24:0;kvar=0;peakfit=1;t=50' -- the
single rel term carries fraction 0, so rel28 stays exactly 0 and the where(mfd, max(zs_old28+raise28*0, zs0), zs)
line is a no-op given zs_old28 >= zs0 always after the raise; kvar=0 so the erodibility multiplier kmul28 stays 1.0
too); it only changes T_my[1] (the simulated time for family upl_type==1), not any z_start value. family-roughness,
plateau-hill-ceiling/base-fit, hill-headroom etc. run AFTER this pre-raise and are not part of the q1 prediction either
-- they are why "measured" can differ from "predicted (1-q1)" at the later lem_start/raw/fitted stages, and the
script reports both numbers rather than assuming they must agree.
"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

SCRIPTS = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
sys.path.insert(0, str(SCRIPTS))
import cearoi_noise_v1 as NZ          # noqa: E402
import cearoi_s12_sheet_geom_v2 as SGEO  # noqa: E402  (the SAME module the driver imports as SGEO)

HERE = Path(__file__).parent
SLUG = "ela_tarem"

# ---- constants copied verbatim from l3_mountain_lem_v41.py (lines 243-252) -----------------------------------------
UPL_Q0 = {1: 0.95, 2: 0.75}
FJ_R_FAST_KM, FJ_R_SLOW_KM, FJ_BETA = 4.0, 40.0, 0.2
FJ_NOISE = ((25.0, 0.25), (8.0, 0.012))
FJ_WARP_BIG = (60.0, 0.30)

y0w, x0w, H, W = 6556, 2365, 1297, 1968
y1w, x1w = y0w + H, x0w + W
sw = (slice(y0w, y1w), slice(x0w, x1w))

F_base = np.load(RF / "uplift_field_20261003_m1_ela_tarem" / f"{SLUG}_uplift_field.npz")
F_ctrl = np.load(HERE / "field_edited" / f"{SLUG}_uplift_field.npz")
P = np.load(RF / "partition_20260925_v17e_ela_tarem" / f"{SLUG}_partition.npz")

Hf, Wf = F_base["u_shape"].shape
assert F_ctrl["u_shape"].shape == (Hf, Wf)

nt = SGEO.sheet_geom(SLUG, Hf, Wf)
assert nt.kind == "affine", "this script only replicates the affine-sheet branch of geom_rows"
step = float(np.mean(nt.mean_step_km()))

upl = F_base["upl_type"][sw]
upeak = F_base["upl_peak"][sw].astype(np.float64)
zs0_base = F_base["z_start"][sw].astype(np.float64)
zs0_ctrl = F_ctrl["z_start"][sw].astype(np.float64)
cls = P["cls"][sw]

# sanity: confirm upl_peak really is identical between the control's edited field copy and the RF baseline field
assert np.array_equal(F_base["upl_peak"], F_ctrl["upl_peak"]), "upl_peak differs between control/baseline fields -- q1 prediction assumption broken"

m1 = (upl == 1)
print("m1 (upl_type==1, fjord plateau) px in window:", int(m1.sum()), "/", H * W)

# ---- replicate lines 2070-2092 of l3_mountain_lem_v41.py exactly -----------------------------------------------------
wat_ = np.isin(cls, (0, 1, 2))
_, (wy_, wx_) = ndimage.distance_transform_edt(~wat_, return_indices=True)
g_r = nt.geom_rows(np.arange(H) + y0w, x0w + W / 2.0, np.arange(x0w, x0w + W, dtype=np.float64))
sy_ = np.hypot(np.asarray(g_r["gyy"], np.float64), np.asarray(g_r["gxy"], np.float64))
sx_ = np.hypot(np.asarray(g_r["gyx"], np.float64), np.asarray(g_r["gxx"], np.float64))
Yr = np.arange(H)[:, None]
dw_ = np.hypot((Yr - wy_) * sy_, (np.arange(W)[None, :] - wx_) * sx_)
del wy_, wx_

nzs_ = []
for sc_km, amp in FJ_NOISE:
    f_ = NZ.value_noise((Hf, Wf), max(2.0, sc_km / step), SLUG, "lem_v12", "fjord_plateau", int(sc_km), octaves=3)[sw].astype(np.float32)
    nzs_.append(amp * np.clip((f_ - f_.mean()) / max(float(f_.std()), 1e-9), -2.5, 2.5))
wbig_ = FJ_WARP_BIG
if wbig_[1] > 0:
    fb_ = NZ.value_noise((Hf, Wf), max(2.0, wbig_[0] / step), SLUG, "lem_v12", "fjord_plateau_big", int(wbig_[0]), octaves=2)[sw].astype(np.float32)
    nzs_[0] = nzs_[0] + wbig_[1] * np.clip((fb_ - fb_.mean()) / max(float(fb_.std()), 1e-9), -2.5, 2.5)
    del fb_
dw_ = dw_ * np.maximum(1.0 + nzs_[0], 0.2)
rr_ = (1 - FJ_BETA) * (1 - np.exp(-dw_ / FJ_R_FAST_KM)) + FJ_BETA * (1 - np.exp(-dw_ / FJ_R_SLOW_KM))
nz_ = nzs_[1]
st_ = ndimage.gaussian_filter(np.isin(cls, (5, 6)).astype(np.float32), max(1.0, 15.0 / step))
st_ = st_ / max(float(st_.max()), 1e-6)
q1 = np.clip(UPL_Q0[1] * rr_ * (1.0 + nz_) + 0.05 * st_, 0.0, 1.0)

pre_ctrl = zs0_ctrl + np.maximum(upeak - zs0_ctrl, 0.0) * q1
pre_base = zs0_base + np.maximum(upeak - zs0_base, 0.0) * q1

# ---- sample at the design stations (reuse measure_survival's FEATS/design/station geometry) ------------------------
sys.path.insert(0, str(HERE))
import measure_survival as MS  # noqa: E402  (module-level setup only; guarded main())

report = {"note": Path(__file__).name, "upl_q0_1": UPL_Q0[1], "stations": {}}
for feat_id, info in MS.FEATS.items():
    cy, cx = info["cy"], info["cx"]
    frac = info["frac"]
    for st in MS.stations_of(feat_id):
        idx = MS.nearest_dense_idx(frac, st["frac"])
        gy, gx = float(cy[idx]), float(cx[idx])
        iy, ix = int(round(gy)) - y0w, int(round(gx)) - x0w
        iy = min(max(iy, 0), H - 1); ix = min(max(ix, 0), W - 1)
        design_delta_here = MS.canvas_value_at(MS.delta_design_canvas, gy, gx)
        q1_here = float(q1[iy, ix])
        upl_here = int(upl[iy, ix])
        upeak_here = float(upeak[iy, ix])
        zc_here = float(zs0_ctrl[iy, ix]); zb_here = float(zs0_base[iy, ix])
        raised_ctrl = upeak_here > zc_here
        raised_base = upeak_here > zb_here
        pred_pre_ctrl = float(pre_ctrl[iy, ix]); pred_pre_base = float(pre_base[iy, ix])
        pred_delta = pred_pre_ctrl - pred_pre_base
        pred_retained_frac_of_design = (pred_delta / design_delta_here) if abs(design_delta_here) > 1e-6 else None
        report["stations"][f"{feat_id}:{st['label']}"] = dict(
            y=gy, x=gx, upl_type_here=upl_here, q1_predicted=q1_here, one_minus_q1=1.0 - q1_here,
            upeak_m=upeak_here, zs0_control_m=zc_here, zs0_baseline_m=zb_here,
            raised_regime_control=bool(raised_ctrl), raised_regime_baseline=bool(raised_base),
            design_delta_z_start_m=design_delta_here,
            predicted_pre_raise_control_m=pred_pre_ctrl, predicted_pre_raise_baseline_m=pred_pre_base,
            predicted_delta_pre_raise_m=pred_delta,
            predicted_retained_pct_of_design=(100.0 * pred_retained_frac_of_design) if pred_retained_frac_of_design is not None else None,
        )

out_path = HERE / "q1_prediction.json"
out_path.write_text(json.dumps(report, indent=1), encoding="utf-8")
print("wrote", out_path)
print(json.dumps(report, indent=1))
