"""S13 builder (driver v42, plan r2 Sec4.1a): patch l3_mountain_lem_v41.py -> l3_mountain_lem_v42.py with the
--control / --control-set hook, via targeted text replacements (each verified to hit the source exactly once).
Writes ONLY into this workspace. Reads v41 from MOD/scripts (read-only).
"""
import hashlib
import sys
from pathlib import Path

SRC = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts\l3_mountain_lem_v41.py")
OUT = Path(__file__).parent / "l3_mountain_lem_v42.py"

src = SRC.read_text(encoding="utf-8")
orig_sha = hashlib.sha256(src.encode("utf-8")).hexdigest()
print("v41 source sha256:", orig_sha, "bytes:", len(src.encode("utf-8")))


def patch(text, old, new, label):
    n = text.count(old)
    if n != 1:
        raise SystemExit(f"REFUSED: anchor for {label!r} matched {n} times (need exactly 1)")
    return text.replace(old, new, 1)


# ---------------------------------------------------------------------------------------------------------------
# P0: docstring changelog entry (prepended before the current top entry)
# ---------------------------------------------------------------------------------------------------------------
OLD_P0 = "v39 (2026-10-02, Sonnet 5 builder; R123-4, S1, audit F104): --erod-bands gains a LOCAL per-pixel"
NEW_P0 = '''v42 (2026-10-04, Sonnet 5 builder; S13 plan r2 Sec4.1a, proof 1 b1a75d1f...): --control <npz> + --control-set
-- A DESIGNED TRUNK/TRIBUTARY/DIVIDE CARRIED THROUGH THE REGIME, not laid on z_start (proof 1 showed a z_start-only
edit is destroyed: the type-1 pre-raise discards 78-94% of it inland, the transient growth replaces most of the
rest, drift 0.5-12 km, rescale x0.01-3.7 with sign flips). The control npz (proof 1's control_design.npz schema:
canvas_y0/x0/h/w in sheet-native px, valley_weight, divide_weight, excluded_mask, delta_z_start, trunk/trib/divide
centre_y/x/frac) drives, on cells it reaches that are not protect/water/range/lone (excluded_mask, re-checked
against this window's own protect/cls): (a) PERSISTENT forcing threaded through every tile job from before any
tiling (folded into km/accf like --erod-bands, per the v38 extension point) -- K x (1 + (kmult-1).valley_weight),
K x (1 - (1-kdiv).divide_weight) on divides, acc_crit_km2 x (1 - (1-accx).valley_weight) -- plus, applied once
AFTER the transient pre-raise and the family-roughness relief (so it is the last word on the model's start), the
start elevation corrected by the design's own depth/rise profile (|delta_z_start| x valley_weight lowering, read
from a snapshot of v41's own pre-raise taken first so the correction is relative to what v41 would have started
there, not to z_start -- Sec4.1a's "corridor_target = the pre-raised surface minus the design depth"); (b) POST-
MODEL (v38 extension point: before the gate block, tile signature untouched for this part), the valley corridor
re-imposed as a MINIMUM envelope (corridor_bed = the same pre-raise snapshot minus the same depth profile,
floor_tol_m above it; only ever lowers; the lowering tapers with valley_weight and the footprint it is considered
over widens with wall_blend, approximating "blended walls over wall_blend x the local width" without a separate
width measurement) -- the brief's text names no symmetric divide backstop, so divide retention here is (a) alone;
(c) <out>/control_report.json: per nominal station (frac 0/0.5/1 along each of trunk/trib/divide) the retained
depth/rise after (a) [zs] and after (b) [z] relative to the pre-raise snapshot, the K/acc_crit ranges actually
applied, and the re-impose volume -- a self-contained diagnostic of the design against ITSELF (width/offset by
cross-section, and the control-vs-an-external-baseline acceptance numbers, are the builder workspace's own
separate measurement against a saved baseline generation's outputs, not this file). Tiles the control footprint
reaches re-roll ('|ctrl42:...'); every other tile resumes bit-for-bit. Flag off (no --control) == v41 bit-exact
(--control-set alone is refused). Every numeric default in --control-set is [PROPOSED] (plan r2 Sec4.1a); nothing
here relaxes a gate or decides a ADQ the author has not ruled.
v39 (2026-10-02, Sonnet 5 builder; R123-4, S1, audit F104): --erod-bands gains a LOCAL per-pixel'''
src = patch(src, OLD_P0, NEW_P0, "P0 docstring")

# ---------------------------------------------------------------------------------------------------------------
# P1: new CLI flags
# ---------------------------------------------------------------------------------------------------------------
OLD_P1 = '''    ap.add_argument("--fit-texture-preserve", nargs="?", const="", default=None, help="v38 (R123-4, tier-1): post-model, restore the raw high-pass texture at the fitted envelope amplitude on the upland/fjord-upland fitted cells (heights/relief envelope unchanged); optional SET 'env=10;types=1,2' (off = v37; the tile signature is unchanged)")
    a = ap.parse_args()'''
NEW_P1 = '''    ap.add_argument("--fit-texture-preserve", nargs="?", const="", default=None, help="v38 (R123-4, tier-1): post-model, restore the raw high-pass texture at the fitted envelope amplitude on the upland/fjord-upland fitted cells (heights/relief envelope unchanged); optional SET 'env=10;types=1,2' (off = v37; the tile signature is unchanged)")
    ap.add_argument("--control", default=None, help="v42 (S13 plan r2 Sec4.1a): a control npz (proof-1 control_design.npz schema) carries a designed trunk/tributary/divide THROUGH the transient regime: (a) persistent K/acc_crit_km2 forcing + a corrected pre-raise start, (b) a post-fit minimum-envelope re-imposition on the valley corridor; writes <out>/control_report.json (off = v41 bit-exact)")
    ap.add_argument("--control-set", default="", help="v42: overrides 'kmult=2.0;accx=0.25;kdiv=0.7;floor_tol_m=50;wall_blend=2.0' (every default [PROPOSED]; needs --control)")
    a = ap.parse_args()'''
src = patch(src, OLD_P1, NEW_P1, "P1 argparse")

# ---------------------------------------------------------------------------------------------------------------
# P2: refuse a bad --control-set / parse it before any work
# ---------------------------------------------------------------------------------------------------------------
OLD_P2 = '''    if fjd_cfg is not None and fjd_cfg['t'] > 0 and any(q_.split(':')[0].strip() == '1' for q_ in a.upl_t.split(',') if q_.strip()):
        raise SystemExit("REFUSED v29: the fjord time is given twice (--fjord-detail-set t=... and --upl-t 1:...); use one")
    slug, out = a.slug, Path(a.out)'''
NEW_P2 = '''    if fjd_cfg is not None and fjd_cfg['t'] > 0 and any(q_.split(':')[0].strip() == '1' for q_ in a.upl_t.split(',') if q_.strip()):
        raise SystemExit("REFUSED v29: the fjord time is given twice (--fjord-detail-set t=... and --upl-t 1:...); use one")
    if a.control_set and not a.control:
        raise SystemExit("REFUSED v42: --control-set needs --control <npz>")
    ctrl_cfg = parse_control_set(a.control_set) if a.control else None     # v42: refuse a bad set before any work
    slug, out = a.slug, Path(a.out)'''
src = patch(src, OLD_P2, NEW_P2, "P2 refuse+parse control-set")

# ---------------------------------------------------------------------------------------------------------------
# P3: new helper functions (parse_control_set, load_control_v42), following _parse_ftp
# ---------------------------------------------------------------------------------------------------------------
OLD_P3 = '''    return cfg


def erod_band_field(shape, step_km, relief, mask, slug, kvar=0.9, along_km=28.0, across_km=4.5):'''
NEW_P3 = '''    return cfg


def parse_control_set(spec):
    """v42 (S13 plan r2 Sec4.1a): the --control-set SET 'kmult=<K mult on valley>;accx=<acc_crit_km2 mult on
    valley>;kdiv=<K mult on divide>;floor_tol_m=<m>;wall_blend=<widths>'. Every default is [PROPOSED] (the plan
    names kmult 1.5-2 [sic 1.5-3], accx 0.25; kdiv/floor_tol_m/wall_blend are this builder's own proposal, same
    status). kmult/kdiv/accx are the PERSISTENT, through-the-run multipliers on the control footprint (mechanism
    a); floor_tol_m/wall_blend govern the POST-FIT minimum-envelope re-imposition on the valley corridor only
    (mechanism b). Refuses an unknown key (no silent typo)."""
    cfg = dict(kmult=2.0, accx=0.25, kdiv=0.7, floor_tol_m=50.0, wall_blend=2.0)
    for part in (spec or '').split(';'):
        part = part.strip()
        if not part:
            continue
        k, v = part.split('=')
        k = k.strip()
        if k not in cfg:
            raise SystemExit(f"REFUSED v42: unknown --control-set key {k!r}")
        cfg[k] = float(v)
    return cfg


def load_control_v42(path, y0w, x0w, H, W):
    """v42: load the control npz (proof-1's control_design.npz schema) and place its small 'canvas' (sheet-native
    pixel offsets canvas_y0/x0, extent canvas_h/w) into THIS window's own (H, W) frame; cells outside the
    intersection of the canvas and the window are left at 0.0 / False. Returns window-shaped float32
    valley_weight, divide_weight, bool excluded_mask, float32 delta_z_start, the open npz (for the centreline /
    station arrays used by control_report.json) and the canvas bbox / intersection size (for the report)."""
    cd = np.load(path)
    cy0, cx0 = int(cd["canvas_y0"]), int(cd["canvas_x0"])
    ch, cw = int(cd["canvas_h"]), int(cd["canvas_w"])
    vw = np.zeros((H, W), np.float32); dw = np.zeros((H, W), np.float32)
    ex = np.zeros((H, W), bool); dz = np.zeros((H, W), np.float32)
    iy0 = max(cy0, y0w); iy1 = min(cy0 + ch, y0w + H)      # intersect the canvas with this window, both in
    ix0 = max(cx0, x0w); ix1 = min(cx0 + cw, x0w + W)      # sheet-native pixel coordinates
    if iy1 > iy0 and ix1 > ix0:
        sy0, sy1 = iy0 - cy0, iy1 - cy0; sx0, sx1 = ix0 - cx0, ix1 - cx0     # into the canvas arrays
        wy0, wy1 = iy0 - y0w, iy1 - y0w; wx0, wx1 = ix0 - x0w, ix1 - x0w     # into this window's (H, W)
        vw[wy0:wy1, wx0:wx1] = cd["valley_weight"][sy0:sy1, sx0:sx1]
        dw[wy0:wy1, wx0:wx1] = cd["divide_weight"][sy0:sy1, sx0:sx1]
        ex[wy0:wy1, wx0:wx1] = cd["excluded_mask"][sy0:sy1, sx0:sx1]
        dz[wy0:wy1, wx0:wx1] = cd["delta_z_start"][sy0:sy1, sx0:sx1]
    return dict(valley_weight=vw, divide_weight=dw, excluded_mask=ex, delta_z_start=dz, npz=cd,
                canvas_bbox_native_yxhw=[cy0, cx0, ch, cw],
                intersect_px=int(max(0, iy1 - iy0) * max(0, ix1 - ix0)))


def erod_band_field(shape, step_km, relief, mask, slug, kvar=0.9, along_km=28.0, across_km=4.5):'''
src = patch(src, OLD_P3, NEW_P3, "P3 helper functions")

# ---------------------------------------------------------------------------------------------------------------
# P4: load the control + fold K/acc_crit_km2 forcing in BEFORE any tiling (v38 extension point: "GROWTH" flags)
# ---------------------------------------------------------------------------------------------------------------
OLD_P4 = '''    z_rec = np.load(RF / part / f"{slug}_elev_feathered.npy")[sw].astype(np.float32)
    # v34: the sheet geometry through the adapter'''
NEW_P4 = '''    z_rec = np.load(RF / part / f"{slug}_elev_feathered.npy")[sw].astype(np.float32)
    # ---- v42 (S13 plan r2 Sec4.1a): THE CONTROL HOOK, part 1 (mechanism a, GROWTH). Loaded and folded into
    # km/accf here, before any pre-raise / tiling / fit code touches them (the v38 extension point's own rule:
    # "fold its field into an existing per-tile input ... in main() BEFORE the tiles are built"), so every
    # downstream consumer -- the transient pre-raise's own math, every tile job's erode() call, every later group
    # fit -- sees the SAME forced km/accf without further patching. The zs correction (also mechanism a) and the
    # post-fit minimum-envelope re-imposition (mechanism b) are applied later, at their own v38-convention points.
    ctrl_rep = None; ctrl_valley_w = None; ctrl_divide_w = None; ctrl_excl = None; ctrl_delta = None
    ctrl_aff = None; ctrl_sig = ''; ctrl_pre_snapshot = None; ctrl_depth_profile = None; ctrl_rise_profile = None
    ctrl_npz_info = None
    if a.control:
        _c42 = load_control_v42(a.control, y0w, x0w, H, W)
        ctrl_npz_info = _c42
        ctrl_valley_w = _c42["valley_weight"]; ctrl_divide_w = _c42["divide_weight"]; ctrl_delta = _c42["delta_z_start"]
        # never touch protect/water/stamp cells: the npz's own exclusion OR this window's own protect/cls re-check
        ctrl_excl = _c42["excluded_mask"] | prot.astype(bool) | np.isin(cls, (0, 1, 2, 4, 5))
        ctrl_valley_w = np.where(ctrl_excl, 0.0, ctrl_valley_w).astype(np.float32)
        ctrl_divide_w = np.where(ctrl_excl, 0.0, ctrl_divide_w).astype(np.float32)
        ctrl_aff = (ctrl_valley_w > 0) | (ctrl_divide_w > 0)
        km_before42 = np.array(km, np.float32)
        km = (np.array(km, np.float32) * (1.0 + (ctrl_cfg['kmult'] - 1.0) * ctrl_valley_w)
              * (1.0 - (1.0 - ctrl_cfg['kdiv']) * ctrl_divide_w)).astype(np.float32)
        accf_before42 = np.array(accf, np.float32)
        accf = (np.array(accf, np.float32) * (1.0 - (1.0 - ctrl_cfg['accx']) * ctrl_valley_w)).astype(np.float32)
        ctrl_sig = '|ctrl42:' + json.dumps(dict(cfg=ctrl_cfg, canvas=_c42["canvas_bbox_native_yxhw"]), sort_keys=True)
        ctrl_rep = dict(enabled=True, npz=str(Path(a.control).resolve()), set=ctrl_cfg,
                         canvas_bbox_native_yxhw=_c42["canvas_bbox_native_yxhw"], intersect_px=_c42["intersect_px"],
                         valley_px=int((ctrl_valley_w > 0).sum()), divide_px=int((ctrl_divide_w > 0).sum()),
                         excluded_px_window=int(ctrl_excl.sum()),
                         k_mult_applied_on_valley_p10_p50_p90=([round(float(np.percentile((km / np.maximum(km_before42, 1e-9))[ctrl_valley_w > 0], q_)), 4) for q_ in (10, 50, 90)] if (ctrl_valley_w > 0).any() else None),
                         k_mult_applied_on_divide_p10_p50_p90=([round(float(np.percentile((km / np.maximum(km_before42, 1e-9))[ctrl_divide_w > 0], q_)), 4) for q_ in (10, 50, 90)] if (ctrl_divide_w > 0).any() else None),
                         acc_crit_before_on_valley_p10_p50_p90=([round(float(np.percentile(accf_before42[ctrl_valley_w > 0], q_)), 3) for q_ in (10, 50, 90)] if (ctrl_valley_w > 0).any() else None),
                         acc_crit_applied_on_valley_p10_p50_p90=([round(float(np.percentile(accf[ctrl_valley_w > 0], q_)), 3) for q_ in (10, 50, 90)] if (ctrl_valley_w > 0).any() else None))
        del km_before42, accf_before42
        print('v42 control hook (mechanism a, K/acc_crit forcing):', {k_: v_ for k_, v_ in ctrl_rep.items() if k_ != 'npz'}, flush=True)
    # v34: the sheet geometry through the adapter'''
src = patch(src, OLD_P4, NEW_P4, "P4 control load + K/acc forcing")

# ---------------------------------------------------------------------------------------------------------------
# P5: the pre-raise start correction (mechanism a, continued) -- last word on zs, after the transient block AND
# the family-roughness relief
# ---------------------------------------------------------------------------------------------------------------
OLD_P5 = """    print('v12 family roughness:', fam_rough_rep, flush=True)"""
NEW_P5 = """    print('v12 family roughness:', fam_rough_rep, flush=True)
    # ---- v42 (S13 plan r2 Sec4.1a): THE CONTROL HOOK, part 2 (mechanism a, the pre-raise correction). Applied
    # here -- after the transient pre-raise AND the family-roughness seeded relief, both of which can move zs
    # within the control footprint -- so it is the LAST word on the model's start elevation for control cells, and
    # is taken RELATIVE to whatever v41 would otherwise have started them at (ctrl_pre_snapshot), not to z_start
    # (Sec4.1a: "corridor_target = the pre-raised surface minus the design depth"). A valley cell is LOWERED by
    # |delta_z_start| x valley_weight; a divide cell is RAISED by delta_z_start x divide_weight (delta_z_start is
    # already >= 0 there). delta_z_start already carries one factor of the design's own raised-cosine weight (the
    # rasterizer's w(d)), so this re-weights it a second time: a deliberately steeper taper toward the corridor
    # edge (the two weightings agree at the centreline, w=1), not a double-count of the centreline depth itself.
    # Unconditional on UM (robust even where the design footprint falls outside any transient-upland cell).
    if a.control and ctrl_aff is not None and ctrl_aff.any():
        ctrl_pre_snapshot = zs.astype(np.float64).copy()
        ctrl_depth_profile = np.abs(ctrl_delta.astype(np.float64)) * ctrl_valley_w.astype(np.float64)
        ctrl_rise_profile = ctrl_delta.astype(np.float64) * ctrl_divide_w.astype(np.float64)
        zsf64 = zs.astype(np.float64)
        zsf64 = np.where(ctrl_valley_w > 0, zsf64 - ctrl_depth_profile, zsf64)
        zsf64 = np.where(ctrl_divide_w > 0, zsf64 + ctrl_rise_profile, zsf64)
        if np.isfinite(ceil).any():     # never raise a divide above its cell's own ceiling
            zsf64 = np.minimum(zsf64, np.where(np.isfinite(ceil), ceil - 1.0, zsf64))
        zs = zsf64.astype(np.float32)
        del zsf64
        ctrl_rep['pre_raise_correction_m'] = dict(
            valley_lowering_p50_p90_max=([round(float(np.percentile(ctrl_depth_profile[ctrl_valley_w > 0], q_)), 1) for q_ in (50, 90)] + [round(float(ctrl_depth_profile[ctrl_valley_w > 0].max()), 1)] if (ctrl_valley_w > 0).any() else None),
            divide_rise_p50_p90_max=([round(float(np.percentile(ctrl_rise_profile[ctrl_divide_w > 0], q_)), 1) for q_ in (50, 90)] + [round(float(ctrl_rise_profile[ctrl_divide_w > 0].max()), 1)] if (ctrl_divide_w > 0).any() else None))
        print('v42 control hook (mechanism a, pre-raise correction):', ctrl_rep['pre_raise_correction_m'], flush=True)"""
src = patch(src, OLD_P5, NEW_P5, "P5 zs pre-raise correction")

# ---------------------------------------------------------------------------------------------------------------
# P6: tile signature -- a tile the control footprint reaches re-rolls; the rest resume (v38 convention)
# ---------------------------------------------------------------------------------------------------------------
OLD_P6 = """        if hh_uaff is not None and hh_uaff[y0_:y1_, x0_:x1_].any():
            s_ = s_ + hh_sig      # v32 (1): a tile holding a hill-kind cell whose run uplift the widened peak changed re-rolls (the rest resume)
        if iso33_plan[ti_]['axis']:"""
NEW_P6 = """        if hh_uaff is not None and hh_uaff[y0_:y1_, x0_:x1_].any():
            s_ = s_ + hh_sig      # v32 (1): a tile holding a hill-kind cell whose run uplift the widened peak changed re-rolls (the rest resume)
        if ctrl_aff is not None and ctrl_aff[y0_:y1_, x0_:x1_].any():
            s_ = s_ + ctrl_sig    # v42: a tile holding a control-forced cell (persistent K/acc_crit, corrected start) re-rolls (the rest resume)
        if iso33_plan[ti_]['axis']:"""
src = patch(src, OLD_P6, NEW_P6, "P6 sig_of control suffix")

# ---------------------------------------------------------------------------------------------------------------
# P7: the post-fit minimum-envelope re-imposition (mechanism b) -- v38 extension point: "apply it in main() just
# before the gate block and the _lem.npy save, and DO NOT touch the tile signature"
# ---------------------------------------------------------------------------------------------------------------
OLD_P7 = """            print('v38 fit-texture-preserve (R123-4):', ftp_rep, flush=True)
    # ---- gates and metrics"""
NEW_P7 = """            print('v38 fit-texture-preserve (R123-4):', ftp_rep, flush=True)
    # ---- v42 (S13 plan r2 Sec4.1a): THE CONTROL HOOK, part 3 (mechanism b, POST-MODEL -- v38 extension point:
    # applied just before the gate block, tile signature NOT touched). Re-imposes the valley corridor as a MINIMUM
    # envelope: corridor_bed = the mechanism-(a) pre-raise SNAPSHOT (what v41 would have started the cell at with
    # no control) minus the same depth profile -- "the design's bed on the FINAL intended surface ... from the
    # saved pre-raise rather than z_start" (Sec4.1a) -- plus floor_tol_m of slack. Only ever LOWERS z; the amount
    # lowered tapers with valley_weight (0 at the nominal corridor edge) and the footprint even CONSIDERED for it
    # widens as wall_blend grows (a wider wall_blend reaches further out toward the edge before the taper reaches
    # 0 -- "blended walls over wall_blend x the local width" approximated through the design's own raised-cosine
    # weight rather than a separately measured local width). The plan's Sec4.1a text names no symmetric backstop
    # for the divide; divide retention after the fits here rests on mechanism (a) alone. Every stat needed for
    # control_report.json is kept in ctrl_rep / ctrl_reimpose; nothing here can raise a cell or move the ceiling.
    ctrl_reimpose = None
    if a.control and ctrl_pre_snapshot is not None:
        corridor_bed = ctrl_pre_snapshot - ctrl_depth_profile
        floor42 = corridor_bed + ctrl_cfg['floor_tol_m']
        thresh42 = 0.6 / max(ctrl_cfg['wall_blend'], 1e-6)
        consider42 = (ctrl_valley_w > thresh42) & ~ctrl_excl
        blend42 = np.clip(ctrl_valley_w / 0.6, 0.0, 1.0)
        z64_42 = z.astype(np.float64)
        over42 = consider42 & (z64_42 > floor42)
        lowering42 = np.where(over42, (z64_42 - floor42) * blend42, 0.0)
        z64_42 = z64_42 - lowering42
        z = z64_42.astype(np.float32)
        vol_m3_42 = 0.0
        if over42.any():
            cell_km2_42 = step * step     # [PROPOSED] a flat step x step cell area for the volume estimate (a nominal
            vol_m3_42 = float(lowering42[over42].sum()) * cell_km2_42 * 1.0e6   # area, not the per-row anisotropic metric)
        ctrl_reimpose = dict(considered_px=int(consider42.sum()), lowered_px=int(over42.sum()),
                             lowering_m_p50_p90_max=([round(float(np.percentile(lowering42[over42], q_)), 2) for q_ in (50, 90)] + [round(float(lowering42[over42].max()), 2)] if over42.any() else [0.0, 0.0, 0.0]),
                             volume_m3_lowered=round(vol_m3_42, 1), floor_tol_m=ctrl_cfg['floor_tol_m'], wall_blend=ctrl_cfg['wall_blend'])
        if ctrl_rep is not None:
            ctrl_rep['post_fit_reimpose'] = ctrl_reimpose
        print('v42 control hook (mechanism b, post-fit re-impose):', ctrl_reimpose, flush=True)
        del corridor_bed, floor42, thresh42, consider42, blend42, z64_42, over42, lowering42, vol_m3_42
    # ---- gates and metrics"""
src = patch(src, OLD_P7, NEW_P7, "P7 post-fit re-imposition")

# ---------------------------------------------------------------------------------------------------------------
# P8: report.json gains the control section
# ---------------------------------------------------------------------------------------------------------------
OLD_P8 = "**({'fit_texture_preserve_v38': ftp_rep} if ftp_rep is not None else {}), gates=g, all_green=all(g.values()), tile_ledger=ledger)"
NEW_P8 = "**({'fit_texture_preserve_v38': ftp_rep} if ftp_rep is not None else {}), **({'control_v42': ctrl_rep} if ctrl_rep is not None else {}), gates=g, all_green=all(g.values()), tile_ledger=ledger)"
src = patch(src, OLD_P8, NEW_P8, "P8 report dict control key")

# ---------------------------------------------------------------------------------------------------------------
# P9: write <out>/control_report.json (mechanism c)
# ---------------------------------------------------------------------------------------------------------------
OLD_P9 = '''    (out / "report.json").write_text(json.dumps(report, indent=1), encoding="utf-8")'''
NEW_P9 = '''    (out / "report.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
    if a.control:
        # ---- v42 (S13 plan r2 Sec4.1a mechanism c): control_report.json -- per NOMINAL station (frac 0 / 0.5 / 1
        # along each of trunk / trib / divide, nearest centreline sample; no cross-section width/offset geometry
        # here -- that lives in the builder workspace's own acceptance-test measurement script, run against a
        # saved baseline generation's outputs), the retained depth/rise after (a) [zs, saved as _lem_start.npy]
        # and after (b) [z, saved as _lem.npy], relative to ctrl_pre_snapshot (what v41 would have started that
        # cell at with no control) and to the design's own delta_z_start there. This file is a self-contained
        # diagnostic of the design against ITSELF; it does not require (or read) a baseline run.
        cd42 = ctrl_npz_info["npz"]
        stations_rep = {}
        for feat42 in ("trunk", "trib", "divide"):
            cy42 = np.asarray(cd42[f"{feat42}_centre_y"], np.float64); cx42 = np.asarray(cd42[f"{feat42}_centre_x"], np.float64)
            fr42 = np.asarray(cd42[f"{feat42}_centre_frac"], np.float64)
            if cy42.size == 0:
                continue
            rows42 = []
            for frac_q42 in (0.0, 0.5, 1.0):
                idx42 = int(np.argmin(np.abs(fr42 - frac_q42)))
                gy42, gx42 = float(cy42[idx42]), float(cx42[idx42])
                wy42, wx42 = int(round(gy42 - y0w)), int(round(gx42 - x0w))
                if not (0 <= wy42 < H and 0 <= wx42 < W):
                    rows42.append(dict(frac=frac_q42, in_window=False)); continue
                design_delta42 = float(ctrl_delta[wy42, wx42])
                w_here42 = float(ctrl_valley_w[wy42, wx42]) if feat42 != "divide" else float(ctrl_divide_w[wy42, wx42])
                base42 = float(ctrl_pre_snapshot[wy42, wx42]) if ctrl_pre_snapshot is not None else float('nan')
                after_a42 = float(zs[wy42, wx42]) - base42
                after_b42 = float(z[wy42, wx42]) - base42
                rows42.append(dict(frac=frac_q42, y=gy42, x=gx42, in_window=True, weight=w_here42,
                                   design_delta_m=design_delta42, pre_raise_snapshot_m=base42,
                                   zs_after_a_m=float(zs[wy42, wx42]), z_after_b_m=float(z[wy42, wx42]),
                                   retained_after_a_m=after_a42, retained_after_b_m=after_b42,
                                   retained_pct_of_design_after_a=(round(100.0 * after_a42 / design_delta42, 1) if abs(design_delta42) > 1e-6 else None),
                                   retained_pct_of_design_after_b=(round(100.0 * after_b42 / design_delta42, 1) if abs(design_delta42) > 1e-6 else None)))
            stations_rep[feat42] = rows42
        ctrl_report_out = dict(schema="cearoi_s13_control_report_v42", driver="l3_mountain_lem_v42.py", tag=a.tag,
                               control_npz=str(Path(a.control).resolve()), set=ctrl_cfg, mechanism_a_b=ctrl_rep,
                               stations=stations_rep,
                               note="retained_after_a/b = (zs|z at the station) minus pre_raise_snapshot_m (what v41's own pre-raise "
                                    "would have left there with no control); compare to design_delta_m (the npz's delta_z_start there). "
                                    "Width / offset (cross-section half-max, lateral offset) are NOT computed here -- see the builder "
                                    "workspace's own acceptance-test script, run against a saved baseline generation's outputs, for those.")
        (out / "control_report.json").write_text(json.dumps(ctrl_report_out, indent=1), encoding="utf-8")
        print('v42 control_report.json written:', {k_: len(v_) for k_, v_ in stations_rep.items()}, flush=True)'''
src = patch(src, OLD_P9, NEW_P9, "P9 write control_report.json")

# write_text()'s default newline=None would translate every \n to os.linesep (\r\n on Windows), silently doubling
# every line ending even though v41's own file on disk is LF-only; write raw bytes instead so v42 matches v41's
# own line-ending convention exactly (and the reported sha256 is the actual file's, not a translated copy's).
OUT.write_bytes(src.encode("utf-8"))
new_sha = hashlib.sha256(src.encode("utf-8")).hexdigest()
print("wrote", OUT, "sha256:", new_sha, "bytes:", len(src.encode("utf-8")))
print("ALL 10 PATCHES APPLIED EXACTLY ONCE EACH")
