#!/usr/bin/env python3
"""c1_stitch_manifest_v1.py -- FREEZE the Stage I base-stitch inputs and contracts (WORLD_STITCH_INSTRUCTIONS §2, §12;
R114) into one generation (Agent N, 2026-10-01; PROPOSED for installation in v3_new_world/modeling/scripts/).

    python c1_stitch_manifest_v1.py --tag 20261002_v1 --out ../intermediates/rf1/world_stitch_manifest_20261002_v1 \
        --source alturasia=drainage_integrity_20261001_c2_alturasia:partition_20260924_v17d_alturasia \
        ... (twelve: the eleven sheets + farhold_group; generation names under rf1 or paths) \
        [--world-art ../intermediates/rf1/c1/_world_land_red8.npy] [--bed-ref ../intermediates/rf1/bathymetry_20260922_v7]

Writes (all JSON; nothing else):
  stitch_input_manifest.json   per source: owner code, heights + partition paths and sha256, dims, dtype, units, datum,
                               nodata policy, transform record + sha256, native step range (km), lake levels (R12 one
                               level; the spread), status evidence (the integrity / sea-cliff / hill-cap gate files of the
                               same generation tag when present, PROVENANCE producer + sha), the structural bed REFERENCE
                               (bed v7: path, sha256, status "coarse structural parent 481 x 1024, built on stitch v1's mask,
                               NOT realised on the new coast"), the world-art raster (R5-4 checks only), code digests.
  grid_and_datum.json          the physics65 / map32k / master grids: shapes, steps, bounds, centre convention, corner
                               geotransforms, radius (cearoi_metric_v1), vertical datum, wrap, polar-boundary policy,
                               off-grid caps.
  source_ownership.json        owner codes; precedence rules (R5-4, R10-3, R107-2, R114-4, R114-5, the Farhold 'foreign'
                               no-vote mask); the measured overlap facts are re-derived by c1_world_stitch_v2.
  field_schema.json            every field of the master / map32k / physics65 products: dtype, units, valid domain, nodata.
  resampling_contract.json     per field semantics and the frozen tolerances (from the Agent N pilot).
  tile_dependencies.json       per master / map32k tile: the contributing sources and the dependency digest.
Refuses when an input hash is unreadable, a source is missing, or a slug is not one of the twelve.
"""
from __future__ import annotations

import argparse
import json
from datetime import date
from pathlib import Path

import numpy as np

import cearoi_world_stitch_lib_v1 as L

SLUG_CODES = {"alturasia": 0, "arisca_ulthwain": 1, "ela_tarem": 2, "kal_torith": 3, "kal_ushar": 4, "karas_guran": 5,
              "kethara": 6, "lp": 7, "maris": 8, "sironia": 9, "polnaria": 10, "farhold_group": 11}
PRODUCERS = ["cearoi_world_stitch_lib_v1.py", "cearoi_s12_sheet_geom_v3.py", "c1_world_master_v1.py",
             "c1_world_raster_2km_v1.py", "c1_world_stitch_v2.py"]
TOLERANCES = dict(
    fraction_closure_abs=2e-6,
    land_area_rel_vs_native=1e-4,
    master_vs_physics65_f_land_p99_abs=0.03,
    map32k_vs_master_area_rel=1e-6,
    titha_summit_exact_m=0.0,
    sil_floors_abs_m=0.0,
    tile_independence="bit-exact (same geographic samples)",
    replay="bit-exact decoded arrays (independent process)",
    note="frozen from the Agent N pilot (scratch, 2026-10-01): windows vs 65 km |f| p99 <= 0.016, full 2-km raster area "
         "-1.8e-7 relative; exact invariants (ownership, IDs, coverage, datums, tile independence) stay exact")


def resolve(p):
    q = Path(p)
    return q if q.exists() else L.RF / p


def transform_record(slug):
    g = L.G3.sheet_geom(slug)
    if g.kind == "azeq":
        p = L.RF / "polnaria_20260918_v4/fit2/polnaria_fit.json"
        kind = "azimuthal_equidistant_south (R10-4 fit)"
    else:
        p = L.RF / f"c1/refit_drymatched_20260918/{slug}/candidate_transform.json"
        kind = "NativeTransform (affine registration refit)" if slug != "farhold_group" else "LatLon group frame (R107-10) as a NativeTransform record"
    return dict(kind=kind, path=str(p), sha256=L.sha256(p))


def status_evidence(slug, int_dir):
    tag = int_dir.name.replace("drainage_integrity_", "").rsplit("_" + slug, 1)[0]
    ev = dict(generation=int_dir.name, tag=tag)
    ij = int_dir / "integrity.json"
    if ij.exists():
        d = json.loads(ij.read_text(encoding="utf-8"))
        ev["integrity"] = {k: d.get(k) for k in ("locked_bitexact", "floors_respected", "cut_cap_respected")}
        ev["integrity"]["unresolved_share_of_land"] = (d.get("after") or {}).get("unresolved_share_of_land")
    pv = int_dir / "PROVENANCE.json"
    if pv.exists():
        d = json.loads(pv.read_text(encoding="utf-8"))
        ev["provenance"] = dict(producer=d["code"]["producer"]["path"], sha256=d["code"]["producer"]["sha256"],
                                run_id=d["run"]["run_id"], authority=d["why"]["authority"])
    else:
        ev["provenance"] = None
    for pref, fn in (("sea_cliff_check_v2_", "sea_cliff_check.json"), ("hill_cap_check_v4_", "hill_cap_check.json")):
        q = int_dir.parent / f"{pref}{tag}_{slug}" / fn
        if q.exists():
            d = json.loads(q.read_text(encoding="utf-8"))
            ev[pref.rstrip("_")] = dict(path=str(q), green=d.get("all_green", d.get("gates_green", None)),
                                        sha256=L.sha256(q))
    return ev


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--tag", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--source", action="append", required=True, help="slug=INTEGRITY_GEN:PARTITION_GEN (names under rf1) or slug=PATH|PATH")
    ap.add_argument("--world-art", default=str(L.RF / "c1/_world_land_red8.npy"))
    ap.add_argument("--bed-ref", default=str(L.RF / "bathymetry_20260922_v7"))
    ap.add_argument("--skip-tile-deps", action="store_true", help="(tests only) omit tile_dependencies.json")
    a = ap.parse_args()
    out = Path(a.out)
    if out.exists():
        raise SystemExit(f"REFUSED (S7-06 guard): {out} exists")
    srcs = []
    seen = set()
    for spec in a.source:
        slug, rest = spec.split("=", 1)
        gen, part = rest.split("|", 1) if "|" in rest else rest.split(":", 1)   # '|' when the values are paths with a drive
        if slug not in SLUG_CODES or slug in seen:
            raise SystemExit(f"REFUSED: unknown or repeated slug {slug}")
        seen.add(slug)
        idir, pdir = resolve(gen), resolve(part)
        hp = idir / f"{slug}_elev_integrity.npy"
        if not hp.exists():
            cand = sorted(idir.glob(f"{slug}_elev_*.npy"))
            if len(cand) != 1:
                raise SystemExit(f"REFUSED: {slug}: no unique heights array in {idir}")
            hp = cand[0]
        pp = pdir / f"{slug}_partition.npz"
        z = np.load(hp, mmap_mode="r")
        P = np.load(pp)
        g = L.G3.sheet_geom(slug)
        H, W = g.frame_shape
        if z.shape != (H, W):
            raise SystemExit(f"REFUSED: {slug}: heights {z.shape} != frame {(H, W)}")
        corners = [(0, 0), (0, W - 1), (H - 1, 0), (H - 1, W - 1), ((H - 1) / 2, (W - 1) / 2)]
        steps = [g.step_at(float(y), float(x)) for y, x in corners]
        lv = L.lake_levels(np.asarray(z), P["cls"], P["lake_id"])
        land = P["land_final"]
        e = dict(slug=slug, owner_code=SLUG_CODES[slug],
                 heights=dict(path=str(hp.resolve()), sha256=L.sha256(hp), dtype=str(z.dtype), shape=[H, W],
                              units="m above the sea-level datum (positive up)", nodata="none: every cell holds a value; "
                              "sea cells 0.0; the partition gives the water identity"),
                 partition=dict(path=str(pp.resolve()), sha256=L.sha256(pp), generation=pdir.name,
                                fields=[k for k in P.files if k != "_meta"],
                                classes={"0": "ocean", "1": "fjord", "2": "lake", "3": "channel", ">=4": "dry land classes"},
                                land_final_includes="lakes and channels (R44 convention)"),
                 transform=transform_record(slug), geometry=g.describe() if hasattr(g, "describe") else dict(kind=g.kind),
                 native_step_km=dict(min=round(min(min(s) for s in steps), 4), max=round(max(max(s) for s in steps), 4)),
                 land_cells=int(land.sum()), lake_levels_m={str(k): v["level_m"] for k, v in lv.items()},
                 lake_level_spread_m={str(k): v["spread_m"] for k, v in lv.items()},
                 has_foreign_mask="foreign" in P.files,
                 status=status_evidence(slug, idir.resolve()))
        srcs.append(e)
        print(f"{slug:16s} {hp.name} {e['heights']['sha256'][:12]} part {pdir.name} lakes {len(lv)} steps {e['native_step_km']}", flush=True)
    if seen != set(SLUG_CODES):
        raise SystemExit(f"REFUSED: the manifest needs all twelve sources; missing {sorted(set(SLUG_CODES) - seen)}")
    srcs.sort(key=lambda e: e["owner_code"])
    here = Path(L.__file__).resolve().parent
    code = {f: L.sha256(here / f) for f in PRODUCERS if (here / f).exists()}
    bed = Path(a.bed_ref)
    bed_files = sorted(p for p in bed.glob("*") if p.is_file())
    manifest = dict(
        schema="cearoi_stitch_input_manifest_v1", tag=a.tag, date=str(date.today()),
        status="BASE STITCH inputs (R114-7 / R114-10): land + water identities; NOT the final detailed assembly",
        authority="R114 (batch 27): R114-1 verify-only polar rules, R114-2 32k map, R114-4 Polnaria's drawing wins, R114-5 "
                  "Kal Torith's tip an off-grid record, R114-6 the four clip coasts completed, R114-7 land-only stitch, "
                  "R114-8 ANY + fractions + pocket passages, R114-10 the base stitch first; WORLD_STITCH_INSTRUCTIONS",
        sources=srcs,
        world_art=dict(path=str(Path(a.world_art).resolve()), sha256=L.sha256(a.world_art),
                       role="R5-4 world-only check and the R6-3 report only (R114-4: Polnaria's drawing wins)"),
        structural_bed_reference=dict(path=str(bed.resolve()), files={p.name: L.sha256(p) for p in bed_files},
                                      status="coarse structural parent (481 x 1024), built on stitch_v1's dilated mask; "
                                             "selected by the manifest (R56-1); NOT resampled into the base stitch and NOT "
                                             "realised on the new coast -- the bathymetry stage does that (R114-7)"),
        code=code, metric=dict(radius_km=L.M.RADIUS_KM, km_per_deg=L.M.KM_PER_DEG, lat_max=L.LAT_MAX,
                               module_sha256=L.sha256(L.SCRIPTS / "cearoi_metric_v1.py")))
    grid = dict(schema="cearoi_grid_and_datum_v1", crs="custom planetary geographic (the Cëaroi sphere), not EPSG:4326",
                radius_km=L.M.RADIUS_KM, km_per_deg=L.M.KM_PER_DEG,
                vertical_datum="metres positive upward relative to mean sea level (0.0); lake surfaces carry their own level",
                convention="north-up, pixel-as-area, centres at half-pixel offsets; row 0 at +84.375; column 0 at 0 E; "
                           "longitude wraps with NO duplicate column; the +-84.375 rows are boundaries, not poles",
                grids={k: dict(H=v["H"], W=v["W"], dlat_deg=v["dlat"], dlon_deg=v["dlon"],
                               corner_geotransform=[0.0, v["dlon"], 0.0, L.LAT_MAX, 0.0, -v["dlat"]],
                               ns_km_per_px=v["dlat"] * L.M.KM_PER_DEG, ew_km_per_px_equator=v["dlon"] * L.M.KM_PER_DEG,
                               tiles=len(L.tiles(k)) if k != "physics65" else None) for k, v in L.GRIDS.items()},
                schedules=L.plan_schedule_check(),
                caps=dict(north="poleward of +84.375: no grid rows; drawn land there (Kal Torith's tip, R114-5) is an "
                                "off-grid record", south="poleward of -84.375: Polnaria's native data kept whole (R6-2); an "
                                "off-grid cap record (area, mean, max) is written by c1_world_stitch_v2"),
                indices="int64 global pixel indices; float64 geometry")
    own = dict(schema="cearoi_source_ownership_v1",
               owner_codes={e["slug"]: e["owner_code"] for e in srcs},
               special_codes={str(L.OWNER_NONE_COVERED): "sea drawn by >= 1 source frame, no land",
                              str(L.OWNER_NONE): "no source frame: ocean by the world default"},
               rules=["1. A source's land is never removed by another source's sea or frame (R5-4 'the zoom-ins' silence is "
                      "not a deletion'; R10-3; R107-2). Where several sources draw land in one target pixel their land "
                      "fractions add (the gate counts such pixels: measured 0 at native resolution, Agent N s02).",
                      "2. The Farhold group's 'foreign' cells (other sheets' land inside its frame) cast no vote.",
                      "3. World-art land with no source land: standalone components would survive (R5-4: none remain); "
                      "fringe components stay ocean (registration fringe, as stitch v1).",
                      "4. R114-4: Polnaria's own drawing wins on its coast; the 603 R6-3 cells stay SEA.",
                      "5. R114-5: land north of +84.375 (Kal Torith's tip, 3,795 km2) is an off-grid record counted in the "
                      "land total; the south cap below -84.375 is Polnaria's off-grid native data (R6-2).",
                      "6. owner = the source with the largest land fraction in the pixel; water identity owned by the "
                      "source whose class dominates; file order is never a tie-breaker (ties impossible: land overlap 0)."],
               lake_uid="(owner code + 1) * 10000 + the source's lake_id")
    schema = dict(schema="cearoi_field_schema_v1", master_and_map32k={
        "f_dry": "float32 [0,1]: dry-land share of the pixel's spherical area",
        "f_lake": "float32 [0,1]: freshwater share (lakes + authored channels; R44 counts it as land)",
        "f_ocean": "float32 [0,1]: marine share (ocean + fjords + water outside every frame); stored as 1 - f_dry - f_lake",
        "z_dry": "float32 m: land surface height aggregated over the DRY fraction only; NaN where f_dry = 0 (never averaged "
                 "with sea or lake surfaces)",
        "zmax": "float32 m: summit layer -- max native dry height in the footprint (nearest cell under enlargement); NaN no dry",
        "zmin": "float32 m: floor layer -- min native dry height in the footprint; NaN where no dry land",
        "water_level": "float32 m: level of the dominant water body (0.0 ocean / fjord; the lake's level; a channel's "
                       "surface); NaN where no water",
        "owner": "uint8: source owner code (source_ownership.json); 254 sea inside >= 1 frame; 255 no frame",
        "water_class": "uint8: dominant water identity 0 none, 1 ocean, 2 fjord, 3 lake, 4 channel",
        "lake_uid": "int32: (owner+1)*10000 + lake_id of the dominant lake (0 none)",
        "valid": "uint8 bits: 1 covered by a source frame, 2 z_dry valid, 4 water fields valid, 8 >= 2 frames, 16 boundary row",
        "coast": "uint8 bits: 1 mixed land/marine pixel, 2 land-dominant pixel beside a marine-dominant one (4-nbr), 4 the "
                 "marine side of that join -- the coastline the marine step joins to (the f_ocean = 0.5 contour)"},
        physics65={"elev_mean": "area-weighted mean of native land (dry + lake surfaces, R44 convention)",
                   "elev_dry_mean": "over dry land", "zmax / zmin": "summit / floor layers",
                   "f_dry / f_lake / f_sea": "area-preserving fractions (ADQ-29 c, R114-8)",
                   "land_any": "the geometry mask (R45-6 a, R114-8)", "land_major": "comparison only", "owner": "uint8"},
        consumer_note="A consumer wanting 'the surface' in a mixed coastal pixel takes z_dry over f_dry, water_level over "
                      "f_lake, and the marine bed (the bathymetry stage) over f_ocean -- never a blended coastal elevation.")
    contract = dict(schema="cearoi_resampling_contract_v1",
                    physics65="forward area binning: every native cell centre -> its world cell, true spherical cell area "
                              "(exact areas; the Agent N prototype s01/s04)",
                    master="inverse map of every master pixel centre into each source (geometry v3); the source's class "
                           "indicators, dry heights and channel surfaces low-passed in the SOURCE frame by a Gaussian of "
                           "variance equal to the footprint box (sigma = s / sqrt(12), truncate 4) where the native cell is "
                           "finer; bilinear sampling (bounded, no overshoot) -- an enlargement where the native cell is "
                           "coarser (effective resolution = the source's native step, recorded per source); fractions "
                           "normalised by the in-frame weight; heights within the dry domain; summit / floor by max / min "
                           "filters over the footprint box; categorical lake id by the maximum over the footprint box (>= 3 x 3)",
                    map32k="EXACT separable area overlap aggregation of the master: weights = R^2 x lon overlap (rad) x "
                           "(sin lat_n - sin lat_s) over each overlap; fractions and dry heights (weighted by f_dry x area) "
                           "aggregated, summit / floor by max / min over overlapping master pixels, categorical fields by "
                           "the area-dominant master value (land owner by land area, water identity by water area)",
                    tile_independence="the footprint is constant per affine source and fixed per global 256 x 256 target "
                                      "block on the azimuthal sheet; source-side padding >= the kernel radius; coast flags "
                                      "from a 1-pixel computed halo -> a pixel's value never depends on the execution tile",
                    any_land_full_land=False, mixed_coastal_elevation_average=False, no_data_zero=False,
                    tolerances=TOLERANCES)
    deps = {}
    if not a.skip_tile_deps:
        policy = dict(lib=L.LIB_VERSION, fields=[f for f, _ in L.MASTER_FIELDS])
        for gname in ("master", "map32k"):
            rows = []
            for t in L.tiles(gname):
                ss = L.tile_sources(manifest, gname, t) if gname == "master" else None
                ents = [e for e in srcs if ss is None or e["slug"] in ss]
                rows.append(dict(t, sources=ss if ss is not None else "the master tiles under its footprint",
                                 dependency_digest=L.dependency_digest(t, gname, ents, code, policy)))
            deps[gname] = rows
            print(f"{gname}: {len(rows)} tiles; with sources {sum(1 for r in rows if r['sources'])}", flush=True)
    out.mkdir(parents=True)
    for name, obj in (("stitch_input_manifest.json", manifest), ("grid_and_datum.json", grid),
                      ("source_ownership.json", own), ("field_schema.json", schema),
                      ("resampling_contract.json", contract)):
        (out / name).write_text(json.dumps(obj, indent=1, default=float), encoding="utf-8")
    if deps:
        (out / "tile_dependencies.json").write_text(json.dumps(deps, indent=1), encoding="utf-8")
    print(f"MANIFEST_OK {out.name}: {len(srcs)} sources; schedules {grid['schedules']}")


if __name__ == "__main__":
    main()
