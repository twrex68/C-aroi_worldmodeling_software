"""Author fill-in CSV for the island gazetteer (R35-3 follow-up).

One row per island (458) + the 4 world-only islands, from the frozen
ledger. Per the author's direction, the integrator pre-fills ID and
Continent ONLY; Name, Chain and Special Geology are the author's fields
(Titha keeps its canon R15-5 entry). The computed 60 km chain IDs remain
available in the ledger and on the plates for cross-reference. UTF-8 BOM
so Excel renders 'Ela Tarëm' correctly. Output:
AUTHOR_ISLAND_GAZETTEER.csv (project root, next to the tables file).
"""
import csv
import json
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PROJECT / "v3_new_world/modeling/scripts"))
import cearoi_native_geom_v1 as G
import cearoi_metric_v1 as M

RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
LEDGER = RF / "island_ledger_20260920_v1.json"
REFIT = RF / "c1/refit_drymatched_20260918"
POLN_FIT = RF / "polnaria_20260918_v4/fit2/polnaria_fit.json"
OUT = PROJECT / "AUTHOR_ISLAND_GAZETTEER.csv"
SQMI_PER_KM2 = 0.386102


def round_rough(x):
    """2 significant figures — it is a ROUGH size."""
    if x <= 0:
        return 0
    from math import floor, log10
    m = 10 ** (floor(log10(x)) - 1)
    return int(round(x / m) * m) if x >= 10 else round(x, 1)


def main():
    if OUT.exists():
        raise SystemExit("REFUSED (S7-06 guard): output exists")
    led = json.loads(LEDGER.read_text(encoding="utf-8"))
    az = G.PolnariaAzeq.from_json(POLN_FIT)
    nts = {s: G.NativeTransform.from_json(
        REFIT / s / "candidate_transform.json")
        for s in led["sheets"] if s != "polnaria"}
    rows = []
    for slug, sheet in led["sheets"].items():
        near_of_chain = {c["chain_id"]:
                         (c["nearest_continent"], c["off_host"],
                          c["nearest_km"], c["host_continent"])
                         for c in sheet["chains"]}
        for isl in sheet["islands"]:
            near, off, dkm, host = near_of_chain[isl["chain_id"]]
            cont = host if not off else f"{host} (nearest: {near}, " \
                                        f"{dkm:.0f} km)"
            if slug == "polnaria":
                cy, cx = isl["centroid_yx"]
                px_km2 = float(az.cell_area_km2(cy, cx))
            else:
                px_km2 = float(nts[slug].cell_area_km2(isl["lat"]))
            sqmi = round_rough(isl["n_px"] * px_km2 * SQMI_PER_KM2)
            rows.append([isl["id"], cont, sqmi, "",
                         isl["chain_id"].split("-", 1)[-1], ""])
    # world grid cell area at each island's latitude
    any_nt = next(iter(nts.values()))
    WH, WW = any_nt.world_shape
    ns_km = (2 * M.WORLD_LAT_MAX / WH) * M.KM_PER_DEG
    for w in led["world_only"]:
        import numpy as np
        ew_km = (360.0 / WW) * M.KM_PER_DEG * \
            float(np.cos(np.radians(w["lat"])))
        sqmi = round_rough(w["cells"] * ns_km * ew_km * SQMI_PER_KM2)
        rows.append([w["id"],
                     f"world ocean (nearest: {w['nearest_continent']}, "
                     f"{w['nearest_km']:.0f} km)",
                     sqmi, w.get("name", ""), "",
                     w.get("identified", "")])
    with open(OUT, "w", newline="", encoding="utf-8-sig") as f:
        wcsv = csv.writer(f)
        wcsv.writerow(["ID", "Continent", "Rough Size (sq mi)", "Name",
                       "Chain", "Special Geology"])
        wcsv.writerows(rows)
    print(f"CSV_OK: {len(rows)} rows -> {OUT.name}")


if __name__ == "__main__":
    main()
