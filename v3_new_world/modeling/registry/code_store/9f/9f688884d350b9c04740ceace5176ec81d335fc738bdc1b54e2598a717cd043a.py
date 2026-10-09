"""District map v1 — R29-1 derive-and-correct, using the feature/district
catalogue (`ChatGPT/CEAROI_FEATURE_AND_DISTRICT_REFERENCE_CATALOGUE_2026-09-20.md`
and its machine-readable v1 JSON).

Derives DISTRICT CANDIDATES per sheet from approved inputs only (partition v3
classes, v13 treatment/plateau/rift fields, lake identities, latitude) — never
from raw elevation alone. Emits, per the catalogue's district-instance
contract: a block-resolution district raster, one instance record per
connected region (stable instance ID, Dxx class or null, ingredients,
water/boundary notes, nulls where unresolved), and a correction plate per
sheet (class colors + instance IDs) for the author's reply-by-ID round.

Class assignment v1 (primary substrate only; overlays stay separate per the
catalogue): D07 rift corridor · D13 lake-rich lowland · D08 plateau/escarpment
· D01 alpine/branching massif (D04 trellis flagged TBD where range structure
is strongly elongated — structural direction fields arrive with OP-STRUCT) ·
D05 rounded dissected uplands · D15 fjord coast (cold-proxy latitudes) ·
D16 rocky coastal mosaic · D09 quiet veined plain (default land).
Blocks: 96 px (~160–215 km). Small regions merge into their dominant
neighbour. Nothing here reclassifies R7 stamps or authored features.
"""
import argparse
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

RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
PART = RF / "partition_20260920_v3"
GEN = RF / "heights_v13_20260920_v3"
REFIT = RF / "c1/refit_drymatched_20260918"
OUT = RF / "districts_20260920_v1"
PUB = PROJECT / "Review/overlays and ai output"
BLOCK = 96
MIN_BLOCKS = 4

CLASSES = {
    0: ("water", (205, 218, 228)),
    1: ("D01 alpine/branching massif", (140, 90, 60)),
    2: ("D04? trellis candidate (structure TBD)", (180, 120, 70)),
    3: ("D05 rounded dissected uplands", (196, 168, 120)),
    4: ("D07 rift corridor", (150, 60, 130)),
    5: ("D08 plateau/escarpment country", (220, 170, 90)),
    6: ("D09 quiet veined plain", (188, 208, 150)),
    7: ("D13 lake-rich lowland", (110, 170, 200)),
    8: ("D15 fjord coast", (90, 130, 170)),
    9: ("D16 rocky coastal mosaic", (150, 150, 130)),
}
D_OF = {1: "D01", 2: "D04", 3: "D05", 4: "D07", 5: "D08", 6: "D09", 7: "D13",
        8: "D15", 9: "D16"}


def block_reduce(a, f=np.mean):
    H, W = a.shape
    Hb, Wb = H // BLOCK, W // BLOCK
    return f(a[:Hb * BLOCK, :Wb * BLOCK]
             .reshape(Hb, BLOCK, Wb, BLOCK), axis=(1, 3))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", default="lp")
    a = ap.parse_args()
    slug = a.slug
    OUT.mkdir(parents=True, exist_ok=True)
    if (OUT / f"{slug}_districts.json").exists():
        raise SystemExit("REFUSED (S7-06 guard): output exists — new generation")

    p = np.load(PART / f"{slug}_partition.npz", allow_pickle=False)
    cls, lake_id, land = p["cls"], p["lake_id"], p["land_final"]
    aux = np.load(GEN / f"{slug}_elev_v13_aux.npz", allow_pickle=False)
    treat, uplift = aux["treat"], aux["plateau_uplift"]
    H, W = cls.shape

    mnt = (treat == 4) | (treat == 5)
    hill = treat == 6
    plain = treat == 12
    rift = treat == 10
    lakes = lake_id > 0
    marine = (treat == 0) | (treat == 1)
    fjord = treat == 1
    coast = land & ndimage.binary_dilation(marine, np.ones((3, 3), bool), 6)

    fb = dict(land=block_reduce(land.astype(np.float32)),
              mnt=block_reduce(mnt.astype(np.float32)),
              hill=block_reduce(hill.astype(np.float32)),
              plain=block_reduce(plain.astype(np.float32)),
              rift=block_reduce(rift.astype(np.float32)),
              lake=block_reduce(lakes.astype(np.float32)),
              plateau=block_reduce((uplift > 400).astype(np.float32)),
              coast=block_reduce(coast.astype(np.float32)),
              fjord=block_reduce(fjord.astype(np.float32)))
    Hb, Wb = fb["land"].shape

    # latitude per block row (cold proxy for D15, R29-3)
    if slug == "polnaria":
        lat_b = np.full(Hb, -75.0)
    else:
        nt = G.NativeTransform.from_json(REFIT / slug / "candidate_transform.json")
        c0, cy_, cx_ = nt.lat_affine()
        rows = (np.arange(Hb) + 0.5) * BLOCK
        lat_b = c0 + cy_ * rows + cx_ * (W / 2)

    d = np.zeros((Hb, Wb), np.uint8)
    landb = fb["land"] > 0.35
    cold = (np.abs(lat_b)[:, None] > 55.0) * np.ones((1, Wb), bool)
    d[landb] = 6                                            # default: D09 plain
    d[landb & (fb["hill"] > 0.18)] = 3                      # D05 uplands
    d[landb & (fb["plateau"] > 0.30)] = 5                   # D08 plateau
    d[landb & (fb["mnt"] > 0.15)] = 1                       # D01 massif
    # coast fraction: a 6-px band in a 96^2 block peaks near 0.06 — thresholds
    # are "any real coastline in the block", not area shares
    d[landb & (fb["coast"] > 0.015) & (fb["hill"] > 0.08)] = 9  # D16 coastal mosaic
    d[landb & (fb["lake"] > 0.12)] = 7                      # D13 lake-rich
    d[landb & cold & (fb["coast"] > 0.012) & ((fb["fjord"] > 0.003)
                                              | (fb["mnt"] > 0.08))] = 8  # D15
    d[landb & (fb["rift"] > 0.15)] = 4                      # D07 rift

    # majority smoothing (3x3 mode, land blocks only), 2 passes
    for _ in range(2):
        d2 = d.copy()
        for y in range(Hb):
            for x in range(Wb):
                if not landb[y, x]:
                    continue
                win = d[max(0, y - 1):y + 2, max(0, x - 1):x + 2]
                vals, cnts = np.unique(win[win > 0], return_counts=True)
                if len(vals):
                    d2[y, x] = vals[np.argmax(cnts)]
        d = d2
    # evidence-anchored classes are restored after smoothing (thin coastal
    # bands and exact rift/lake footprints must not be majority-filtered away)
    d[landb & (fb["coast"] > 0.015) & (fb["hill"] > 0.08)] = 9
    d[landb & cold & (fb["coast"] > 0.012) & ((fb["fjord"] > 0.003)
                                              | (fb["mnt"] > 0.08))] = 8
    d[landb & (fb["rift"] > 0.15)] = 4
    d[landb & (fb["lake"] > 0.12)] = 7

    # instances: connected regions per class; merge the small into neighbours
    # (two passes so freshly-merged strays cascade)
    for _pass in range(2):
        for c in range(1, 10):
            lab, n = ndimage.label(d == c, np.ones((3, 3), bool))
            for i in range(1, n + 1):
                m = lab == i
                if m.sum() < MIN_BLOCKS:
                    ring = ndimage.binary_dilation(m, np.ones((3, 3), bool)) & ~m
                    vals, cnts = np.unique(d[ring & landb & (d > 0)],
                                           return_counts=True)
                    if len(vals):
                        d[m] = vals[np.argmax(cnts)]
    inst = np.zeros((Hb, Wb), np.int32)
    nid = 0
    inst_records = []
    for c in range(1, 10):
        lab, n = ndimage.label(d == c, np.ones((3, 3), bool))
        for i in range(1, n + 1):
            m = lab == i
            if m.sum() < MIN_BLOCKS:
                continue
            nid += 1
            inst[m] = nid
            ys, xs = np.nonzero(m)
            spy = int(ys.max() - ys.min())
            spx = int(xs.max() - xs.min())
            trellis_flag = bool(c == 1 and (m.sum() >= 12)
                                and (max(spy, spx) > 3 * max(1, min(spy, spx))))
            inst_records.append(dict(
                district_instance_id=f"{slug.upper()}-D{nid:02d}",
                class_id=("D04" if trellis_flag else D_OF[c]),
                class_confidence=("candidate; strongly elongated massif — "
                                  "trellis vs alpine needs the OP-STRUCT "
                                  "direction field" if trellis_flag else
                                  "derived_candidate"),
                domain="land bed",
                geometry=dict(block_px=BLOCK,
                              bbox_blocks=[int(ys.min()), int(xs.min()),
                                           int(ys.max()), int(xs.max())],
                              n_blocks=int(m.sum())),
                status="derived_candidate",
                authority="R29-1 derivation from partition v3 + v13 treatment; "
                          "catalogue classes; author correction pending",
                evidence=dict(mnt=round(float(fb["mnt"][m].mean()), 3),
                              hill=round(float(fb["hill"][m].mean()), 3),
                              plain=round(float(fb["plain"][m].mean()), 3),
                              lake=round(float(fb["lake"][m].mean()), 3),
                              plateau=round(float(fb["plateau"][m].mean()), 3),
                              coast=round(float(fb["coast"][m].mean()), 3)),
                physical_parameters=None,
                structure=None, water_contract=None, material_contract=None,
                boundary_contract=None,
                validation=None))
    report = dict(producer=Path(__file__).name, slug=slug,
                  date=str(date.today()),
                  authority="R29-1; catalogue "
                            "CEAROI_FEATURE_AND_DISTRICT_REFERENCE_CATALOGUE_"
                            "2026-09-20 (+ v1 JSON)",
                  block_px=BLOCK, n_instances=len(inst_records),
                  class_counts={D_OF[c]: int((d == c).sum())
                                for c in range(1, 10) if (d == c).any()},
                  instances=inst_records)
    np.savez_compressed(OUT / f"{slug}_districts.npz", district=d,
                        instance=inst, _meta=np.array(json.dumps(
                            {k: report[k] for k in ("producer", "slug", "date",
                                                    "authority", "block_px")})))
    (OUT / f"{slug}_districts.json").write_text(json.dumps(report, indent=1),
                                                encoding="utf-8")

    # ---- correction plate (legend beside the map; staggered ID labels) -------------
    up = 12
    img = np.zeros((Hb * up, Wb * up, 3), np.uint8)
    for c, (_, col) in CLASSES.items():
        img[np.kron(d == c, np.ones((up, up), bool))] = col
    instu = np.kron(inst, np.ones((up, up), np.int32))
    edge_u = np.zeros(instu.shape, bool)
    edge_u[:-1] |= instu[:-1] != instu[1:]
    edge_u[:, :-1] |= instu[:, :-1] != instu[:, 1:]
    edge_u = ndimage.binary_dilation(edge_u, np.ones((2, 2), bool))
    img[edge_u & (instu > 0)] = (30, 30, 30)
    LEG_W = 380
    roster_h = 80 + 22 * len(CLASSES) + 12 + 17 * ((len(inst_records) + 1) // 2)
    canvas = Image.new("RGB", (Wb * up + LEG_W, max(Hb * up, roster_h, 320)),
                       (248, 246, 240))
    canvas.paste(Image.fromarray(img), (0, 0))
    dr = ImageDraw.Draw(canvas)
    f18 = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 18)
    f14 = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 14)
    for k, r in enumerate(inst_records):
        y0, x0, y1, x1 = r["geometry"]["bbox_blocks"]
        m = inst == int(r["district_instance_id"].split("D")[-1])
        ys, xs = np.nonzero(m)
        cyp = float(ys.mean()) * up + (0 if k % 2 == 0 else 14)
        cxp = float(xs.mean()) * up
        t = r["district_instance_id"].split("-")[-1]
        dr.text((cxp - 12, cyp - 9), t, font=f18, fill=(0, 0, 0))
        dr.text((cxp - 11, cyp - 8), t, font=f18, fill=(255, 255, 210))
    lx = Wb * up + 14
    dr.text((lx, 8), f"{slug.upper()} district candidates v1", font=f18,
            fill=(0, 0, 0))
    dr.text((lx, 32), "R29-1: correct by instance ID (class,", font=f14,
            fill=(60,) * 3)
    dr.text((lx, 50), "boundary, split/merge, or 'ok').", font=f14,
            fill=(60,) * 3)
    ly = 80
    for c, (name, col) in CLASSES.items():
        dr.rectangle([lx, ly, lx + 18, ly + 14], fill=col, outline=0)
        dr.text((lx + 26, ly - 1), name, font=f14, fill=(0, 0, 0))
        ly += 22
    ly += 10
    ly0 = ly
    half = (len(inst_records) + 1) // 2
    for k, r in enumerate(inst_records):
        col_x = lx if k < half else lx + 180
        row_y = ly0 + 17 * (k if k < half else k - half)
        dr.text((col_x, row_y),
                f"{r['district_instance_id'].split('-')[-1]}: "
                f"{r['class_id']} ({r['geometry']['n_blocks']})",
                font=f14, fill=(0, 0, 0))
    canvas.save(OUT / f"{slug}_districts_plate.png")
    canvas.save(PUB / f"{slug}_districts_plate.png")
    print(f"DISTRICTS_OK {slug}: {len(inst_records)} instances, "
          f"classes {report['class_counts']}")


if __name__ == "__main__":
    main()
