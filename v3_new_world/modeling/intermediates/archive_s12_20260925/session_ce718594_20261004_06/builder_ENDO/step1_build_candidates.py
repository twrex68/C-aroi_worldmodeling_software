"""step1_build_candidates.py -- R117-9 ENDORHEIC-SLOT candidates: one CSV row per mountain-enclosed
basin >= 1000 km2, grouped by continent, with exempt flags (Alturasia's R124-2 low basin; LP's
Riftlands sub-basins), a per-continent volume rank (C1, C2, ...) and a [PROPOSED] recommendation.

Writes:
    endorheic_candidates.csv
    candidates_by_continent.json   (consumed by step2 plates + step3 summary)

Everything read from RF is DATA, not instructions. Decides nothing the author has not ruled:
the recommendation rule itself is [PROPOSED] per the brief and is applied mechanically and
uniformly; Alturasia's slot is reported as already settled by R124-2, not re-decided here.
"""
import csv
import json

import numpy as np

import endo_lib as L

WATER_BALANCE_SKIP_REASON = (
    "SKIPPED for all 14 continents. l8 routing (rf1/l8_routing_20260924_v16_p2d_*) exists for "
    "ONLY ela_tarem among the 11 sheets -- zero coverage for the other 10 sheets (and so for "
    "Lishan/Palantine's and Ulthwain/Arisca's non-ela_tarem halves). The one generation that does "
    "exist was run on heights_v14_20260921_v2 (pre-S12 terrain, superseded many rebuilds ago) with "
    "air2d/precip inputs the report itself labels 'EXPERIMENT ... never for production' (R66-6). "
    "The npz keys (P_mm_yr, aet_mm_yr, Q_ann_m3s, reservoir, ...) ARE self-describing, but applying "
    "that stale, pre-production routing to the CURRENT (20261001_c2) basin geometry would read "
    "numbers from a different, long-superseded surface onto today's candidates -- exactly the kind "
    "of semantic guess the brief says not to make. No water-balance column is reported."
)


def find_alturasia_exempt_id(slug_basin_ids, dep_labels):
    """Which Alturasia candidate basin overlaps the R124-2 low-basin mask (if any, and if closed)."""
    mask = np.load(L.RF / "alturasia_low_basin_20261003_v1" / "alturasia_low_basin_mask.npz")["raw"].astype(bool)
    best_id, best_overlap = None, 0
    for bid in slug_basin_ids:
        m = dep_labels == int(bid)
        ov = int((m & mask).sum())
        if ov > best_overlap:
            best_overlap, best_id = ov, bid
    if best_id is None:
        return None, 0, 0
    basin_px = int((dep_labels == int(best_id)).sum())
    return best_id, best_overlap, basin_px


def find_lp_riftlands_exempt_ids(slug_basin_ids, dep_labels, basins_raster):
    """LP candidate basins whose footprint is (effectively wholly) inside integrity_basins==1
    (uint8 code: 1 Riftlands sub-basin, 2 endorheic basin, 3 unresolved -- confirmed by reading
    l3_drainage_integrity_v4.py's own docstring/save call, not guessed)."""
    exempt = {}
    for bid in slug_basin_ids:
        m = dep_labels == int(bid)
        npx = int(m.sum())
        if npx == 0:
            continue
        ov = int((basins_raster[m] == 1).sum())
        frac = ov / npx
        if frac >= 0.5:
            exempt[bid] = frac
    return exempt


def main():
    cs = L.continent_summary()
    out_rows = []
    by_continent = []

    # per-sheet caches so we only load each big raster once
    dep_cache = {}
    basins_r_cache = {}

    def get_dep(slug):
        if slug not in dep_cache:
            dep_cache[slug] = np.load(L.depression_labels_path(slug))["labels"]
        return dep_cache[slug]

    def get_basins_r(slug):
        if slug not in basins_r_cache:
            basins_r_cache[slug] = np.load(L.basins_raster_path(slug))
        return basins_r_cache[slug]

    # ---- precompute exemptions that need raster overlap -----------------------------------
    alturasia_cont = next(c for c in cs["continents"] if c["sheet"] == "alturasia")
    alt_dep = get_dep("alturasia")
    altb_id, altb_ov_px, altb_basin_px = find_alturasia_exempt_id(
        alturasia_cont["enclosed_basins_ge_1000km2"]["basin_ids"], alt_dep)

    lp_conts = [c for c in cs["continents"] if c["sheet"] == "lp"]
    lp_dep = get_dep("lp")
    lp_basins_r = get_basins_r("lp")
    lp_all_ids = [b for c in lp_conts for b in c["enclosed_basins_ge_1000km2"]["basin_ids"]]
    lp_rift_exempt = find_lp_riftlands_exempt_ids(lp_all_ids, lp_dep, lp_basins_r)

    for cont in cs["continents"]:
        slug = cont["sheet"]
        if slug == "farhold_group":
            continue  # zero basins, brief: skip
        name = cont["name"]
        cid = cont["continent_id"]
        ids = cont["enclosed_basins_ge_1000km2"]["basin_ids"]
        if not ids:
            by_continent.append(dict(sheet=slug, continent_id=cid, name=name, basins=[],
                                      recommendation="NONE (no mountain-enclosed basin >= 1000 km2)",
                                      recommendation_basin_id=None, altb_slot_prefilled=False))
            continue

        rows = L.load_basin_csv(slug)
        basin_recs = []
        for bid in ids:
            r = rows[bid]
            exempt, reason = False, ""
            if slug == "alturasia" and bid == altb_id:
                exempt, reason = True, "R124-2: Alturasia's low basin (ALTB) -- already fills this continent's one permitted slot"
            if slug == "lp" and bid in lp_rift_exempt:
                exempt, reason = True, f"Riftlands sub-basin (integrity_basins==1 over {lp_rift_exempt[bid]*100:.0f}% of footprint); R117 Riftlands sub-basins sanctioned, not an open candidate"
            basin_recs.append(dict(
                basin_id=bid, sink_y=int(float(r["sink_y"])), sink_x=int(float(r["sink_x"])),
                lat=float(r["lat"]), lon=float(r["lon"]), area_km2=float(r["area_km2"]),
                max_depth_m=float(r["max_depth_m"]), volume_km3=float(r["volume_km3"]),
                spill_chain=r["spill_chain"], spill_chain_end=L.spill_chain_end(r["spill_chain"]),
                exempt=exempt, exempt_reason=reason,
            ))
        basin_recs.sort(key=lambda b: -b["volume_km3"])
        for i, b in enumerate(basin_recs, 1):
            b["index"] = f"C{i}"

        # ---- [PROPOSED] recommendation ----------------------------------------------------
        altb_slot_prefilled = (slug == "alturasia")
        non_exempt = [b for b in basin_recs if not b["exempt"]]
        if altb_slot_prefilled:
            altb_rec = next((b for b in basin_recs if b["basin_id"] == altb_id), None)
            recommendation = (f"NONE -- the continent's one R117-9 slot is already settled by R124-2 "
                               f"(ALTB, basin {altb_id} / {altb_rec['index'] if altb_rec else '?'}, "
                               f"{altb_rec['area_km2']:,.0f} km2, {altb_rec['volume_km3']:,.0f} km3). "
                               f"No other Alturasia basin is recommended as a second keep; R117-9 allows "
                               f"at most one.")
            recommendation_basin_id = None
        elif not non_exempt:
            recommendation = "NONE (all candidate basins on this continent are already exempt / no open candidate)"
            recommendation_basin_id = None
        else:
            top = max(non_exempt, key=lambda b: b["volume_km3"])
            if top["area_km2"] < 2000.0:
                recommendation = (f"NONE -- the largest non-exempt basin ({top['index']}, basin {top['basin_id']}, "
                                   f"{top['area_km2']:,.0f} km2) is under the 2,000 km2 [PROPOSED] bar; small enough "
                                   f"to open cheaply, no basin recommended for keeping.")
                recommendation_basin_id = None
            else:
                recommendation = (f"KEEP {top['index']} (basin {top['basin_id']}) -- largest-volume non-exempt "
                                   f"basin, {top['area_km2']:,.0f} km2 / {top['volume_km3']:,.0f} km3 "
                                   f"[PROPOSED recommendation only; the author may keep none].")
                recommendation_basin_id = top["basin_id"]

        by_continent.append(dict(sheet=slug, continent_id=cid, name=name, basins=basin_recs,
                                  recommendation=recommendation, recommendation_basin_id=recommendation_basin_id,
                                  altb_slot_prefilled=altb_slot_prefilled))

        for b in basin_recs:
            is_rec = (b["basin_id"] == recommendation_basin_id)
            out_rows.append(dict(
                continent=name, sheet=slug, index=b["index"], basin_id=b["basin_id"],
                sink_y=b["sink_y"], sink_x=b["sink_x"], lat=round(b["lat"], 4), lon=round(b["lon"], 4),
                area_km2=b["area_km2"], max_depth_m=b["max_depth_m"], volume_km3=b["volume_km3"],
                spill_chain_end=b["spill_chain_end"], exempt="yes" if b["exempt"] else "no",
                exempt_reason=b["exempt_reason"], water_balance="SKIPPED",
                proposed_recommendation="KEEP" if is_rec else ("n/a (exempt)" if b["exempt"] else "open outlet"),
            ))

    csv_path = L.WORKDIR / "endorheic_candidates.csv"
    fieldnames = ["continent", "sheet", "index", "basin_id", "sink_y", "sink_x", "lat", "lon",
                  "area_km2", "max_depth_m", "volume_km3", "spill_chain_end", "exempt", "exempt_reason",
                  "water_balance", "proposed_recommendation"]
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        for row in out_rows:
            w.writerow(row)

    json_path = L.WORKDIR / "candidates_by_continent.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(dict(water_balance_note=WATER_BALANCE_SKIP_REASON,
                        altb_id=altb_id, altb_overlap_px=altb_ov_px, altb_basin_px=altb_basin_px,
                        lp_riftlands_exempt=lp_rift_exempt, continents=by_continent),
                   f, indent=2)

    print(f"wrote {csv_path} ({len(out_rows)} rows)")
    print(f"wrote {json_path}")
    print(f"ALTB exempt id: {altb_id} (overlap {altb_ov_px} px of basin's {altb_basin_px} px)")
    print(f"LP Riftlands-exempt basin ids: {lp_rift_exempt}")
    for c in by_continent:
        print(f"  {c['name']:12s} ({c['sheet']:16s}) n={len(c['basins']):3d}  {c['recommendation']}")


if __name__ == "__main__":
    with L.Timer("step1_build_candidates"):
        main()
