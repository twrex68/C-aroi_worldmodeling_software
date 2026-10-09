"""run_build2.py -- S13 W1 deliverable 5 REBUILD: continent-ID rasters from the author's corrected split lines
(AUTHOR_RULINGS_2026-10-04_R126.md). Rebuilds ONLY lp and arisca_ulthwain (the two split sheets); copies the
other ten sheets' rasters byte-identically from the predecessor workspace (builder_CID) per the brief ("The ten
other sheets' rasters are unchanged -- copy them from builder_CID byte-identically").

Scoped builder run. Writes ONLY into this workspace directory. Reads MOD and the predecessor workspace
read-only.
"""
from __future__ import annotations

import csv
import json
import platform
import shutil
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cid_lib2 as L

WORKDIR = Path(__file__).resolve().parent
RF = L.RF
ROOT = L.ROOT
PRED = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_CID")

AUTHOR_RULING = ROOT / "AUTHOR_RULINGS_2026-10-04_R126.md"
LP_IMAGE = ROOT / "Review" / "Cearoi reference images" / "lp_continent_split_plate- corrected.png"
AU_IMAGE = ROOT / "Review" / "Cearoi reference images" / "arisca_ulthwain_continent_split_plate corrected.png"
LP_DRAFT_PLATE = PRED / "lp_continent_split_plate.png"
AU_DRAFT_PLATE = PRED / "arisca_ulthwain_continent_split_plate.png"

COPIED_SHEETS = ["ela_tarem", "alturasia", "kal_torith", "kal_ushar", "karas_guran",
                  "kethara", "maris", "polnaria", "sironia", "farhold_group"]

BASIN_DIR_TMPL = "basin_inventory2_20261004_w1_{slug}"
BASIN_MIN_KM2 = 1000.0
BASIN_KIND = "mountain_enclosed"
MAX_GAP_KM = 50.0


def copy_single(slug: str, report: dict):
    """Byte-identical copy of the predecessor's single-continent raster + json."""
    src_npy = PRED / f"{slug}_continent_ids.npy"
    src_json = PRED / f"{slug}_continent_ids.json"
    dst_npy = WORKDIR / f"{slug}_continent_ids.npy"
    dst_json = WORKDIR / f"{slug}_continent_ids.json"
    shutil.copyfile(src_npy, dst_npy)
    shutil.copyfile(src_json, dst_json)
    assert L.sha256_file(src_npy) == L.sha256_file(dst_npy)
    assert L.sha256_file(src_json) == L.sha256_file(dst_json)
    cid = np.load(dst_npy)
    name = L.SINGLE_NAMES[slug]
    area = L.area_by_id(slug, cid, [1])[1]
    report["sheets"][slug] = dict(
        kind="single_copied_from_predecessor", source_npy=str(src_npy), source_sha256=L.sha256_file(src_npy),
        shape=list(cid.shape), continent_ids={1: name}, land_km2=round(area, 2),
        npy=dst_npy.name, json=dst_json.name,
    )
    return {1: dict(name=name, land_km2=area, cid_array=cid)}


def rebuild_split(slug: str, H_expected: int, corrected_image: Path, draft_plate: Path,
                   west_name: str, east_name: str, report: dict):
    land, ppath, phash = L.load_land(slug)
    H, W = land.shape
    assert H == H_expected, (slug, H, H_expected)

    corr_rgb, draft_rgb, diff, reg_diag = L.registration_diff(corrected_image, draft_plate)
    row_native, col_native, extract_diag = L.authored_knots_native(slug, H, W, corr_rgb, diff)
    col_line, fit_for_barrier, gap_diag = L.build_col_line_with_gap_check(
        slug, H, W, land, row_native, col_native, max_gap_km=MAX_GAP_KM)
    cid, split_diag = L.two_sided_split(land, col_line, fit_for_barrier)

    name = {1: west_name, 2: east_name}
    npy, js = L.save_npy_json(WORKDIR, slug, cid, {0: "non-land", 1: west_name, 2: east_name})
    areas = L.area_by_id(slug, cid, [1, 2])
    g = L.geom_for(slug, H, W)
    ys1, xs1 = np.where(cid == 1)
    ys2, xs2 = np.where(cid == 2)
    lat1, lon1 = g.latlon(np.array([ys1[len(ys1) // 2]], np.float64), np.array([xs1[len(xs1) // 2]], np.float64))
    lat2, lon2 = g.latlon(np.array([ys2[len(ys2) // 2]], np.float64), np.array([xs2[len(xs2) // 2]], np.float64))

    report["sheets"][slug] = dict(
        kind="split_rebuilt_from_author_line",
        author_ruling=str(AUTHOR_RULING.relative_to(ROOT)), author_ruling_sha256=L.sha256_file(AUTHOR_RULING),
        corrected_image=str(corrected_image.relative_to(ROOT)), corrected_image_sha256=L.sha256_file(corrected_image),
        draft_plate_reference=str(draft_plate), draft_plate_sha256=L.sha256_file(draft_plate),
        partition_path=str(ppath.relative_to(ROOT)), partition_sha256=phash,
        registration=reg_diag, line_extraction=extract_diag, gap_and_extension=gap_diag,
        shape=[H, W], continent_ids={1: west_name, 2: east_name},
        split_diagnostics=split_diag,
        sample_point_check=dict(west_sample_lat=round(float(lat1[0]), 3), west_sample_lon=round(float(lon1[0]), 3),
                                 east_sample_lat=round(float(lat2[0]), 3), east_sample_lon=round(float(lon2[0]), 3)),
        land_km2={west_name: round(areas[1], 2), east_name: round(areas[2], 2)},
        npy=npy.name, json=js.name,
    )
    return {1: dict(name=west_name, land_km2=areas[1], cid_array=cid),
            2: dict(name=east_name, land_km2=areas[2], cid_array=cid)}


def basin_counts_for_sheet(slug: str, cid_info: dict):
    csv_path = RF / BASIN_DIR_TMPL.format(slug=slug) / "basin_inventory.csv"
    if not csv_path.exists():
        return None, dict(missing=str(csv_path))
    out = {info["name"]: dict(count=0, basin_ids=[]) for info in cid_info.values()}
    cid_lookup = {cid_val: info["name"] for cid_val, info in cid_info.items()}
    any_array = next(iter(cid_info.values()))["cid_array"]
    H, W = any_array.shape
    unresolved = []
    with open(csv_path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row.get("kind_v2") != BASIN_KIND:
                continue
            try:
                area_km2 = float(row["area_km2"])
            except (TypeError, ValueError):
                continue
            if area_km2 < BASIN_MIN_KM2:
                continue
            y = int(round(float(row["sink_y"])))
            x = int(round(float(row["sink_x"])))
            if not (0 <= y < H and 0 <= x < W):
                unresolved.append(row["id"])
                continue
            cval = int(any_array[y, x])
            cname = cid_lookup.get(cval)
            if cname is None:
                unresolved.append(row["id"])
                continue
            out[cname]["count"] += 1
            out[cname]["basin_ids"].append(row["id"])
    return out, dict(csv_path=str(csv_path.relative_to(ROOT)), csv_sha256=L.sha256_file(csv_path),
                      min_km2=BASIN_MIN_KM2, kind_v2_filter=BASIN_KIND, unresolved_basin_ids=unresolved)


def main():
    t_all = L.Timer("all")
    with t_all:
        report = dict(sheets={}, sources={}, timing={}, env={})
        report["env"] = dict(python=sys.version, platform=platform.platform(), numpy=np.__version__)
        report["sources"]["author_ruling_R126"] = dict(
            doc=str(AUTHOR_RULING.relative_to(ROOT)), sha256=L.sha256_file(AUTHOR_RULING),
            quote="arisca_ulthwain_continent_split_plate corrected.png and lp_continent_split_plate- corrected.png "
                  "have the correct splits in yellow. For LP lishan is the left side, palantine the right. For UA "
                  "ulthwain is the left side and arisca the right.",
        )

        cid_infos = {}
        for slug in COPIED_SHEETS:
            with L.Timer(slug) as t:
                cid_infos[slug] = copy_single(slug, report)
            report["timing"][slug] = round(t.dt, 2)
            print(f"{slug}: copied, {t.dt:.3f}s", flush=True)

        with L.Timer("lp") as t:
            cid_infos["lp"] = rebuild_split("lp", 7572, LP_IMAGE, LP_DRAFT_PLATE, "Lishan", "Palantine", report)
        report["timing"]["lp"] = round(t.dt, 2)
        print(f"lp: rebuilt, {t.dt:.2f}s  {report['sheets']['lp']['land_km2']}", flush=True)

        with L.Timer("arisca_ulthwain") as t:
            cid_infos["arisca_ulthwain"] = rebuild_split(
                "arisca_ulthwain", 4722, AU_IMAGE, AU_DRAFT_PLATE, "Ulthwain", "Arisca", report)
        report["timing"]["arisca_ulthwain"] = round(t.dt, 2)
        print(f"arisca_ulthwain: rebuilt, {t.dt:.2f}s  {report['sheets']['arisca_ulthwain']['land_km2']}", flush=True)

        continents = []
        for slug, info in cid_infos.items():
            basin_out, basin_meta = basin_counts_for_sheet(slug, info)
            for cid_val, cinfo in info.items():
                name = cinfo["name"]
                entry = dict(name=name, sheet=slug, continent_id=cid_val,
                             land_km2=round(cinfo["land_km2"], 2), land_sqmi=round(cinfo["land_km2"] / L.SQMI_KM2, 2))
                if basin_out is not None:
                    b = basin_out.get(name, dict(count=0, basin_ids=[]))
                    entry["enclosed_basins_ge_1000km2"] = dict(count=b["count"], basin_ids=b["basin_ids"])
                else:
                    entry["enclosed_basins_ge_1000km2"] = dict(count=None, note=basin_meta)
                entry["basin_source"] = basin_meta if basin_out is not None else None
                continents.append(entry)

        summary = dict(
            generated_by="builder_CID2/run_build2.py",
            status="REBUILT from AUTHOR_RULINGS_2026-10-04_R126.md's corrected split lines; tracked nothing (the "
                   "integrator installs); supersedes the DRAFT continent_summary.json in builder_CID",
            basin_filter=dict(kind_v2=BASIN_KIND, min_area_km2=BASIN_MIN_KM2),
            continents=continents,
            total_land_km2=round(sum(c["land_km2"] for c in continents), 2),
            total_enclosed_basins=sum(c["enclosed_basins_ge_1000km2"]["count"] or 0 for c in continents
                                       if c["enclosed_basins_ge_1000km2"].get("count") is not None),
        )
        with open(WORKDIR / "continent_summary2.json", "w", encoding="utf-8") as f:
            json.dump(summary, f, indent=2, ensure_ascii=False)

    report["timing"]["TOTAL"] = round(t_all.dt, 2)
    report["peak_mem_mb"] = round(L.peak_mem_mb(), 1)
    with open(WORKDIR / "run_report2.json", "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False, default=str)
    print("TOTAL", report["timing"]["TOTAL"], "s, peak mem", report["peak_mem_mb"], "MB", flush=True)


if __name__ == "__main__":
    main()
