"""c1_rough_country_locator_v1.py -- the R100-2 rough-country LOCATOR LEDGER (2026-09-26).

The author's regional schedule (R100-2, 28 proposal regions on ten sheets) names rough country by its position
relative to ranges, lakes, coasts and the sheet ("west of the range", "between the Y of the central ranges", "the
isthmus"). Before anything is built, this producer measures every rough-country patch on the registered hill-art
sheets and the current partitions, binds it to stable source IDs, and lists for each proposal region the patches that
match the author's wording -- as CANDIDATES for the author's confirmation, never as made matches (the direction:
"if a description and a registered plate disagree, display the possible matching patches rather than silently
flipping the direction").

Rough country = the drawn hill stamps (class 6) and lone-mountain stamps (class 5) of the partition (R3: the brown
hill stamps govern rough-country extent). A PROVINCE joins stamps across gaps of up to JOIN_KM (a morphological
closing) and adds a fringe of FRINGE_KM (the transition zone). Areas are physical (per-cell km2 from the native
transform). Bearings are in the SHEET FRAME (image up = north as drawn; no sheet is registered with a reflection),
which is the frame of the author's wording. A range anchor is measured from the range's NEAREST EDGE (distance and
the side of the range the patch lies on), not from its centroid: the ranges are 300-4,600 km long.

Outputs (in --out): ledger.json (every patch, every region's candidates), LEDGER.md (the tables), and one plate per
sheet <slug>_rough_country_plate.png (the hill-art at 1/4 scale, the provinces outlined and labelled, the range atlas
IDs, the rule anchors, the regions' primary candidates in red), published to
Review/overlays and ai output/S12_rough_country/.

    python c1_tracked_run_v2.py --authority "R100-2" --why "..." -- c1_rough_country_locator_v1.py --out <dir>
"""
import argparse
import json
from datetime import date
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

import cearoi_districts_loader_v1 as DL
import cearoi_sheet_geom_v2 as SG

Image.MAX_IMAGE_PIXELS = None
PROJECT = Path(__file__).resolve().parents[3]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
REVIEW = PROJECT / "Review"
PUB = REVIEW / "overlays and ai output" / "S12_rough_country"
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
RANGES = {"ela_tarem": "ranges_20260925_v4_ela_tarem", "kal_ushar": "ranges_20260925_v4_kal_ushar", "polnaria": "ranges_20260925_v4_polnaria"}
TAG = {"lp": "LP", "alturasia": "ALT", "arisca_ulthwain": "UA", "ela_tarem": "ET", "kal_torith": "KT", "kal_ushar": "KU",
       "karas_guran": "KG", "kethara": "KE", "maris": "MA", "sironia": "SI", "polnaria": "PO"}
ATLAS_TAG = {"lp": "LP", "alturasia": "AL", "arisca_ulthwain": "AU", "ela_tarem": "ET", "kal_torith": "KT", "kal_ushar": "KU",
             "karas_guran": "KG", "kethara": "KE", "maris": "MA", "sironia": "SI", "polnaria": "PO"}
SLUGS = ["alturasia", "arisca_ulthwain", "ela_tarem", "kal_torith", "kal_ushar", "karas_guran", "kethara", "lp", "maris", "sironia", "polnaria"]
JOIN_KM, FRINGE_KM, MIN_STAMP_KM2 = 50.0, 20.0, 300.0     # proposal parameters (see LEDGER.md)
SIZE_KM2 = {"small": 60000.0, "medium": 250000.0}        # province km2: small < 60k, medium < 250k, large otherwise (proposal)
Q = 2                                                     # the province morphology runs at 1/Q resolution (max-pooled masks)
QE = 4                                                    # the distance fields (sea, range edges) run at 1/QE

# The proposal regions (R100-2): the author's location text and a LOCATOR RULE.
#   anchors: range atlas IDs (measured from the range's nearest EDGE: 'km' = edge distance, 'bearing' = the side of the
#            range the patch lies on, sheet frame 0 = up/N, 90 = right/E), district instance IDs (overlap), or a keyword
#            (central, south_tip, west_coast, nw_lake, riftlands, carrand, isthmus, island_k: centroid geometry).
#   sector: (lo, hi) sheet-frame bearing range accepted; alt_sector: the opposite flank, shown but flagged.
#   max_km: edge distance (ranges) or centroid distance (keywords/districts); size: the class the wording implies.
#   between: range IDs the patch must also lie near (edge distance <= between_km); coastal: sea distance (km) cap;
#   lone_led: lone stamps >= 30% of the stamp area; half: 'north'/'south' of the anchor's centroid row.
REGIONS = [
    dict(id="ALT-1", slug="alturasia", text="rough area west of the range", anchors=["AL-R05"], sector=(200, 340), max_km=700, size=None),
    dict(id="ALT-2", slug="alturasia", text="large central uplifted plateau, rough country and scattered lone peaks", anchors=["central"], sector=None, max_km=1800, size="large"),
    dict(id="ALT-3", slug="alturasia", text="small rough patch northwest of the southwest mountains", anchors=["AL-R07"], sector=(260, 20), max_km=500, size="small"),
    dict(id="ALT-4", slug="alturasia", text="small rough patch south of the northern mountains", anchors=["AL-R01"], sector=(110, 250), max_km=500, size="small"),
    dict(id="UA-1", slug="arisca_ulthwain", text="large rough, dissected riftlands between the Y of the central ranges", anchors=["ARISCA_ULTHWAIN-E003"], sector=None, max_km=None, size=None),
    dict(id="UA-2", slug="arisca_ulthwain", text="rough country extending south and east from the eastern-shore mountains", anchors=["AU-R02"], sector=(60, 240), max_km=800, size=None),
    dict(id="UA-3", slug="arisca_ulthwain", text="rough belt running northwest along the western mountains", anchors=["AU-R03"], sector=None, max_km=450, size=None),
    dict(id="UA-4", slug="arisca_ulthwain", text="small lone/rough cluster beside the interior lake in the northwest peninsula", anchors=["nw_lake"], sector=None, max_km=450, size="small"),
    dict(id="ET-1", slug="ela_tarem", text="rough country along the eastern side of the western ranges (direction unresolved: both flanks shown)", anchors=["ET-R01", "ET-R03", "ET-R06", "ET-R04", "ET-R07"], sector=(30, 150), max_km=500, size=None, alt_sector=(210, 330),
         note="On the registered sheet (reflect False, rotation 0) every Ela Tarëm range lies along the continent's EASTERN flank and the drawn rough country lies WEST of the ranges; east of them only coastal slivers exist. Candidates on the western flank are marked 'ALT sector'. The author confirms the flank or the range before an ID is assigned."),
    dict(id="ET-2", slug="ela_tarem", text="rough patch extending from the south at the continent's bottom", anchors=["south_tip"], sector=None, max_km=1000, size=None),
    dict(id="KT-1", slug="kal_torith", text="rough country and minor features between range and shore", anchors=["KT-R01", "KT-R02", "KT-R03"], sector=None, max_km=450, size=None, coastal=300.0),
    dict(id="KU-1", slug="kal_ushar", text="central heart with scattered lone clusters and rough country", anchors=["central"], sector=None, max_km=1300, size=None),
    dict(id="KG-1", slug="karas_guran", text="northern rough country and peaks between two ranges", anchors=["KG-R01"], sector=(110, 300), max_km=600, size=None, between=["KG-R02", "KG-R03"], between_km=600),
    dict(id="KG-2", slug="karas_guran", text="rough country along the western mountains", anchors=["KG-R02", "KG-R06"], sector=(170, 360), max_km=500, size=None),
    dict(id="KG-3", slug="karas_guran", text="central eastern rough country between two ranges", anchors=["KG-R03", "KG-R05", "KG-R07"], sector=(90, 280), max_km=600, size=None, between=["KG-R04", "KG-R08"], between_km=600),
    dict(id="KE-1", slug="kethara", text="west-coast lone peaks rising out of flat plains", anchors=["west_coast"], sector=None, max_km=None, size=None, lone_led=True, coastal=250.0),
    dict(id="KE-2", slug="kethara", text="rough country and lone peaks behind the mountains, stretching north to the fjordlands", anchors=["KE-R04", "KE-R03", "KE-R02", "KE-R01"], sector=(20, 160), max_km=900, size=None),
    dict(id="LP-1", slug="lp", text="north of the mountains ringing the Riftlands: high plateau country with canyons/mesas", anchors=["LP-R02"], sector=(280, 80), max_km=900, size=None),
    dict(id="LP-2", slug="lp", text="east side of the central eastern range, along its upper two thirds (R04 and R02 both shown)", anchors=["LP-R04", "LP-R02"], sector=(30, 150), max_km=600, size=None),
    dict(id="LP-3", slug="lp", text="between the two central ranges on either side of Carrand, fading to a plain in the centre", anchors=["carrand"], sector=None, max_km=900, size=None,
         note="'The two central ranges' is unresolved on the registered sheet: the Carrand Sea (lake 1) is flanked by LP-R01/LP-R03 to the west, LP-R02 to the east and LP-R04 to the south, all 1,400-2,500 km from its centre; the candidates are every province within 900 km of the Carrand, with their nearest range edges listed. The author names the two ranges."),
    dict(id="LP-4", slug="lp", text="isthmus near its ranges and lone clusters", anchors=["isthmus"], sector=None, max_km=3600, size=None,
         note="The registered neck (COAST_AUDIT 2026-09-14, -8.9N/39.0E) falls at the far southern tip of the LP sheet, where the drawn land is still about 1,350 km wide; the 102-mile neck itself is below the sheet's drawn coast or on the world map. The candidates are the provinces of the whole southern tongue up to LP-R09 and LP-R11 (up to 3,600 km from the neck, distances listed). The author confirms which ground 'the isthmus' means."),
    dict(id="LP-5", slug="lp", text="west side of the western range, northern sector", anchors=["LP-R01"], sector=(200, 340), max_km=700, size=None, half="north"),
    dict(id="LP-6", slug="lp", text="west side of the western range, southern sector", anchors=["LP-R01"], sector=(200, 340), max_km=700, size=None, half="south"),
    dict(id="MA-1", slug="maris", text="large elevated hinterland plateau inside the northern mountains", anchors=["MARIS-E008", "MARIS-E009", "MA-R01"], sector=(90, 270), max_km=600, size=None),
    dict(id="MA-2", slug="maris", text="southern mountains, shoreward side", anchors=["MA-R02"], sector=None, max_km=400, size=None, coastal=300.0),
    dict(id="SI-1", slug="sironia", text="raised rough band west and north of the central range", anchors=["SI-R01"], sector=(225, 45), max_km=700, size=None),
    dict(id="SI-2", slug="sironia", text="interior of Sironia's first massive island", anchors=["island_1"], sector=None, max_km=None, size=None),
    dict(id="SI-3", slug="sironia", text="interior of Sironia's second massive island", anchors=["island_2"], sector=None, max_km=None, size=None),
]


def font(sz, bold=True):
    return ImageFont.truetype(f"C:/Windows/Fonts/{'arialbd' if bold else 'arial'}.ttf", sz)


def art_path(slug):
    for base in (REVIEW, REVIEW / "Cearoi reference images"):
        p = base / ART[slug]
        if p.exists():
            return p
    raise FileNotFoundError(ART[slug])


def ellipse(ry, rx):
    ry, rx = max(1, int(round(ry))), max(1, int(round(rx)))
    yy, xx = np.mgrid[-ry:ry + 1, -rx:rx + 1]
    return (yy / ry) ** 2 + (xx / rx) ** 2 <= 1.0


def pool_any(m, q):
    H, W = m.shape
    Hq, Wq = H // q, W // q
    return m[:Hq * q, :Wq * q].reshape(Hq, q, Wq, q).any(axis=(1, 3))


def bearing_sheet(ay, ax, py, px):
    """Sheet-frame bearing from (ay, ax) to (py, px): 0 = up (north as drawn), 90 = right (east)."""
    return float(np.degrees(np.arctan2(px - ax, ay - py)) % 360.0)


def in_sector(b, lo, hi):
    lo %= 360; hi %= 360
    return (lo <= b <= hi) if lo <= hi else (b >= lo or b <= hi)


def size_class(km2):
    return "small" if km2 < SIZE_KM2["small"] else ("medium" if km2 < SIZE_KM2["medium"] else "large")


def analyse_sheet(slug, atlas, ruled, promo):
    P = np.load(RF / PART[slug] / f"{slug}_partition.npz")
    cls, lake_id = P["cls"], P["lake_id"]
    H, W = cls.shape
    z_rec = np.load(RF / PART[slug] / f"{slug}_elev_feathered.npy", mmap_mode="r")
    geom = SG.sheet_geom(slug)
    dy, dx = geom.mean_step_km()
    rdir = RF / RANGES.get(slug, "ranges_20260918_v3")
    owner = np.load(rdir / f"{slug}_ranges.npz")["owner"]
    water = np.isin(cls, (0, 1, 2, 3)) | (lake_id > 0)
    land = ~water
    stamps = np.isin(cls, (5, 6))
    if slug == "polnaria":
        yy, xx = np.mgrid[0:H, 0:W]
        area = geom.area_km2(yy, xx).astype(np.float32)
        del yy, xx
    else:
        ar = geom.area_km2(np.arange(H), np.full(H, W / 2.0))
        area = np.repeat(ar.astype(np.float32)[:, None], W, axis=1)
    # ---- provinces at 1/Q: closing over JOIN_KM gaps, then a FRINGE_KM fringe, on land
    sq = pool_any(stamps, Q); lq = pool_any(land, Q)
    dyq, dxq = dy * Q, dx * Q
    core = ndimage.binary_closing(sq, ellipse(JOIN_KM / 2 / dyq, JOIN_KM / 2 / dxq)) | sq
    core &= lq
    prov_q = ndimage.binary_dilation(core, ellipse(FRINGE_KM / dyq, FRINGE_KM / dxq)) & lq
    labq, n = ndimage.label(prov_q, np.ones((3, 3), bool))
    lab = np.kron(labq, np.ones((Q, Q), labq.dtype))
    lab = np.pad(lab, ((0, H - lab.shape[0]), (0, W - lab.shape[1])))[:H, :W]
    lab[~land] = 0
    # ---- distance fields at 1/QE: the sea/lakes, and every range's edge (with the nearest cell)
    wq = pool_any(water, QE)
    dsea_q = ndimage.distance_transform_edt(~wq, sampling=(dy * QE, dx * QE)).astype(np.float32)
    ranges_here = {}
    for r in atlas["sheets"][slug]["ranges"]:
        ranges_here[r["atlas_id"]] = dict(range_id=r["range_id"], cy=r["centroid_yx"][0], cx=r["centroid_yx"][1], axis=r["axis_bearing_deg"],
                                         type=ruled.get((slug, r["range_id"]), {}).get("type"))
    for r in promo.get(slug, []):
        ranges_here[f"{ATLAS_TAG[slug]}-R{r['range_id']:02d}"] = dict(range_id=r["range_id"], cy=r["centroid_yx"][0], cx=r["centroid_yx"][1],
                                                                     axis=r["axis_bearing_deg"], type=r["type"] + " (promoted R90-3)")
    rng_cells = owner * (cls == 4)
    edge = {}
    for nm, r in ranges_here.items():
        mq = pool_any(rng_cells == r["range_id"], QE)
        if not mq.any():
            continue
        d_, (iy_, ix_) = ndimage.distance_transform_edt(~mq, sampling=(dy * QE, dx * QE), return_indices=True)
        edge[nm] = (d_.astype(np.float32), iy_.astype(np.int32), ix_.astype(np.int32))
    rid_of = {v["range_id"]: k for k, v in ranges_here.items()}
    # ---- districts (review purpose: labels only); the instance raster carries the E-number
    dl = DL.load_districts(slug, purpose="review")
    inst_blk = dl["instance"]
    recs = {int(r["district_instance_id"].rsplit("-E", 1)[1]): r for r in dl["records"]}
    BLOCK = 96
    inst = np.kron(inst_blk.astype(np.int32), np.ones((BLOCK, BLOCK), np.int32))
    inst = np.pad(inst, ((0, max(0, H - inst.shape[0])), (0, max(0, W - inst.shape[1]))), mode="edge")[:H, :W]
    # ---- per-patch measures
    lab_r = lab.ravel()
    prov_km2 = np.bincount(lab_r, weights=area.ravel(), minlength=n + 1)[1:]
    stamp_km2 = np.bincount(lab_r, weights=(area * stamps).ravel(), minlength=n + 1)[1:]
    hill_km2 = np.bincount(lab_r, weights=(area * (cls == 6)).ravel(), minlength=n + 1)[1:]
    lone_km2 = np.bincount(lab_r, weights=(area * (cls == 5)).ravel(), minlength=n + 1)[1:]
    lab_l, n_l = ndimage.label(cls == 5, np.ones((3, 3), bool))
    if n_l:
        first = np.asarray(ndimage.minimum(np.arange(H * W, dtype=np.int64).reshape(H, W), lab_l, np.arange(1, n_l + 1)), np.int64)
        lone_patch = lab_r[first]
        lone_top = np.asarray(ndimage.maximum(z_rec, lab_l, np.arange(1, n_l + 1)), np.float64)
    else:
        lone_patch = np.zeros(0, np.int64); lone_top = np.zeros(0)
    n_lones = np.bincount(lone_patch, minlength=n + 1)[1:]
    # range adjacency: owner ids within 10 km of the province
    near = ndimage.binary_dilation(lab > 0, ellipse(10.0 / dy, 10.0 / dx))
    sel = near & (rng_cells > 0)
    touch = {}
    if sel.any():
        pl = ndimage.grey_dilation(lab, footprint=ellipse(10.0 / dy, 10.0 / dx))[sel]
        pairs = np.unique(np.stack([pl, rng_cells[sel]]), axis=1)
        for pi, ri in pairs.T:
            if pi > 0:
                touch.setdefault(int(pi), set()).add(int(ri))
    del near, sel
    objs = ndimage.find_objects(lab)
    cnt = np.bincount(lab_r, minlength=n + 1)[1:]
    yy_ = np.repeat(np.arange(H, dtype=np.float64)[:, None], W, axis=1)
    cy_all = np.bincount(lab_r, weights=yy_.ravel(), minlength=n + 1)[1:] / np.maximum(cnt, 1)
    del yy_
    xx_ = np.repeat(np.arange(W, dtype=np.float64)[None, :], H, axis=0)
    cx_all = np.bincount(lab_r, weights=xx_.ravel(), minlength=n + 1)[1:] / np.maximum(cnt, 1)
    del xx_
    order = np.argsort(-prov_km2)
    patches = []
    k = 0
    for j in order:
        i = j + 1
        if stamp_km2[j] < MIN_STAMP_KM2 or objs[j] is None:
            continue
        k += 1
        pid = f"{TAG[slug]}-RC{k:02d}"
        sl = objs[j]
        m = lab[sl] == i
        cy, cx = float(cy_all[j]), float(cx_all[j])
        lat, lon = geom.latlon(cy, cx)
        ii = inst[sl][m]
        vals, cnts = np.unique(ii, return_counts=True)
        dsh = sorted([(int(c), int(v)) for v, c in zip(vals, cnts) if v > 0], reverse=True)[:3]
        tot = float(m.sum())
        dist_list = [dict(instance=recs[v]["district_instance_id"] if v in recs else f"inst{v}", class_id=recs[v]["class_id"] if v in recs else None,
                          share=round(c / tot, 3)) for c, v in dsh]
        cyq, cxq = min(int(cy) // QE, dsea_q.shape[0] - 1), min(int(cx) // QE, dsea_q.shape[1] - 1)
        ds = float(dsea_q[cyq, cxq])
        mq = pool_any(m, QE)
        y0q, x0q = sl[0].start // QE, sl[1].start // QE
        dq = dsea_q[y0q:y0q + mq.shape[0], x0q:x0q + mq.shape[1]]
        hq, wq_ = min(dq.shape[0], mq.shape[0]), min(dq.shape[1], mq.shape[1])
        mq = mq[:hq, :wq_]; dq = dq[:hq, :wq_]
        dmin = float(dq[mq].min()) if mq.any() else ds
        lt = lone_top[lone_patch == i] if n_l else np.zeros(0)
        re_ = {}
        for nm, (d_, iy_, ix_) in edge.items():
            ny, nx = int(iy_[cyq, cxq]) * QE, int(ix_[cyq, cxq]) * QE
            re_[nm] = dict(km=round(float(d_[cyq, cxq])), bearing_deg=round(bearing_sheet(ny, nx, cy, cx)), nearest_yx=[ny, nx])
        patches.append(dict(patch=pid, label=int(i), province_km2=round(float(prov_km2[j])), stamp_km2=round(float(stamp_km2[j])),
                            hill_km2=round(float(hill_km2[j])), lone_km2=round(float(lone_km2[j])), n_lone_stamps=int(n_lones[j]),
                            lone_summit_max_m=round(float(lt.max())) if lt.size else None, size_class=size_class(float(prov_km2[j])),
                            centroid_yx=[int(round(cy)), int(round(cx))], lat=round(float(lat), 2), lon=round(float(lon), 2),
                            bbox_yxyx=[int(sl[0].start), int(sl[1].start), int(sl[0].stop), int(sl[1].stop)],
                            extent_km=[round((sl[0].stop - sl[0].start) * dy), round((sl[1].stop - sl[1].start) * dx)],
                            sea_km_centroid=round(ds), sea_km_min=round(dmin), touches_ranges=sorted(rid_of.get(r, f"rid{r}") for r in touch.get(int(i), ())),
                            range_edges=re_, districts=dist_list, sheet_pos=[round(cy / H, 2), round(cx / W, 2)]))
    ys_, xs_ = np.nonzero(pool_any(land, QE))
    land_bbox = [int(ys_.min()) * QE, int(xs_.min()) * QE, int(ys_.max()) * QE, int(xs_.max()) * QE]
    return dict(patches=patches, lab=lab, ranges=ranges_here, H=H, W=W, dy=dy, dx=dx, cls=cls, lake_id=lake_id, land=land, inst=inst,
                recs=recs, area=area, geom=geom, water=water, dsea_q=dsea_q, land_bbox=land_bbox)


def find_isthmus(S):
    """The narrow land that joins two large cores: erode the main body by a growing sea distance until it splits into two
    components each >= 15% of the body; the isthmus is the removed land touching both cores (a neck detector)."""
    land = pool_any(S["land"], QE); d = S["dsea_q"][:land.shape[0], :land.shape[1]]
    lab, n = ndimage.label(land, np.ones((3, 3), bool))
    if n == 0:
        return None
    sz = np.bincount(lab.ravel()); sz[0] = 0; main = int(np.argmax(sz)); body = lab == main; tot = float(body.sum())
    for T in range(60, 620, 40):
        core = body & (d >= T)
        lc, nc = ndimage.label(core, np.ones((3, 3), bool))
        if nc < 2:
            continue
        cs = np.bincount(lc.ravel()); cs[0] = 0
        big = np.nonzero(cs >= 0.15 * tot)[0]
        if big.size < 2:
            continue
        big = big[np.argsort(-cs[big])][:2]
        neck = body & (d < T)
        ln, nn = ndimage.label(neck, np.ones((3, 3), bool))
        touchA = np.unique(ln[ndimage.binary_dilation(lc == big[0], np.ones((3, 3), bool)) & neck])
        touchB = np.unique(ln[ndimage.binary_dilation(lc == big[1], np.ones((3, 3), bool)) & neck])
        both = np.setdiff1d(np.intersect1d(touchA, touchB), [0])
        if both.size == 0:
            continue
        # the connector: the smallest neck component touching both cores
        j = int(both[np.argmin(np.bincount(ln.ravel())[both])])
        ys, xs = np.nonzero(ln == j)
        return dict(T_km=T, core_km2=[round(float((S["area"][::QE, ::QE][:land.shape[0], :land.shape[1]] * (lc == b)).sum() * QE * QE)) for b in big],
                    neck_px_q=int(ys.size), cy=float(ys.mean()) * QE, cx=float(xs.mean()) * QE,
                    bbox=[int(ys.min()) * QE, int(xs.min()) * QE, int(ys.max()) * QE, int(xs.max()) * QE])
    return None


def anchor_points(slug, S, names):
    """(name, y, x, extra): the rule's anchors. Range anchors carry extra['range'] (edge geometry); keywords resolve to
    measured geography."""
    H, W, cls, lake_id, land = S["H"], S["W"], S["cls"], S["lake_id"], S["land"]
    y0l, x0l, y1l, x1l = S["land_bbox"]
    pts = []
    for nm in names:
        if nm in S["ranges"]:
            r = S["ranges"][nm]; pts.append((nm, r["cy"], r["cx"], dict(range=nm))); continue
        if nm.startswith(("ARISCA", "MARIS", "KARAS", "LP-E", "KETHARA", "ALTURASIA", "ELA", "KAL", "SIRONIA", "POLNARIA")):
            rec = [v for v in S["recs"].values() if v["district_instance_id"] == nm]
            if rec:
                vi = int(nm.rsplit("-E", 1)[1]); m = S["inst"] == vi
                ys, xs = np.nonzero(m); pts.append((nm, float(ys.mean()), float(xs.mean()), dict(mask_inst=vi))); continue
        if nm == "central":
            ys, xs = np.nonzero(land[::QE, ::QE]); pts.append((nm, float(np.median(ys)) * QE, float(np.median(xs)) * QE, None)); continue
        if nm == "south_tip":
            ys, xs = np.nonzero(land[::QE, ::QE]); yq = np.percentile(ys, 97)
            pts.append((nm, float(yq) * QE, float(xs[ys >= yq].mean()) * QE, None)); continue
        if nm == "west_coast":
            pts.append((nm, (y0l + y1l) / 2.0, x0l + 0.2 * (x1l - x0l), dict(west_x=x0l + 0.35 * (x1l - x0l)))); continue
        if nm == "nw_lake":
            lq = (lake_id > 0) & (np.add.outer((np.arange(H) < y0l + 0.45 * (y1l - y0l)).astype(np.int8), (np.arange(W) < x0l + 0.45 * (x1l - x0l)).astype(np.int8)) == 2)
            if lq.any():
                ll, nl = ndimage.label(lq); sz = np.bincount(ll.ravel())[1:]; big = int(np.argmax(sz)) + 1
                ys, xs = np.nonzero(ll == big)
                pts.append((f"nw lake (lake_id {int(np.bincount(lake_id[ll == big]).argmax())}, {int(sz.max())} px)", float(ys.mean()), float(xs.mean()), None))
            continue
        if nm == "riftlands":
            m = cls == 10
            if m.any():
                ys, xs = np.nonzero(m); pts.append((nm, float(ys.mean()), float(xs.mean()), None))
            continue
        if nm == "carrand":
            m = lake_id == 1
            ys, xs = np.nonzero(m); pts.append(("Carrand Sea (lake 1)", float(ys.mean()), float(xs.mean()), dict(bbox=[int(ys.min()), int(xs.min()), int(ys.max()), int(xs.max())]))); continue
        if nm == "isthmus":
            # the registered neck (modeling/COAST_AUDIT_2026-09-14.md: "Isthmus narrowest neck: ~102 mi wide at ~-8.9N / 39.0E;
            # land continues ~900 mi south of the neck"), located on this sheet through its native transform
            known = {"lp": (-8.9, 39.0)}
            if slug in known:
                la0, lo0 = known[slug]
                yy, xx = np.mgrid[0:H:8, 0:W:8]
                la, lo = S["geom"].latlon(yy.astype(np.float64), xx.astype(np.float64))
                dd = np.hypot(la - la0, ((lo - lo0 + 180.0) % 360.0 - 180.0) * np.cos(np.radians(la0)))
                j = int(np.argmin(dd)); cy_, cx_ = float(yy.ravel()[j]), float(xx.ravel()[j])
                row = land[int(cy_)]
                xs_ = np.nonzero(row)[0]
                wpx = int(xs_.size)
                pts.append((f"isthmus neck (COAST_AUDIT 2026-09-14: ~102 mi wide at -8.9N/39.0E; here row {int(cy_)}, land {wpx} px = {wpx * S['dx']:.0f} km wide)", cy_, cx_, dict(width_km=round(wpx * S["dx"]))))
            else:
                it = find_isthmus(S)
                if it:
                    pts.append((f"isthmus (neck detector: land within {it['T_km']} km of the sea joining cores of {it['core_km2'][0]:,} and {it['core_km2'][1]:,} km2)", it["cy"], it["cx"], it))
            continue
        if nm.startswith("island_"):
            k = int(nm.split("_")[1])
            lab_land, nl = ndimage.label(land, np.ones((3, 3), bool))
            szk = np.bincount(lab_land.ravel(), weights=S["area"].ravel()); szk[0] = 0
            order = np.argsort(-szk)
            if len(order) > k:
                ii = int(order[k]); ys, xs = np.nonzero(lab_land == ii)
                pts.append((f"{nm} (land body {ii}, {szk[ii]:,.0f} km2)", float(ys.mean()), float(xs.mean()), dict(mask_land=ii, km2=round(float(szk[ii])))))
            continue
    return pts


def match_region(reg, S):
    pts = anchor_points(reg["slug"], S, reg["anchors"])
    dy, dx = S["dy"], S["dx"]
    lab_land = None
    out = []
    for p in S["patches"]:
        py, px = p["centroid_yx"]
        hits = []
        for nm, ay, ax, ex in pts:
            if isinstance(ex, dict) and "range" in ex:
                re_ = p["range_edges"].get(ex["range"])
                if re_ is None:
                    continue
                b, d, mode = float(re_["bearing_deg"]), float(re_["km"]), "edge"
            else:
                b = bearing_sheet(ay, ax, py, px); d = float(np.hypot((py - ay) * dy, (px - ax) * dx)); mode = "centroid"
            ok = reg.get("max_km") is None or d <= reg["max_km"]
            side = f"{mode}"
            sec = reg.get("sector")
            if ok and sec is not None and not in_sector(b, *sec):
                if reg.get("alt_sector") and in_sector(b, *reg["alt_sector"]):
                    side = "ALT sector (the other flank)"
                else:
                    ok = False
            if ok and isinstance(ex, dict) and "mask_inst" in ex:
                sl = tuple(slice(a, b_) for a, b_ in zip(p["bbox_yxyx"][:2], p["bbox_yxyx"][2:]))
                ov = float(((S["lab"][sl] == p["label"]) & (S["inst"][sl] == ex["mask_inst"])).sum()) / max(float((S["lab"][sl] == p["label"]).sum()), 1.0)
                ok = ov >= 0.15
                side = f"overlaps the district {ov:.0%}"
            if ok and isinstance(ex, dict) and "mask_land" in ex:
                if lab_land is None:
                    lab_land, _ = ndimage.label(S["land"], np.ones((3, 3), bool))
                sl = tuple(slice(a, b_) for a, b_ in zip(p["bbox_yxyx"][:2], p["bbox_yxyx"][2:]))
                ov = float(((S["lab"][sl] == p["label"]) & (lab_land[sl] == ex["mask_land"])).sum()) / max(float((S["lab"][sl] == p["label"]).sum()), 1.0)
                ok = ov > 0.5
                side = f"on the island ({ov:.0%})"
            if ok and isinstance(ex, dict) and "west_x" in ex:
                ok = px <= ex["west_x"]
                side = "western third of the land"
            if ok and reg.get("half"):
                ok = (py < ay) if reg["half"] == "north" else (py >= ay)
            if ok:
                hits.append(dict(anchor=nm, bearing_deg=round(b), km=round(d), note=side))
        if not hits:
            continue
        if reg.get("coastal") and p["sea_km_min"] > reg["coastal"]:
            continue
        if reg.get("lone_led") and p["lone_km2"] < 0.3 * p["stamp_km2"]:
            continue
        if reg.get("between"):
            dm = [p["range_edges"][b]["km"] for b in reg["between"] if b in p["range_edges"]]
            if not dm or min(dm) > reg.get("between_km", 600):
                continue
            hits.append(dict(anchor="between: nearest edge of " + ", ".join(reg["between"]), km=round(min(dm))))
        score = p["province_km2"] * (1.0 if reg.get("size") in (None, p["size_class"]) else 0.35)
        if reg.get("size") == "small" and p["size_class"] == "large":
            score *= 0.2
        out.append(dict(patch=p["patch"], score=round(score), hits=hits, province_km2=p["province_km2"], size_class=p["size_class"],
                        n_lone_stamps=p["n_lone_stamps"], districts=[d["instance"] for d in p["districts"]], touches_ranges=p["touches_ranges"]))
    out.sort(key=lambda r: -r["score"])
    anchors = []
    for nm, ay, ax, ex in pts:
        exx = None
        if isinstance(ex, dict):
            exx = {k: v for k, v in ex.items() if k != "mask_inst"}
            if "mask_inst" in ex:
                exx["district_instance"] = ex["mask_inst"]
        anchors.append(dict(anchor=nm, yx=[round(ay), round(ax)], extra=exx))
    return out[:5], anchors


def plate(slug, S, regions_here, out):
    art = Image.open(art_path(slug)).convert("RGB").reduce(4)
    q = 4
    labq = S["lab"][::q, ::q][:art.height, :art.width]
    im = np.asarray(art).copy()
    prim = {}
    for reg, (cands, _) in regions_here:
        for rank, c in enumerate(cands):
            prim[c["patch"]] = min(prim.get(c["patch"], 9), rank)
    for p in S["patches"]:
        m = labq == p["label"]
        if not m.any():
            continue
        edge = m & ~ndimage.binary_erosion(m, iterations=2)
        col = (225, 30, 30) if prim.get(p["patch"], 9) == 0 else ((240, 140, 20) if prim.get(p["patch"], 9) < 9 else (70, 80, 110))
        im[edge] = col
    pil = Image.fromarray(im)
    d = ImageDraw.Draw(pil)
    f13, f14, f18, f22 = font(13), font(14), font(18), font(22)
    for p in S["patches"]:
        if p["province_km2"] < 20000 and prim.get(p["patch"], 9) == 9:
            continue
        cy, cx = p["centroid_yx"][0] / q, p["centroid_yx"][1] / q
        col = (225, 30, 30) if prim.get(p["patch"], 9) == 0 else ((200, 110, 10) if prim.get(p["patch"], 9) < 9 else (60, 60, 90))
        txt = f"{p['patch']} {p['province_km2'] / 1000:.0f}k"
        tw = d.textlength(txt, font=f13)
        d.rectangle([cx - tw / 2 - 3, cy - 8, cx + tw / 2 + 3, cy + 8], fill=(255, 255, 255))
        d.text((cx - tw / 2, cy - 8), txt, font=f13, fill=col)
    for nm, r in S["ranges"].items():
        cy, cx = r["cy"] / q, r["cx"] / q
        tw = d.textlength(nm, font=f18)
        d.rectangle([cx - tw / 2 - 4, cy - 12, cx + tw / 2 + 4, cy + 12], fill=(20, 60, 160))
        d.text((cx - tw / 2, cy - 11), nm, font=f18, fill=(255, 255, 255))
    for reg, (cands, anchors) in regions_here:
        for a in anchors:
            ay, ax = a["yx"][0] / q, a["yx"][1] / q
            if a["extra"] and "range" in (a["extra"] or {}):
                continue
            d.ellipse([ax - 7, ay - 7, ax + 7, ay + 7], outline=(0, 150, 0), width=3)
            if a["extra"] and "bbox" in a["extra"]:
                y0, x0, y1, x1 = [v / q for v in a["extra"]["bbox"]]
                d.rectangle([x0, y0, x1, y1], outline=(0, 150, 0), width=2)
        if cands:
            p = next(pp for pp in S["patches"] if pp["patch"] == cands[0]["patch"])
            y0, x0, y1, x1 = [v / q for v in p["bbox_yxyx"]]
            txt = f"{reg['id']} ?"
            tw = d.textlength(txt, font=f22)
            d.rectangle([x0, max(0, y0 - 30), x0 + tw + 8, max(0, y0 - 30) + 28], fill=(225, 30, 30))
            d.text((x0 + 4, max(0, y0 - 30) + 2), txt, font=f22, fill=(255, 255, 255))
    LW = 780
    canvas = Image.new("RGB", (pil.width + LW, max(pil.height, 900)), (245, 242, 235))
    canvas.paste(pil, (0, 0))
    d = ImageDraw.Draw(canvas)
    x = pil.width + 14; y = 10
    d.text((x, y), f"{slug}: rough-country LOCATOR (R100-2), candidates for the author's confirmation", font=f22, fill=(0, 0, 0)); y += 30
    d.text((x, y), f"hill/lone stamps joined across {JOIN_KM:.0f} km gaps + {FRINGE_KM:.0f} km fringe = a PROVINCE; areas physical km2.", font=f14, fill=(40, 40, 40)); y += 18
    d.text((x, y), "red = primary candidate (labelled 'ID ?'); orange = other candidates; slate = unassigned provinces.", font=f14, fill=(40, 40, 40)); y += 18
    d.text((x, y), f"size classes (proposal): small < {SIZE_KM2['small'] / 1000:.0f}k, medium < {SIZE_KM2['medium'] / 1000:.0f}k km2, large above.", font=f14, fill=(40, 40, 40)); y += 18
    d.text((x, y), "Blue = range atlas IDs (rules measure from the range's nearest edge); green = keyword/district anchors.", font=f14, fill=(40, 40, 40)); y += 26
    for reg, (cands, anchors) in regions_here:
        d.text((x, y), f"{reg['id']}: {reg['text'][:90]}", font=f18, fill=(150, 0, 0)); y += 22
        if not cands:
            d.text((x + 12, y), "no province matches the rule -- see LEDGER.md; the author locates it on this plate", font=f14, fill=(0, 0, 0)); y += 18
        for c in cands[:4]:
            h = c["hits"][0]
            line = f"{c['patch']}  {c['province_km2'] / 1000:.0f}k km2 {c['size_class']}, {c['n_lone_stamps']} lones; {h['anchor'][:34]} {h.get('bearing_deg', '')}deg {h['km']} km; {', '.join(c['districts'][:2])}"
            d.text((x + 12, y), line[:120], font=f14, fill=(0, 0, 0)); y += 17
        y += 6
    if not regions_here:
        d.text((x, y), "no proposal region on this sheet; the general fidelity rules apply (R100-2).", font=f18, fill=(0, 0, 0)); y += 22
    d.text((x, canvas.height - 22), f"c1_rough_country_locator_v1 {date.today()}  partition {PART[slug]}  art {ART[slug]}", font=f14, fill=(90, 90, 90))
    fn = out / f"{slug}_rough_country_plate.png"
    canvas.save(fn)
    return fn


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
    atlas = json.loads((RF / "range_atlas_20260924_v1/range_atlas.json").read_text(encoding="utf-8"))
    rt = json.loads((RF / "range_types_ruled_20260925_v4/range_types_ruled.json").read_text(encoding="utf-8"))
    ruled = {(r["sheet"], r["range_id"]): r for r in rt["ranges"]}
    promo = {}
    for s in ("ela_tarem", "kal_ushar", "polnaria"):
        pj = RF / PART[s] / "promotion.json"
        if pj.exists():
            promo[s] = json.loads(pj.read_text(encoding="utf-8"))["ranges"]
    ledger = dict(producer=Path(__file__).name, date=str(date.today()), authority="R100-2 (ADQ-110 answered; the regional schedule)",
                  method=dict(join_km=JOIN_KM, fringe_km=FRINGE_KM, min_stamp_km2=MIN_STAMP_KM2, size_km2=SIZE_KM2, morphology_q=Q, distance_q=QE,
                              bearing_frame="sheet (image up = north as drawn; no sheet is registered with a reflection)",
                              range_anchor="nearest range edge: km and the side (bearing from the nearest range cell to the patch centroid)",
                              stamps="partition classes 5 (lone) + 6 (hill)"),
                  inputs=dict(partitions=PART, ranges=RANGES, atlas="range_atlas_20260924_v1", ruled="range_types_ruled_20260925_v4",
                              districts="cearoi_districts_loader_v1 (v10 chain, review purpose)", art=ART),
                  sheets={}, regions=[])
    md = ["# Rough-country locator ledger (R100-2), " + str(date.today()), "",
          "Every binding below is a CANDIDATE for the author's confirmation. A province is the drawn hill and lone stamps joined across "
          f"{JOIN_KM:.0f} km gaps with a {FRINGE_KM:.0f} km fringe; areas are physical km2; bearings are in the sheet frame (up = north as drawn). "
          "A range anchor is measured from the range's nearest edge (km) and gives the side of the range the patch lies on. "
          f"Size classes (proposal): small < {SIZE_KM2['small']:,.0f} km2, medium < {SIZE_KM2['medium']:,.0f} km2, large above.", ""]
    for slug in a.slugs:
        print(f"== {slug}", flush=True)
        S = analyse_sheet(slug, atlas, ruled, promo)
        regs = [r for r in REGIONS if r["slug"] == slug]
        regions_here = []
        for reg in regs:
            cands, anchors = match_region(reg, S)
            regions_here.append((reg, (cands, anchors)))
            ledger["regions"].append(dict(id=reg["id"], sheet=slug, author_location=reg["text"], rule={k: v for k, v in reg.items() if k not in ("id", "slug", "text")},
                                          anchors=anchors, candidates=cands, status="candidate(s) shown -- awaiting the author's confirmation" if cands else "NO MATCH under the rule -- the author locates it on the plate"))
            print(f"  {reg['id']}: {[c['patch'] for c in cands]}  anchors {[an['anchor'][:40] for an in anchors]}", flush=True)
        fn = plate(slug, S, regions_here, out)
        ledger["sheets"][slug] = dict(n_provinces=len(S["patches"]), patches=S["patches"], ranges=S["ranges"], plate=fn.name, land_bbox=S["land_bbox"],
                                      province_km2_total=round(sum(p["province_km2"] for p in S["patches"])),
                                      by_size={c: sum(1 for p in S["patches"] if p["size_class"] == c) for c in ("small", "medium", "large")})
        md += [f"## {slug} ({TAG[slug]}): {len(S['patches'])} provinces, {ledger['sheets'][slug]['province_km2_total']:,} km2; plate `{fn.name}`", ""]
        if regs:
            md += ["| region | the author's location | candidates (patch: province km2, class, lones; anchor side/edge distance; districts; ranges touched) | status |", "|---|---|---|---|"]
            for reg, (cands, anchors) in regions_here:
                cs = "<br>".join(f"**{c['patch']}**: {c['province_km2']:,} km2 {c['size_class']}, {c['n_lone_stamps']} lones; {c['hits'][0]['anchor']} {c['hits'][0].get('bearing_deg', '')}° {c['hits'][0]['km']} km ({c['hits'][0].get('note', '')}); {', '.join(c['districts'][:2])}; {', '.join(c['touches_ranges'][:3])}" for c in cands) or "—"
                if reg.get("note"):
                    cs = f"*{reg['note']}*<br>" + cs
                an = "; ".join(a_["anchor"] for a_ in anchors) or "no anchor found"
                md.append(f"| {reg['id']} | {reg['text']} (anchors: {an}) | {cs} | {'candidates, confirm' if cands else 'NO MATCH: locate on the plate'} |")
            md.append("")
        md += ["| patch | province km2 | stamps km2 (hill / lone) | lones | class | centroid y,x | lat, lon | sea km (min) | nearest range edge | districts |", "|---|---|---|---|---|---|---|---|---|---|"]
        for p in S["patches"][:40]:
            ne = min(p["range_edges"].items(), key=lambda kv: kv[1]["km"]) if p["range_edges"] else None
            nes = f"{ne[0]} {ne[1]['km']} km, side {ne[1]['bearing_deg']}°" if ne else "—"
            md.append(f"| {p['patch']} | {p['province_km2']:,} | {p['stamp_km2']:,} ({p['hill_km2']:,} / {p['lone_km2']:,}) | {p['n_lone_stamps']} | {p['size_class']} | {p['centroid_yx'][0]},{p['centroid_yx'][1]} | {p['lat']}, {p['lon']} | {p['sea_km_min']} | {nes} | {', '.join(d['instance'] + ' ' + str(d['class_id']) for d in p['districts'][:2])} |")
        if len(S["patches"]) > 40:
            md.append(f"| … {len(S['patches']) - 40} smaller provinces in ledger.json | | | | | | | | | |")
        md.append("")
        del S
    (out / "ledger.json").write_text(json.dumps(ledger, indent=1, ensure_ascii=False), encoding="utf-8")
    (out / "LEDGER.md").write_text("\n".join(md), encoding="utf-8")
    if not a.no_pub:
        PUB.mkdir(parents=True, exist_ok=True)
        for f in out.glob("*_rough_country_plate.png"):
            (PUB / f.name).write_bytes(f.read_bytes())
        (PUB / "LEDGER.md").write_text("\n".join(md), encoding="utf-8")
    print("LOCATOR_OK", out, flush=True)


if __name__ == "__main__":
    main()
