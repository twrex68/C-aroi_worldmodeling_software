"""R44 corrections: the Farhold/Fain transposition, the re-fitted arcs, and
the area table canon needs (S9).

The author's 2026-09-21 answers:
  Q2 - "farhold fain swap confirmed, transposition error on my end" ->
       LP-ISL-097 moves from the Farhold Islands to the Isles of Fain. That
       makes ARC-03 a FOUR-member arc, so its geometry is re-fitted here
       (the trench pairing in annex stage B keys off it).
  Q4 - "yes, replace, this was a new mapping exercise" -> canon's
       per-continent areas are replaced by the measured ones. This emits the
       table, mainland-only (canon lists islands separately as a ~9 M sq mi
       balance), so the canon edit is transcription, not arithmetic.
  Q5 - option (a): the drawn Polnaria sheet is the truth.

Also closes an accounting gap found while preparing the table: the R43-5
world total (154.27 M sq mi) covers the ELEVEN SHEETS ONLY and silently
excluded the world-only islands. They are measured here and added, so the
canon figure is complete.

Outputs a corrected gazetteer generation (v2, append-only: nothing is
deleted, the moved row carries its provenance) plus the arc/area JSON.
"""
import hashlib
import json
import sys
from datetime import date
from pathlib import Path

import numpy as np
from scipy import ndimage

PROJECT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import cearoi_metric_v1 as M

RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
GAZ_IN = RF / "island_gazetteer_authored_v1.json"
GAZ_OUT = RF / "island_gazetteer_authored_v2.json"
ATTR = RF / "land_attribution_20260921_v1.json"
STITCH = RF / "world_stitch_20260921_v1"
POLN = RF / "polnaria_world_20260919_v3/report.json"
OUT = RF / "r44_arcs_and_areas_20260921_v1.json"

KM2_PER_SQMI = 2.589988
MOVE_ID = "LP-ISL-097"
FROM_GROUP = "Farhold Islands"
TO_GROUP = "Isles of Fain"


def sha256(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def gc_km(a1, o1, a2, o2):
    p1, p2 = np.radians(a1), np.radians(a2)
    dl = np.radians(np.asarray(o2) - np.asarray(o1))
    a = (np.sin((p2 - p1) / 2) ** 2
         + np.cos(p1) * np.cos(p2) * np.sin(dl / 2) ** 2)
    return 2 * M.RADIUS_KM * np.arcsin(np.sqrt(np.clip(a, 0.0, 1.0)))


def bearing(a1, o1, a2, o2):
    p1, p2 = np.radians(a1), np.radians(a2)
    dl = np.radians(o2 - o1)
    y = np.sin(dl) * np.cos(p2)
    x = np.cos(p1) * np.sin(p2) - np.sin(p1) * np.cos(p2) * np.cos(dl)
    return float((np.degrees(np.arctan2(y, x)) + 360.0) % 360.0)


def chain_stats(pts):
    """pts: [(id, lat, lon)] -> ordered chain metrics."""
    best = (-1.0, 0)
    for i in range(len(pts)):
        for j in range(i + 1, len(pts)):
            d = float(gc_km(pts[i][1], pts[i][2], pts[j][1], pts[j][2]))
            if d > best[0]:
                best = (d, i)
    rem = list(range(len(pts)))
    order = [best[1]]
    rem.remove(best[1])
    while rem:
        c = pts[order[-1]]
        k = min(rem, key=lambda k: float(gc_km(c[1], c[2],
                                               pts[k][1], pts[k][2])))
        order.append(k)
        rem.remove(k)
    seq = [pts[k] for k in order]
    hops = [round(float(gc_km(seq[i][1], seq[i][2],
                              seq[i + 1][1], seq[i + 1][2])), 1)
            for i in range(len(seq) - 1)]
    e2e = float(gc_km(seq[0][1], seq[0][2], seq[-1][1], seq[-1][2]))
    return {
        "order": [{"id": s[0], "lat": s[1], "lon": s[2]} for s in seq],
        "hop_km": hops,
        "chain_length_km": round(sum(hops), 1),
        "end_to_end_km": round(e2e, 1),
        "end_to_end_bearing_deg": round(
            bearing(seq[0][1], seq[0][2], seq[-1][1], seq[-1][2]), 1),
        "straightness": round(e2e / sum(hops), 3) if sum(hops) else None,
    }


def main():
    if GAZ_OUT.exists() or OUT.exists():
        raise SystemExit("REFUSED (S7-06 guard): output exists")

    gaz = json.loads(GAZ_IN.read_text(encoding="utf-8"))
    attr = json.loads(ATTR.read_text(encoding="utf-8"))

    # ---- 1. the authored swap (append-only, provenance kept) ----
    moved = None
    for r in gaz["islands"]:
        if r["id"] == MOVE_ID:
            assert r.get("group") == FROM_GROUP, r.get("group")
            r["group"] = TO_GROUP
            r["group_history"] = [
                {"was": FROM_GROUP, "now": TO_GROUP,
                 "authority": "R44-2, author 2026-09-21: 'farhold fain swap "
                              "confirmed, transposition error on my end'",
                 "evidence": "the row sits at (17.4N, 114.4E), 18,739 km from "
                             "Titha and inside the Isles of Fain cluster "
                             "(LP-ISL-003 at 13.2N, 115.1E)"}]
            moved = r
    assert moved is not None, f"{MOVE_ID} not found"
    for v in gaz.get("volcanic_register", []):
        if v.get("id") == MOVE_ID:
            v["group"] = TO_GROUP
    gaz["version"] = 2
    gaz["date"] = str(date.today())
    gaz["authority"] = (gaz.get("authority", "") +
                        " | v2: R44-2 Farhold->Fain transposition fix "
                        "(LP-ISL-097), author-confirmed 2026-09-21")
    gaz["supersedes"] = {"file": GAZ_IN.name, "sha256": sha256(GAZ_IN)}
    GAZ_OUT.write_text(json.dumps(gaz, indent=1, ensure_ascii=False),
                       encoding="utf-8")

    # ---- 2. re-fit the arcs on the corrected grouping ----
    reg = gaz["volcanic_register"]
    arcs = {}
    for aid, group in (("ARC-01", "Deep Channel"), ("ARC-02", "Anasura"),
                       ("ARC-03", "Isles of Fain")):
        pts = [(r["id"], float(r["lat"]), float(r["lon"])) for r in reg
               if r["group"] == group and r.get("lat") is not None]
        # LP-ISL-097 is in the gazetteer rows, not the volcanic register
        if aid == "ARC-03":
            led = (moved.get("ledger") or {})
            if led.get("lat") is not None:
                pts.append((MOVE_ID, float(led["lat"]), float(led["lon"])))
        arcs[aid] = ({"n_members": len(pts), **chain_stats(pts)}
                     if len(pts) >= 2 else
                     {"n_members": len(pts),
                      "note": "single member - no trend measurable"})

    # ---- 3. world-only island area (the R43-5 accounting gap) ----
    z = np.load(STITCH / "world_stitch_v1.npz", allow_pickle=False)
    land, owner = z["land"], z["owner"]
    H, W = land.shape
    edges = np.radians(M.WORLD_LAT_MAX
                       - np.arange(H + 1) * (2 * M.WORLD_LAT_MAX / H))
    row_km2 = ((M.RADIUS_KM ** 2) * np.radians(360.0 / W)
               * (np.sin(edges[:-1]) - np.sin(edges[1:])))
    wo_mask = land & (owner == 254)
    wo_km2 = float((wo_mask.sum(axis=1) * row_km2).sum())
    lab, n = ndimage.label(wo_mask, np.ones((3, 3), bool))

    # ---- 4. the area table for the canon edit (mainland-only) ----
    NAMES = {"lp": "Lishan & Palantine", "kethara": "Kethara",
             "karas_guran": "Karas Guran",
             "arisca_ulthwain": "Ulthwain + Arisca",
             "alturasia": "Alturëasia", "kal_ushar": "Kal Ushar",
             "ela_tarem": "Ela Tarëm", "sironia": "Sironia",
             "maris": "Maris", "kal_torith": "Kal Torith"}
    rows, main_tot = [], 0.0
    for slug, s in attr["sheets"].items():
        mainland = s["area_fractional_Msqmi"] * (
            1 - s["island_share_of_fractional"])
        main_tot += mainland
        rows.append({"sheet": slug, "name": NAMES[slug],
                     "measured_mainland_Msqmi": round(mainland, 2),
                     "canon_old_Msqmi": s["canon_Msqmi"],
                     "delta_pct": round((mainland / s["canon_Msqmi"] - 1)
                                        * 100, 1)})
    rows.sort(key=lambda r: -r["measured_mainland_Msqmi"])

    poln = json.loads(POLN.read_text(encoding="utf-8"))
    poln_m = poln["polnaria_land_area_km2"] / KM2_PER_SQMI / 1e6
    isl_ten = attr["totals"]["island_area_fractional_Msqmi"]
    wo_m = wo_km2 / KM2_PER_SQMI / 1e6
    world = main_tot + isl_ten + poln_m + wo_m

    out = {
        "producer": "c1_r44_gazetteer_and_arcs_v1.py",
        "date": str(date.today()),
        "authority": "R44 (author answers of 2026-09-21): Q1 (b), Q2 "
                     "1 hotspot + Farhold/Fain swap, Q4 replace continent "
                     "areas, Q5 (a) Polnaria sheet is truth",
        "provenance": {"gazetteer_v1": sha256(GAZ_IN),
                       "land_attribution": sha256(ATTR),
                       "world_stitch": sha256(STITCH / "world_stitch_v1.npz"),
                       "radius_km": M.RADIUS_KM},
        "farhold_fain_swap": {
            "id": MOVE_ID, "from": FROM_GROUP, "to": TO_GROUP,
            "lat": (moved.get("ledger") or {}).get("lat"),
            "lon": (moved.get("ledger") or {}).get("lon"),
            "gazetteer_v2": GAZ_OUT.name,
            "effect": "Isles of Fain (ARC-03) becomes a FOUR-member arc; "
                      "Farhold drops to 19 rows. Re-fitted below."},
        "arcs_refitted": arcs,
        "world_only_islands": {
            "components": int(n), "cells": int(wo_mask.sum()),
            "area_Msqmi": round(wo_m, 2),
            "note": "measured at world-frame resolution (their native source "
                    "IS the world mask), so this figure carries the same "
                    "ANY-rule dilation as the raster - an upper bound"},
        "canon_area_table": {
            "basis": "area-preserving (fractional) measurement of the frozen "
                     "sheets, MAINLAND ONLY - canon lists islands separately",
            "continents": rows,
            "mainland_total_Msqmi": round(main_tot, 2),
            "islands_of_the_ten_Msqmi": round(isl_ten, 2),
            "polnaria_Msqmi": round(poln_m, 2),
            "polnaria_canon_old_Msqmi": 14.4,
            "world_only_islands_Msqmi": round(wo_m, 2),
            "world_total_Msqmi": round(world, 2),
            "canon_old_total_Msqmi": 152.66,
            "world_vs_canon_pct": round((world / 152.66 - 1) * 100, 1),
            "correction_note": "R43-5 quoted 154.27 for the world, which "
                               "covered the eleven sheets only and omitted "
                               "the world-only islands; this total includes "
                               "them.",
        },
    }
    OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False),
                   encoding="utf-8")

    print(f"wrote {GAZ_OUT.name} and {OUT.name}\n")
    print(f"  {MOVE_ID}: {FROM_GROUP} -> {TO_GROUP}")
    for aid, a in arcs.items():
        print(f"  {aid}: n={a['n_members']} "
              f"len={a.get('chain_length_km', '-')} km "
              f"bearing={a.get('end_to_end_bearing_deg', '-')} "
              f"straightness={a.get('straightness', '-')}")
    print(f"\n  mainland total   {main_tot:7.2f} M sq mi")
    print(f"  islands (ten)    {isl_ten:7.2f}")
    print(f"  Polnaria         {poln_m:7.2f}  (canon 14.4)")
    print(f"  world-only isls  {wo_m:7.2f}")
    print(f"  WORLD TOTAL      {world:7.2f}  vs canon 152.66 "
          f"({out['canon_area_table']['world_vs_canon_pct']:+}%)")


if __name__ == "__main__":
    main()
