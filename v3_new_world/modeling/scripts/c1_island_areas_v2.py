"""c1_island_areas_v2.py -- v1 + the Polnaria match: a gazetteer row without a ledger longitude (Polnaria's eight) is
matched by latitude and pixel count (v1 stopped there). -- v1's text follows.
c1_island_areas_v1.py -- every island's area REMEASURED on the rolled surfaces (S12, 2026-10-01; the author: "also make
sure to remeasure islands to get accurate area with the finer updates we've done").

What is measured. On each of the eleven sheets, the coastline of the rolled surface is the partition the rollout chain ran
on (c1_s12_rollout_v3/v4: v17e on Ela Tarem / Kal Ushar / Polnaria, v17b on Sironia, v17d elsewhere -- the Stage G
shoreline feather and the R86/R87 lake lobes); every later stage keeps water bit-exact and land above water (the
protection and land_above_sea gates), so the land mask is the partition's. Land = not ocean / fjord / lake / channel and
not a lake body (the island inventory's rule, c1_island_inventory_v2), labelled 8-connected -- the same labelling on the
same partitions, so each body joins the inventory row (sheet, body) exactly (the pixel counts are checked).

Names. The inventory joined each BODY to its nearest gazetteer island within (body radius + 60 km), so several bodies
could carry one id (on Maris, 1-px specks beside a 146-px island took its id). Here the join is ONE-TO-ONE: every
(gazetteer island of the sheet's continent, body) pair within (body radius + 60 km) is scored d_km + 30 km x |ln(A_new /
A_gazetteer)| (the gazetteer's rough area; a size mismatch of e costs 30 km) and assigned greedily by score, each id and
each body used once. A gazetteer island left without a body is listed with its nearest body (merged into a larger body,
or below the grid).

What is new. The AREA: every cell's own spherical area from the S12 sheet-geometry adapter (cearoi_s12_sheet_geom_v1:
the registration refit's per-cell area on the ten sheets, the fitted azimuthal-equidistant cell on Polnaria). The
inventory took the area of each ROW at the sheet's centre column for the ten affine sheets -- exact only where a row is a
parallel; on rotated sheets (Maris ~83 deg) a row crosses latitudes. The gazetteer's `rough_sqmi` is the S9 ledger's
rough figure on the v14 partitions (before Stage G).

Outputs (one generation folder): island_areas.json (per body: sheet, body, gazetteer id / name / group / chain, px,
area_km2, area_sqmi, the inventory's km2, the gazetteer's rough sq mi, both deltas, a flag when the body touches the sheet
edge (clipped there)); per sheet the mainland and island totals; per named group the totals; ISLAND_AREAS.md (the author
table, by sheet then group); report.json. World-only islands (the Farhold six) are listed from the inventory with status
"pending Stage H" -- their areas come from the world-island sheets.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from pathlib import Path

import numpy as np
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cearoi_s12_sheet_geom_v1 as SG
from c1_island_inventory_v2 import CONT, MATCH_KM, gc_km

PROJECT = Path(__file__).resolve().parents[3]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
INV = RF / "island_inventory_20260926_v2/inventory.json"
GAZ = RF / "island_gazetteer_authored_v3.json"
SQMI_KM2 = 2.589988110336
PART = {
    "alturasia": "partition_20260924_v17d_alturasia", "arisca_ulthwain": "partition_20260924_v17d_arisca_ulthwain",
    "ela_tarem": "partition_20260925_v17e_ela_tarem", "kal_torith": "partition_20260924_v17d_kal_torith",
    "kal_ushar": "partition_20260925_v17e_kal_ushar", "karas_guran": "partition_20260924_v17d_karas_guran",
    "kethara": "partition_20260924_v17d_kethara", "lp": "partition_20260924_v17d_lp",
    "maris": "partition_20260924_v17d_maris", "polnaria": "partition_20260925_v17e_polnaria",
    "sironia": "partition_20260924_v17b_sironia",
}
# the candidate final surfaces (audit F67) -- read only to check that every land cell stands above the water beside it
FINAL = {
    "ela_tarem": "20260929_r1", "lp": "20260929_r1", "kethara": "20260929_r1", "arisca_ulthwain": "20260929_r1",
    "sironia": "20260929_r1", "kal_torith": "20260929_r1", "alturasia": "20260929_v1", "karas_guran": "20260929_v1",
    "kal_ushar": "20260929_v1", "polnaria": "20260929_v1", "maris": "20260929_v1",
}
BLOCK = 256


def area_grid(geom, H, W):
    """Per-cell km2 (float64) in row blocks."""
    out = np.empty((H, W), np.float64)
    xs = np.arange(W, dtype=np.float64)
    for y0 in range(0, H, BLOCK):
        y1 = min(H, y0 + BLOCK)
        yy = np.repeat(np.arange(y0, y1, dtype=np.float64)[:, None], W, axis=1)
        xx = np.repeat(xs[None, :], y1 - y0, axis=0)
        out[y0:y1] = geom.area_km2(yy, xx)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--slugs", nargs="*", default=list(PART))
    a = ap.parse_args()
    out = Path(a.out)
    if out.exists():
        raise SystemExit(f"REFUSED: {out} exists")
    out.mkdir(parents=True)
    inv = json.loads(INV.read_text(encoding="utf-8"))
    gaz = {r["id"]: r for r in json.loads(GAZ.read_text(encoding="utf-8"))["islands"]}
    inv_by = {(r["sheet"], r["body"]): r for r in inv["islands"] if r.get("sheet") in PART and r.get("body") is not None}
    rows, per_sheet, checks = [], {}, {}
    for slug in a.slugs:
        print(f"== {slug}", flush=True)
        P = np.load(RF / PART[slug] / f"{slug}_partition.npz")
        cls, lake_id = P["cls"], P["lake_id"]
        H, W = cls.shape
        geom = SG.sheet_geom(slug, H, W)
        area = area_grid(geom, H, W)
        land = ~np.isin(cls, (0, 1, 2, 3)) & (lake_id == 0)
        lab, n = ndimage.label(land, np.ones((3, 3), bool))
        px = np.bincount(lab.ravel(), minlength=n + 1)
        km2 = np.bincount(lab.ravel(), weights=area.ravel(), minlength=n + 1)
        # the inventory's row-at-the-centre-column area, recomputed, to separate the metric change from anything else
        if slug == "polnaria":
            km2_inv = km2.copy()
        else:
            ar = geom.area_km2(np.arange(H, dtype=np.float64), np.full(H, W / 2.0))
            km2_inv = np.bincount(lab.ravel(), weights=np.repeat(ar[:, None], W, axis=1).ravel(), minlength=n + 1)
        main_i = int(np.argmax(km2[1:]) + 1)
        objs = ndimage.find_objects(lab)
        idx = np.arange(1, n + 1)
        cyy = ndimage.mean(np.repeat(np.arange(H, dtype=np.float32)[:, None], W, axis=1), lab, idx)
        cxx = ndimage.mean(np.repeat(np.arange(W, dtype=np.float32)[None, :], H, axis=0), lab, idx)
        blat, blon = geom.latlon(np.asarray(cyy, np.float64), np.asarray(cxx, np.float64))
        # the one-to-one gazetteer match
        gz_c = [gg for gg in gaz.values() if gg.get("continent") == CONT[slug] and (gg.get("ledger") or {}).get("lat") is not None]
        KM_PER_DEG = float(gc_km(0.0, 0.0, 1.0, 0.0))
        pairs = []
        for gg in gz_c:
            lg = gg["ledger"]
            try:
                a_old = float(str(gg.get("rough_sqmi") or "").replace(",", "")) * SQMI_KM2
            except ValueError:
                a_old = None
            for i in range(1, n + 1):
                if i == main_i:
                    continue
                r_i = float(np.sqrt(km2[i] / np.pi))
                if lg.get("lon") is None:   # v2: latitude only (a lower bound) + the pixel count
                    dkm = abs(float(blat[i - 1]) - float(lg["lat"])) * KM_PER_DEG
                    if dkm > r_i + MATCH_KM:
                        continue
                    pen = 30.0 * abs(np.log(max(px[i], 1) / float(lg["n_px"]))) if lg.get("n_px") else (
                        30.0 * abs(np.log(max(km2[i], 1e-3) / a_old)) if a_old else 0.0)
                    pairs.append((dkm + pen, dkm, gg["id"], i))
                    continue
                dkm = gc_km(float(blat[i - 1]), float(blon[i - 1]), float(lg["lat"]), float(lg["lon"]))
                if dkm > r_i + MATCH_KM:
                    continue
                pen = 30.0 * abs(np.log(max(km2[i], 1e-3) / a_old)) if a_old else 0.0
                pairs.append((dkm + pen, dkm, gg["id"], i))
        pairs.sort()
        g_of, used_g = {}, set()
        for sc, dkm, gid_, i in pairs:
            if gid_ in used_g or i in g_of:
                continue
            g_of[i] = (gid_, round(dkm, 1), round(sc, 1)); used_g.add(gid_)
        unmatched_g = []
        for gg in gz_c:
            if gg["id"] in used_g:
                continue
            lg = gg["ledger"]
            if lg.get("lon") is None:
                dd = [(abs(float(blat[i - 1]) - float(lg["lat"])) * KM_PER_DEG, i) for i in range(1, n + 1)]
            else:
                dd = [(gc_km(float(blat[i - 1]), float(blon[i - 1]), float(lg["lat"]), float(lg["lon"])), i) for i in range(1, n + 1)]
            dmin, inear = min(dd)
            unmatched_g.append(dict(gazetteer_id=gg["id"], name=gg.get("name"), group=gg.get("group"), rough_sqmi=gg.get("rough_sqmi"),
                                    nearest_body=int(inear), nearest_km=round(dmin, 1), nearest_is_mainland=bool(inear == main_i),
                                    nearest_km2=round(float(km2[inear]), 2)))
        # check: the final surface keeps every land cell above sea level next to the ocean (the coastline unchanged)
        z = np.load(RF / f"drainage_integrity_{FINAL[slug]}_{slug}" / f"{slug}_elev_integrity.npy", mmap_mode="r")
        sea = np.isin(cls, (0, 1))
        coast = land & ndimage.binary_dilation(sea, np.ones((3, 3), bool))
        zc = np.asarray(z[coast], np.float64)
        checks[slug] = dict(final=FINAL[slug], coast_land_cells=int(coast.sum()), coast_land_le_0m=int((zc <= 0).sum()))
        sheet_rows = []
        for i in range(1, n + 1):
            if i == main_i:
                continue
            sl = objs[i - 1]
            edge = bool(sl[0].start == 0 or sl[1].start == 0 or sl[0].stop == H or sl[1].stop == W)
            r_inv = inv_by.get((slug, i))
            gid, mkm, msc = g_of.get(i, (None, None, None))
            g = gaz.get(gid) if gid else None
            A = float(km2[i])
            old_sq = None
            if g is not None and g.get("rough_sqmi") not in (None, ""):
                try:
                    old_sq = float(str(g["rough_sqmi"]).replace(",", ""))
                except ValueError:
                    old_sq = None
            row = dict(sheet=slug, body=i, px=int(px[i]), px_inventory=(r_inv or {}).get("px"),
                       gazetteer_id=gid, name=(g or {}).get("name"), group=(g or {}).get("group"),
                       chain=(g or {}).get("chain"), match_km=mkm, match_score=msc,
                       inventory_gazetteer_id=(r_inv or {}).get("gazetteer_id"),
                       lat=round(float(blat[i - 1]), 3), lon=round(float(blon[i - 1]), 3),
                       area_km2=round(A, 2), area_sqmi=round(A / SQMI_KM2, 2),
                       inventory_km2=(r_inv or {}).get("area_km2"),
                       d_vs_inventory_pct=(round(100 * (A / r_inv["area_km2"] - 1), 3) if r_inv and r_inv.get("area_km2") else None),
                       metric_only_pct=round(100 * (A / km2_inv[i] - 1), 3) if km2_inv[i] > 0 else None,
                       gazetteer_rough_sqmi=old_sq,
                       d_vs_gazetteer_pct=(round(100 * (A / SQMI_KM2 / old_sq - 1), 1) if old_sq else None),
                       touches_sheet_edge=edge)
            sheet_rows.append(row)
        rows += sheet_rows
        per_sheet[slug] = dict(partition=PART[slug], bodies=n, mainland_km2=round(float(km2[main_i]), 1),
                               mainland_sqmi=round(float(km2[main_i]) / SQMI_KM2, 1),
                               mainland_km2_inventory_metric=round(float(km2_inv[main_i]), 1),
                               islands=len(sheet_rows), island_km2=round(sum(r["area_km2"] for r in sheet_rows), 1),
                               island_sqmi=round(sum(r["area_km2"] for r in sheet_rows) / SQMI_KM2, 1),
                               px_mismatch_vs_inventory=sum(1 for r in sheet_rows if r["px_inventory"] not in (None, r["px"])),
                               unmatched_bodies=sum(1 for r in sheet_rows if r["px_inventory"] is None),
                               edge_bodies=sum(1 for r in sheet_rows if r["touches_sheet_edge"]),
                               gazetteer_islands=len(gz_c), gazetteer_matched=len(used_g), gazetteer_unmatched=unmatched_g,
                               names_changed_vs_inventory=sum(1 for r in sheet_rows if r["inventory_gazetteer_id"] != r["gazetteer_id"]),
                               geometry=geom.describe())
        print(f"   bodies {n}, islands {len(sheet_rows)}, island km2 {per_sheet[slug]['island_km2']:.0f}, "
              f"mainland {per_sheet[slug]['mainland_km2']:.0f}, check {checks[slug]}", flush=True)
        del area, lab, cls, lake_id, land
    # world-only islands: carried from the inventory, pending Stage H
    world = [dict(gazetteer_id=r.get("gazetteer_id"), name=r.get("name"), group=r.get("group"),
                  inventory_km2=r.get("area_km2"), status="pending Stage H: measured on the world-island sheets (1 km)")
             for r in inv["islands"] if r.get("sheet") not in PART]
    groups = {}
    for r in rows:
        k = r["group"] or "(unassigned)"
        gsum = groups.setdefault(k, dict(n=0, km2=0.0, named=0))
        gsum["n"] += 1; gsum["km2"] += r["area_km2"]; gsum["named"] += int(bool(r["name"]) and r["name"] != "Unnamed")
    for k in groups:
        groups[k]["km2"] = round(groups[k]["km2"], 1); groups[k]["sqmi"] = round(groups[k]["km2"] / SQMI_KM2, 1)
    dm = [r["metric_only_pct"] for r in rows if r["metric_only_pct"] is not None]
    dg = [r["d_vs_gazetteer_pct"] for r in rows if r["d_vs_gazetteer_pct"] is not None]
    tot_new = sum(r["area_km2"] for r in rows)
    tot_old_g = sum(r["gazetteer_rough_sqmi"] * SQMI_KM2 for r in rows if r["gazetteer_rough_sqmi"])
    tot_new_g = sum(r["area_km2"] for r in rows if r["gazetteer_rough_sqmi"])
    summary = dict(
        islands=len(rows), island_km2=round(tot_new, 1), island_sqmi=round(tot_new / SQMI_KM2, 1),
        with_gazetteer_area=len(dg), gazetteer_matched_km2_old=round(tot_old_g, 1), gazetteer_matched_km2_new=round(tot_new_g, 1),
        gazetteer_total_change_pct=round(100 * (tot_new_g / tot_old_g - 1), 2) if tot_old_g else None,
        d_vs_gazetteer_pct_p10_p50_p90=[round(float(v), 1) for v in np.percentile(dg, (10, 50, 90))] if dg else None,
        metric_change_pct_p10_p50_p90_absmax=([round(float(v), 3) for v in np.percentile(dm, (10, 50, 90))]
                                              + [round(float(np.max(np.abs(dm))), 3)]) if dm else None,
        world_only_pending=len(world))
    res = dict(producer="c1_island_areas_v2.py", date=str(date.today()),
               authority="the author 2026-10-01: 'remeasure islands to get accurate area with the finer updates we've done'; "
                         "R100-3 (the island inventory); R5-4 (world-only islands)",
               inputs=dict(partitions=PART, inventory=str(INV.relative_to(PROJECT)), gazetteer=str(GAZ.relative_to(PROJECT)),
                           final_surfaces={k: f"drainage_integrity_{v}_{k}" for k, v in FINAL.items()},
                           geometry="cearoi_s12_sheet_geom_v1 (per-cell spherical area)"),
               conventions=dict(land="not ocean/fjord/lake/channel and lake_id == 0 (the inventory's rule)", connectivity=8,
                                sqmi_km2=SQMI_KM2, mainland="the largest body per sheet"),
               summary=summary, per_sheet=per_sheet, coast_checks=checks, groups=groups, islands=rows, world_only=world)
    (out / "island_areas.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    # the author table
    L = ["# Island areas remeasured on the rolled surfaces (S12, 2026-10-01)", "",
         "Areas are spherical, cell by cell (the S12 sheet-geometry adapter), on the partitions the rollout ran on (the Stage G "
         "feathered coasts). `gazetteer` = the S9 rough figure (v14 partitions, before the feather). `edge` = the body touches "
         "its sheet's border (clipped there; the stitch completes it). The six world-only Farhold islands are measured on "
         "their Stage H sheets (pending).", "",
         f"**{summary['islands']} islands, {summary['island_km2']:,.0f} km² ({summary['island_sqmi']:,.0f} sq mi).** "
         f"Against the gazetteer's rough figures ({summary['with_gazetteer_area']} matched): total "
         f"{summary['gazetteer_total_change_pct']:+.2f}%, per island p10/p50/p90 {summary['d_vs_gazetteer_pct_p10_p50_p90']}%. "
         f"The metric change alone (per-cell vs the inventory's per-row area): p10/p50/p90 and |max| "
         f"{summary['metric_change_pct_p10_p50_p90_absmax']}%.", "",
         "| sheet | mainland km² (sq mi) | islands | island km² (sq mi) |", "|---|---|---|---|"]
    for s, v in per_sheet.items():
        L.append(f"| {s} | {v['mainland_km2']:,.0f} ({v['mainland_sqmi']:,.0f}) | {v['islands']} | {v['island_km2']:,.0f} ({v['island_sqmi']:,.0f}) |")
    L += ["", "## By group", "", "| group | islands | named | km² | sq mi |", "|---|---|---|---|---|"]
    for k, v in sorted(groups.items(), key=lambda kv: -kv[1]["km2"]):
        L.append(f"| {k} | {v['n']} | {v['named']} | {v['km2']:,.0f} | {v['sqmi']:,.0f} |")
    for s in per_sheet:
        L += ["", f"## {s}", "", "| id | name | group | km² | sq mi | gazetteer sq mi | Δ | edge |", "|---|---|---|---|---|---|---|---|"]
        for r in sorted([r for r in rows if r["sheet"] == s], key=lambda r: -r["area_km2"]):
            dg_ = f"{r['d_vs_gazetteer_pct']:+.1f}%" if r["d_vs_gazetteer_pct"] is not None else ""
            L.append(f"| {r['gazetteer_id'] or ('body ' + str(r['body']))} | {r['name'] or ''} | {r['group'] or ''} | "
                     f"{r['area_km2']:,.1f} | {r['area_sqmi']:,.1f} | {r['gazetteer_rough_sqmi'] if r['gazetteer_rough_sqmi'] is not None else ''} | "
                     f"{dg_} | {'edge' if r['touches_sheet_edge'] else ''} |")
    L += ["", "## World-only (pending Stage H)", "", "| id | name | 64-km stitch km² |", "|---|---|---|"]
    for w in world:
        L.append(f"| {w['gazetteer_id']} | {w['name'] or ''} | {w['inventory_km2']} |")
    (out / "ISLAND_AREAS.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    (out / "report.json").write_text(json.dumps(dict(summary=summary, per_sheet=per_sheet, coast_checks=checks), indent=1), encoding="utf-8")
    print("summary:", json.dumps(summary))


if __name__ == "__main__":
    main()
