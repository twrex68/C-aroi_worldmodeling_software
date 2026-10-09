"""Farhold hotspot track geometry v3 (S9 stage-A evidence).

The R30-annex stage-A open item "Farhold track direction and age order"
(R42-2 / R15-5) asks for a direction. This measures whether the AUTHOR'S OWN
Farhold group assignment (R41: "the Farhold Islands (LP + the world ocean) -
Titha's group: all four world-only islands belong to it") already carries
one, so the author can confirm or correct a measured candidate rather than
supply a bearing from nothing.

v2 supersedes v1 (preserved), which had two defects found on its own run:
  * W-ISL ids were joined to the wrong components (W-ISL-01 IS Titha; v1
    mapped it to the next body down);
  * the trailing limb was selected by a bearing window alone, which is
    distance-blind, so LP-ISL-097 -- 18,739 km away in the Isles of Fain
    cluster -- was admitted and dragged the fit (max cross-track 5,714 km).

Method: fit a great circle through Titha and the group by SVD, then reject
iteratively on CROSS-TRACK distance (a track is a line, so a member far off
the line is not on it). Survivors split by along-track sign into limbs.
Report each member's along-track distance and the size gradient an age
progression should show.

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
OUT = RF / "farhold_track_20260921_v3.json"

CROSS_TRACK_TOL_KM = 750.0   # ~11 world cells; a track is a line, not a field
LEDGER_CELLS = [237, 73, 11, 11]      # W-ISL-01..04 as the ledger sized them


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


def fit_pole(vecs):
    """Pole of the best-fit great circle through a set of unit vectors."""
    _, _, vt = np.linalg.svd(np.asarray(vecs))
    v = vt[-1]
    return v / np.linalg.norm(v)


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

    # ---- world-only members (gazetteer leaves their lat/lon null) ----
    lab, n = ndimage.label(owner == 254, np.ones((3, 3), bool))
    wo = []
    for i in range(1, n + 1):
        m = lab == i
        wo.append({"cells": int(m.sum()),
                   "lat": float(LA[m].mean()), "lon": float(LO[m].mean()),
                   "peak_m": float(elev[m].max())})
    wo.sort(key=lambda c: -c["cells"])
    titha = next(c for c in wo if c["peak_m"] >= 6000)

    # W-ISL-01..04 are the four LEDGERED components by size, Titha first.
    # The stitch's two extra (fringe-promoted) bodies were never ledgered and
    # so never carried a W-ISL id -- they are excluded here by construction
    # and reported separately in the stage-A measurements artifact.
    pool = list(wo)
    ledgered = []
    for want in LEDGER_CELLS:
        hit = next((c for c in pool if c["cells"] == want), None)
        if hit is not None:
            ledgered.append(hit)
            pool.remove(hit)
    ledgered.sort(key=lambda c: -c["cells"])
    assert ledgered and ledgered[0] is titha, "W-ISL-01 must be Titha"
    wids = {f"W-ISL-{k:02d}": c for k, c in enumerate(ledgered, 1)}

    # ---- assemble the authored group ----
    rows = [r for r in gaz["islands"]
            if (r.get("group") or "").startswith("Farhold")]
    members = []
    for r in rows:
        led = r.get("ledger") or {}
        la, lo = led.get("lat"), led.get("lon")
        src = "gazetteer ledger"
        if la is None and r["id"] in wids:
            la, lo = wids[r["id"]]["lat"], wids[r["id"]]["lon"]
            src = "world stitch component"
        rec = {"id": r["id"], "name": r.get("name"),
               "rough_sqmi": (float(r["rough_sqmi"])
                              if r.get("rough_sqmi") not in (None, "") else None),
               "coord_source": src if la is not None else None}
        if la is None:
            rec.update(lat=None, lon=None, note="no coordinate available")
        else:
            rec.update(
                lat=round(float(la), 3), lon=round(float(lo), 3),
                km_from_titha=round(float(gc_km(titha["lat"], titha["lon"],
                                                la, lo)), 1),
                bearing_from_titha_deg=round(
                    bearing_deg(titha["lat"], titha["lon"],
                                float(la), float(lo)), 1))
        members.append(rec)

    is_titha = lambda m: m["id"] == "W-ISL-01"
    placed = [m for m in members
              if m.get("lat") is not None and not is_titha(m)]

    # ---- iterative cross-track rejection about a great circle ----
    tv = unit(titha["lat"], titha["lon"])
    keep = list(placed)
    rejected = []
    while True:
        pole = fit_pole([tv] + [unit(m["lat"], m["lon"]) for m in keep])
        xt = {m["id"]: abs(float(np.dot(unit(m["lat"], m["lon"]), pole)))
              * M.RADIUS_KM for m in keep}
        worst = max(xt, key=xt.get)
        if xt[worst] <= CROSS_TRACK_TOL_KM or len(keep) <= 2:
            break
        m = next(k for k in keep if k["id"] == worst)
        m["cross_track_km"] = round(xt[worst], 1)
        rejected.append(m)
        keep.remove(m)

    pole = fit_pole([tv] + [unit(m["lat"], m["lon"]) for m in keep])
    # along-track: signed angle from Titha within the fitted plane
    ref = np.cross(pole, tv)
    ref /= np.linalg.norm(ref)
    for m in keep:
        v = unit(m["lat"], m["lon"])
        m["cross_track_km"] = round(
            abs(float(np.dot(v, pole))) * M.RADIUS_KM, 1)
        m["along_track_km"] = round(
            float(np.arctan2(np.dot(v, ref), np.dot(v, tv))) * M.RADIUS_KM, 1)

    pos = [m for m in keep if m["along_track_km"] > 0]
    neg = [m for m in keep if m["along_track_km"] <= 0]
    # the principal limb is the populated side; a hotspot trail is the run of
    # islands, not whichever side the SVD happened to sign positive
    if len(neg) > len(pos):
        pos, neg = neg, pos
        for m in keep:
            m["along_track_km"] = round(-m["along_track_km"], 1)
    limb = sorted(pos, key=lambda m: m["along_track_km"])
    other = sorted(neg, key=lambda m: -m["along_track_km"])

    def trend(ms):
        if not ms:
            return None
        bs = np.radians([m["bearing_from_titha_deg"] for m in ms])
        return round(float((np.degrees(np.arctan2(np.sin(bs).mean(),
                                                  np.cos(bs).mean())) + 360)
                           % 360), 1)

    sizes = [m["rough_sqmi"] for m in limb if m["rough_sqmi"]]
    dists = [m["along_track_km"] for m in limb if m["rough_sqmi"]]
    corr = float(np.corrcoef(dists, sizes)[0, 1]) if len(sizes) > 2 else None

    titha_sqmi = next((m["rough_sqmi"] for m in members if is_titha(m)), None)

    out = {
        "producer": "c1_farhold_track_v3.py",
        "date": str(date.today()),
        "authority": "R41 (the author's Farhold group assignment), R42-2 "
                     "(hotspot = Titha + the other 3), R15-5 (Titha layout "
                     "reserved). MEASUREMENT ONLY - geometry, not ages. "
                     "Supersedes v1/v2 (preserved). v1: wrong W-ISL join + "
                     "distance-blind limb selection. v2: fixed both, but "
                     "labelled the ONE-member side the trailing limb and "
                     "the 14-member side the opposite - v3 names the "
                     "principal limb by member count.",
        "provenance": {
            "gazetteer_authored": sha256(GAZ),
            "world_stitch_npz": sha256(STITCH / "world_stitch_v1.npz"),
            "radius_km": M.RADIUS_KM,
            "cross_track_tol_km": CROSS_TRACK_TOL_KM,
        },
        "titha": {"id": "W-ISL-01", "lat": round(titha["lat"], 3),
                  "lon": round(titha["lon"], 3), "cells": titha["cells"],
                  "peak_m": titha["peak_m"], "rough_sqmi": titha_sqmi},
        "group_rows": len(rows),
        "members": members,
        "principal_limb": {
            "definition": "members surviving cross-track rejection about "
                          "the best-fit great circle through Titha, on "
                          "the MORE POPULATED along-track side",
            "n": len(limb),
            "mean_bearing_from_titha_deg": trend(limb),
            "bearing_spread_deg": ([round(min(m["bearing_from_titha_deg"]
                                              for m in limb), 1),
                                    round(max(m["bearing_from_titha_deg"]
                                              for m in limb), 1)]
                                   if limb else None),
            "along_track_span_km": ([min(m["along_track_km"] for m in limb),
                                     max(m["along_track_km"] for m in limb)]
                                    if limb else None),
            "max_cross_track_km": (max(m["cross_track_km"] for m in limb)
                                   if limb else None),
            "order_outward": [
                {"id": m["id"], "along_track_km": m["along_track_km"],
                 "cross_track_km": m["cross_track_km"],
                 "bearing": m["bearing_from_titha_deg"],
                 "rough_sqmi": m["rough_sqmi"]} for m in limb],
            "size_vs_along_track_corr": (round(corr, 3)
                                         if corr is not None else None),
        },
        "counter_limb": [
            {"id": m["id"], "along_track_km": m["along_track_km"],
             "cross_track_km": m["cross_track_km"],
             "bearing": m["bearing_from_titha_deg"],
             "rough_sqmi": m["rough_sqmi"]} for m in other],
        "off_track_rejected": [
            {"id": m["id"], "km_from_titha": m["km_from_titha"],
             "bearing": m["bearing_from_titha_deg"],
             "cross_track_km": m["cross_track_km"],
             "lat": m["lat"], "lon": m["lon"],
             "rough_sqmi": m["rough_sqmi"]} for m in rejected],
        "reading": (
            "IF the author's Farhold grouping is a hotspot track, the "
            "trailing limb's bearing is the plate-motion direction and Titha "
            "-- the largest member and the only one carrying an active canon "
            "peak (6,500 m, R15-5) -- is the young end: islands grow OLDER "
            "outward along the limb. That is the geometry the author's own "
            "grouping already implies. The age order, and whether the near "
            "satellites belong to the trail or to Titha's own edifice, "
            "remain author items."),
        "flags": [],
    }

    for m in out["off_track_rejected"]:
        if m["km_from_titha"] > 10000:
            out["flags"].append(
                f"{m['id']} sits {m['km_from_titha']:.0f} km from Titha at "
                f"({m['lat']}, {m['lon']}) -- that is the Isles of Fain "
                f"neighbourhood (ARC-03), not Farhold. Reads as a "
                f"group-column slip in the authored CSV. The author's CSV "
                f"wins (R41), so this needs a confirm, never a silent move.")
    miss = [m["id"] for m in members if m.get("lat") is None]
    if miss:
        out["flags"].append(f"no coordinate for: {', '.join(miss)}")

    OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False),
                   encoding="utf-8")

    tl = out["principal_limb"]
    print(f"wrote {OUT.name}\n")
    print(f"  Farhold group: {len(rows)} rows, {len(placed)} placed "
          f"(excl. Titha)")
    print(f"  trailing limb n={tl['n']} bearing={tl['mean_bearing_from_titha_deg']} deg "
          f"spread={tl['bearing_spread_deg']}")
    print(f"  along-track span {tl['along_track_span_km']} km, "
          f"max cross-track {tl['max_cross_track_km']} km")
    print(f"  size vs along-track corr: {tl['size_vs_along_track_corr']}")
    print(f"  counter limb: {[(m['id'], m['along_track_km']) for m in out['counter_limb']]}")
    print(f"  rejected off-track: "
          f"{[(m['id'], m['cross_track_km']) for m in out['off_track_rejected']]}")
    for f in out["flags"]:
        print(f"  FLAG: {f}")


if __name__ == "__main__":
    main()
