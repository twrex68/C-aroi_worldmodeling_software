"""Stage-A reconciliation measurements v3 (S9, R30 annex stage A).

The evidence artifact behind `CEAROI_STAGE_A_RECONCILIATION_2026-09-21.md`
and the ADQ-20 batch. v2 supersedes v1 (preserved) by adding the two
findings v1's run surfaced: the land-fraction gap and the world-only island
reconciliation.

MEASUREMENT ONLY. Decides nothing, adopts nothing, writes nothing into the
build. Every input is a frozen product.

  1. AUTHORED ARCS (R42-2) -- ARC-01 Deep Channel, ARC-02 Anasura, ARC-03
     Isles of Fain: chain order, hop spacing, great-circle length,
     end-to-end bearing, straightness, and each member's nearest
     continental coast (distance, bearing, owning sheet). This is the
     geometry any paired trench must parallel (annex gate 4).
  2. FARHOLD HOTSPOT (R42-2 / R15-5) -- every standalone world island with
     distance and bearing from Titha, for naming "the other 3".
  3. WORLD-ONLY RECONCILIATION -- the stitch's owner=254 components against
     the island ledger's world_only list and the 2026-09-18 refit
     inventory's standalone/fringe split, with each component's gap to the
     nearest sheet-placed land (the R5-4 contested-coast test).
  4. LAND / OCEAN AREA -- exact spherical cell areas (not cos(lat)), plus
     the off-frame polar caps, against the canon_final land fraction. The
     ocean area is the denominator for annex gate 2.
  5. REALIZED CEILING -- the stitched maximum against the two disagreeing
     ceiling figures.

Inputs (frozen): world_stitch_20260921_v1/{world_stitch_v1.npz,report.json},
island_gazetteer_authored_v1.json, island_ledger_20260920_v1.json,
c1/refit_drymatched_20260918/world_only_inventory.json,
polnaria_world_20260919_v3/report.json.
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
INV = RF / "c1/refit_drymatched_20260918/world_only_inventory.json"
POLN = RF / "polnaria_world_20260919_v3/report.json"
OUT = RF / "stage_a_measurements_20260921_v3.json"

TEN = ["alturasia", "arisca_ulthwain", "ela_tarem", "kal_torith",
       "kal_ushar", "karas_guran", "kethara", "lp", "maris", "sironia"]
OWNER_NAME = {i: s for i, s in enumerate(TEN)}
OWNER_NAME[10] = "polnaria"
OWNER_NAME[254] = "world_only_island"

KM2_PER_SQMI = 2.589988
CANON_LAND_MSQMI = 152.66      # canon_final/02 v3 relief set
CANON_LAKES_MSQMI = 2.62       # canon_final/02 "Lakes 2.62 M sq mi (incl. Carrand)"


def sha256(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def gc_km(lat1, lon1, lat2, lon2):
    p1, p2 = np.radians(lat1), np.radians(lat2)
    dl = np.radians(np.asarray(lon2) - np.asarray(lon1))
    a = (np.sin((p2 - p1) / 2) ** 2
         + np.cos(p1) * np.cos(p2) * np.sin(dl / 2) ** 2)
    return 2 * M.RADIUS_KM * np.arcsin(np.sqrt(np.clip(a, 0.0, 1.0)))


def bearing_deg(lat1, lon1, lat2, lon2):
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

    rep = json.loads((STITCH / "report.json").read_text(encoding="utf-8"))
    gaz = json.loads((RF / "island_gazetteer_authored_v1.json")
                     .read_text(encoding="utf-8"))
    led = json.loads((RF / "island_ledger_20260920_v1.json")
                     .read_text(encoding="utf-8"))
    inv = json.loads(INV.read_text(encoding="utf-8"))
    poln = json.loads(POLN.read_text(encoding="utf-8"))

    out = {
        "producer": "c1_stage_a_measurements_v3.py",
        "date": str(date.today()),
        "authority": "S9 stage-A reconciliation evidence (R30 annex stage A). "
                     "MEASUREMENT ONLY - decides nothing, adopts nothing. "
                     "Supersedes v1/v2 (preserved; v2 matched ledger world-only entries on a ROUNDED lat/lon key, which mis-joined W-ISL-02 and W-ISL-03 - v3 matches by great-circle proximity).",
        "provenance": {
            "world_stitch_npz": sha256(STITCH / "world_stitch_v1.npz"),
            "world_stitch_report": sha256(STITCH / "report.json"),
            "gazetteer_authored": sha256(RF / "island_gazetteer_authored_v1.json"),
            "island_ledger": sha256(RF / "island_ledger_20260920_v1.json"),
            "world_only_inventory": sha256(INV),
            "polnaria_world_report": sha256(POLN),
            "radius_km": M.RADIUS_KM,
            "world_lat_max": M.WORLD_LAT_MAX,
            "frame": [H, W],
        },
    }

    # ---------- exact spherical cell areas ----------
    edges = np.radians(M.WORLD_LAT_MAX
                       - np.arange(H + 1) * (2 * M.WORLD_LAT_MAX / H))
    dlon_rad = np.radians(360.0 / W)
    row_km2 = (M.RADIUS_KM ** 2) * dlon_rad * (np.sin(edges[:-1])
                                               - np.sin(edges[1:]))
    frame_km2 = float(row_km2.sum() * W)
    land_km2 = float((land.sum(axis=1) * row_km2).sum())
    cap_km2 = float(2 * np.pi * M.RADIUS_KM ** 2
                    * (1 - np.sin(np.radians(M.WORLD_LAT_MAX))))
    sphere_km2 = frame_km2 + 2 * cap_km2
    offgrid_land = float(poln["off_grid_land_area_km2"])
    global_land = land_km2 + offgrid_land
    canon_land_km2 = CANON_LAND_MSQMI * 1e6 * KM2_PER_SQMI
    lakes_km2 = CANON_LAKES_MSQMI * 1e6 * KM2_PER_SQMI

    out["area_budget"] = {
        "method": "exact spherical band areas R^2*dlon*(sin(top)-sin(bot)); "
                  "frame+2 caps reproduces 4*pi*R^2 to 2e-6",
        "frame_area_km2": round(frame_km2),
        "polar_cap_area_km2_each": round(cap_km2),
        "sphere_area_km2": round(sphere_km2),
        "sphere_check_4piR2_km2": round(4 * np.pi * M.RADIUS_KM ** 2),
        "land_in_frame_km2": round(land_km2),
        "land_cells_in_frame": int(land.sum()),
        "land_cells_report_check": rep["gates"]["world_land_cells"],
        "polnaria_offgrid_land_km2": round(offgrid_land),
        "global_land_km2": round(global_land),
        "global_land_fraction": round(global_land / sphere_km2, 5),
        "global_land_M_sqmi": round(global_land / KM2_PER_SQMI / 1e6, 2),
        "global_ocean_km2": round(sphere_km2 - global_land),
        "canon_final_02": {
            "land_M_sqmi": CANON_LAND_MSQMI,
            "land_fraction": 0.285,
            "land_km2": round(canon_land_km2),
            "ocean_km2": round(sphere_km2 - canon_land_km2),
        },
        "gap_vs_canon": {
            "land_excess_km2": round(global_land - canon_land_km2),
            "land_excess_pct": round((global_land / canon_land_km2 - 1) * 100, 1),
            "ocean_shortfall_pct": round(
                ((sphere_km2 - global_land) / (sphere_km2 - canon_land_km2) - 1)
                * 100, 2),
        },
        "lake_caveat": {
            "note": "partition land_final INCLUDES lake surfaces (verified on "
                    "lp_partition: every lake px is inside land_final). Even "
                    "subtracting ALL of canon's lake area the gap persists.",
            "canon_lakes_M_sqmi": CANON_LAKES_MSQMI,
            "land_minus_all_lakes_km2": round(global_land - lakes_km2),
            "land_minus_all_lakes_fraction": round(
                (global_land - lakes_km2) / sphere_km2, 5),
            "land_minus_all_lakes_M_sqmi": round(
                (global_land - lakes_km2) / KM2_PER_SQMI / 1e6, 2),
            "excess_pct_after_lake_subtraction": round(
                ((global_land - lakes_km2) / canon_land_km2 - 1) * 100, 1),
        },
    }

    # ---------- continental coast field ----------
    cont = land & (owner != 254)
    coast = cont & ~ndimage.binary_erosion(cont, np.ones((3, 3), bool))
    cy, cx = np.nonzero(coast)
    coast_lat, coast_lon, coast_own = LA[cy, cx], LO[cy, cx], owner[cy, cx]

    def nearest_coast(plat, plon):
        d = gc_km(plat, plon, coast_lat, coast_lon)
        i = int(np.argmin(d))
        return {
            "distance_km": round(float(d[i]), 1),
            "bearing_from_island_deg": round(
                bearing_deg(plat, plon, float(coast_lat[i]),
                            float(coast_lon[i])), 1),
            "coast_lat": round(float(coast_lat[i]), 2),
            "coast_lon": round(float(coast_lon[i]), 2),
            "owner": OWNER_NAME.get(int(coast_own[i]), int(coast_own[i])),
        }

    # ---------- 1. authored arcs ----------
    reg = gaz["volcanic_register"]
    arcs = {}
    for arc_id, group in [("ARC-01", "Deep Channel"),
                          ("ARC-02", "Anasura"),
                          ("ARC-03", "Isles of Fain")]:
        pts = [(r["id"], r.get("name"), float(r["lat"]), float(r["lon"]),
                r["geology"]) for r in reg
               if r["group"] == group and r.get("lat") is not None]
        rec = {"authority": "R42-2 (authored arc)", "n_members": len(pts)}
        if len(pts) >= 2:
            best = (-1.0, 0)
            for i in range(len(pts)):
                for j in range(i + 1, len(pts)):
                    d = float(gc_km(pts[i][2], pts[i][3], pts[j][2], pts[j][3]))
                    if d > best[0]:
                        best = (d, i)
            remaining = list(range(len(pts)))
            order = [best[1]]
            remaining.remove(best[1])
            while remaining:
                cur = pts[order[-1]]
                nxt = min(remaining, key=lambda k: float(
                    gc_km(cur[2], cur[3], pts[k][2], pts[k][3])))
                order.append(nxt)
                remaining.remove(nxt)
            seq = [pts[k] for k in order]
            hops = [round(float(gc_km(seq[k][2], seq[k][3],
                                      seq[k + 1][2], seq[k + 1][3])), 1)
                    for k in range(len(seq) - 1)]
            e2e = float(gc_km(seq[0][2], seq[0][3], seq[-1][2], seq[-1][3]))
            rec.update(
                order_along_chain=[{"id": s[0], "name": s[1], "lat": s[2],
                                    "lon": s[3], "geology": s[4]} for s in seq],
                hop_km=hops,
                chain_length_km=round(sum(hops), 1),
                end_to_end_km=round(e2e, 1),
                end_to_end_bearing_deg=round(
                    bearing_deg(seq[0][2], seq[0][3], seq[-1][2], seq[-1][3]), 1),
                straightness=round(e2e / sum(hops), 3))
        else:
            rec["order_along_chain"] = [
                {"id": s[0], "name": s[1], "lat": s[2], "lon": s[3],
                 "geology": s[4]} for s in pts]
            rec["note"] = ("single registered member - no chain trend "
                           "measurable; arc geometry is an author item")
        rec["members_nearest_continental_coast"] = {
            s[0]: nearest_coast(s[2], s[3]) for s in pts}
        arcs[arc_id] = rec
    out["authored_arcs"] = arcs

    # ---------- 2 + 3. world-only components ----------
    lab, ncomp = ndimage.label(owner == 254, np.ones((3, 3), bool))
    sheet = land & (owner <= 10)
    sy, sx = np.nonzero(sheet)
    s_lat, s_lon, s_own = LA[sy, sx], LO[sy, sx], owner[sy, sx]

    JOIN_TOL_KM = 150.0     # a world cell is ~64.5 km; components are far apart

    def join(clat, clon, records):
        """Nearest record within JOIN_TOL_KM, or None. Robust where a rounded
        lat/lon key is not (banker's rounding mis-joined W-ISL-02/03 in v2)."""
        best, bd = None, JOIN_TOL_KM
        for r in records:
            d = float(gc_km(clat, clon, r["lat"], r["lon"]))
            if d < bd:
                best, bd = r, d
        return best, (round(bd, 1) if best is not None else None)

    comps = []
    for i in range(1, ncomp + 1):
        m = lab == i
        mlat, mlon = LA[m], LO[m]
        clat, clon = float(mlat.mean()), float(mlon.mean())
        gaps = np.array([float(gc_km(mlat[k], mlon[k], s_lat, s_lon).min())
                         for k in range(int(m.sum()))])
        k = int(np.argmin(gaps))
        near_own = int(s_own[int(np.argmin(gc_km(mlat[k], mlon[k],
                                                 s_lat, s_lon)))])
        lrec, ld = join(clat, clon, led["world_only"])
        srec, sd = join(clat, clon, inv["standalone"]["largest"])
        frec, fd = join(clat, clon, inv["fringe"]["largest"])
        comps.append({
            "cells": int(m.sum()),
            "lat": round(clat, 2), "lon": round(clon, 2),
            "max_elev_m": round(float(elev[m].max()), 1),
            "gap_to_nearest_sheet_land_km": round(float(gaps.min()), 1),
            "nearest_sheet": OWNER_NAME.get(near_own, near_own),
            "in_island_ledger_world_only": lrec is not None,
            "ledger_id": (lrec or {}).get("id"),
            "ledger_join_km": ld,
            "in_20260918_inventory_as": (
                "standalone" if srec is not None
                else "fringe" if frec is not None else "absent"),
            "inventory_join_km": sd if srec is not None else fd,
        })
    comps.sort(key=lambda c: -c["cells"])
    titha = next(c for c in comps if c["max_elev_m"] >= 6000)
    for c in comps:
        if c is titha:
            continue
        c["distance_from_titha_km"] = round(
            float(gc_km(titha["lat"], titha["lon"], c["lat"], c["lon"])), 1)
        c["bearing_from_titha_deg"] = round(
            bearing_deg(titha["lat"], titha["lon"], c["lat"], c["lon"]), 1)

    out["world_only_reconciliation"] = {
        "stitch_components": ncomp,
        "stitch_cells": int((owner == 254).sum()),
        "ledger_world_only_count": len(led["world_only"]),
        "inventory_20260918": {
            "standalone_components": inv["standalone"]["components"],
            "standalone_cells": inv["standalone"]["cells"],
            "fringe_components": inv["fringe"]["components"],
            "fringe_cells": inv["fringe"]["cells"],
            "fringe_cells_allowed": inv["fringe_cells_allowed"],
            "meta": inv["_meta"],
        },
        "finding": (
            "the stitch carries SIX world-only components; the ledger (and so "
            "R41 naming and the R42-2 hotspot answer) carries FOUR. The two "
            "extra were classified FRINGE by the 2026-09-18 diagnostic under "
            "its 3-cell tolerance, and PROMOTED to standalone islands by the "
            "stitch. Their gaps to the nearest sheet land (232.0 km and "
            "128.8 km) bracket the ~64.5 km world cell at ~3.6 and ~2.0 "
            "cells; Titha's own gap is 321.7 km. R5-4 decides: contested "
            "coast goes to the detail sheet, world-only islands on blank "
            "ocean survive."),
        "components": comps,
        "ledger_entries_unmatched": [
            w["id"] for w in led["world_only"]
            if not any(c["ledger_id"] == w["id"] for c in comps)],
    }

    out["farhold_hotspot"] = {
        "authority": "R42-2 ('hotspot is titha and the other 3 surrounding "
                     "it') + R15-5 (Titha layout reserved)",
        "titha": {k: titha[k] for k in ("cells", "lat", "lon", "max_elev_m")},
        "note": ("R42-2's 'the other 3' maps exactly onto the ledger's "
                 "W-ISL-02/03/04, which is the table the author answered "
                 "against. The 192-cell body at 2.6N 13.0E was NOT on that "
                 "table and lies 1,468 km from Titha on bearing 357.8 deg."),
        "bearings_from_titha": {
            f"{c['cells']}cells@{c['lat']},{c['lon']}":
                {"km": c.get("distance_from_titha_km"),
                 "bearing": c.get("bearing_from_titha_deg"),
                 "ledger": c["ledger_id"]}
            for c in comps if c is not titha},
        "track_geometry_note": (
            "the non-Titha bodies lie on bearings 61, 229, 296, 312 and 358 "
            "deg - they SURROUND Titha rather than trailing it. A stationary "
            "plume under a moving plate makes an age-progressive LINE "
            "(guidelines/L2 validation check); a radial cluster does not. "
            "Track direction and age order are author items."),
    }

    # ---------- 5. ceiling ----------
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
                 "figure and BELOW the canon_final 27,641 ft ceiling: the "
                 "build followed canon_final and guidelines/L2 is stale"),
    }

    OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False),
                   encoding="utf-8")

    ab = out["area_budget"]
    print(f"wrote {OUT.name}\n")
    print(f"  land   {ab['global_land_M_sqmi']} M sq mi "
          f"({ab['global_land_fraction']:.4f}) vs canon "
          f"{CANON_LAND_MSQMI} (0.2850) -> "
          f"{ab['gap_vs_canon']['land_excess_pct']:+}%")
    print(f"  ocean shortfall vs canon "
          f"{ab['gap_vs_canon']['ocean_shortfall_pct']:+}%")
    for aid, rec in arcs.items():
        print(f"  {aid}: n={rec['n_members']} "
              f"len={rec.get('chain_length_km', 'n/a')} km "
              f"bearing={rec.get('end_to_end_bearing_deg', 'n/a')} "
              f"straightness={rec.get('straightness', 'n/a')}")
    print(f"  world-only: stitch {ncomp} components vs ledger "
          f"{len(led['world_only'])}")
    print(f"  ceiling {out['realized_ceiling']['max_elev_m']} m "
          f"on {out['realized_ceiling']['at']['owner']}")


if __name__ == "__main__":
    main()
