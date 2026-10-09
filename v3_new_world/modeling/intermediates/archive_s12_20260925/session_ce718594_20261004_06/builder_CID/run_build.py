"""run_build.py -- S13 W1 deliverable 5: DRAFT continent-ID rasters, one per sheet, + continent_summary.json.

Scoped builder run. Writes ONLY into this workspace directory. Reads MOD read-only.
"""
from __future__ import annotations

import csv
import json
import platform
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cid_lib as L

WORKDIR = Path(__file__).resolve().parent
RF = L.RF

# LP-E008 / D02 (R35-4 L2 datum) -- "interior mountain range created by the Lishan continent subducting WEST
# under Palantine" -- districts v9 (districts_20260920_v9/lp_districts.json+.npz), v6_instance 8.
LP_DISTRICTS_NPZ = RF / "districts_20260920_v9" / "lp_districts.npz"
LP_DISTRICTS_JSON = RF / "districts_20260920_v9" / "lp_districts.json"
LP_E008_INSTANCE = 8
LP_BLOCK_PX = 96

# AU: no explicit "B6" tag inside the district/range-atlas records; matched [PROPOSED] to
# ARISCA_ULTHWAIN-E018 / atlas AU-R01 -- the largest range on the sheet, noted "collision front geometry (author
# round 3): the Y-shaped system is the FRONT", fabric grain theta_native_deg=86.5 (near east-west, matching
# canon's "sharply east-west range" for B6 / Meridian Suture / "the Ridgeline"). districts v10
# (districts_20260920_v10/arisca_ulthwain_districts.json+.npz), v6_instance 18.
AU_DISTRICTS_NPZ = RF / "districts_20260920_v10" / "arisca_ulthwain_districts.npz"
AU_DISTRICTS_JSON = RF / "districts_20260920_v10" / "arisca_ulthwain_districts.json"
AU_E018_INSTANCE = 18
AU_BLOCK_PX = 96

CANON_SOURCE = L.ROOT / "canon_final" / "02_geology_and_tectonics_NARRATIVE.md"
CANON_SOURCE2 = L.ROOT / "canon_final" / "02_geology_and_tectonics_REFRESHER.md"
AU_RIFT_NOTE_SOURCE = L.ROOT / "v3_new_world" / "CEAROI_V3_MAP_BUILD_INSTRUCTIONS.md"

BASIN_DIR_TMPL = "basin_inventory2_20261004_w1_{slug}"
BASIN_MIN_KM2 = 1000.0
BASIN_KIND = "mountain_enclosed"


def process_single(slug: str, report: dict):
    land, ppath, phash = L.load_land(slug)
    H, W = land.shape
    cid = land.astype(np.uint8)  # 1 = land, 0 = sea
    name = L.SINGLE_NAMES[slug]
    npy, js = L.save_npy_json(WORKDIR, slug, cid, {0: "non-land", 1: name})
    area = L.area_by_id(slug, cid, [1])[1]
    report["sheets"][slug] = dict(
        kind="single", partition_path=str(ppath.relative_to(L.ROOT)), partition_sha256=phash,
        shape=[H, W], continent_ids={1: name}, land_km2=round(area, 2),
        npy=str(npy.name), json=str(js.name),
    )
    return {1: dict(name=name, land_km2=area, cid_array=cid)}


def process_split(slug: str, districts_npz: Path, districts_json: Path, instance_id: int, block_px: int,
                   west_name: str, east_name: str, match_note: str, report: dict):
    land, ppath, phash = L.load_land(slug)
    H, W = land.shape
    dhash = L.sha256_file(districts_npz)
    djhash = L.sha256_file(districts_json)
    mask_blk = L.block_instance_mask(districts_npz, instance_id)
    col_line, fit = L.crest_line_from_blocks(mask_blk, block_px, H, W)
    cid, diag = L.two_sided_split(land, col_line, fit)
    name = {1: west_name, 2: east_name}
    npy, js = L.save_npy_json(WORKDIR, slug, cid, {0: "non-land", 1: west_name, 2: east_name})
    areas = L.area_by_id(slug, cid, [1, 2])
    # sample lon at the two seed centroids, to double-check west/east against true longitude, not just raster column
    g = L.geom_for(slug, H, W)
    ys1, xs1 = np.where(cid == 1)
    ys2, xs2 = np.where(cid == 2)
    lat1, lon1 = g.latlon(np.array([ys1[len(ys1) // 2]], np.float64), np.array([xs1[len(xs1) // 2]], np.float64))
    lat2, lon2 = g.latlon(np.array([ys2[len(ys2) // 2]], np.float64), np.array([xs2[len(xs2) // 2]], np.float64))
    report["sheets"][slug] = dict(
        kind="split", partition_path=str(ppath.relative_to(L.ROOT)), partition_sha256=phash,
        districts_npz=str(districts_npz.relative_to(L.ROOT)), districts_npz_sha256=dhash,
        districts_json=str(districts_json.relative_to(L.ROOT)), districts_json_sha256=djhash,
        v6_instance=instance_id, block_px=block_px, match_note=match_note,
        shape=[H, W], continent_ids={1: west_name, 2: east_name},
        crest_line_fit=fit,
        split_diagnostics=diag,
        sample_point_check=dict(west_sample_lat=round(float(lat1[0]), 3), west_sample_lon=round(float(lon1[0]), 3),
                                 east_sample_lat=round(float(lat2[0]), 3), east_sample_lon=round(float(lon2[0]), 3)),
        land_km2={west_name: round(areas[1], 2), east_name: round(areas[2], 2)},
        npy=str(npy.name), json=str(js.name),
    )
    return {1: dict(name=west_name, land_km2=areas[1], cid_array=cid),
            2: dict(name=east_name, land_km2=areas[2], cid_array=cid)}


def basin_counts_for_sheet(slug: str, cid_info: dict):
    """Returns {continent_name: {"count": n, "basin_ids": [...]}} for mountain_enclosed basins >= 1000 km2,
    looked up at (sink_y, sink_x) against this sheet's continent-id raster."""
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
    return out, dict(csv_path=str(csv_path.relative_to(L.ROOT)), csv_sha256=L.sha256_file(csv_path),
                      min_km2=BASIN_MIN_KM2, kind_v2_filter=BASIN_KIND, unresolved_basin_ids=unresolved)


def main():
    t_all = L.Timer("all")
    with t_all:
        report = dict(sheets={}, sources={}, timing={}, env={})
        report["env"] = dict(python=sys.version, platform=platform.platform(), numpy=np.__version__)

        report["sources"]["canon_LP_split"] = dict(
            doc=str(CANON_SOURCE.relative_to(L.ROOT)), sha256=L.sha256_file(CANON_SOURCE),
            quote="Lishan & Palantine -- the north-west continent, ... a single mass welded along the B1 suture: "
                  "Lishan the western half, Palantine the eastern half (and the Riftlands).",
        )
        report["sources"]["canon_AU_split"] = dict(
            doc=str(CANON_SOURCE.relative_to(L.ROOT)), sha256=L.sha256_file(CANON_SOURCE),
            doc2=str(CANON_SOURCE2.relative_to(L.ROOT)), sha256_2=L.sha256_file(CANON_SOURCE2),
            quote="Ulthwain & Arisca -- the southern continent, ... two halves of equal mass divided along the "
                  "Ridgeline (the B6 Meridian Suture): Ulthwain west, Arisca east (author-confirmed).",
            b6_definition_source=str(CANON_SOURCE.relative_to(L.ROOT)),
            b6_definition_quote="B6 -- Meridian Suture (continental collision): the sharply east-west range where "
                                 "the Meridian arm accreted onto Santhoman.",
            CONFLICT_FLAG=dict(
                doc=str(AU_RIFT_NOTE_SOURCE.relative_to(L.ROOT)), sha256=L.sha256_file(AU_RIFT_NOTE_SOURCE),
                quote="The Arisca/Ulthwain B6 boundary is an active rift (author-locked) -- rift-flank ranges + "
                      "divergence carry into L2/L3, not a collision suture.",
                note="OPEN QUESTION (not resolved by this builder): canon_final/02_geology_and_tectonics_"
                     "NARRATIVE.md calls B6 a continental-collision suture; CEAROI_V3_MAP_BUILD_INSTRUCTIONS.md "
                     "calls the same B6 an active rift, author-locked. Both agree on the geography (Ulthwain "
                     "west / Arisca east, equal halves) and both agree it is NOT a subduction-volcanic belt. "
                     "Flagged for the author/integrator; not adjudicated here.",
            ),
        )

        cid_infos = {}

        for slug in ["ela_tarem", "alturasia", "kal_torith", "kal_ushar", "karas_guran",
                     "kethara", "maris", "polnaria", "sironia", "farhold_group"]:
            with L.Timer(slug) as t:
                cid_infos[slug] = process_single(slug, report)
            report["timing"][slug] = round(t.dt, 2)
            print(f"{slug}: {t.dt:.2f}s  land_km2={report['sheets'][slug]['land_km2']:.1f}", flush=True)

        with L.Timer("lp") as t:
            cid_infos["lp"] = process_split(
                "lp", LP_DISTRICTS_NPZ, LP_DISTRICTS_JSON, LP_E008_INSTANCE, LP_BLOCK_PX,
                "Lishan", "Palantine",
                match_note="LP-E008 / class D02, v6_instance 8 -- the L2 datum named verbatim in the brief "
                            "(R35-4: 'interior mountain range created by the Lishan continent subducting WEST "
                            "under Palantine'). Direct ID match, not a proposed guess.",
                report=report)
        report["timing"]["lp"] = round(t.dt, 2)
        print(f"lp: {t.dt:.2f}s  {report['sheets']['lp']['land_km2']}", flush=True)

        with L.Timer("arisca_ulthwain") as t:
            cid_infos["arisca_ulthwain"] = process_split(
                "arisca_ulthwain", AU_DISTRICTS_NPZ, AU_DISTRICTS_JSON, AU_E018_INSTANCE, AU_BLOCK_PX,
                "Ulthwain", "Arisca",
                match_note="[PROPOSED MATCH] ARISCA_ULTHWAIN-E018 / atlas AU-R01, v6_instance 18 -- no district "
                            "or range-atlas record carries an explicit 'B6' tag. Matched by elimination: it is "
                            "the sheet's largest range (176 blocks / 7.0M km2 footprint, of only 4 ranges total), "
                            "explicitly noted 'collision front geometry ... the Y-shaped system is the FRONT', "
                            "and its measured rock-fabric grain theta_native_deg=86.5 degrees is near east-west, "
                            "matching canon's description of B6 as 'the sharply east-west range'. The other 3 "
                            "ranges' axis bearings (35.8, 149.8, 125.1 deg) and fabric do not match as well.",
                report=report)
        report["timing"]["arisca_ulthwain"] = round(t.dt, 2)
        print(f"arisca_ulthwain: {t.dt:.2f}s  {report['sheets']['arisca_ulthwain']['land_km2']}", flush=True)

        # ---- continent_summary.json -----------------------------------------------------------------------
        continents = []
        for slug, info in cid_infos.items():
            basin_out, basin_meta = basin_counts_for_sheet(slug, info)
            for cid_val, cinfo in info.items():
                name = cinfo["name"]
                entry = dict(
                    name=name, sheet=slug, continent_id=cid_val,
                    land_km2=round(cinfo["land_km2"], 2),
                    land_sqmi=round(cinfo["land_km2"] / L.SQMI_KM2, 2),
                )
                if basin_out is not None:
                    b = basin_out.get(name, dict(count=0, basin_ids=[]))
                    entry["enclosed_basins_ge_1000km2"] = dict(count=b["count"], basin_ids=b["basin_ids"])
                else:
                    entry["enclosed_basins_ge_1000km2"] = dict(count=None, note=basin_meta)
                entry["basin_source"] = basin_meta if basin_out is not None else None
                continents.append(entry)

        summary = dict(
            generated_by="builder_CID/run_build.py",
            status="DRAFT -- awaiting the author's confirmation plate review (R117-2 / plan r2 S13 W1 item 5)",
            basin_filter=dict(kind_v2=BASIN_KIND, min_area_km2=BASIN_MIN_KM2),
            continents=continents,
            total_land_km2=round(sum(c["land_km2"] for c in continents), 2),
            total_enclosed_basins=sum(c["enclosed_basins_ge_1000km2"]["count"] or 0 for c in continents
                                       if c["enclosed_basins_ge_1000km2"].get("count") is not None),
        )
        with open(WORKDIR / "continent_summary.json", "w", encoding="utf-8") as f:
            json.dump(summary, f, indent=2, ensure_ascii=False)

        report["peak_mem_mb"] = round(L.peak_mem_mb(), 1)
    report["timing"]["TOTAL"] = round(t_all.dt, 2)
    report["peak_mem_mb"] = round(L.peak_mem_mb(), 1)
    with open(WORKDIR / "run_report.json", "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False, default=str)
    print("TOTAL", report["timing"]["TOTAL"], "s, peak mem", report["peak_mem_mb"], "MB", flush=True)


if __name__ == "__main__":
    main()
