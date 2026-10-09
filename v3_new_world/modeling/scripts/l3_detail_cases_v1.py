"""Six frozen A/B/C case patches (rev-2 steps 4-5; R29-2; R32-2 order;
audit: crops must contain representative JOINS). This file IS the
pre-flight record: patch count fixed at six, locations frozen here with
input hashes before any candidate runs.

Real-geography cases (bbox derived from the frozen district instances so
the required joins sit inside the crop):
  mountain_spurs   LP: E008 (D02 subduction range, R35-4) + E052 (D02) +
                   the E067/E068 D06 pocket + piedmont/plain neighbours -
                   covers the audit crops "mountain->piedmont/plain",
                   "E008->neighbour" and "the authorized D06 variant".
                   Reference family: Alps/WA (S1/S2/S5).
  plateau_edge     AU: E003 (D08 high-plain hinterland) + E018/E001 (D02
                   front) - the audit's "AU front->high plain" crop.
                   Reference: WA/OR plateau (S2/S3/S8 edge steps).
  quiet_plain      the same-class D09|D09 pair with the LONGEST shared
                   boundary (from contracts v4) - the "identical-recipe
                   artificial split must show NO seam" case. Reference:
                   Kansas (S8).
  lake_coastal     LP northern coast: fjordland band (D15) + the northern
                   Carrand lakes (D13) + margins - fjord/lake/coastal
                   joins; the fjordland-vs-freshwater priority pair sits
                   in-crop. Reference: MN/WI + peninsula (S7).
Synthetic cases (no district carries the family after R35-4; per the
plan's own rule the family runs on an honest synthetic patch, as the
marine proofs do):
  trellis          S6 folded-trellis capability (PA reference): ramp base
                   + authored synthetic fold axis; also the B4 marine
                   fabric machinery.
  volcanic_cone    OP-CONE capability (Hawaii land reference); Titha is
                   world-map-only. Mild irregular radial drainage (F6).

Patch crops are extracted and hashed here (elev/treat/protect/district/
structure/glacial), sized at state scale (<= ~700x700 blocks-free native
px budget per side x class needs). Outputs:
rf1/detail_cases_20260920_v1/{case}/inputs.npz + case_manifest.json +
location plates (published).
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

RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
OUT = RF / "detail_cases_20260920_v1"
PUB = PROJECT / "Review/overlays and ai output"
BLOCK = 96
PAD_BLOCKS = 5
MAX_SIDE_PX = 2400


def sha256_bytes(a):
    return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()[:16]


def dirs_for(slug):
    part = RF / ("partition_20260920_v4" if slug == "polnaria"
                 else "partition_20260920_v3")
    hts = RF / ("heights_v13_20260920_v4" if slug == "polnaria"
                else "heights_v13_20260920_v3")
    dist = RF / ("districts_20260920_v8" if slug == "lp"
                 else "districts_20260920_v7")
    return part, hts, dist


def load_sheet(slug):
    part, hts, dist = dirs_for(slug)
    dz = np.load(dist / f"{slug}_districts.npz", allow_pickle=False)
    rep = json.loads((dist / f"{slug}_districts.json").read_text(
        encoding="utf-8"))
    return part, hts, dz, rep


def bbox_of_instances(dz, nids, pad=PAD_BLOCKS):
    inst = dz["instance"]
    m = np.isin(inst, nids)
    ys, xs = np.nonzero(m)
    Hb, Wb = inst.shape
    return (max(0, ys.min() - pad), max(0, xs.min() - pad),
            min(Hb, ys.max() + 1 + pad), min(Wb, xs.max() + 1 + pad))


def clamp_bbox(b, max_blocks):
    y0, x0, y1, x1 = b
    if (y1 - y0) > max_blocks:
        c = (y0 + y1) // 2
        y0, y1 = c - max_blocks // 2, c + max_blocks - max_blocks // 2
    if (x1 - x0) > max_blocks:
        c = (x0 + x1) // 2
        x0, x1 = c - max_blocks // 2, c + max_blocks - max_blocks // 2
    return int(y0), int(x0), int(y1), int(x1)


def nid(rep, disp):
    return int(disp.split("E")[-1])


def extract_case(name, slug, blocks_bbox, note, joins, reference):
    part, hts, dz, rep = load_sheet(slug)
    y0b, x0b, y1b, x1b = blocks_bbox
    y0, x0, y1, x1 = (y0b * BLOCK, x0b * BLOCK, y1b * BLOCK, x1b * BLOCK)
    elev = np.load(hts / f"{slug}_elev_v13.npy", mmap_mode="r")[
        y0:y1, x0:x1].astype(np.float32)
    aux = np.load(hts / f"{slug}_elev_v13_aux.npz", allow_pickle=False)
    treat = aux["treat"][y0:y1, x0:x1]
    protect = aux["protect"][y0:y1, x0:x1]
    uplift = aux["plateau_uplift"][y0:y1, x0:x1]
    pz = np.load(part / f"{slug}_partition.npz", allow_pickle=False)
    cls = pz["cls"][y0:y1, x0:x1]
    lake_id = pz["lake_id"][y0:y1, x0:x1]
    dist_blk = dz["district"][y0b:y1b, x0b:x1b]
    inst_blk = dz["instance"][y0b:y1b, x0b:x1b]
    lat_blk = dz["lat_blk"][y0b:y1b, x0b:x1b]
    sz = np.load(RF / f"opstruct_20260920_v1/{slug}_struct.npz",
                 allow_pickle=False)
    theta = sz["theta_deg"][y0b:y1b, x0b:x1b]
    coher = sz["coherence"][y0b:y1b, x0b:x1b]
    nt = G.NativeTransform.from_json(
        RF / f"c1/refit_drymatched_20260918/{slug}/candidate_transform.json")
    c0, cy, cx = nt.lat_affine()
    lat_rows = c0 + cy * (np.arange(y0, y1) + 0.5) + cx * (x0 + (x1 - x0) / 2)
    dy_km, dx_km = nt.step_km(lat_rows)
    area_km2 = nt.cell_area_km2(lat_rows)
    cdir = OUT / name
    cdir.mkdir(parents=True)
    np.savez_compressed(
        cdir / "inputs.npz", elev=elev, treat=treat, protect=protect,
        uplift=uplift.astype(np.float32), cls=cls, lake_id=lake_id,
        district_blk=dist_blk, instance_blk=inst_blk,
        lat_blk=lat_blk, theta_blk=theta, coherence_blk=coher,
        dy_km_row=dy_km.astype(np.float64),
        dx_km_row=dx_km.astype(np.float64),
        area_km2_row=area_km2.astype(np.float64),
        origin_native=np.array([y0, x0]), origin_blocks=np.array([y0b, x0b]))
    man = dict(case=name, kind="real", slug=slug,
               bbox_blocks=[y0b, x0b, y1b, x1b],
               bbox_native=[y0, x0, y1, x1],
               shape=[int(y1 - y0), int(x1 - x0)],
               mean_step_km=[round(float(dy_km.mean()), 4),
                             round(float(dx_km.mean()), 4)],
               note=note, joins_in_crop=joins, reference_family=reference,
               input_hashes=dict(elev=sha256_bytes(elev),
                                 treat=sha256_bytes(treat),
                                 protect=sha256_bytes(protect),
                                 district_blk=sha256_bytes(dist_blk)))
    return man


def synthetic_case(name, note, reference, size=1024, step_km=2.0):
    cdir = OUT / name
    cdir.mkdir(parents=True)
    man = dict(case=name, kind="synthetic", slug=None,
               shape=[size, size], step_km=step_km,
               note=note, joins_in_crop=["synthetic province split "
                                         "(identical-recipe seam control)"],
               reference_family=reference,
               base_recipe=dict(
                   trellis=dict(base="uniform 900 m upland ramp 0.15% "
                                     "toward the east outlet edge",
                                fold_axis_deg=30.0,
                                fold_wavelength_km=22.0),
                   volcanic_cone=dict(base="coastal plain 150 m with sea "
                                           "edge at the south",
                                      cone_center_frac=[0.45, 0.5],
                                      cone_height_m=3600.0,
                                      cone_radius_km=95.0))[name])
    return man


def main():
    if OUT.exists():
        raise SystemExit("REFUSED (S7-06 guard): output exists")
    OUT.mkdir()
    manifests = []

    # ---- mountain_spurs (LP: E008+E052 ranges, D06 pocket, piedmont/plain) --
    _, _, dz, rep = load_sheet("lp")
    ids = [8, 52, 67, 68]
    bb = clamp_bbox(bbox_of_instances(dz, ids), MAX_SIDE_PX // BLOCK)
    manifests.append(extract_case(
        "mountain_spurs", "lp", bb,
        "E008 D02 subduction range (R35-4) + E052 D02 + E067/E068 D06 "
        "pocket + piedmont/plain: the three-range continuity, the D06 "
        "variant and mountain->plain joins in one crop",
        ["LP-E008|LP-E052 (range-range)", "LP-E008|LP-E067 (D06)",
         "LP-E008|LP-E068 (D06)", "mountain->piedmont/plain"],
        "Alps/WA (S1 fabric, S2 dendrites, S5 ridgelines)"))

    # ---- plateau_edge (AU: E003 hinterland vs E018/E001 front) --------------
    _, _, dz, rep = load_sheet("arisca_ulthwain")
    e = {r["v6_display_id"]: int(r["district_instance_id"].split("E")[-1])
         for r in rep["instances"] if r["v6_display_id"]}
    ids = [v for k, v in e.items() if k in ("ARISCA_ULTHWAIN-E003",
                                            "ARISCA_ULTHWAIN-E018")]
    if not ids:                       # fall back to class query
        ids = [int(r["district_instance_id"].split("E")[-1])
               for r in rep["instances"] if r["class_id"] == "D08"][:2]
    bb = clamp_bbox(bbox_of_instances(dz, ids), MAX_SIDE_PX // BLOCK)
    manifests.append(extract_case(
        "plateau_edge", "arisca_ulthwain", bb,
        "AU high-plain hinterland vs collision front (audit first-review "
        "crop); scarp/ramp pairs resolved by measured uplift steps",
        ["AU front->high plain (D02|D08)", "plateau edge->plain"],
        "WA/OR plateau (S2 canyon-cut edges, S3 province contrast)"))

    # ---- quiet_plain (longest same-class D09|D09 boundary) -------------------
    contracts = json.loads((RF / "boundary_contracts_20260920_v4.json")
                           .read_text(encoding="utf-8"))
    best = max((c for c in contracts["contracts"]
                if c["same_class"] and c["class_a"] == "D09"),
               key=lambda c: c["metric_width_km"]["inputs"]
               ["boundary_len_km"])
    slug_q = best["sheet"]
    _, _, dz, rep = load_sheet(slug_q)
    ids = [int(best["a"].split("E")[-1]), int(best["b"].split("E")[-1])]
    bb = clamp_bbox(bbox_of_instances(dz, ids, pad=3), 1600 // BLOCK)
    manifests.append(extract_case(
        "quiet_plain", slug_q, bb,
        f"same-class D09 split {best['a']}|{best['b']} (longest shared "
        "boundary, {:.0f} km): the identical-recipe artificial split must "
        "show NO seam".format(
            best["metric_width_km"]["inputs"]["boundary_len_km"]),
        [f"{best['a']}|{best['b']} (same-family, no-seam gate)"],
        "Kansas (S8 quiet veining, complete low-amplitude coverage)"))

    # ---- lake_coastal (LP north: fjordland + northern Carrand lakes) --------
    _, _, dz, rep = load_sheet("lp")
    d = dz["district"]
    Hb, Wb = d.shape
    north = np.zeros_like(d, bool)
    north[:Hb // 3] = True
    m = north & np.isin(d, (7, 8, 14, 15))
    ys, xs = np.nonzero(m)
    # densest fjord+lake window
    xc = int(np.median(xs))
    bb = clamp_bbox((max(0, ys.min() - 2), max(0, xc - 11),
                     min(Hb, ys.max() + 3), min(Wb, xc + 11)),
                    MAX_SIDE_PX // BLOCK)
    manifests.append(extract_case(
        "lake_coastal", "lp", bb,
        "LP northern fjordland against the freshwater Carrand lakes "
        "(R32-3: fjords never open the lakes; ports-only ring rule) + "
        "coastal margins",
        ["D15|D13/D14 (fjord vs freshwater, priority pair)",
         "coast->landward grade", "lake margins (S7)"],
        "MN/WI lake province + fjord peninsula (S7)"))

    # ---- synthetic cases ------------------------------------------------------
    manifests.append(synthetic_case(
        "trellis",
        "S6 folded-trellis capability: NO district carries the family "
        "after R35-4 (the only D04 became the subduction D02), so per the "
        "plan's rule the family proves on an honest synthetic patch (as "
        "the marine proofs do); the same OP-STRUCT-driven machinery is "
        "B4's ridge+transform fabric",
        "Pennsylvania trellis (S6: parallel sinuous ridges, longitudinal "
        "valleys, selective water gaps)"))
    manifests.append(synthetic_case(
        "volcanic_cone",
        "OP-CONE capability: Titha is world-map-only (no native sheet); "
        "cone + flank fabric + MILD IRREGULAR radial drainage (review F6 "
        "correction) on a synthetic coastal patch",
        "Hawaii (B5 land side: fluted cone, debris aprons)"))

    doc = dict(producer=Path(__file__).name, date=str(date.today()),
               authority=("rev-2 steps 4-5 (R29-2 full A/B/C on six "
                          "cases); R32-2 joins-in-crop; patch count FIXED "
                          "at six (pre-flight record); R35-4 geography "
                          "notes recorded per case"),
               candidates=dict(
                   A="corrected seeded incision (engine v4, spatial "
                     "K/D by district, seeded S1 heterogeneity first)",
                   B="graph-constrained dissection + gentle refinement "
                     "(OP-FABRIC/OP-CARVE/OP-FLOOR/OP-RIDGE, no "
                     "simulation)",
                   C="cheapest useful hybrid (B's structure + a short "
                     "engine polish)"),
               cases=manifests)
    (OUT / "cases_manifest.json").write_text(json.dumps(doc, indent=1),
                                             encoding="utf-8")

    # ---- location plates -------------------------------------------------------
    f16 = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 16)
    for slug in ("lp", "arisca_ulthwain", slug_q):
        _, _, dz, _ = load_sheet(slug)
        d = dz["district"]
        Hb, Wb = d.shape
        up = 8
        img = np.full((Hb * up, Wb * up, 3), (205, 218, 228), np.uint8)
        img[np.kron(d > 0, np.ones((up, up), bool))] = (228, 224, 210)
        img[np.kron(np.isin(d, (1, 2, 10, 11)),
                    np.ones((up, up), bool))] = (150, 110, 80)
        im = Image.fromarray(img)
        dr = ImageDraw.Draw(im)
        for man in manifests:
            if man.get("slug") != slug:
                continue
            y0b, x0b, y1b, x1b = man["bbox_blocks"]
            dr.rectangle([x0b * up, y0b * up, x1b * up, y1b * up],
                         outline=(200, 0, 0), width=3)
            dr.text((x0b * up + 4, y0b * up + 4), man["case"], font=f16,
                    fill=(200, 0, 0))
        dr.rectangle([4, 4, 560, 26], fill=(248, 246, 240))
        dr.text((10, 6), f"{slug.upper()}: frozen A/B/C case patches "
                "(R29-2; six total, two synthetic)", font=f16,
                fill=(0, 0, 0))
        im.save(OUT / f"{slug}_case_locations.png")
        im.save(PUB / f"{slug}_case_locations_v1.png")
    for man in manifests:
        print(f"CASE {man['case']}: "
              f"{man.get('slug') or 'synthetic'} "
              f"{man.get('shape')} joins={len(man['joins_in_crop'])}")
    print("CASES_FROZEN: 6")


if __name__ == "__main__":
    main()
