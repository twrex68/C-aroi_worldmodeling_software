"""District map v2 â€” applies the author's round-1 corrections (R31) and the
three directives: mountain-class VARIETY from location + L2 tectonics (R31-2),
finer SUBDIVISION for >2x-Earth landmasses (R31-3), and TRANSITIONAL districts
on approved ground (R31-4). Consumes v1's preserved instance rasters to apply
`district_author_corrections_v1.json`; non-corrected v1 areas keep their class
(R31-5: silence = largely approved) but may be SPLIT into smaller instances.

Mountain typing (L2: dominantly collisional; two Kethara north-coast volcanic
arcs; hotspots reserved): coastal elongated belts -> D03 marginal cordillera
(Kethara north-coast belts additionally noted "volcanic arc, L2"); large
interior massifs -> D02 collision front + hinterland; strongly elongated
interior -> D04 trellis candidate (structure TBD); the rest -> D01. Transitional
elements: D11 mountain-front piedmont (hill aprons touching massifs), D12
intermontane floors (plain corridors enclosed by high ground), D17 river-mouth/
lake-margin lowlands (plains adjacent to lake districts). Instances larger than
~250 blocks split geographically (deterministic k-means) with v1 parentage
recorded. Everything else follows v1's contract records and plate format.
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
V1 = RF / "districts_20260920_v1"
CORR = RF / "district_author_corrections_v1.json"
OUT = RF / "districts_20260920_v6"
# v3: the AU riftlands moved to the author-MARKED triangle inside the
# inverted-Y range arms; the v2 lake-proximity D07 guess reverts.
# v4 (round 3): AU E001/E003 = collision front + HIGH PLAIN HINTERLAND (the
# Riftlands designation moved to Karas Guran E020 = D07); basin-and-range D06
# at LP E057, NW Kal Ushar (E002 + northern E011), SW Kethara E017; ~50% of
# cold-latitude lake area defaults to the glacial reading (stable-seeded).
PUB = PROJECT / "Review/overlays and ai output"
BLOCK = 96
MIN_BLOCKS = 4
SPLIT_ABOVE = 250
S8 = np.ones((3, 3), bool)

CLASSES = {
    0: ("water", (205, 218, 228)),
    1: ("D01 alpine/branching massif", (140, 90, 60)),
    2: ("D04? trellis candidate (structure TBD)", (185, 125, 75)),
    3: ("D05 rounded dissected uplands", (196, 168, 120)),
    4: ("D07 rift highlands / lake corridor", (150, 60, 130)),
    5: ("D08 plateau/escarpment country", (220, 170, 90)),
    6: ("D09 quiet veined plain", (188, 208, 150)),
    7: ("D13 lake-rich lowland (glacial where noted)", (110, 170, 200)),
    8: ("D15 fjord coast", (90, 130, 170)),
    9: ("D16 rocky coastal mosaic", (150, 150, 130)),
    10: ("D02 collision front + hinterland", (110, 60, 50)),
    11: ("D03 marginal cordillera (arc where noted)", (150, 110, 45)),
    12: ("D11 mountain-front piedmont", (214, 194, 150)),
    13: ("D12 intermontane floor", (170, 196, 160)),
    14: ("D14 highland lake system", (60, 150, 150)),
    15: ("D17 river-mouth / lake-margin lowland", (205, 215, 120)),
    16: ("D06 fault-block basin and range", (175, 130, 110)),
}
D_OF = {1: "D01", 2: "D04", 3: "D05", 4: "D07", 5: "D08", 6: "D09", 7: "D13",
        8: "D15", 9: "D16", 10: "D02", 11: "D03", 12: "D11", 13: "D12",
        14: "D14", 15: "D17", 16: "D06"}
CODE_OF = {v: k for k, v in D_OF.items()}


def block_reduce(a, f=np.mean):
    H, W = a.shape
    Hb, Wb = H // BLOCK, W // BLOCK
    return f(a[:Hb * BLOCK, :Wb * BLOCK]
             .reshape(Hb, BLOCK, Wb, BLOCK), axis=(1, 3))


def kmeans_split(ys, xs, k, seed=7):
    pts = np.stack([ys, xs], 1).astype(np.float64)
    rng = np.random.default_rng(seed)
    ctr = pts[rng.choice(len(pts), k, replace=False)]
    for _ in range(12):
        d2 = ((pts[:, None, :] - ctr[None]) ** 2).sum(-1)
        lab = d2.argmin(1)
        for j in range(k):
            m = lab == j
            if m.any():
                ctr[j] = pts[m].mean(0)
    return lab


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", default="lp")
    a = ap.parse_args()
    slug = a.slug
    OUT.mkdir(parents=True, exist_ok=True)
    if (OUT / f"{slug}_districts.json").exists():
        raise SystemExit("REFUSED (S7-06 guard): output exists â€” new generation")

    p = np.load(PART / f"{slug}_partition.npz", allow_pickle=False)
    cls, lake_id, land = p["cls"], p["lake_id"], p["land_final"]
    aux = np.load(GEN / f"{slug}_elev_v13_aux.npz", allow_pickle=False)
    treat, uplift = aux["treat"], aux["plateau_uplift"]
    H, W = cls.shape
    v1z = np.load(V1 / f"{slug}_districts.npz", allow_pickle=False)
    v1_inst = v1z["instance"]
    corr = json.loads(CORR.read_text(encoding="utf-8"))

    mnt = (treat == 4) | (treat == 5)
    hill = treat == 6
    marine = (treat == 0) | (treat == 1)
    coast = land & ndimage.binary_dilation(marine, S8, 6)
    fb = dict(land=block_reduce(land.astype(np.float32)),
              mnt=block_reduce(mnt.astype(np.float32)),
              hill=block_reduce(hill.astype(np.float32)),
              rift=block_reduce((treat == 10).astype(np.float32)),
              lake=block_reduce((lake_id > 0).astype(np.float32)),
              plateau=block_reduce((uplift > 400).astype(np.float32)),
              coast=block_reduce(coast.astype(np.float32)),
              fjord=block_reduce((treat == 1).astype(np.float32)))
    Hb, Wb = fb["land"].shape
    if slug == "polnaria":
        lat_b = np.full(Hb, -75.0)
    else:
        nt = G.NativeTransform.from_json(REFIT / slug / "candidate_transform.json")
        c0, cy_, cx_ = nt.lat_affine()
        lat_b = c0 + cy_ * (np.arange(Hb) + 0.5) * BLOCK + cx_ * (W / 2)

    landb = fb["land"] > 0.35
    cold = (np.abs(lat_b)[:, None] > 55.0) * np.ones((1, Wb), bool)
    d = np.zeros((Hb, Wb), np.uint8)
    d[landb] = 6
    d[landb & (fb["hill"] > 0.18)] = 3
    d[landb & (fb["plateau"] > 0.30)] = 5
    massif = landb & (fb["mnt"] > 0.15)
    d[massif] = 1

    # ---- R31-2 mountain typing per massif component --------------------------------
    notes_grid = {}
    labm, nm = ndimage.label(massif, S8)
    for i in range(1, nm + 1):
        m = labm == i
        n = int(m.sum())
        if n < 2:
            continue
        ys, xs = np.nonzero(m)
        spy, spx = ys.max() - ys.min() + 1, xs.max() - xs.min() + 1
        elong = max(spy, spx) / max(1, min(spy, spx))
        coastal = float(fb["coast"][m].mean()) > 0.008
        arc = (slug == "kethara" and coastal
               and float(np.abs(lat_b[ys]).mean()) > 55.0)
        if arc:
            d[m] = 11
            notes_grid[(11, i)] = "volcanic arc (L2: Kethara north-coast arc)"
        elif coastal and elong > 2.2 and n >= 12:
            d[m] = 11
        elif (not coastal) and elong > 3.0 and n >= 12:
            d[m] = 2
        elif (not coastal) and n >= 60:
            d[m] = 10
        # else stays D01

    # ---- transitional districts (R31-4) --------------------------------------------
    massif_now = np.isin(d, (1, 2, 10, 11))
    near_massif = ndimage.binary_dilation(massif_now, S8, 1)
    d[landb & (d == 6) & near_massif & (fb["hill"] > 0.05)] = 12       # D11
    high = massif_now | (d == 3) | (d == 5)
    highn = ndimage.uniform_filter(high.astype(np.float32), 5)
    d[landb & (d == 6) & (highn > 0.55)] = 13                          # D12

    # majority smoothing (2 passes), then evidence restores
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
    d[landb & (fb["coast"] > 0.015) & (fb["hill"] > 0.08)] = 9
    d[landb & cold & (fb["coast"] > 0.012) & ((fb["fjord"] > 0.003)
                                              | (fb["mnt"] > 0.08))] = 8
    d[landb & (fb["rift"] > 0.15)] = 4
    d[landb & (fb["lake"] > 0.12)] = 7
    lake_dist = np.isin(d, (7, 14))
    near_lake = ndimage.binary_dilation(lake_dist, S8, 1)
    d[landb & (d == 6) & near_lake] = 15                               # D17

    # ---- author corrections (R31) over v1 instance footprints ----------------------
    v1b = v1_inst                                    # same block grid as v1
    forced_notes = {}
    for o in corr["instance_overrides"]:
        if o["sheet"] != slug:
            continue
        m = v1b == o["v1_instance"]
        if not m.any():
            continue
        code = CODE_OF[o["class"]]
        d[m & landb] = code
        forced_notes[("ov", o["v1_instance"])] = o["note"]
    if slug == "kethara":
        band_rows = []
        for vid in (34, 36, 12, 29, 30):
            ys, xs = np.nonzero(v1b == vid)
            if len(ys):
                band_rows.append(int(ys.max()))
        if band_rows:
            rmax = max(band_rows) + 1
            m = (np.arange(Hb)[:, None] <= rmax) & landb & (fb["coast"] > 0.010)
            d[m] = 8
    if slug == "kal_torith":
        b8 = np.nonzero(v1b == 8)
        b6 = np.nonzero(v1b == 6)
        if len(b8[0]) and len(b6[0]):
            r0 = min(b8[0].min(), b6[0].min())
            r1 = max(b8[0].max(), b6[0].max())
            c0_ = min(b8[1].min(), b6[1].min())
            c1_ = max(b8[1].max(), b6[1].max())
            m = np.zeros((Hb, Wb), bool)
            m[r0:r1 + 1, c0_:c1_ + 1] = True
            d[m & landb & (fb["coast"] > 0.012)] = 8
    if slug == "arisca_ulthwain":
        # author-MARKED riftlands triangle inside the arms of the inverted-Y
        # range (plate annotation, corrections JSON `triangle_rc`)
        tri = None
        for rd in corr["region_directives"]:
            if rd["sheet"] == slug and "triangle_rc" in rd:
                tri = np.asarray(rd["triangle_rc"], np.float64)
        if tri is not None:
            yy, xx = np.mgrid[0:Hb, 0:Wb].astype(np.float64)

            def sgn(pa, pb):
                return ((pb[1] - pa[1]) * (yy - pa[0])
                        - (pb[0] - pa[0]) * (xx - pa[1]))
            s1, s2, s3 = sgn(tri[0], tri[1]), sgn(tri[1], tri[2]), \
                sgn(tri[2], tri[0])
            inside = ((s1 <= 0) & (s2 <= 0) & (s3 <= 0)) | \
                     ((s1 >= 0) & (s2 >= 0) & (s3 >= 0))
            d[inside & landb] = 4
            forced_notes[("au_rift", 0)] = ("AU riftlands (author-marked "
                                            "triangle inside the inverted-Y "
                                            "range arms)")

    # ---- round-3 corrections over v3 instance footprints ---------------------------
    v3_notes = []                       # (mask, class_code, note)
    v3dir = RF / "districts_20260920_v3"
    if (v3dir / f"{slug}_districts.npz").exists():
        v3_inst = np.load(v3dir / f"{slug}_districts.npz",
                          allow_pickle=False)["instance"]
        for o in corr.get("v3_instance_overrides", []):
            if o["sheet"] != slug or o.get("superseded"):
                continue
            m = v3_inst == o["v3_instance"]
            if m.any():
                d[m & landb] = CODE_OF[o["class"]]
                v3_notes.append((m, CODE_OF[o["class"]], o["note"]))
        if slug == "kal_ushar":
            m = (v3_inst == 11) & (np.arange(Hb)[:, None] < 32)
            if m.any():
                d[m & landb] = 16
                v3_notes.append((m, 16, "NW Kal Ushar basin and range "
                                        "(author: northern E011)"))

    # ---- round-4: the LP northern coast is FJORDLAND (author) ----------------------
    v4dir = RF / "districts_20260920_v4"
    if slug == "lp":
        depth = 3.0 + 4.0 * np.exp(-(((np.arange(Wb) - 49.0) / 13.0) ** 2))
        band = np.zeros((Hb, Wb), bool)
        for x in range(Wb):
            rows = np.nonzero(landb[:, x])[0]
            if len(rows) == 0:
                continue
            r0 = rows[0]                      # northernmost land block
            band[r0:r0 + int(round(depth[x])), x] = True
        band &= landb & ~np.isin(d, (7, 14))  # lake districts keep class
        d[band] = 8
        v3_notes.append((band, 8, "LP northern-coast fjordland (author round "
                                  "4: 300-500 mi inland W/E, ~900 mi center "
                                  "near the northern Carrand lakes)"))
        if (v4dir / f"{slug}_districts.npz").exists():
            v4_inst = np.load(v4dir / f"{slug}_districts.npz",
                              allow_pickle=False)["instance"]
            for o in corr.get("v4_instance_overrides", []):
                if o["sheet"] != slug:
                    continue
                m = v4_inst == o["v4_instance"]
                if m.any():
                    d[m & landb & ~np.isin(d, (7, 14))] = CODE_OF[o["class"]]
                    v3_notes.append((m, CODE_OF[o["class"]], o["note"]))

    # ---- round-5 (LP): the long interior range = THREE ranges of varying
    # types; basin-and-range = the pocket W of it, E of v5 E048, S of v5 E051
    v5dir = RF / "districts_20260920_v5"
    if slug == "lp" and (v5dir / "lp_districts.npz").exists() \
            and (v3dir / "lp_districts.npz").exists():
        v5_inst = np.load(v5dir / "lp_districts.npz",
                          allow_pickle=False)["instance"]
        foot57 = (np.load(v3dir / "lp_districts.npz",
                          allow_pickle=False)["instance"] == 57)
        range_blocks = foot57 & massif
        ys57, xs57 = np.nonzero(range_blocks)
        if len(ys57) >= 9:
            seg = kmeans_split(ys57, xs57, 3)
            order = np.argsort([ys57[seg == j].mean() for j in range(3)])
            seg_cls = {order[0]: 1, order[1]: 10, order[2]: 2}   # N->S D01/D02/D04?
            for j in range(3):
                mj = np.zeros((Hb, Wb), bool)
                mj[ys57[seg == j], xs57[seg == j]] = True
                d[mj] = seg_cls[j]
                v3_notes.append((mj, seg_cls[j],
                                 "one of the THREE ranges of the long interior "
                                 "system (author round 5); type is a candidate "
                                 "— correct by ID"))
        # non-massif blocks of the old footprint revert to base evidence (plain)
        d[foot57 & landb & ~massif & ~np.isin(d, (7, 14))] = 6
        e48 = v5_inst == 48
        e51 = v5_inst == 51
        if e48.any() and e51.any():
            r_top = int(np.nonzero(e51)[0].max()) + 1
            r_bot = int(ys57.max()) if len(ys57) else Hb - 1
            pocket = np.zeros((Hb, Wb), bool)
            for y in range(r_top, min(r_bot + 1, Hb)):
                w48 = np.nonzero(e48[y])[0]
                west = int(w48.max()) + 1 if len(w48) else 34
                rng_cols = np.nonzero(range_blocks[y])[0]
                east = int(rng_cols.min()) if len(rng_cols) else None
                if east is not None and east > west:
                    pocket[y, west:east] = True
            pocket &= landb & ~np.isin(d, (7, 14)) & ~massif
            d[pocket] = 16
            v3_notes.append((pocket, 16,
                             "LP basin and range (author round 5: west of the "
                             "long interior range, east of E048, south of E051)"))

    # ---- instances: label, split large (R31-3), merge tiny -------------------------
    for _pass in range(2):
        for c in range(1, 17):
            lab, n = ndimage.label(d == c, S8)
            for i in range(1, n + 1):
                m = lab == i
                if m.sum() < MIN_BLOCKS:
                    ring = ndimage.binary_dilation(m, S8) & ~m
                    vals, cnts = np.unique(d[ring & landb & (d > 0)],
                                           return_counts=True)
                    if len(vals):
                        d[m] = vals[np.argmax(cnts)]
    inst = np.zeros((Hb, Wb), np.int32)
    recs = []
    nid = 0
    for c in range(1, 17):
        lab, n = ndimage.label(d == c, S8)
        for i in range(1, n + 1):
            m = lab == i
            nblk = int(m.sum())
            if nblk < MIN_BLOCKS:
                continue
            ys, xs = np.nonzero(m)
            if nblk > SPLIT_ABOVE:
                k = int(np.ceil(nblk / SPLIT_ABOVE))
                sub = kmeans_split(ys, xs, k)
                parts = [(ys[sub == j], xs[sub == j]) for j in range(k)]
            else:
                parts = [(ys, xs)]
            for (py, px) in parts:
                if len(py) < MIN_BLOCKS:
                    continue
                nid += 1
                inst[py, px] = nid
                # v1 parent by max overlap
                v1p = np.bincount(v1b[py, px].ravel()).argmax()
                note = None
                for key, nt_ in list(forced_notes.items()):
                    if key[0] == "ov" and v1p == key[1]:
                        note = nt_
                if slug == "kethara" and c == 11:
                    note = (note + "; " if note else "") + \
                        "volcanic arc (L2 Kethara north-coast)"
                for (vm, vcode, vnote) in v3_notes:
                    if vcode == c:
                        ol = float(vm[py, px].mean())
                        if ol > 0.5:
                            note = vnote
                recs.append(dict(
                    district_instance_id=f"{slug.upper()}-E{nid:03d}",
                    class_id=D_OF[c],
                    status="derived_candidate_v2",
                    v1_parent=(f"{slug.upper()}-D{int(v1p):02d}"
                               if v1p > 0 else None),
                    note=note,
                    domain="land bed",
                    geometry=dict(block_px=BLOCK, n_blocks=int(len(py)),
                                  bbox_blocks=[int(py.min()), int(px.min()),
                                               int(py.max()), int(px.max())]),
                    authority="R31 corrections + directives on R29-1 base",
                    physical_parameters=None, structure=None,
                    water_contract=("outlet to KG v1 D17 (author)"
                                    if (slug == "karas_guran" and c == 14)
                                    else None),
                    boundary_contract=None, validation=None))
    # ---- glacial default (author round 3): ~50% of cold-lat lake area --------------
    import cearoi_seeds_v1 as SS
    cold_d13 = []
    for r in recs:
        if r["class_id"] != "D13":
            continue
        y0b, x0b, y1b, x1b = r["geometry"]["bbox_blocks"]
        mean_lat = float(np.abs(lat_b[(y0b + y1b) // 2]))
        if mean_lat > 55.0:
            cold_d13.append(r)
    if cold_d13:
        total = sum(r["geometry"]["n_blocks"] for r in cold_d13)
        pre = [r for r in cold_d13 if r["note"] and "glacial" in r["note"]]
        rest = [r for r in cold_d13 if r not in pre]
        rest.sort(key=lambda r: SS.feature_seed(
            20260918, slug, "glacial50", r["district_instance_id"]))
        got = sum(r["geometry"]["n_blocks"] for r in pre)
        for r in rest:
            if got >= 0.5 * total:
                break
            r["note"] = ((r["note"] + "; ") if r["note"] else "") + \
                "glacial lake region (R31 round-3 ~50% cold-latitude default)"
            got += r["geometry"]["n_blocks"]

    report = dict(producer=Path(__file__).name, slug=slug, date=str(date.today()),
                  authority="R31 rounds 1-3 (corrections, variety/subdivision/"
                            "transitionals, basin-and-range + riftlands "
                            "relocation + glacial default); catalogue v1 JSON; "
                            "L2 tectonics",
                  block_px=BLOCK, n_instances=len(recs),
                  class_counts={D_OF[c]: int((d == c).sum())
                                for c in range(1, 17) if (d == c).any()},
                  instances=recs)
    np.savez_compressed(OUT / f"{slug}_districts.npz", district=d, instance=inst,
                        _meta=np.array(json.dumps({k: report[k] for k in
                                                   ("producer", "slug", "date",
                                                    "authority", "block_px")})))
    (OUT / f"{slug}_districts.json").write_text(json.dumps(report, indent=1),
                                                encoding="utf-8")

    # ---- plate ----------------------------------------------------------------------
    up = 12
    img = np.zeros((Hb * up, Wb * up, 3), np.uint8)
    for c, (_, col) in CLASSES.items():
        img[np.kron(d == c, np.ones((up, up), bool))] = col
    instu = np.kron(inst, np.ones((up, up), np.int32))
    eu = np.zeros(instu.shape, bool)
    eu[:-1] |= instu[:-1] != instu[1:]
    eu[:, :-1] |= instu[:, :-1] != instu[:, 1:]
    eu = ndimage.binary_dilation(eu, np.ones((2, 2), bool))
    img[eu & (instu > 0)] = (30, 30, 30)
    LEG_W = 420
    roster_h = 96 + 22 * len(CLASSES) + 12 + 17 * ((len(recs) + 2) // 3)
    canvas = Image.new("RGB", (Wb * up + LEG_W, max(Hb * up, roster_h, 340)),
                       (248, 246, 240))
    canvas.paste(Image.fromarray(img), (0, 0))
    dr = ImageDraw.Draw(canvas)
    f18 = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 18)
    f14 = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 14)
    for k, r in enumerate(recs):
        m = inst == int(r["district_instance_id"].split("E")[-1])
        ys, xs = np.nonzero(m)
        cyp = float(ys.mean()) * up + (0 if k % 2 == 0 else 14)
        cxp = float(xs.mean()) * up
        t = r["district_instance_id"].split("-")[-1]
        dr.text((cxp - 14, cyp - 9), t, font=f18, fill=(0, 0, 0))
        dr.text((cxp - 13, cyp - 8), t, font=f18, fill=(255, 255, 210))
    lx = Wb * up + 14
    dr.text((lx, 8), f"{slug.upper()} districts v2 (R31)", font=f18,
            fill=(0, 0, 0))
    dr.text((lx, 32), "Round-2 correction by ID; v1 parents in JSON.",
            font=f14, fill=(60,) * 3)
    ly = 60
    for c, (name, col) in CLASSES.items():
        dr.rectangle([lx, ly, lx + 18, ly + 14], fill=col, outline=0)
        dr.text((lx + 26, ly - 1), name, font=f14, fill=(0, 0, 0))
        ly += 22
    ly += 8
    third = (len(recs) + 2) // 3
    for k, r in enumerate(recs):
        col_x = lx + 135 * (k // third)
        row_y = ly + 17 * (k % third)
        dr.text((col_x, row_y),
                f"{r['district_instance_id'].split('-')[-1]}:{r['class_id']}",
                font=f14, fill=(0, 0, 0))
    canvas.save(OUT / f"{slug}_districts_plate.png")
    canvas.save(PUB / f"{slug}_districts_v6_plate.png")
    print(f"DISTRICTS_V6_OK {slug}: {len(recs)} instances, "
          f"{report['class_counts']}")


if __name__ == "__main__":
    main()
