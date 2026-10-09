"""Island gazetteer + ledger v1 (R35-3 / ADQ-6/7; closes S7-08 as data).

The author: "give me gazetteers with all the island chains and there
nearest continent in the label, apply IDs to islands and I will identify
hotspot/volcanic."

Per sheet (frozen partitions; Polnaria = v4): every non-mainland land
component becomes an ISLAND record (stable geometry-hash ID, display ID
{SHEET}-ISL-###, size-ordered); islands cluster into CHAINS by a 30 km gap
rule (implementation value, judged at the plates); every chain is labeled
with its NEAREST CONTINENT (great-circle to sampled coasts of all eleven
continents, Polnaria via its world placement) — the host continent is
flagged when a chain sits closer to a different one. World-only standalone
islands (the R5-4 inventory) get W-ISL-## IDs; Titha (5.3°S 13.2°E) is
already canon as the R15-5 hotspot volcano and is pre-labeled.

Outputs: rf1/island_ledger_20260920_v1.json (S7-08 ledger), eleven
{slug}_island_gazetteer_plate.png + one world plate (published), and a
fill-in section appended to AUTHOR_GAZETTEER_TABLES.md (hotspot/volcanic?
+ name columns for the author, by ID).
"""
import hashlib
import json
import sys
from datetime import date
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

PROJECT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PROJECT / "v3_new_world/modeling/scripts"))
import cearoi_native_geom_v1 as G
import cearoi_metric_v1 as M

RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
REFIT = RF / "c1/refit_drymatched_20260918"
POLN_FIT = RF / "polnaria_20260918_v4/fit2/polnaria_fit.json"
POLN_WORLD = RF / "polnaria_world_20260919_v3/polnaria_on_world_v3.npz"
INV = REFIT / "world_only_inventory.json"
OUT_LEDGER = RF / "island_ledger_20260920_v1.json"
OUT_DIR = RF / "island_gazetteer_20260920_v1"
PUB = PROJECT / "Review/overlays and ai output"
GAZ = PROJECT / "AUTHOR_GAZETTEER_TABLES.md"
CHAIN_GAP_KM = 60.0          # v1 first run used 30 km: 458 islands fell
MIN_ISL_PX = 8               # into 417 near-singleton chains - unusable as
MAJOR_MIN_PX = 300           # a review table. 60 km + a MAJOR tier (>= 2
MAJOR_MIN_ISLANDS = 2        # islands or >= 300 px) keeps the table and
#                              plate labels reviewable; the ledger stays
#                              complete either way.
NAME = dict(alturasia="Alturasia", arisca_ulthwain="Arisca Ulthwain",
            ela_tarem="Ela Tarëm", kal_torith="Kal Torith",
            kal_ushar="Kal Ushar", karas_guran="Karas Guran",
            kethara="Kethara", lp="Lishan & Palantine",
            maris="Maris", polnaria="Polnaria", sironia="Sironia")
SLUGS = list(NAME)
CHAIN_COLS = [(200, 60, 40), (40, 110, 200), (40, 160, 60), (200, 140, 20),
              (150, 60, 170), (0, 160, 160), (160, 100, 40), (220, 60, 130),
              (100, 130, 20), (90, 90, 200)]


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def haversine_km(lat1, lon1, lat2, lon2):
    p1, p2 = np.radians(lat1), np.radians(lat2)
    dp = p2 - p1
    dl = np.radians(np.asarray(lon2) - lon1)
    a = np.sin(dp / 2) ** 2 + np.cos(p1) * np.cos(p2) * np.sin(dl / 2) ** 2
    return 2 * np.arcsin(np.sqrt(np.clip(a, 0, 1))) * M.KM_PER_DEG * \
        180.0 / np.pi


def coast_samples():
    """(lat, lon) coast samples per continent, for nearest-continent."""
    out = {}
    for slug in SLUGS:
        part = RF / ("partition_20260920_v4" if slug == "polnaria"
                     else "partition_20260920_v3")
        land = np.load(part / f"{slug}_partition.npz",
                       allow_pickle=False)["land_final"].astype(bool)
        edge = land & ~ndimage.binary_erosion(land)
        ys, xs = np.nonzero(edge)
        step = max(1, len(ys) // 1500)
        ys, xs = ys[::step].astype(np.float64), xs[::step].astype(np.float64)
        if slug == "polnaria":
            wz = np.load(POLN_WORLD, allow_pickle=False)
            key = next((k for k in wz.files
                        if wz[k].ndim == 2 and wz[k].dtype != np.dtype("U")),
                       None)
            if key is None:
                out[slug] = (np.array([]), np.array([]))
                continue
            wm = wz[key] > 0
            WH, WW = wm.shape
            we = wm & ~ndimage.binary_erosion(wm)
            wy, wx = np.nonzero(we)
            st = max(1, len(wy) // 1500)
            wy, wx = wy[::st], wx[::st]
            lat = M.WORLD_LAT_MAX - (wy + .5) * (2 * M.WORLD_LAT_MAX / WH)
            lon = (wx + .5) * 360.0 / WW
            out[slug] = (lat, lon)
        else:
            nt = G.NativeTransform.from_json(
                REFIT / slug / "candidate_transform.json")
            lat, lon = nt.latlon(ys, xs)
            out[slug] = (np.asarray(lat), np.asarray(lon))
        del land
    return out


def nearest_continent(lat, lon, samples, exclude=None):
    best = (None, 1e18)
    for slug, (la, lo) in samples.items():
        if slug == exclude or len(la) == 0:
            continue
        dmin = float(haversine_km(lat, lon, la, lo).min())
        if dmin < best[1]:
            best = (slug, dmin)
    return best


def main():
    if OUT_LEDGER.exists() or OUT_DIR.exists():
        raise SystemExit("REFUSED (S7-06 guard): output exists")
    OUT_DIR.mkdir()
    samples = coast_samples()
    f14 = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 14)
    f16 = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 16)
    ledger = dict(producer=Path(__file__).name, date=str(date.today()),
                  authority="R35-3 (ADQ-6/7 gazetteer order); closes S7-08 "
                            "as data",
                  chain_gap_km=CHAIN_GAP_KM, min_island_px=MIN_ISL_PX,
                  provenance={}, sheets={}, world_only=[])
    gaz_rows = []
    for slug in SLUGS:
        part = RF / ("partition_20260920_v4" if slug == "polnaria"
                     else "partition_20260920_v3")
        ledger["provenance"][slug] = sha256_file(
            part / f"{slug}_partition.npz")
        land = np.load(part / f"{slug}_partition.npz",
                       allow_pickle=False)["land_final"].astype(bool)
        lab, ncomp = ndimage.label(land, np.ones((3, 3), bool))
        sizes = np.bincount(lab.ravel())
        sizes[0] = 0
        main_id = int(sizes.argmax())
        isl_mask = land & (lab != main_id)
        if slug == "polnaria":
            az = G.PolnariaAzeq.from_json(POLN_FIT)
            mean_step = az.radial_km
        else:
            nt = G.NativeTransform.from_json(
                REFIT / slug / "candidate_transform.json")
            dyk, dxk = nt.mean_step_km()
            mean_step = 0.5 * (dyk + dxk)
        gap_px = max(2, int(round(CHAIN_GAP_KM / mean_step / 2)))
        chain_lab, nch = ndimage.label(
            ndimage.binary_dilation(isl_mask, np.ones((3, 3), bool),
                                    gap_px), np.ones((3, 3), bool))
        islands = []
        for ci in range(1, ncomp + 1):
            if ci == main_id or sizes[ci] < MIN_ISL_PX:
                continue
            m = lab == ci
            ys, xs = np.nonzero(m)
            cy, cx = float(ys.mean()), float(xs.mean())
            if slug == "polnaria":
                la = float(az.lat(cy, cx))
                lo = None
            else:
                la, lo = (float(v) for v in nt.latlon(cy, cx))
            islands.append(dict(
                n_px=int(sizes[ci]), centroid_yx=[round(cy, 1),
                                                  round(cx, 1)],
                lat=round(la, 2), lon=(round(lo, 2) if lo is not None
                                       else None),
                chain=int(chain_lab[int(cy), int(cx)]),
                bbox=[int(ys.min()), int(xs.min()), int(ys.max()),
                      int(xs.max())],
                geom_id=hashlib.sha1(
                    f"{slug}|{ys.min()},{xs.min()},{ys.max()},{xs.max()}|"
                    f"{sizes[ci]}".encode()).hexdigest()[:10]))
        islands.sort(key=lambda i: -i["n_px"])
        for k, isl in enumerate(islands, 1):
            isl["id"] = f"{slug.upper()}-ISL-{k:03d}"
        chains = {}
        for isl in islands:
            chains.setdefault(isl["chain"], []).append(isl)
        chain_recs = []
        for j, (raw, members) in enumerate(
                sorted(chains.items(),
                       key=lambda kv: -sum(m["n_px"] for m in kv[1])), 1):
            cid = f"{slug.upper()}-CH-{j:02d}"
            for mrec in members:
                mrec["chain_id"] = cid
            big = members[0]
            if big["lon"] is not None:
                ncont, dkm = nearest_continent(big["lat"], big["lon"],
                                               samples)
            else:
                ncont, dkm = slug, 0.0
            total_px = sum(m["n_px"] for m in members)
            major = (len(members) >= MAJOR_MIN_ISLANDS
                     or total_px >= MAJOR_MIN_PX)
            chain_recs.append(dict(
                chain_id=cid, n_islands=len(members),
                total_px=total_px, major=major,
                islands=[m["id"] for m in members],
                host_continent=NAME[slug],
                nearest_continent=NAME.get(ncont, ncont),
                nearest_km=round(dkm, 0),
                off_host=(ncont != slug)))
            if major:
                gaz_rows.append((cid, NAME[slug], NAME.get(ncont, ncont),
                                 round(dkm), len(members)))
        ledger["sheets"][slug] = dict(
            mainland_px=int(sizes[main_id]), n_islands=len(islands),
            n_chains=len(chain_recs), chains=chain_recs, islands=islands)

        # ---- plate ---------------------------------------------------------------
        q = 8
        Hn, Wn = land.shape
        img = np.full((Hn // q, Wn // q, 3), (208, 220, 230), np.uint8)
        ms = (lab == main_id)[:Hn // q * q, :Wn // q * q] \
            .reshape(Hn // q, q, Wn // q, q).any(axis=(1, 3))
        img[ms] = (226, 224, 210)
        for j, cr in enumerate(chain_recs):
            col = (CHAIN_COLS[j % len(CHAIN_COLS)] if cr["major"]
                   else (120, 140, 160))
            for iid in cr["islands"]:
                isl = next(i for i in islands if i["id"] == iid)
                y0, x0, y1, x1 = isl["bbox"]
                blk = isl_mask[y0:y1 + 1, x0:x1 + 1]
                yy, xx = np.nonzero(blk)
                img[np.clip((yy + y0) // q, 0, Hn // q - 1),
                    np.clip((xx + x0) // q, 0, Wn // q - 1)] = col
        im = Image.fromarray(img)
        dr = ImageDraw.Draw(im)
        for j, cr in enumerate(chain_recs):
            if not cr["major"]:
                continue
            col = CHAIN_COLS[j % len(CHAIN_COLS)]
            first = next(i for i in islands if i["id"] == cr["islands"][0])
            y0, x0, y1, x1 = first["bbox"]
            tx, ty = x1 / q + 6, y0 / q - 8
            tag = cr["chain_id"].split("-", 1)[-1]      # "CH-51"
            if cr["off_host"]:
                tag += (f"  NEAREST: {cr['nearest_continent']} "
                        f"({cr['nearest_km']:.0f} km)")
            dr.text((tx + 1, ty + 1), tag, font=f14, fill=(255, 255, 255))
            dr.text((tx, ty), tag, font=f14, fill=col)
            for iid in cr["islands"]:
                isl = next(i for i in islands if i["id"] == iid)
                if isl["n_px"] >= 300:
                    yy, xx = isl["centroid_yx"]
                    dr.text((xx / q + 3, yy / q + 3),
                            isl["id"].split("-")[-1], font=f14,
                            fill=(0, 0, 0))
        n_major = sum(1 for c in chain_recs if c["major"])
        dr.rectangle([4, 4, 660, 42], fill=(248, 246, 240))
        dr.text((10, 8), f"{NAME[slug]} island gazetteer v1 (R35-3): "
                f"{len(islands)} islands; {n_major} MAJOR chains labeled "
                f"(colored),", font=f16, fill=(0, 0, 0))
        dr.text((10, 26), "minor islets gray-blue (full inventory in the "
                f"ledger). Nearest continent = {NAME[slug]} unless a chain "
                "is tagged NEAREST otherwise. Identify hotspot/volcanic "
                f"by ID; chain gap {CHAIN_GAP_KM:.0f} km.", font=f14,
                fill=(0, 0, 0))
        im.save(OUT_DIR / f"{slug}_island_gazetteer_plate.png")
        im.save(PUB / f"{slug}_island_gazetteer_plate.png")
        print(f"GAZ_OK {slug}: {len(islands)} islands / "
              f"{len(chain_recs)} chains "
              f"({sum(1 for c in chain_recs if c['major'])} major, "
              f"off-host: {sum(1 for c in chain_recs if c['off_host'])})")

    # ---- world-only standalone islands ------------------------------------------
    inv = json.loads(INV.read_text(encoding="utf-8"))
    ledger["provenance"]["world_only_inventory"] = sha256_file(INV)
    for k, comp in enumerate(sorted(inv["standalone"]["largest"],
                                    key=lambda c: -c["cells"]), 1):
        ncont, dkm = nearest_continent(comp["lat"], comp["lon"], samples)
        rec = dict(id=f"W-ISL-{k:02d}", cells=comp["cells"],
                   lat=comp["lat"], lon=comp["lon"],
                   nearest_continent=NAME.get(ncont, ncont),
                   nearest_km=round(dkm, 0))
        if abs(comp["lat"] + 5.3) < 0.5 and abs(comp["lon"] - 13.2) < 0.5:
            rec["name"] = "Titha"
            rec["identified"] = "hotspot volcano (R15-5, canon; 6,500 m peak)"
        ledger["world_only"].append(rec)
        gaz_rows.append((rec["id"], "world ocean",
                         rec["nearest_continent"], rec["nearest_km"], 1))
    OUT_LEDGER.write_text(json.dumps(ledger, indent=1), encoding="utf-8")

    # ---- author fill-in table ------------------------------------------------------
    n_all = sum(s["n_chains"] for s in ledger["sheets"].values())
    lines = ["", "## Island chains & world islands (R35-3, 2026-09-20) — "
             "fill in hotspot/volcanic + names by ID", "",
             "MAJOR chains only (>= 2 islands or >= 300 px); the complete "
             f"inventory ({sum(s['n_islands'] for s in ledger['sheets'].values())} "
             f"islands in {n_all} chains) is in "
             "`rf1/island_ledger_20260920_v1.json`. Plates: "
             "`Review/overlays and ai output/*_island_gazetteer_plate.png` "
             "(major chains colored+labeled, minor islets gray-blue).", "",
             "| ID | host | nearest continent | dist (km) | islands | "
             "hotspot/volcanic? | name |",
             "|---|---|---|---:|---:|---|---|"]
    for (cid, host, near, dkm, n) in gaz_rows:
        pre = ("hotspot volcano — Titha (R15-5, canon)"
               if cid == "W-ISL-01" else "")
        lines.append(f"| {cid} | {host} | {near} | {dkm:.0f} | {n} | "
                     f"{pre} | |")
    with open(GAZ, "a", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"LEDGER_OK: {sum(s['n_islands'] for s in ledger['sheets'].values())} "
          f"islands, {sum(s['n_chains'] for s in ledger['sheets'].values())} "
          f"chains, {len(ledger['world_only'])} world-only; gazetteer table "
          "appended")


if __name__ == "__main__":
    main()
