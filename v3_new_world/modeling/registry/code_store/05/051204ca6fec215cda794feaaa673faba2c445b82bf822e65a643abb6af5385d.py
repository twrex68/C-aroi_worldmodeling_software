"""Farhold hotspot track geometry (S9 stage-A evidence).

The R30-annex stage-A open item "Farhold track direction and age order"
(R42-2 / R15-5) asks for a direction. This measures whether the AUTHOR'S OWN
Farhold group assignment (R41: "the Farhold Islands (LP + the world ocean) -
Titha's group: all four world-only islands belong to it") already carries
one, so the author can confirm or correct a measured candidate instead of
supplying a bearing from nothing.

Method: take every island the authored gazetteer places in the Farhold
group, measure great-circle distance and initial bearing from Titha, then
split the group by bearing coherence. A hotspot track is an age-progressive
LINE (guidelines/L2 validation check); satellites around the active edifice
are not part of the trail. Reports the trailing limb's least-squares
great-circle trend, each member's along-track distance, and the size
gradient that an age progression should show.

MEASUREMENT ONLY. Decides nothing; proposes nothing as canon. Bearings and
distances are geometry, not ages: the age ORDER remains the author's.

Inputs (frozen): island_gazetteer_authored_v1.json,
world_stitch_20260921_v1/world_stitch_v1.npz (for the world-only members,
whose lat/lon the gazetteer leaves null).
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
GAZ = RF / "island_gazetteer_authored_v1.json"
OUT = RF / "farhold_track_20260921_v1.json"

BEARING_WINDOW_DEG = 45.0    # half-width for "coherent limb" membership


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


def unit(lat, lon):
    p, l = np.radians(lat), np.radians(lon)
    return np.array([np.cos(p) * np.cos(l), np.cos(p) * np.sin(l), np.sin(p)])


def main():
    if OUT.exists():
        raise SystemExit("REFUSED (S7-06 guard): output exists")

    gaz = json.loads(GAZ.read_text(encoding="utf-8"))
    z = np.load(STITCH / "world_stitch_v1.npz", allow_pickle=False)
    elev, owner = z["elev"], z["owner"]
    H, W = owner.shape
    lat1, lon1 = M.world_latlon((H, W))
    LA = np.repeat(lat1[:, None], W, 1)
    LO = np.repeat(lon1[None, :], H, 0)

    # world-only members: the gazetteer leaves their lat/lon null, so take
    # them from the stitch's owner=254 components (ordered by size, as the
    # ledger's W-ISL numbering was)
    lab, n = ndimage.label(owner == 254, np.ones((3, 3), bool))
    wo = []
    for i in range(1, n + 1):
        m = lab == i
        wo.append({"cells": int(m.sum()),
                   "lat": float(LA[m].mean()), "lon": float(LO[m].mean()),
                   "peak_m": float(elev[m].max())})
    wo.sort(key=lambda c: -c["cells"])
    titha = next(c for c in wo if c["peak_m"] >= 6000)
    # ledger W-ISL numbering skipped the two fringe-promoted bodies; join the
    # gazetteer's W-ISL ids to the ledgered components by size order
    ledgered = [c for c in wo
                if c["cells"] in (237, 73, 11, 11) and c["peak_m"] < 6000.1]
    ledgered.sort(key=lambda c: -c["cells"])
    wids = {}
    for k, c in enumerate(ledgered, 1):
        wids[f"W-ISL-{k:02d}"] = c

    rows = [r for r in gaz["islands"]
            if (r.get("group") or "").startswith("Farhold")]
    members = []
    for r in rows:
        led = r.get("ledger") or {}
        la, lo = led.get("lat"), led.get("lon")
        if la is None and r["id"] in wids:
            la, lo = wids[r["id"]]["lat"], wids[r["id"]]["lon"]
        if la is None:
            members.append({"id": r["id"], "name": r.get("name"),
                            "rough_sqmi": r.get("rough_sqmi"),
                            "lat": None, "lon": None,
                            "note": "no coordinate available"})
            continue
        members.append({
            "id": r["id"], "name": r.get("name"),
            "rough_sqmi": (float(r["rough_sqmi"])
                           if r.get("rough_sqmi") not in (None, "") else None),
            "lat": round(float(la), 3), "lon": round(float(lo), 3),
            "km_from_titha": round(float(gc_km(titha["lat"], titha["lon"],
                                               la, lo)), 1),
            "bearing_from_titha_deg": round(
                bearing_deg(titha["lat"], titha["lon"], float(la),
                            float(lo)), 1),
        })

    placed = [m for m in members if m.get("km_from_titha") is not None
              and m["km_from_titha"] > 1.0]

    # dominant bearing: circular mean weighted by nothing (geometry only)
    br = np.radians([m["bearing_from_titha_deg"] for m in placed])
    mean_b = (np.degrees(np.arctan2(np.sin(br).mean(),
                                    np.cos(br).mean())) + 360) % 360

    def angdiff(a, b):
        return abs((a - b + 180) % 360 - 180)

    limb = [m for m in placed
            if angdiff(m["bearing_from_titha_deg"], mean_b) <= BEARING_WINDOW_DEG]
    off = [m for m in placed if m not in limb]
    lb = np.radians([m["bearing_from_titha_deg"] for m in limb])
    limb_b = (np.degrees(np.arctan2(np.sin(lb).mean(),
                                    np.cos(lb).mean())) + 360) % 360

    # great-circle trend through Titha + the limb: pole = smallest-singular
    # vector of the member unit vectors; along-track = angle from Titha
    P = np.array([unit(titha["lat"], titha["lon"])]
                 + [unit(m["lat"], m["lon"]) for m in limb])
    _, _, vt = np.linalg.svd(P - P.mean(axis=0))
    pole = vt[-1] / np.linalg.norm(vt[-1])
    cross_km = [round(float(abs(np.dot(unit(m["lat"], m["lon"]), pole))
                            * M.RADIUS_KM), 1) for m in limb]
    limb_sorted = sorted(limb, key=lambda m: m["km_from_titha"])

    sizes = [m["rough_sqmi"] for m in limb_sorted if m["rough_sqmi"]]
    dists = [m["km_from_titha"] for m in limb_sorted if m["rough_sqmi"]]
    corr = (float(np.corrcoef(dists, sizes)[0, 1])
            if len(sizes) > 2 else None)

    out = {
        "producer": "c1_farhold_track_v1.py",
        "date": str(date.today()),
        "authority": "R41 (the author's Farhold group assignment), R42-2 "
                     "(hotspot = Titha + the other 3), R15-5 (Titha layout "
                     "reserved). MEASUREMENT ONLY - geometry, not ages.",
        "provenance": {"gazetteer_authored": sha256(GAZ),
                       "world_stitch_npz": sha256(STITCH / "world_stitch_v1.npz"),
                       "radius_km": M.RADIUS_KM,
                       "bearing_window_deg": BEARING_WINDOW_DEG},
        "titha": {"lat": round(titha["lat"], 3), "lon": round(titha["lon"], 3),
                  "cells": titha["cells"], "peak_m": titha["peak_m"],
                  "rough_sqmi": next((m["rough_sqmi"] for m in members
                                      if m["id"] == "W-ISL-01"), None)},
        "group_size": len(rows),
        "members": members,
        "trailing_limb": {
            "definition": f"members within {BEARING_WINDOW_DEG} deg of the "
                          "group's circular-mean bearing from Titha",
            "n": len(limb),
            "mean_bearing_from_titha_deg": round(limb_b, 1),
            "bearing_spread_deg": [
                round(min(m["bearing_from_titha_deg"] for m in limb), 1),
                round(max(m["bearing_from_titha_deg"] for m in limb), 1)],
            "length_km": round(max(m["km_from_titha"] for m in limb), 1),
            "nearest_km": round(min(m["km_from_titha"] for m in limb), 1),
            "cross_track_offsets_km": cross_km,
            "max_cross_track_km": round(max(cross_km), 1),
            "order_outward": [
                {"id": m["id"], "km": m["km_from_titha"],
                 "bearing": m["bearing_from_titha_deg"],
                 "rough_sqmi": m["rough_sqmi"]} for m in limb_sorted],
            "size_vs_distance_corr": (round(corr, 3)
                                      if corr is not None else None),
        },
        "off_limb": [
            {"id": m["id"], "km": m["km_from_titha"],
             "bearing": m["bearing_from_titha_deg"],
             "rough_sqmi": m["rough_sqmi"], "lat": m["lat"], "lon": m["lon"]}
            for m in off],
        "reading": (
            "IF the author's Farhold grouping is a hotspot track, the "
            "trailing limb's bearing is the plate-motion direction and Titha "
            "(largest, and the only member carrying an active canon peak) is "
            "the young end: islands grow OLDER outward along the limb. This "
            "is the geometry the grouping already implies; the age order and "
            "whether the near satellites belong to the trail or to Titha's "
            "own edifice remain author items."),
        "flags": [],
    }

    for m in out["off_limb"]:
        if m["km"] > 10000:
            out["flags"].append(
                f"{m['id']} is {m['km']:.0f} km from Titha at "
                f"({m['lat']}, {m['lon']}) - that is the Isles of Fain "
                f"neighbourhood, not Farhold. Looks like a group-column slip "
                f"in the authored CSV; the author's CSV wins, so this needs "
                f"a confirm, not a silent move.")
    if any(m["rough_sqmi"] is None for m in limb):
        out["flags"].append("some limb members carry no area figure")

    OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False),
                   encoding="utf-8")

    tl = out["trailing_limb"]
    print(f"wrote {OUT.name}\n")
    print(f"  Farhold group: {len(rows)} rows, {len(placed)} with coordinates")
    print(f"  trailing limb: n={tl['n']}  bearing={tl['mean_bearing_from_titha_deg']} deg "
          f"(spread {tl['bearing_spread_deg']})")
    print(f"  length {tl['nearest_km']} -> {tl['length_km']} km, "
          f"max cross-track {tl['max_cross_track_km']} km")
    print(f"  size-vs-distance corr: {tl['size_vs_distance_corr']}")
    print(f"  off-limb: {[(m['id'], m['km'], m['bearing']) for m in out['off_limb']]}")
    for f in out["flags"]:
        print(f"  FLAG: {f}")


if __name__ == "__main__":
    main()
