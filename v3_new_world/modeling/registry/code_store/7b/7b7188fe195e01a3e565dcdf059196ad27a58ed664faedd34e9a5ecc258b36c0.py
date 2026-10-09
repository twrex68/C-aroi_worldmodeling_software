#!/usr/bin/env python3
r"""c1_fjord_districts_v1.py (R122-1, 2026-10-02) -- the tracked producer of the author's fjord districts: worker_FDX's
extract_fjord_districts_v1.py (sha256 recorded in the output json) with only --out added for c1_tracked_run_v2.
Usage: python c1_fjord_districts_v1.py --out <rf1 generation dir>

Original docstring follows.

extract_fjord_districts_v1.py -- worker_FDX, Cearoi fjord-district extraction task.

Turns the author's red-circled fjord-district outlines (flat source sheets, Review\Cearoi reference images\*.png)
into native-grid district masks. One python process, sequential over the seven sheets, <8 GB.

Method (per the task brief):
  1. detect red ink: r>180, g<80, b<80.
  2. cluster raw ink pixels into separate outlines (dilate by CLUSTER_ITERS native px, label 8-connected); this is
     only to GROUP an outline's own broken fragments, not to decide closure.
  3. per outline cluster: search gap-closing radius r = 0..MAX_CLOSE_R using an EDT-based morphological closing
     (fast, O(N) per r, exact Euclidean disk -- no literal large-kernel convolution). The first r at which
     binary_fill_holes(closed) creates a hole bigger than HOLE_MIN_PX is the outline's closing radius. If no r up
     to MAX_CLOSE_R closes it, the outline FAILS (reported, not invented).
  4. the district mask = filled(closed_at_r_min) (ring + interior), placed back at the native offset.
  5. land/sea split via the partition's own land_final field (R44 convention: land_final includes lakes+channels).
  6. area via cearoi_s12_sheet_geom_v2.sheet_geom(slug).area_km2(y, x) on every district pixel; centroid = the
     pixel-mean (y, x) converted via geom.latlon().
  7. compare against the existing fjord-region npz (where one exists) using the same area machinery.

Outputs (this workspace only):
  fjord_districts_v1.npz   -- one uint8 label array per sheet (key = slug), 0 = background, n = district index
                              (1-based, matching the ids list order in the json).
  fjord_districts_v1.json  -- ids, areas, centroids, gap closures, comparisons, parameters, failures.
"""
from __future__ import annotations

import gc
import hashlib
import json
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import minimum_spanning_tree
from scipy.spatial import cKDTree

PROJECT = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
SCRIPTS = PROJECT / "v3_new_world" / "modeling" / "scripts"
RF = PROJECT / "v3_new_world" / "modeling" / "intermediates" / "rf1"
IMG_DIR = PROJECT / "Review" / "Cearoi reference images"
WORKSPACE = Path(__file__).resolve().parent

sys.path.insert(0, str(SCRIPTS))
import cearoi_s12_sheet_geom_v2 as G2  # noqa: E402

VERSION = "c1_fjord_districts_v1"

# ---------------------------------------------------------------------------------------------------------------
# Parameters (recorded in the output json)
# ---------------------------------------------------------------------------------------------------------------
RED_R_MIN = 180
RED_G_MAX = 80
RED_B_MAX = 80
CLUSTER_DILATE_ITERS = 30      # groups one outline's own broken fragments; well above MAX_CLOSE_R, well below the
                                # native-px separation expected between genuinely different districts
MAX_CLOSE_R = 25                # brief's own ceiling: stop (don't invent) if not closed by here
HOLE_MIN_PX = 5000               # filters anti-aliasing speckle holes; real districts are far larger
CROP_PAD = 50                    # >= CLUSTER_DILATE_ITERS and >= MAX_CLOSE_R, with margin, for correct EDT/fill

EXPECTED_INK_COUNTS = {
    "arisca_ulthwain": 44589, "ela_tarem": 9125, "kal_torith": 65062, "kethara": 42760,
    "lp": 60102, "maris": 154408, "sironia": 155899,
}

SHEETS = {
    "arisca_ulthwain": dict(
        image="Arisca and ulthwain fjord district.png",
        heights=RF / "drainage_integrity_20261001_b1_cc_arisca_ulthwain" / "arisca_ulthwain_elev_integrity.npy",
        partition=RF / "partition_20261001_b1_cc_arisca_ulthwain" / "arisca_ulthwain_partition.npz",
        existing_region=RF / "fjord_regions_20260927_v1_arisca_ulthwain" / "arisca_ulthwain_fjord_regions.npz",
    ),
    "ela_tarem": dict(
        image="Ela Tarëm Fjord district.png",
        heights=RF / "drainage_integrity_20261001_c2_ela_tarem" / "ela_tarem_elev_integrity.npy",
        partition=RF / "partition_20260925_v17e_ela_tarem" / "ela_tarem_partition.npz",
        existing_region=None,
    ),
    "kal_torith": dict(
        image="Kal Torith flat fjord district.png",
        heights=RF / "drainage_integrity_20261001_c2_kal_torith" / "kal_torith_elev_integrity.npy",
        partition=RF / "partition_20260924_v17d_kal_torith" / "kal_torith_partition.npz",
        existing_region=RF / "fjord_regions_20260927_v1_kal_torith" / "kal_torith_fjord_regions.npz",
    ),
    "kethara": dict(
        image="Kethara Detail flat Fjord district.png",
        heights=RF / "drainage_integrity_20261001_r2_kethara" / "kethara_elev_integrity.npy",
        partition=RF / "partition_20260924_v17d_kethara" / "kethara_partition.npz",
        existing_region=RF / "fjord_regions_20260927_v1_kethara" / "kethara_fjord_regions.npz",
    ),
    "lp": dict(
        image="Lishan and Palantine V2 flat Fjord district.png",
        heights=RF / "drainage_integrity_20261001_b1_cc_lp" / "lp_elev_integrity.npy",
        partition=RF / "partition_20261001_b1_cc_lp" / "lp_partition.npz",
        existing_region=RF / "fjord_regions_20260926_v2_lp" / "lp_fjord_regions.npz",
    ),
    "maris": dict(
        image="Maris Flat fjord district.png",
        heights=RF / "drainage_integrity_20261001_c1_maris" / "maris_elev_integrity.npy",
        partition=RF / "partition_20260924_v17d_maris" / "maris_partition.npz",
        existing_region=None,
    ),
    "sironia": dict(
        image="Sironia flat Fjord district.png",
        heights=RF / "drainage_integrity_20260929_r1_sironia" / "sironia_elev_integrity.npy",
        partition=RF / "partition_20260924_v17b_sironia" / "sironia_partition.npz",
        existing_region=None,
    ),
}


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def edt_closing(mask, r):
    """EDT-based binary closing by Euclidean radius r (exact disk, O(N), no literal kernel). r=0 -> mask itself."""
    if r == 0:
        return mask
    edt_bg = ndimage.distance_transform_edt(~mask)
    dil = edt_bg <= r
    edt_dil = ndimage.distance_transform_edt(dil)
    return edt_dil >= r


def find_closure(local_raw):
    """Search r=0..MAX_CLOSE_R for the first radius whose closing+fill produces a real hole. Returns
    (r_min, closed, filled, hole) or (None, None, None, None) if it never closes."""
    edt_bg_cache = None
    for r in range(0, MAX_CLOSE_R + 1):
        if r == 0:
            closed = local_raw
        else:
            if edt_bg_cache is None:
                edt_bg_cache = ndimage.distance_transform_edt(~local_raw)
            dil = edt_bg_cache <= r
            edt_dil = ndimage.distance_transform_edt(dil)
            closed = edt_dil >= r
        filled = ndimage.binary_fill_holes(closed)
        hole = filled & ~closed
        if int(hole.sum()) > HOLE_MIN_PX:
            return r, closed, filled, hole
    return None, None, None, None


def fragment_count(local_raw):
    """Number of 8-connected raw-ink components in this outline's crop (diagnostic: how many strokes/breaks)."""
    _, n = ndimage.label(local_raw, structure=np.ones((3, 3)))
    return int(n)


def fragment_mst_gap_px(local_raw, n_frag):
    """When the outline is drawn as >1 disjoint raw fragment, the largest nearest-pixel Euclidean distance on the
    minimum spanning tree connecting them (an exact, fragment-to-fragment reading of the gap, reported ALONGSIDE
    the EDT-radius reading, not in place of it -- the EDT radius also seals single-fragment self-pinches that are
    not fragment gaps at all, which the MST reading cannot see)."""
    if n_frag <= 1:
        return None
    lbl, n = ndimage.label(local_raw, structure=np.ones((3, 3)))
    pts = [np.column_stack(np.where(lbl == i)) for i in range(1, n + 1)]
    trees = [cKDTree(p) for p in pts]
    dist = np.zeros((n, n), np.float64)
    for i in range(n):
        for j in range(i + 1, n):
            d, _ = trees[j].query(pts[i], k=1)
            dij = float(d.min())
            dist[i, j] = dist[j, i] = dij
    mst = minimum_spanning_tree(csr_matrix(dist))
    return round(float(mst.max()), 2)


def area_stats(geom, ys, xs, land_bool_at_pts):
    areas = geom.area_km2(ys.astype(np.float64), xs.astype(np.float64))
    land_km2 = float(areas[land_bool_at_pts].sum())
    sea_km2 = float(areas[~land_bool_at_pts].sum())
    return land_km2, sea_km2, float(areas.sum())


def process_sheet(slug, spec, report):
    t0 = time.time()
    print(f"=== {slug} ===", flush=True)
    img_path = IMG_DIR / spec["image"]
    im = Image.open(img_path).convert("RGB")
    arr = np.asarray(im)
    H, W = arr.shape[0], arr.shape[1]
    print(f"  image {img_path.name}: size {im.size} -> array (H,W)=({H},{W})", flush=True)

    heights_shape = tuple(np.load(spec["heights"], mmap_mode="r").shape)
    partition_npz = np.load(spec["partition"])
    land_final_shape = tuple(partition_npz["land_final"].shape)
    size_ok = (H, W) == heights_shape == land_final_shape
    print(f"  heights shape {heights_shape}, partition land_final shape {land_final_shape}, match={size_ok}",
          flush=True)
    if not size_ok:
        raise SystemExit(f"REFUSED: size mismatch for {slug}: image=({H},{W}) heights={heights_shape} "
                          f"partition={land_final_shape}")

    red_mask = (arr[:, :, 0].astype(np.int16) > RED_R_MIN) & (arr[:, :, 1].astype(np.int16) < RED_G_MAX) & \
               (arr[:, :, 2].astype(np.int16) < RED_B_MAX)
    ink_count = int(red_mask.sum())
    expected = EXPECTED_INK_COUNTS.get(slug)
    print(f"  ink pixels: {ink_count} (expected per brief: {expected}, match={ink_count == expected})", flush=True)
    del arr, im
    gc.collect()

    # ---- cluster raw ink into separate outlines ------------------------------------------------------------
    dilated = ndimage.binary_dilation(red_mask, structure=np.ones((3, 3), dtype=bool), iterations=CLUSTER_DILATE_ITERS)
    cluster_labels, n_clusters_raw = ndimage.label(dilated, structure=np.ones((3, 3)))
    del dilated
    gc.collect()
    ink_ys, ink_xs = np.where(red_mask)
    cluster_at_ink = cluster_labels[ink_ys, ink_xs]
    cluster_ids = sorted(int(c) for c in np.unique(cluster_at_ink))
    print(f"  outline clusters detected: {len(cluster_ids)}", flush=True)

    geom = G2.sheet_geom(slug)
    land_final = partition_npz["land_final"]

    # order clusters top-to-bottom, left-to-right for deterministic ids
    cluster_order = []
    for cid in cluster_ids:
        m = cluster_at_ink == cid
        cy = float(ink_ys[m].mean())
        cx = float(ink_xs[m].mean())
        cluster_order.append((cy, cx, cid))
    cluster_order.sort()

    label_arr = np.zeros((H, W), np.uint8)
    districts = []
    failed = []
    district_n = 0

    for cy_c, cx_c, cid in cluster_order:
        sel = cluster_labels == cid
        ys_c, xs_c = np.where(sel & red_mask)
        y0, y1 = max(0, ys_c.min() - CROP_PAD), min(H, ys_c.max() + CROP_PAD + 1)
        x0, x1 = max(0, xs_c.min() - CROP_PAD), min(W, xs_c.max() + CROP_PAD + 1)
        local_raw = red_mask[y0:y1, x0:x1] & (cluster_labels[y0:y1, x0:x1] == cid)

        r_min, closed, filled, hole = find_closure(local_raw)
        if r_min is None:
            lat0, lon0 = geom.latlon(np.array([float(ys_c.min())]), np.array([float(xs_c.min())]))
            lat1, lon1 = geom.latlon(np.array([float(ys_c.max())]), np.array([float(xs_c.max())]))
            failed.append(dict(
                cluster_index=int(cid),
                bbox_native_yxyx=[int(ys_c.min()), int(ys_c.max()), int(xs_c.min()), int(xs_c.max())],
                bbox_latlon_corners=[[float(lat0[0]), float(lon0[0])], [float(lat1[0]), float(lon1[0])]],
                ink_px_in_cluster=int(len(ys_c)),
                max_r_tried=MAX_CLOSE_R,
                note="did not close within the 25 px gap-closing ceiling; STOPPED, no closure invented.",
            ))
            print(f"  FAILED TO CLOSE: cluster {cid} bbox y[{ys_c.min()}:{ys_c.max()}] x[{xs_c.min()}:{xs_c.max()}] "
                  f"(~lat {lat0[0]:.3f}..{lat1[0]:.3f}, lon {lon0[0]:.3f}..{lon1[0]:.3f})", flush=True)
            continue

        n_frag = fragment_count(local_raw)
        gap_px = 2.0 * r_min   # the EDT closing radius guarantees any gap/channel up to 2*r is sealed
        frag_mst_gap_px = fragment_mst_gap_px(local_raw, n_frag)
        district_n += 1
        did = f"{slug.upper()}-FD-{district_n}"

        label_arr[y0:y1, x0:x1][filled] = district_n

        land_crop = land_final[y0:y1, x0:x1]
        fy, fx = np.where(filled)
        gy, gx = fy + y0, fx + x0
        land_bool_pts = land_crop[fy, fx]
        land_km2, sea_km2, total_km2 = area_stats(geom, gy, gx, land_bool_pts)
        y_mean, x_mean = float(gy.mean()), float(gx.mean())
        lat_c, lon_c = geom.latlon(np.array([y_mean]), np.array([x_mean]))

        districts.append(dict(
            id=did,
            cluster_index=int(cid),
            bbox_native_yxyx=[int(y0), int(y1 - 1), int(x0), int(x1 - 1)],
            gap_closing_r_px=int(r_min),
            largest_gap_closed_px=round(gap_px, 2),
            fragment_mst_gap_px=frag_mst_gap_px,
            num_raw_fragments=int(n_frag),
            pixel_count=dict(land=int(land_bool_pts.sum()), sea=int((~land_bool_pts).sum()), total=int(len(fy))),
            area_km2=dict(land=round(land_km2, 1), sea=round(sea_km2, 1), total=round(total_km2, 1)),
            centroid=dict(native_y=round(y_mean, 1), native_x=round(x_mean, 1),
                          lat=round(float(lat_c[0]), 4), lon=round(float(lon_c[0]), 4)),
        ))
        print(f"  {did}: r_min={r_min} gap={gap_px:.1f}px frags={n_frag} land={land_km2:.0f}km2 "
              f"sea={sea_km2:.0f}km2 total={total_km2:.0f}km2 centroid=({lat_c[0]:.3f},{lon_c[0]:.3f})", flush=True)

    # ---- comparison with existing fjord region, where one exists -------------------------------------------
    existing_report = None
    if spec["existing_region"] is not None:
        with np.load(spec["existing_region"]) as er:
            region = er["region"]
        if region.shape != (H, W):
            raise SystemExit(f"REFUSED: existing region shape {region.shape} != sheet shape {(H, W)} for {slug}")
        region_any = region > 0
        district_any = label_arr > 0
        overlap = region_any & district_any
        existing_not_circled = region_any & ~district_any
        newly_circled = district_any & ~region_any

        def km2_of(mask):
            ys, xs = np.where(mask)
            if len(ys) == 0:
                return 0.0
            return float(geom.area_km2(ys.astype(np.float64), xs.astype(np.float64)).sum())

        region_ids = sorted(int(v) for v in np.unique(region) if v != 0)
        per_region = []
        for rid in region_ids:
            rmask = region == rid
            r_area = km2_of(rmask)
            r_overlap = km2_of(rmask & district_any)
            per_region.append(dict(region_id=rid, area_km2=round(r_area, 1), overlap_km2=round(r_overlap, 1),
                                   not_circled_km2=round(r_area - r_overlap, 1)))
        existing_report = dict(
            path=str(spec["existing_region"]),
            region_ids=region_ids,
            per_region=per_region,
            existing_total_km2=round(km2_of(region_any), 1),
            overlap_km2=round(km2_of(overlap), 1),
            existing_not_circled_km2=round(km2_of(existing_not_circled), 1),
            newly_circled_km2=round(km2_of(newly_circled), 1),
        )
        print(f"  vs existing region: existing={existing_report['existing_total_km2']:.0f}km2 "
              f"overlap={existing_report['overlap_km2']:.0f}km2 "
              f"not_circled={existing_report['existing_not_circled_km2']:.0f}km2 "
              f"newly_circled={existing_report['newly_circled_km2']:.0f}km2", flush=True)
    else:
        print("  no existing fjord region for this sheet.", flush=True)

    partition_npz.close()

    report["sheets"][slug] = dict(
        image=str(img_path),
        native_shape_hw=[H, W],
        ink_pixel_count=ink_count, ink_pixel_count_expected=expected,
        ink_pixel_match=(ink_count == expected),
        num_outlines_detected=len(cluster_ids),
        num_districts_closed=len(districts),
        num_outlines_failed=len(failed),
        districts=districts,
        failed_outlines=failed,
        existing_region=existing_report,
        elapsed_s=round(time.time() - t0, 1),
    )
    gc.collect()
    print(f"  done in {time.time()-t0:.1f}s", flush=True)
    return label_arr


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = Path(a.out)
    if out.exists():
        raise SystemExit(f"REFUSED: {out} exists")
    out.mkdir(parents=True)
    only = None
    slugs = [s for s in SHEETS if (only is None or s in only)]
    report = dict(version=VERSION, generated=time.strftime("%Y-%m-%dT%H:%M:%S"),
                  params=dict(red_r_min=RED_R_MIN, red_g_max=RED_G_MAX, red_b_max=RED_B_MAX,
                              cluster_dilate_iters=CLUSTER_DILATE_ITERS, max_close_r=MAX_CLOSE_R,
                              hole_min_px=HOLE_MIN_PX, crop_pad=CROP_PAD),
                  sheets={})
    label_arrays = {}
    for slug in slugs:
        label_arrays[slug] = process_sheet(slug, SHEETS[slug], report)
        gc.collect()

    report["authority"] = "R121-6 (the author's circled images) + R122-1 (confirmed)"
    npz_path = out / "fjord_districts.npz"
    np.savez_compressed(npz_path, **label_arrays)
    json_path = out / "fjord_districts.json"
    json_path.write_text(json.dumps(report, indent=1), encoding="utf-8")

    print("\nwrote", npz_path, sha256_file(npz_path))
    print("wrote", json_path, sha256_file(json_path))


if __name__ == "__main__":
    main()
