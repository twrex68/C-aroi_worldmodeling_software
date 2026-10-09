"""Gazetteer round-2 ingest + L2 registry refresh (R45, S9).

The author's 2026-09-21 answers:
  Q3 - "Unledgered-A is Mon Alar, the rest to name later, rescan
        AUTHOR_ISLAND_GAZETTEER_v2.csv for names of many of the larger
        islands"; "W-ISL-04 and 03 are the same, the rest are all part of
        the Farhold Islands"
  Q2 - "assign as geology dictates" (the Farhold track direction)

Ingests the author's UPDATED CSV over gazetteer v2, emitting v3. Append-only
semantics: every changed field keeps its prior value in a `*_history` entry
with the authority, exactly as the R44 swap did. Nothing is deleted.

Carries three consequences the CSV implies but does not state:
  * LP-ISL-004 is renamed **Anasura -> Sana Ger**, and its chain with it,
    so **ARC-02 is renamed** in the L2 marine registry;
  * the two unledgered world bodies enter the gazetteer as real islands
    (R45), UNLEDGERED-A as **Mon Alar**;
  * the Farhold group gains the world bodies the author assigned to it.

Also writes the refreshed `l2_marine_registry_v2.json` so stage B reads one
current registry rather than a registry plus a pile of rulings.
"""
import csv
import hashlib
import io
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
CSV_IN = PROJECT / "AUTHOR_ISLAND_GAZETTEER_v2.csv"
GAZ_IN = RF / "island_gazetteer_authored_v2.json"
GAZ_OUT = RF / "island_gazetteer_authored_v3.json"
REG_IN = RF / "l2_marine_registry_v1.json"
REG_OUT = RF / "l2_marine_registry_v2.json"
ARCS = RF / "r44_arcs_and_areas_20260921_v1.json"
STITCH = RF / "world_stitch_20260921_v1"
KM2_PER_SQMI = 2.589988
AUTH = "R45 (author 2026-09-21): CSV round-2 rescan"


def sha256(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def blank(v):
    return v in (None, "", "Unnamed", "unnamed")


def main():
    if GAZ_OUT.exists() or REG_OUT.exists():
        raise SystemExit("REFUSED (S7-06 guard): output exists")

    gaz = json.loads(GAZ_IN.read_text(encoding="utf-8"))
    rows = {r["ID"]: r for r in csv.DictReader(
        io.open(CSV_IN, encoding="utf-8-sig"))}
    by_id = {r["id"]: r for r in gaz["islands"]}

    stats = {"named": 0, "renamed": 0, "regrouped": 0, "geology": 0}
    for iid, rec in by_id.items():
        c = rows.get(iid)
        if not c:
            continue
        for field, col, key in (("name", "Name", "name_history"),
                                ("group", "Chain name", "group_history"),
                                ("special_geology", "Special Geology",
                                 "geology_history")):
            was, now = rec.get(field), c.get(col)
            if blank(now) or (was or "") == (now or ""):
                continue
            rec.setdefault(key, []).append(
                {"was": was, "now": now, "authority": AUTH})
            rec[field] = now
            if field == "name":
                stats["named" if blank(was) else "renamed"] += 1
            elif field == "group":
                stats["regrouped"] += 1
            else:
                stats["geology"] += 1

    # ---- the two unledgered world bodies become real islands (R45) ----
    z = np.load(STITCH / "world_stitch_v1.npz", allow_pickle=False)
    land, owner, elev = z["land"], z["owner"], z["elev"]
    H, W = land.shape
    lat1, lon1 = M.world_latlon((H, W))
    LA = np.repeat(lat1[:, None], W, 1)
    LO = np.repeat(lon1[None, :], H, 0)
    edges = np.radians(M.WORLD_LAT_MAX
                       - np.arange(H + 1) * (2 * M.WORLD_LAT_MAX / H))
    row_km2 = ((M.RADIUS_KM ** 2) * np.radians(360.0 / W)
               * (np.sin(edges[:-1]) - np.sin(edges[1:])))
    lab, n = ndimage.label(land & (owner == 254), np.ones((3, 3), bool))
    comps = []
    for i in range(1, n + 1):
        m = lab == i
        comps.append({"cells": int(m.sum()),
                      "lat": round(float(LA[m].mean()), 3),
                      "lon": round(float(LO[m].mean()), 3),
                      "peak_m": round(float(elev[m].max()), 1),
                      "sqmi": round(float((m.sum(axis=1) * row_km2).sum())
                                    / KM2_PER_SQMI)})
    unledgered = sorted([c for c in comps if c["cells"] not in (237, 73, 11)],
                        key=lambda c: -c["cells"])
    added = []
    for k, c in enumerate(unledgered):
        wid = f"W-ISL-{5 + k:02d}"
        rec = {"id": wid,
               "name": "Mon Alar" if k == 0 else "Unnamed",
               "chain": None, "group": "Farhold Islands",
               "special_geology": None,
               "rough_sqmi": str(c["sqmi"]),
               "continent": "world ocean",
               "ledger": {"lat": c["lat"], "lon": c["lon"],
                          "n_cells": c["cells"], "peak_m": c["peak_m"]},
               "provenance": (
                   "ADDED R45: present in world_stitch_20260921_v1 but absent "
                   "from island_ledger_20260920_v1 (the 2026-09-18 diagnostic "
                   "filed it as 'fringe'). Confirmed a real drawn island on "
                   "world_islands_confirm_plate_v1.png, cropped from the "
                   "author's 8192x3848 map. Author: 'Unledgered-A is Mon "
                   "Alar, the rest to name later ... the rest are all part of "
                   "the Farhold Islands'")}
        gaz["islands"].append(rec)
        by_id[wid] = rec
        added.append((wid, rec["name"], c["cells"], c["sqmi"]))

    # ---- Farhold membership for the world bodies + the 03/04 pairing ----
    for wid in ("W-ISL-02", "W-ISL-03", "W-ISL-04"):
        r = by_id.get(wid)
        if r and r.get("group") != "Farhold Islands":
            r.setdefault("group_history", []).append(
                {"was": r.get("group"), "now": "Farhold Islands",
                 "authority": AUTH + " ('the rest are all part of the "
                                     "Farhold Islands')"})
            r["group"] = "Farhold Islands"
    for wid in ("W-ISL-03", "W-ISL-04"):
        r = by_id.get(wid)
        if r:
            r["pair_note"] = (
                "author 2026-09-21: 'W-ISL-04 and 03 are the same'. MEASURED: "
                "two distinct drawn bodies 345 km apart, both 11 cells in a "
                "4x3 bbox with near-identical footprints (masks differ by "
                "which corner is notched) and identical elevation ranges "
                "(121.98-149.70 m). Consistent with one stamp used twice. "
                "Recorded as a PAIR under one identity pending a one-line "
                "confirm; NOT merged, because they are two drawn bodies")

    gaz["version"] = 3
    gaz["date"] = str(date.today())
    gaz["authority"] = gaz.get("authority", "") + f" | v3: {AUTH}"
    gaz["supersedes"] = {"file": GAZ_IN.name, "sha256": sha256(GAZ_IN)}
    gaz["round2_csv"] = {"file": CSV_IN.name, "sha256": sha256(CSV_IN)}
    gaz["round2_stats"] = stats
    GAZ_OUT.write_text(json.dumps(gaz, indent=1, ensure_ascii=False),
                       encoding="utf-8")

    # ---- L2 marine registry v2 ----
    reg = json.loads(REG_IN.read_text(encoding="utf-8"))
    arcs = json.loads(ARCS.read_text(encoding="utf-8"))["arcs_refitted"]
    reg["version"] = 2
    reg["date"] = str(date.today())
    reg["authority"] = (reg["authority"] +
                        " | v2: R43 (CB-01 old-ocean closing; ocean mean "
                        "3,834 m; deepest -12,000 m), R44 (arc sets coexist; "
                        "one hotspot; Farhold->Fain swap), R45 (round-2 "
                        "names; Anasura -> Sana Ger)")
    reg["convergent_boundaries"][0].update({
        "authored_reading": "R43-1: an OLD OCEAN CLOSING - collision suture "
                            "WITH continental underthrusting (readings a+c)",
        "volcanism": "NON-VOLCANIC (canon_final/02 B1 rule preserved)",
        "trench": "RELICT scar only - subdued, sediment-buried; NOT one of "
                  "the three canonical deeps (R43-1)"})
    for a in reg["volcanic_arcs"]:
        fit = arcs.get(a["id"], {})
        a["geometry"] = {k: fit.get(k) for k in
                         ("n_members", "chain_length_km",
                          "end_to_end_bearing_deg", "straightness")}
        a["status"] = "island-bearing arc (R44-1)"
        if a["id"] == "ARC-02":
            a["name"] = "Sana Ger"
            a["renamed_from"] = "Anasura"
            a["rename_authority"] = AUTH + " (CSV v2: LP-ISL-004 Anasura -> " \
                                           "Sana Ger, chain with it)"
        if a["id"] == "ARC-03":
            a["members_note"] = ("FOUR members after the R44-2 "
                                 "Farhold->Fain transposition fix "
                                 "(LP-ISL-097 joined)")
    reg["island_less_arcs_R44_1"] = {
        "authority": "R44-1 (reading b): R42-2 named the arcs THAT HAVE "
                     "ISLANDS; these survive as continental cordilleras with "
                     "no offshore chain, which is why an island table could "
                     "not surface them",
        "members": ["B3 Ostral Trench (Kethara east, Andean-type)",
                    "B10 Kethara Trench (Kethara west margin)",
                    "B5 Austral Trench (southern continent south coast)",
                    "B7 Boreal Trench (northern coastal uplift + volcanics)"],
        "canonical_deeps": "-12000 / -11800 / -11500 m (R43-3) site on three "
                           "of these four - siting is ADQ-30"}
    reg["hotspot_tracks"][0].update({
        "count_authored": "ONE hotspot world-wide (R44-2); guidelines/L2's "
                          "Meridian Isles / Kethara swell / S-Ocean "
                          "seamounts are SUPERSEDED",
        "members": ["W-ISL-01 Titha Island (canon 6,500 m peak)",
                    "W-ISL-02", "W-ISL-03 + W-ISL-04 (pair)",
                    "W-ISL-05 Mon Alar", "W-ISL-06",
                    "plus the LP Farhold limb"],
        "track_geometry": "principal limb 14 members, bearing 041.9 deg, "
                          "1,152-5,004 km, max cross-track 604 km; Titha the "
                          "largest member and only active canon peak",
        "direction_authored": "R45: 'assign as geology dictates' -> the "
                              "stationary-plume reading: Titha is the YOUNG "
                              "active end, age increases NE along 041.9 deg, "
                              "plate motion NE. The size-vs-distance "
                              "correlation is only -0.364; that is expected "
                              "where edifice volume and erosion both vary, "
                              "and is recorded, not smoothed away"})
    reg["open_items"] = [
        "ADQ-30: which three of the four island-less margins carry the "
        "canonical deeps (-12000/-11800/-11500 m)",
        "ADQ-25: Titha layout - AUTHORED R45, realization pending",
        "ADQ-26 (deferred R43-4): Northern Sill / Sea Wall dimensions and "
        "crest datum, re-measured with the sea and climate runs",
        "gazetteer: the remaining unnamed islands (round 3+, 28 plates out)",
        "W-ISL-03 / W-ISL-04 'are the same' - recorded as a pair, one-line "
        "confirm outstanding",
    ]
    reg["supersedes"] = {"file": REG_IN.name, "sha256": sha256(REG_IN)}
    REG_OUT.write_text(json.dumps(reg, indent=1, ensure_ascii=False),
                       encoding="utf-8")

    print(f"wrote {GAZ_OUT.name} and {REG_OUT.name}\n")
    print(f"  round-2 CSV: named {stats['named']}, renamed {stats['renamed']}, "
          f"regrouped {stats['regrouped']}, geology {stats['geology']}")
    for wid, nm, ce, sq in added:
        print(f"  added {wid} '{nm}' ({ce} cells, ~{sq:,} sq mi) -> Farhold")
    print(f"  ARC-02 renamed Anasura -> Sana Ger")
    print(f"  registry v2: CB-01 relict, 4 island-less arcs, 1 hotspot, "
          f"track 041.9 deg")


if __name__ == "__main__":
    main()
