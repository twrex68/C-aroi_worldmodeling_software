"""c1_rough_provinces_v1.py -- the rough-country PROVINCE rasters of the R100-2 locator, recomputed (S12, 2026-09-26).

The locator (c1_rough_country_locator_v1.analyse_sheet, lines 153-180 and 208-209) saves its ledger (every province's
label, bbox, centroid and physical km2) but NOT the label raster. R101-1 binds the author's rough-country regions to
those province ids (e.g. "ET-RC02"). This helper recomputes the raster by the SAME code path -- the locator's own
constants (JOIN_KM, FRINGE_KM, Q), its own helpers (pool_any, ellipse), its partition (PART[slug]) and the same sheet
geometry -- and checks every ledger province's km2 against the recomputed one (the binding is valid only if they match).

    import c1_rough_provinces_v1 as RP
    P = RP.recompute("ela_tarem", ledger_path)      # dict: lab (H, W) int32, core (H, W) bool, check [...], ...

lab  : the province label raster at native resolution (0 = none), identical to the locator's `lab`;
core : the province CORES at native resolution -- the stamps (classes 5 + 6) closed across JOIN_KM gaps (the locator's
       `core`, before its FRINGE_KM fringe), on land;
check: per ledger patch: label, ledger km2, recomputed km2, relative error.
No randomness. Read-only on its inputs.
"""
import json
from pathlib import Path

import numpy as np
from scipy import ndimage

import c1_rough_country_locator_v1 as RCL
import cearoi_sheet_geom_v2 as SG

RF = RCL.RF
LEDGER_DEFAULT = RF / "rough_country_locator_20260926_v1" / "ledger.json"


def recompute(slug, ledger_path=None, want_core=True):
    """The locator's province morphology for one sheet (c1_rough_country_locator_v1.py:153-180, 208-209)."""
    ledger_path = Path(ledger_path) if ledger_path else LEDGER_DEFAULT
    part_name = RCL.PART[slug]
    P = np.load(RF / part_name / f"{slug}_partition.npz")
    cls, lake_id = P["cls"], P["lake_id"]
    H, W = cls.shape
    geom = SG.sheet_geom(slug)
    dy, dx = geom.mean_step_km()
    water = np.isin(cls, (0, 1, 2, 3)) | (lake_id > 0)
    land = ~water
    stamps = np.isin(cls, (5, 6))
    if slug == "polnaria":
        yy, xx = np.mgrid[0:H, 0:W]
        area = geom.area_km2(yy, xx).astype(np.float32)
        del yy, xx
    else:
        ar = geom.area_km2(np.arange(H), np.full(H, W / 2.0))
        area = np.repeat(ar.astype(np.float32)[:, None], W, axis=1)
    Q = RCL.Q
    sq = RCL.pool_any(stamps, Q); lq = RCL.pool_any(land, Q)
    dyq, dxq = dy * Q, dx * Q
    core = ndimage.binary_closing(sq, RCL.ellipse(RCL.JOIN_KM / 2 / dyq, RCL.JOIN_KM / 2 / dxq)) | sq
    core &= lq
    prov_q = ndimage.binary_dilation(core, RCL.ellipse(RCL.FRINGE_KM / dyq, RCL.FRINGE_KM / dxq)) & lq
    labq, n = ndimage.label(prov_q, np.ones((3, 3), bool))
    lab = np.kron(labq, np.ones((Q, Q), labq.dtype))
    lab = np.pad(lab, ((0, H - lab.shape[0]), (0, W - lab.shape[1])))[:H, :W]
    lab[~land] = 0
    prov_km2 = np.bincount(lab.ravel(), weights=area.ravel(), minlength=n + 1)
    core_n = None
    if want_core:
        core_n = np.kron(core.astype(np.uint8), np.ones((Q, Q), np.uint8)).astype(bool)
        core_n = np.pad(core_n, ((0, H - core_n.shape[0]), (0, W - core_n.shape[1])))[:H, :W] & land
    led = json.loads(ledger_path.read_text(encoding="utf-8"))
    sheet = led["sheets"][slug]
    check = []
    for p in sheet["patches"]:
        lb = int(p["label"])
        rk = float(prov_km2[lb]) if lb <= n else float("nan")
        check.append(dict(patch=p["patch"], label=lb, ledger_km2=int(p["province_km2"]), recomputed_km2=round(rk, 1),
                          rel_err=round(abs(rk - p["province_km2"]) / max(float(p["province_km2"]), 1.0), 6)))
    meth = led.get("method", {})
    same_method = (float(meth.get("join_km", -1)) == RCL.JOIN_KM and float(meth.get("fringe_km", -1)) == RCL.FRINGE_KM
                   and int(meth.get("morphology_q", -1)) == Q)
    return dict(lab=lab.astype(np.int32), core=core_n, labq=labq, coreq=core, Q=Q, dy=dy, dx=dx, n_labels=int(n),
                partition=part_name, ledger=str(ledger_path), patches={p["patch"]: p for p in sheet["patches"]},
                check=check, max_rel_err=max((c["rel_err"] for c in check), default=0.0), same_method=same_method,
                method=dict(join_km=RCL.JOIN_KM, fringe_km=RCL.FRINGE_KM, q=Q, source="c1_rough_country_locator_v1.analyse_sheet:153-180,208-209"))
