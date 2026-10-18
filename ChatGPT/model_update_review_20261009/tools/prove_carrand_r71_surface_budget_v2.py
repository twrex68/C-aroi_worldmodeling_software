"""R71 direct lake-surface fluxes on four approved native lake masks.

This is an incomplete connected-system ledger: upstream inflow, throughflow and
storage changes remain unknown until the current catchments and terrain are run.
"""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "v3_new_world/modeling/scripts"))
sys.path.insert(0, str(ROOT / "ChatGPT"))
import cearoi_climate_loader_v1 as CL
import cearoi_hydro_v2 as H
import cearoi_s12_sheet_geom_v1 as GEO
import c1_greenhouse_tunes_v1 as EBM
from world_model.water_budget import WaterTerm, assess_budget

MASK = ROOT / "ChatGPT/world_model/evidence/carrand_individual_masks_v1.work/individual_lakes_candidate_v1.npz"
MASK_REPORT = ROOT / "ChatGPT/world_model/evidence/carrand_individual_masks_v1.work/worker.json"
APPROVAL = ROOT / "ChatGPT/world_model/profiles/carrand_named_lake_beds_approval_v1.json"
OUTPUT = ROOT / "ChatGPT/model_update_review_20261009/evidence/carrand_r71_lake_surface_flux_v2.json"
L8 = ROOT / "v3_new_world/modeling/intermediates/rf1/l8_water_balance_20260923_v2_r71_carrand_provisional/water_balance_v1.npz"


def sha(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def flux(phase_rate, annual_rate, temp, radiation, elevation, area, p_scale=1.0, t_shift_c=0.0):
    p_mm = (phase_rate * (H.PHASE_D / 360.0) * p_scale).astype(np.float32)
    t = (temp + t_shift_c).astype(np.float32)
    run, aet, _pet, _swe, _glacier = H.bucket(
        p_mm, t, radiation, annual_rate * p_scale, elevation,
        np.ones(area.size, dtype=bool), 15,
    )
    p = np.sum(p_mm, axis=1, dtype=np.float64)
    e = np.sum(aet, axis=1, dtype=np.float64)
    q = np.sum(run, axis=1, dtype=np.float64)
    return {"precipitation_km3_per_620Ed": float(np.dot(area, p) * 1e-6),
            "evaporation_km3_per_620Ed": float(np.dot(area, e) * 1e-6),
            "net_surface_km3_per_620Ed": float(np.dot(area, q) * 1e-6),
            "phase_balance_max_mm": float(np.max(np.abs(p - e - q)))}


def main():
    approval = json.loads(APPROVAL.read_text(encoding="utf-8"))
    if not approval.get("approved") or len(approval["accepted_lakes"]) != 4:
        raise ValueError("Four approved named-lake controls required")
    report = json.loads(MASK_REPORT.read_text(encoding="utf-8"))
    crop = report["crop_bbox_y0_y1_x0_x1"]
    with np.load(MASK, allow_pickle=False) as source:
        mask = source["water_feature_id"]
    if mask.shape != (crop[1] - crop[0], crop[3] - crop[2]):
        raise ValueError("Native mask/crop registration mismatch")
    A2, a2meta = CL.load("air2d", purpose="solve", expect_keys=["T_surface_phases", "lat"])
    PR, pmeta = CL.load("precip", purpose="solve", expect_keys=["P_rate_phases", "P_rate_annual", "lat"])
    if a2meta["freeze_id"] != "climate_stage_freeze_20260922_v16" or pmeta["freeze_id"] != a2meta["freeze_id"]:
        raise ValueError("R71 freeze mismatch")
    if not np.array_equal(A2["lat"], PR["lat"]):
        raise ValueError("R71 air/precip latitude mismatch")
    rows, cols = PR["P_rate_annual"].shape
    if (rows, cols) != (656, 1312):
        raise ValueError("Unexpected R71 climate grid")
    lat0 = float(PR["lat"][0])
    lat_step = float(PR["lat"][0] - PR["lat"][1])
    lon_step = 360.0 / cols
    geo = GEO.sheet_geom("lp", 7572, 8192)
    ra_lat = H.toa_phase_mean(PR["lat"], EBM.S0_CEAROI * 1.002)
    with np.load(L8, allow_pickle=False) as prior:
        l8_precip_year = prior["P_year"]
    result = {"schema": "carrand-r71-lake-surface-flux-v2", "status": "PROVISIONAL_INCOMPLETE",
              "period": "620 Earth days (one Cëaroi year)",
              "inputs": {"approval": {"path": str(APPROVAL.relative_to(ROOT)).replace("\\", "/"), "sha256": sha(APPROVAL)},
                         "native_masks": {"path": str(MASK.relative_to(ROOT)).replace("\\", "/"), "sha256": sha(MASK)},
                         "air2d": {"version": a2meta["version"], "sha256": a2meta["sha256"]},
                         "precip": {"version": pmeta["version"], "sha256": pmeta["sha256"]},
                         "l8_crosscheck": {"path": str(L8.relative_to(ROOT)).replace("\\", "/"), "sha256": sha(L8)}},
              "forcing": "Adopted R71 v16; open-water evaporation from the existing L8 bucket, with approved lake surface heights",
              "sensitivity": {"precipitation_scales": [0.8, 1.2], "temperature_shifts_C": [-4.0, 4.0],
                              "meaning": "declared scenario envelope, not a confidence interval or calibrated error"},
              "lakes": []}
    for code, item in enumerate(approval["accepted_lakes"], 1):
        # Approval order is Carrand, Wuran, Osul, Saral, matching mask codes 1..4.
        if item["lake"] != ("carrand", "wuran", "osul", "saral")[code - 1]:
            raise ValueError("Named-lake code/approval order mismatch")
        ry, rx = np.nonzero(mask == code)
        y, x = ry + crop[0], rx + crop[2]
        lat, lon = geo.latlon(y, x)
        cell_area = geo.area_km2(y, x)
        area_km2 = float(cell_area.sum())
        if not np.isclose(area_km2, item["area_km2"], rtol=1e-8, atol=0.02):
            raise ValueError(f"Approved lake area mismatch: {item['lake']}")
        iy = np.clip(np.rint((lat0 - lat) / lat_step).astype(np.int64), 0, rows - 1)
        ix = np.mod(np.rint(lon / lon_step).astype(np.int64), cols)
        weights = np.bincount(iy * cols + ix, weights=cell_area, minlength=rows * cols)
        unique = np.flatnonzero(weights)
        cy, cx = np.divmod(unique, cols)
        area = weights[unique]
        phase_rate = PR["P_rate_phases"][:, cy, cx].T.astype(np.float32)
        annual_rate = PR["P_rate_annual"][cy, cx].astype(np.float64)
        temp = A2["T_surface_phases"][:, cy, cx].T.astype(np.float32)
        radiation = ra_lat[:, cy].T.astype(np.float32)
        elevation = np.full(unique.size, item["surface_m"], np.float64)
        central = flux(phase_rate, annual_rate, temp, radiation, elevation, area)
        independent_precip = float(np.dot(area, l8_precip_year[cy, cx]) * 1e-6)
        if abs(central["precipitation_km3_per_620Ed"] - independent_precip) > 0.01:
            raise ValueError(f"R71 L8 precipitation cross-check failed: {item['lake']}")
        if central["phase_balance_max_mm"] > 0.001:
            raise ValueError(f"Open-water arithmetic failed: {item['lake']}")
        scenarios = [flux(phase_rate, annual_rate, temp, radiation, elevation, area, p_scale=p, t_shift_c=t)
                     for p in (0.8, 1.2) for t in (-4.0, 4.0)]
        envelope = {key: [min(s[key] for s in scenarios), max(s[key] for s in scenarios)]
                    for key in ("precipitation_km3_per_620Ed", "evaporation_km3_per_620Ed", "net_surface_km3_per_620Ed")}
        terms = [WaterTerm("precipitation", item["lake"], "r71_year", "inflow",
                           central["precipitation_km3_per_620Ed"] * 1e9, pmeta["version"], "independent"),
                 WaterTerm("evaporation", item["lake"], "r71_year", "outflow",
                           central["evaporation_km3_per_620Ed"] * 1e9, "L8 open-water bucket", "independent")]
        ledger = assess_budget(terms, scope_id=item["lake"], period_id="r71_year",
                               required_terms={"precipitation": "inflow", "evaporation": "outflow",
                                               "catchment_inflow": "inflow", "throughflow_out": "outflow",
                                               "storage_change": "storage_change"},
                               absolute_tolerance_m3=0, relative_tolerance=0.01)
        result["lakes"].append({"lake": item["lake"], "surface_m": item["surface_m"],
                                "native_cells": int(ry.size), "approved_area_km2": item["area_km2"],
                                "remeasured_area_km2": area_km2, "r71_climate_cells": int(unique.size),
                                "lat_range_deg": [float(lat.min()), float(lat.max())],
                                "independent_l8_precipitation_km3_per_620Ed": independent_precip,
                                "precipitation_crosscheck_difference_km3": central["precipitation_km3_per_620Ed"] - independent_precip,
                                "central": central, "scenario_envelope": envelope,
                                "ledger": ledger})
    result["limitations"] = ["Old R71 air temperatures are sampled without a new lake-climate solve or elevation-lapse correction.",
                             "Nearest-cell climate sampling is area-weighted on the approved native masks; subgrid precipitation and shoreline changes remain unresolved.",
                             "Catchment inflow, channel throughflow, storage changes and routed conservation are missing; the old one-lake LP inventory is not substituted for four approved lakes.",
                             "Bathymetry and 3-D lake circulation do not follow from a surface P–E balance."]
    OUTPUT.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"out": str(OUTPUT), "status": result["status"],
                      "lakes": [{"lake": l["lake"], "net_km3_per_620Ed": l["central"]["net_surface_km3_per_620Ed"],
                                 "ledger_status": l["ledger"]["status"]} for l in result["lakes"]]}, indent=2))


if __name__ == "__main__":
    main()
