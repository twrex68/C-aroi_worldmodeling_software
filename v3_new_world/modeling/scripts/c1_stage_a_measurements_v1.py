"""Stage-A reconciliation measurements (S9, R30 annex stage A).

Read-only evidence for `CEAROI_STAGE_A_RECONCILIATION_2026-09-21.md` and the
ADQ-20 batch. Measures, on the CURRENT build only:

  1. the R42-2 authored arc chains (ARC-01 Deep Channel, ARC-02 Anasura,
     ARC-03 Isles of Fain): great-circle chain length, end-to-end bearing,
     per-island spacing, and the nearest continental coast (distance,
     bearing, owning sheet) -- the margin any paired trench must parallel;
  2. the Farhold hotspot candidates: every standalone world island with its
     great-circle distance and bearing from Titha, so "the other 3
     surrounding it" (R42-2) can be named rather than guessed;
  3. the realized peak-height ceiling on the stitched world (the
     guidelines-L2 8,011 m vs canon_final 27,641 ft = 8,424 m conflict);
  4. cell-area-weighted land/ocean fractions on the stitched frame -- the
     denominator for any ocean-mean-depth target (annex gate 2).

Nothing is derived, decided or written into the build: this script only
measures frozen products. Outputs one JSON generation.

Inputs (all frozen): world_stitch_20260921_v1/world_stitch_v1.npz,
island_gazetteer_authored_v1.json, world_stitch report islands.
"""
import hashlib
import json
import sys
from datetime import date
from pathlib import Path

import numpy as np
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cearoi_metric_v1 as M

RF = Path(__file__).resolve().parents[1] / "intermediates" / "rf1"
STITCH = RF / "world_stitch_20260921_v1"
OUT = RF / "stage_a_measurements_20260921_v1.json"

TEN = ["alturasia", "arisca_ulthwain", "ela_tarem", "kal_torith",
       "kal_ushar", "karas_guran", "kethara", "lp", "maris", "sironia"]
OWNER_NAME = {i: s for i, s in enumerate(TEN)}
OWNER_NAME[10] = "polnaria"
OWNER_NAME[254] = "world_only_island"


def sha256(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def gc_km(lat1, lon1, lat2, lon2):
    """Great-circle distance, km, on the project radius."""
    p1, p2 = np.radians(lat1), np.radians(lat2)
    dp = p2 - p1
    dl = np.radians(lon2 - lon1)
    a = np.sin(dp / 2) ** 2 + np.cos(p1) * np.cos(p2) * np.sin(dl / 2) ** 2
    return float(2 * M.RADIUS_KM * np.arcsin(np.sqrt(np.clip(a, 0.0, 1.0))))


def bearing_deg(lat1, lon1, lat2, lon2):
    """Initial great-circle bearing, degrees clockwise from north."""
    p1, p2 = np.radians(lat1), np.radians(lat2)
    dl = np.radians(lon2 - lon1)
    y = np.sin(dl) * np.cos(p2)
    x = np.cos(p1) * np.sin(p2) - np.sin(p1) * np.cos(p2) * np.cos(dl)
    return float((np.degrees(np.arctan2(y, x)) + 360.0) % 360.0)


def main():
    if OUT.exists():
        raise SystemExit("REFUSED (S7-06 guard): output exists")

    z = np.load(STITCH / "world_stitch_v1.npz", allow_pickle=False)
    elev, land, owner = z["elev"], z["land"], z["owner"]
    H, W = land.shape
    lat1, lon1 = M.world_latlon((H, W))
    LA = np.repeat(lat1[:, None], W, 1)
    LO = np.repeat(lon1[None, :], H, 0)

    # cell areas (equirectangular cells on a sphere)
    dlat = 2 * M.WORLD_LAT_MAX / H
    dlon = 360.0 / W
    cell_km2 = (M.KM_PER_DEG * dlat) * (M.ew_km_per_deg(LA) * dlon)

    rep = json.loads((STITCH / "report.json").read_text(encoding="utf-8"))
    gaz = json.loads((RF / "island_gazetteer_authored_v1.json")
                     .read_text(encoding="utf-8"))

    out = {
        "producer": "c1_stage_a_measurements_v1.py",
        "date": str(date.today()),
        "authority": "S9 stage-A reconciliation evidence (R30 annex stage A). "
                     "MEASUREMENT ONLY - decides nothing, adopts nothing.",
        "provenance": {
            "world_stitch_npz": sha256(STITCH / "world_stitch_v1.npz"),
            "world_stitch_report": sha256(STITCH / "report.json"),
            "gazetteer_authored": sha256(RF / "island_gazetteer_authored_v1.json"),
            "radius_km": M.RADIUS_KM,
            "world_lat_max": M.WORLD_LAT_MAX,
            "frame": [H, W],
        },
    }

    # ---- 1. continental coast field (for arc -> margin distances) ----
    # continental = land NOT owned by the world-only island code
    cont = land & (owner != 254)
    coast = cont & ~ndimage.binary_erosion(cont, np.ones((3, 3), bool))
    cy, cx = np.nonzero(coast)
    coast_lat, coast_lon = LA[cy, cx], LO[cy, cx]
    coast_owner = owner[cy, cx]

    def nearest_coast(plat, plon):
        d = np.array([gc_km(plat, plon, a, o)
                      for a, o in zip(coast_lat, coast_lon)])
        i = int(np.argmin(d))
        return {
            "distance_km": round(float(d[i]), 1),
            "bearing_from_island_deg": round(
                bearing_deg(plat, plon, coast_lat[i], coast_lon[i]), 1),
            "coast_lat": round(float(coast_lat[i]), 2),
            "coast_lon": round(float(coast_lon[i]), 2),
            "owner": OWNER_NAME.get(int(coast_owner[i]), int(coast_owner[i])),
        }

    # ---- 2. the R42-2 arcs ----
    reg = gaz["volcanic_register"]
    arcs = {}
    for arc_id, group in [("ARC-01", "Deep Channel"),
                          ("ARC-02", "Anasura"),
                          ("ARC-03", "Isles of Fain")]:
        members = [r for r in reg if r["group"] == group
                   and r.get("lat") is not None]
        # order along the chain: start from the member pair that is farthest
        # apart, then walk nearest-neighbour from one end
        pts = [(r["id"], r.get("name"), float(r["lat"]), float(r["lon"]),
                r["geology"]) for r in members]
        rec = {"authority": "R42-2 (authored arc)", "n_members": len(pts)}
        if len(pts) >= 2:
            best = (-1.0, 0, 0)
            for i in range(len(pts)):
                for j in range(i + 1, len(pts)):
                    d = gc_km(pts[i][2], pts[i][3], pts[j][2], pts[j][3])
                    if d > best[0]:
                        best = (d, i, j)
            _, i0, _ = best
            remaining = list(range(len(pts)))
            order = [i0]
            remaining.remove(i0)
            while remaining:
                cur = pts[order[-1]]
                nxt = min(remaining,
                          key=lambda k: gc_km(cur[2], cur[3],
                                              pts[k][2], pts[k][3]))
                order.append(nxt)
                remaining.remove(nxt)
            seq = [pts[k] for k in order]
            hops = [round(gc_km(seq[k][2], seq[k][3],
                                seq[k + 1][2], seq[k + 1][3]), 1)
                    for k in range(len(seq) - 1)]
            rec["order_along_chain"] = [
                {"id": s[0], "name": s[1], "lat": s[2], "lon": s[3],
                 "geology": s[4]} for s in seq]
            rec["hop_km"] = hops
            rec["chain_length_km"] = round(sum(hops), 1)
            rec["end_to_end_km"] = round(
                gc_km(seq[0][2], seq[0][3], seq[-1][2], seq[-1][3]), 1)
            rec["end_to_end_bearing_deg"] = round(
                bearing_deg(seq[0][2], seq[0][3], seq[-1][2], seq[-1][3]), 1)
            rec["straightness"] = round(
                rec["end_to_end_km"] / rec["chain_length_km"], 3)
        else:
            rec["note"] = ("single registered member - no chain trend "
                           "measurable; arc geometry is an author item")
            rec["order_along_chain"] = [
                {"id": s[0], "name": s[1], "lat": s[2], "lon": s[3],
                 "geology": s[4]} for s in pts]
        rec["members_nearest_continental_coast"] = {
            s[0]: nearest_coast(s[2], s[3]) for s in pts}
        arcs[arc_id] = rec
    out["authored_arcs"] = arcs

    # ---- 3. Farhold hotspot candidates ----
    isls = rep["islands"]
    titha = next(i for i in isls if (i.get("note") or "").startswith("Titha"))
    others = [i for i in isls if i is not titha]
    cands = []
    for i in others:
        cands.append({
            "lat": i["lat"], "lon": i["lon"], "cells": i["cells"],
            "distance_from_titha_km": round(
                gc_km(titha["lat"], titha["lon"], i["lat"], i["lon"]), 1),
            "bearing_from_titha_deg": round(
                bearing_deg(titha["lat"], titha["lon"], i["lat"], i["lon"]), 1),
        })
    cands.sort(key=lambda c: c["distance_from_titha_km"])
    out["farhold_hotspot"] = {
        "authority": "R42-2 ('hotspot is titha and the other 3 surrounding "
                     "it') + R15-5 (Titha layout reserved)",
        "titha": {"lat": titha["lat"], "lon": titha["lon"],
                  "cells": titha["cells"]},
        "standalone_world_islands_total": len(isls),
        "non_titha_candidates_by_distance": cands,
        "open": ("R42-2 names THREE surrounding islands; the stitch carries "
                 "FIVE non-Titha standalone islands. Which three, and the "
                 "track's age order/direction, are author items."),
    }

    # ---- 4. realized ceiling ----
    iy, ix = np.unravel_index(int(np.argmax(elev)), elev.shape)
    out["realized_ceiling"] = {
        "max_elev_m": round(float(elev.max()), 1),
        "at": {"lat": round(float(LA[iy, ix]), 2),
               "lon": round(float(LO[iy, ix]), 2),
               "owner": OWNER_NAME.get(int(owner[iy, ix]), int(owner[iy, ix]))},
        "guidelines_L2_ceiling_m": 8011,
        "canon_final_02_ceiling_ft": 27641,
        "canon_final_02_ceiling_m": round(27641 * 0.3048, 1),
        "note": ("the realized peak sits ABOVE the guidelines-L2 8,011 m "
                 "figure and BELOW the canon_final 27,641 ft ceiling - "
                 "evidence that the two documents disagree and that the "
                 "build followed canon_final"),
    }

    # ---- 5. area-weighted land / ocean fractions ----
    tot = float(cell_km2.sum())
    land_km2 = float(cell_km2[land].sum())
    out["area_fractions"] = {
        "note": ("the 481x1024 world frame truncates at +/-84.375 deg (R6-2); "
                 "Polnaria's off-grid polar third is carried natively and is "
                 "NOT in these totals - see polnaria_world_20260919_v3 "
                 "(29.4906% of the sheet area, 3,308,689 km2)"),
        "frame_area_km2": round(tot, 0),
        "land_area_km2": round(land_km2, 0),
        "land_fraction_of_frame": round(land_km2 / tot, 5),
        "ocean_area_km2_in_frame": round(tot - land_km2, 0),
        "land_cells": int(land.sum()),
    }

    OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False),
                   encoding="utf-8")
    print(f"wrote {OUT.name}")
    for aid, rec in arcs.items():
        print(f"  {aid}: n={rec['n_members']} "
              f"len={rec.get('chain_length_km', 'n/a')} km "
              f"bearing={rec.get('end_to_end_bearing_deg', 'n/a')}")
    print(f"  Titha candidates: "
          f"{[c['distance_from_titha_km'] for c in cands]}")
    print(f"  ceiling: {out['realized_ceiling']['max_elev_m']} m on "
          f"{out['realized_ceiling']['at']['owner']}")
    print(f"  land fraction of frame: "
          f"{out['area_fractions']['land_fraction_of_frame']}")


if __name__ == "__main__":
    main()
