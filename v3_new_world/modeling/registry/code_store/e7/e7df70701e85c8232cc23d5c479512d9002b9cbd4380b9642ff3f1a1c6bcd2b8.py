"""c1_island_inventory_v1.py -- the R100-3 (ADQ-111) COMPLETE ISLAND INVENTORY and the proposed classification (2026-09-26).

R100-3 retires the old 150,000 km2 exclusion as a blanket rule and requires that EVERY island gets an entry:
processed, a specifically authored exception, or under-resolved with a named delivery plan; that "large" is defined
from the inventoried sizes and the proposed classification is displayed before calibration; and that the 10/40/50
busy/medium/low mix is allocated by island COUNT over the complete eligible inventory with deterministic
stratification and explicit integer rounding, stable across sheet reruns and biased toward larger islands.

This producer measures every separate land body on every sheet's current partition (physical cell areas), matches it
to the authored gazetteer (v3) by position, flags the authored exceptions (special geology: Titha, the volcanic
islands, Ersend, the ARISCA_ULTHWAIN-ISL-007 interior highlands), assigns the PROPOSED size bin, plateau class and
feature category, and writes the ledger, the allocation report and one plate per sheet. Nothing here changes a height.

Proposed conventions (every number a pilot design choice, R100-3):
- size bins by dry-land km2: islet < 100; small 100-2,000; medium 2,000-20,000; large 20,000-200,000; massive >= 200,000.
- eligible for the plateau recipe: area >= 100 km2 and >= 12 cells, not an authored exception; islets are
  UNDER-RESOLVED (delivery: Stage G shoreline feathering + rolling relief, no plateau).
- plateau class (the maximum of the plateau envelope, never exceeded): massive/large 2,000 m by default, with a seeded
  minority in the 2,500 m (15%) and 3,000 m (10%) classes; medium 1,200 m; small 500 m. The realized plateau top is
  drawn in [0.85, 1.0] x class inside the pilot. Islands with drawn mountain stamps keep their summits above the plateau.
- plateau coverage target drawn in [0.30, 0.60] of the island; 1-3 blocks (busy: 2-4).
- feature category by count: 10% busy / 40% medium / 50% low over the eligible inventory, allocated per size bin with
  busy weights massive 0.30, large 0.20, medium 0.10, small 0.05 (rescaled so the overall busy count is 10%), medium
  weights 0.40 everywhere, low = the rest; largest-remainder rounding; within a bin the seeded draw orders the islands.
- seeds: cearoi_seeds_v1 keyed by the gazetteer id where matched, else by (sheet, centroid lat/lon to 0.01 deg).

    python c1_tracked_run_v2.py --authority "R100-3" --why "..." -- c1_island_inventory_v1.py --out <dir>
"""
import argparse
import json
from datetime import date
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

import cearoi_metric_v1 as M
import cearoi_seeds_v1 as SS
import cearoi_sheet_geom_v2 as SG

Image.MAX_IMAGE_PIXELS = None
PROJECT = Path(__file__).resolve().parents[3]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
REVIEW = PROJECT / "Review"
PUB = REVIEW / "overlays and ai output" / "S12_island_inventory"
SEED = 20260918
ART = {
    "lp": "Lishan and Palantine V2 flat hill extent.png",
    "alturasia": "Altruëasia v2 flat hill extent.png",
    "arisca_ulthwain": "Arisca and ulthwain flat hill extent.png",
    "ela_tarem": "Ela Tarëm hill extent.png",
    "kal_torith": "Kal Torith flat hill extent.png",
    "kal_ushar": "Kal Ushar update flat zoom hill extent.png",
    "karas_guran": "Karas Guran flat hill extent.png",
    "kethara": "Kethara Detail flat hill extent.png",
    "maris": "Maris Flat hill extent.png",
    "sironia": "Sironia flat hill extent.png",
    "polnaria": "Polnaria V2 with hills.png",
}
PART = {"alturasia": "partition_20260924_v17d_alturasia", "arisca_ulthwain": "partition_20260924_v17d_arisca_ulthwain",
        "ela_tarem": "partition_20260925_v17e_ela_tarem", "kal_torith": "partition_20260924_v17d_kal_torith",
        "kal_ushar": "partition_20260925_v17e_kal_ushar", "karas_guran": "partition_20260924_v17d_karas_guran",
        "kethara": "partition_20260924_v17d_kethara", "lp": "partition_20260924_v17d_lp", "maris": "partition_20260924_v17d_maris",
        "polnaria": "partition_20260925_v17e_polnaria", "sironia": "partition_20260924_v17b_sironia"}
CONT = {"lp": "Lishan & Palantine", "alturasia": "Alturasia", "arisca_ulthwain": "Arisca Ulthwain", "ela_tarem": "Ela Tarëm",
        "kal_torith": "Kal Torith", "kal_ushar": "Kal Ushar", "karas_guran": "Karas Guran", "kethara": "Kethara", "maris": "Maris",
        "sironia": "Sironia", "polnaria": "Polnaria"}
SLUGS = ["alturasia", "arisca_ulthwain", "ela_tarem", "kal_torith", "kal_ushar", "karas_guran", "kethara", "lp", "maris", "sironia", "polnaria"]
GAZ = RF / "island_gazetteer_authored_v3.json"
BINS = [("islet", 0.0), ("small", 100.0), ("medium", 2000.0), ("large", 20000.0), ("massive", 200000.0)]
MIN_PX = 12
MATCH_KM = 60.0
BUSY_W = {"massive": 0.30, "large": 0.20, "medium": 0.10, "small": 0.05}
MEDIUM_W = 0.40
PLATEAU_CLASS = {"massive": 2000.0, "large": 2000.0, "medium": 1200.0, "small": 500.0, "islet": None}
HIGH_CLASS_SHARE = (("3000", 0.10, 3000.0), ("2500", 0.15, 2500.0))   # seeded minority among large + massive


def font(sz, bold=True):
    return ImageFont.truetype(f"C:/Windows/Fonts/{'arialbd' if bold else 'arial'}.ttf", sz)


def art_path(slug):
    for base in (REVIEW, REVIEW / "Cearoi reference images"):
        p = base / ART[slug]
        if p.exists():
            return p
    raise FileNotFoundError(ART[slug])


def size_bin(km2):
    b = BINS[0][0]
    for name, lo in BINS:
        if km2 >= lo:
            b = name
    return b


def gc_km(lat1, lon1, lat2, lon2):
    """Great-circle km on Cëaroi (cearoi_metric_v1 carries the planet's radius; never Earth's 6,371 km)."""
    return float(M.gc_km(lat1, lon1, lat2, lon2))


def largest_remainder(total, weights):
    w = np.asarray(weights, np.float64); w = w / max(w.sum(), 1e-12) * total
    fl = np.floor(w).astype(int); rem = total - int(fl.sum())
    order = np.argsort(-(w - fl))
    for i in order[:rem]:
        fl[i] += 1
    return fl


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--slugs", nargs="*", default=SLUGS)
    ap.add_argument("--no-pub", action="store_true")
    a = ap.parse_args()
    out = Path(a.out)
    if out.exists():
        raise SystemExit(f"REFUSED: {out} exists")
    out.mkdir(parents=True)
    gaz = json.loads(GAZ.read_text(encoding="utf-8"))
    gz = gaz["islands"]
    by_cont = {}
    for it in gz:
        by_cont.setdefault(it.get("continent"), []).append(it)
    rows = []
    per_sheet = {}
    for slug in a.slugs:
        print(f"== {slug}", flush=True)
        P = np.load(RF / PART[slug] / f"{slug}_partition.npz")
        cls, lake_id = P["cls"], P["lake_id"]
        H, W = cls.shape
        z_rec = np.load(RF / PART[slug] / f"{slug}_elev_feathered.npy", mmap_mode="r")
        geom = SG.sheet_geom(slug)
        if slug == "polnaria":
            yy, xx = np.mgrid[0:H, 0:W]
            area = geom.area_km2(yy, xx).astype(np.float32); del yy, xx
        else:
            ar = geom.area_km2(np.arange(H), np.full(H, W / 2.0))
            area = np.repeat(ar.astype(np.float32)[:, None], W, axis=1)
        land = ~np.isin(cls, (0, 1, 2, 3)) & (lake_id == 0)
        lab, n = ndimage.label(land, np.ones((3, 3), bool))
        px = np.bincount(lab.ravel(), minlength=n + 1)
        km2 = np.bincount(lab.ravel(), weights=area.ravel(), minlength=n + 1)
        main = int(np.argmax(km2[1:]) + 1)
        objs = ndimage.find_objects(lab)
        idx = np.arange(1, n + 1)
        cy = ndimage.mean(np.repeat(np.arange(H)[:, None], W, axis=1).astype(np.float32), lab, idx)
        cx = ndimage.mean(np.repeat(np.arange(W)[None, :], H, axis=0).astype(np.float32), lab, idx)
        rng_px = np.bincount(lab.ravel(), weights=(cls == 4).ravel(), minlength=n + 1)
        lone_px = np.bincount(lab.ravel(), weights=(cls == 5).ravel(), minlength=n + 1)
        hill_px = np.bincount(lab.ravel(), weights=(cls == 6).ravel(), minlength=n + 1)
        zmax = np.asarray(ndimage.maximum(z_rec, lab, idx), np.float64)
        stamp = np.isin(cls, (4, 5))
        ztop = np.asarray(ndimage.maximum(np.where(stamp, z_rec, -1e9), lab, idx), np.float64)
        cands = by_cont.get(CONT[slug], [])
        sheet_rows = []
        for i in range(1, n + 1):
            if i == main:
                continue
            A = float(km2[i]); npx = int(px[i])
            lat, lon = geom.latlon(float(cy[i - 1]), float(cx[i - 1]))
            lat, lon = float(lat), float(lon)
            r_i = float(np.sqrt(A / np.pi))
            best = None
            for it in cands:
                lg = it.get("ledger") or {}
                if lg.get("lat") is None or lg.get("lon") is None:
                    continue
                dkm = float(gc_km(lat, lon, float(lg["lat"]), float(lg["lon"])))
                if dkm <= r_i + MATCH_KM and (best is None or dkm < best[1]):
                    best = (it, dkm)
            sb = size_bin(A)
            ex = None
            if best is not None and best[0].get("special_geology"):
                ex = best[0]["special_geology"]
            key = ("gaz", best[0]["id"]) if best is not None else ("pos", slug, round(lat, 2), round(lon, 2))
            row = dict(sheet=slug, body=i, px=npx, area_km2=round(A, 1), size_bin=sb, centroid_yx=[int(round(cy[i - 1])), int(round(cx[i - 1]))],
                       lat=round(lat, 3), lon=round(lon, 3), bbox_yxyx=[objs[i - 1][0].start, objs[i - 1][1].start, objs[i - 1][0].stop, objs[i - 1][1].stop],
                       range_px=int(rng_px[i]), lone_px=int(lone_px[i]), hill_px=int(hill_px[i]), record_max_m=round(float(zmax[i - 1]), 1),
                       stamp_top_m=(round(float(ztop[i - 1]), 1) if ztop[i - 1] > -1e8 else None),
                       gazetteer_id=best[0]["id"] if best else None, name=best[0].get("name") if best else None, group=best[0].get("group") if best else None,
                       match_km=round(best[1], 1) if best else None, authored_exception=ex, seed_key=list(key))
            row["eligible"] = bool(A >= 100.0 and npx >= MIN_PX and ex is None)
            if ex is not None:
                row["status"] = "AUTHORED EXCEPTION: keeps its drawn geology (R100-3); listed separately"
            elif not row["eligible"]:
                row["status"] = "UNDER-RESOLVED islet: no plateau; delivery = Stage G shoreline feathering + rolling relief in Stage F"
            else:
                row["status"] = "processed (plateau recipe, R100-3)"
            sheet_rows.append(row)
        rows += sheet_rows
        per_sheet[slug] = dict(n_bodies=n, mainland_km2=round(float(km2[main])), islands=len(sheet_rows), island_km2=round(float(sum(r["area_km2"] for r in sheet_rows))),
                               eligible=sum(1 for r in sheet_rows if r["eligible"]), exceptions=sum(1 for r in sheet_rows if r["authored_exception"]),
                               by_bin={b: sum(1 for r in sheet_rows if r["size_bin"] == b) for b, _ in BINS})
        # plate
        art = Image.open(art_path(slug)).convert("RGB").reduce(4)
        d = ImageDraw.Draw(art)
        f12, f14, f18 = font(12), font(14), font(18)
        for r in sheet_rows:
            y0, x0, y1, x1 = [v / 4 for v in r["bbox_yxyx"]]
            col = (150, 0, 150) if r["authored_exception"] else ((220, 30, 30) if r["size_bin"] in ("large", "massive") else ((230, 120, 20) if r["size_bin"] == "medium" else ((30, 120, 200) if r["size_bin"] == "small" else (110, 110, 110))))
            d.rectangle([x0 - 2, y0 - 2, x1 + 2, y1 + 2], outline=col, width=2 if r["size_bin"] != "islet" else 1)
            if r["size_bin"] in ("medium", "large", "massive") or r["authored_exception"]:
                txt = f"{r['gazetteer_id'] or ('body ' + str(r['body']))} {r['area_km2'] / 1000:.1f}k {r['size_bin'][:3]}"
                d.rectangle([x0, y1 + 2, x0 + d.textlength(txt, font=f12) + 4, y1 + 16], fill=(255, 255, 255))
                d.text((x0 + 2, y1 + 2), txt, font=f12, fill=col)
        d.rectangle([0, 0, 700, 62], fill=(255, 255, 255))
        d.text((6, 4), f"{slug}: island inventory (R100-3), {len(sheet_rows)} bodies; red large/massive, orange medium, blue small, grey islet, purple authored exception", font=f14, fill=(0, 0, 0))
        d.text((6, 24), f"mainland {per_sheet[slug]['mainland_km2']:,} km2; islands {per_sheet[slug]['island_km2']:,} km2; eligible {per_sheet[slug]['eligible']}; exceptions {per_sheet[slug]['exceptions']}; bins {per_sheet[slug]['by_bin']}", font=f12, fill=(0, 0, 0))
        d.text((6, 42), f"c1_island_inventory_v1 {date.today()}; partition {PART[slug]}; gazetteer v3 match <= r + {MATCH_KM:.0f} km", font=f12, fill=(80, 80, 80))
        art.save(out / f"{slug}_island_inventory_plate.png")
        del P, cls, lake_id, land, lab, area
    # ---- world-only islands (stage H)
    world = [it for it in gz if str(it.get("continent", "")).startswith("world ocean")]
    for it in world:
        rows.append(dict(sheet="world", body=None, px=None, area_km2=None, size_bin=None, gazetteer_id=it["id"], name=it.get("name"), group=it.get("group"),
                         authored_exception=it.get("special_geology"), eligible=False, rough_sqmi=it.get("rough_sqmi"),
                         status="WORLD-ONLY island (no detail sheet): delivered in stage H (world-island sheets); Titha keeps its authored geology (R45/R100-3)"))
    # ---- allocation (proposal): 10/40/50 by count over the eligible inventory, stratified by size bin, seeded order within the bin
    elig = [r for r in rows if r.get("eligible")]
    for r in elig:
        rg = SS.rng(SEED, "island_inventory_v1", *[str(k) for k in r["seed_key"]])
        r["draw"] = float(rg.random()); r["draw2"] = float(rg.random()); r["draw3"] = float(rg.random())
    N = len(elig)
    n_busy, n_med = largest_remainder(N, [0.10, 0.40, 0.50])[:2]
    bins = {b: [r for r in elig if r["size_bin"] == b] for b, _ in BINS if b != "islet"}
    bw = np.array([BUSY_W[b] * len(bins[b]) for b in bins])
    busy_per_bin = largest_remainder(int(n_busy), bw) if bw.sum() > 0 else np.zeros(len(bins), int)
    mw = np.array([MEDIUM_W * len(bins[b]) for b in bins])
    med_per_bin = largest_remainder(int(n_med), mw) if mw.sum() > 0 else np.zeros(len(bins), int)
    alloc = {}
    for (b, lst), nb, nm in zip(bins.items(), busy_per_bin, med_per_bin):
        nb = min(int(nb), len(lst)); nm = min(int(nm), len(lst) - nb)
        lst.sort(key=lambda r: (-(r["draw"] + 0.25 * np.log10(max(r["area_km2"], 1.0)) / 6.0), r["sheet"], r["body"]))   # seeded, a mild size bias inside the bin
        for j, r in enumerate(lst):
            r["feature_category"] = "busy" if j < nb else ("medium" if j < nb + nm else "low")
        alloc[b] = dict(n=len(lst), busy=nb, medium=nm, low=len(lst) - nb - nm)
    # plateau class (proposal): large + massive mostly 2,000 m; a seeded minority higher, biased to the largest by the draw2 + size term
    lm = [r for r in elig if r["size_bin"] in ("large", "massive")]
    lm.sort(key=lambda r: -(r["draw2"] + 0.5 * np.log10(max(r["area_km2"], 1.0)) / 6.0))
    n3 = int(round(HIGH_CLASS_SHARE[0][1] * len(lm))); n25 = int(round(HIGH_CLASS_SHARE[1][1] * len(lm)))
    for j, r in enumerate(lm):
        r["plateau_class_m"] = 3000.0 if j < n3 else (2500.0 if j < n3 + n25 else 2000.0)
    for r in elig:
        if "plateau_class_m" not in r:
            r["plateau_class_m"] = PLATEAU_CLASS[r["size_bin"]]
        pc = r["plateau_class_m"]
        r["plateau_top_proposed_m"] = round(pc * (0.85 + 0.15 * r["draw3"]), 0)
        if r["stamp_top_m"] is not None and r["stamp_top_m"] > 0:
            r["plateau_top_proposed_m"] = round(min(r["plateau_top_proposed_m"], 0.6 * r["stamp_top_m"]), 0)
            r["note_stamps"] = "drawn mountain stamps stay the summits; the plateau is held under 0.6 x the stamp top (carried from R98, a proposal)"
        r["plateau_cover_target"] = round(0.30 + 0.30 * ((r["draw"] * 7.31) % 1.0), 2)
        r["plateau_blocks"] = int(1 + ((r["draw2"] * 5.17) % 1.0) * (3 if r["feature_category"] == "busy" else 2.0)) + (1 if r["feature_category"] == "busy" else 0)
    tot_area = sum(r["area_km2"] for r in elig)
    cat_share = {c: dict(count=sum(1 for r in elig if r["feature_category"] == c), count_share=round(sum(1 for r in elig if r["feature_category"] == c) / max(N, 1), 3),
                         area_share=round(sum(r["area_km2"] for r in elig if r["feature_category"] == c) / max(tot_area, 1), 3),
                         by_bin={b: sum(1 for r in elig if r["feature_category"] == c and r["size_bin"] == b) for b in bins}) for c in ("busy", "medium", "low")}
    pclass = {str(int(k)): sum(1 for r in lm if r["plateau_class_m"] == k) for k in (2000.0, 2500.0, 3000.0)}
    report = dict(producer=Path(__file__).name, date=str(date.today()), authority="R100-3 (ADQ-111 answered)", seed=SEED, seed_schema=SS.SEED_SCHEMA,
                  conventions=dict(bins_km2=BINS, min_px=MIN_PX, match_km=MATCH_KM, busy_weights=BUSY_W, medium_weight=MEDIUM_W, plateau_class_m=PLATEAU_CLASS,
                                   high_class_share=HIGH_CLASS_SHARE, plateau_top_range="[0.85, 1.0] x class", cover_target="[0.30, 0.60]"),
                  inputs=dict(partitions=PART, gazetteer=GAZ.name),
                  totals=dict(bodies=len(rows), eligible=N, exceptions=sum(1 for r in rows if r.get("authored_exception")), islets=sum(1 for r in rows if r.get("size_bin") == "islet"),
                              world_only=len(world), by_bin={b: sum(1 for r in rows if r.get("size_bin") == b) for b, _ in BINS}),
                  allocation=dict(targets=dict(busy=int(n_busy), medium=int(n_med), low=int(N - n_busy - n_med)), per_bin=alloc, shares=cat_share,
                                  large_massive_plateau_classes=pclass, majority_large_2000=bool(pclass.get("2000", 0) > 0.5 * max(len(lm), 1))),
                  per_sheet=per_sheet, islands=rows)
    (out / "inventory.json").write_text(json.dumps(report, indent=1, ensure_ascii=False), encoding="utf-8")
    md = [f"# Island inventory (R100-3 / ADQ-111), {date.today()}", "",
          f"Every separate land body on the eleven current partitions, physical km2, matched to gazetteer v3. Eligible = area >= 100 km2, >= {MIN_PX} cells, not an authored exception. "
          "All classes, plateau heights and categories below are PROPOSALS for the pilot (R100-3), displayed before calibration.", "",
          f"Totals: {len(rows)} bodies ({N} eligible; {report['totals']['exceptions']} authored exceptions; {report['totals']['islets']} islets under 100 km2; {len(world)} world-only). By bin: {report['totals']['by_bin']}.", "",
          f"Allocation by count (10/40/50): targets {report['allocation']['targets']}; per bin {alloc}; shares {json.dumps(cat_share)}.", "",
          f"Large + massive plateau classes: {pclass} (majority in the 2,000 m class: {report['allocation']['majority_large_2000']}).", ""]
    for slug in a.slugs:
        ps = per_sheet[slug]
        md += [f"## {slug}: {ps['islands']} islands, {ps['island_km2']:,} km2 (mainland {ps['mainland_km2']:,} km2); eligible {ps['eligible']}, exceptions {ps['exceptions']}; bins {ps['by_bin']}", "",
               "| body | gazetteer | name | km2 | bin | stamps (range/lone/hill px) | record max m | category | plateau class m | plateau top m | cover | blocks | status |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
        for r in sorted([r for r in rows if r["sheet"] == slug], key=lambda r: -r["area_km2"]):
            if r["size_bin"] == "islet" and not r["authored_exception"]:
                continue
            md.append(f"| {r['body']} | {r['gazetteer_id'] or '—'} | {r['name'] or '—'} | {r['area_km2']:,.0f} | {r['size_bin']} | {r['range_px']}/{r['lone_px']}/{r['hill_px']} | {r['record_max_m']:.0f} | {r.get('feature_category', '—')} | {r.get('plateau_class_m') or '—'} | {r.get('plateau_top_proposed_m') or '—'} | {r.get('plateau_cover_target', '—')} | {r.get('plateau_blocks', '—')} | {r['status'][:60]} |")
        n_islet = sum(1 for r in rows if r["sheet"] == slug and r["size_bin"] == "islet" and not r["authored_exception"])
        md += [f"| … {n_islet} islets under 100 km2 (in inventory.json) | | | | | | | | | | | | UNDER-RESOLVED: Stage G feathering + rolling relief |", ""]
    md += ["## World-only islands (stage H)", "", "| id | name | group | rough sq mi (author) | authored geology | status |", "|---|---|---|---|---|---|"]
    for r in [r for r in rows if r["sheet"] == "world"]:
        md.append(f"| {r['gazetteer_id']} | {r['name'] or '—'} | {r['group'] or '—'} | {r.get('rough_sqmi') or '—'} | {r['authored_exception'] or '—'} | {r['status']} |")
    (out / "INVENTORY.md").write_text("\n".join(md), encoding="utf-8")
    if not a.no_pub:
        PUB.mkdir(parents=True, exist_ok=True)
        for f in out.glob("*_island_inventory_plate.png"):
            (PUB / f.name).write_bytes(f.read_bytes())
        (PUB / "INVENTORY.md").write_text("\n".join(md), encoding="utf-8")
    print("INVENTORY_OK", out, json.dumps(report["totals"]), json.dumps(report["allocation"]["targets"]), flush=True)


if __name__ == "__main__":
    main()
